import { useCallback, useEffect, useRef, useState } from 'react'
import type { ChatAdapter, ChatMessage, ChatRequest, ChatResponse, UiError } from '../types/chat'
import { MAX_HISTORY_TURNS, MAX_MESSAGE_CODE_POINTS } from '../types/chat'

type Operation = { request: ChatRequest; target?: string }
const safeError = (value: unknown): UiError => {
  if (value && typeof value === 'object' && 'code' in value && 'message' in value && 'retryable' in value) {
    const candidate = value as UiError
    const copy: Partial<Record<UiError['code'], string>> = {
      NETWORK_ERROR: 'Chưa gửi được tin nhắn. Bạn kiểm tra kết nối rồi thử lại nhé.',
      TIMEOUT: 'Phản hồi mất nhiều thời gian hơn dự kiến. Bạn có thể thử lại tin này.',
      SERVICE_UNAVAILABLE: 'Trợ lý đang gián đoạn. Bạn có thể thử lại sau.',
      INVALID_RESPONSE: 'Chưa đọc được phản hồi. Bạn có thể thử lại tin này.',
      CANCELLED: 'Đã dừng chờ phản hồi.',
    }
    return { code: candidate.code, message: copy[candidate.code] ?? 'Chưa xử lý được yêu cầu. Bạn thử lại sau nhé.',
      retryable: candidate.retryable === true }
  }
  return { code: 'UNKNOWN_ERROR', message: 'Chưa gửi được tin nhắn. Bạn thử lại nhé.', retryable: true }
}

export function useChat(adapter: ChatAdapter) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [draft, updateDraft] = useState('')
  const [sending, setSending] = useState(false)
  const [error, setError] = useState<UiError | null>(null)
  const [pendingRequest, setPendingRequest] = useState<ChatRequest | null>(null)
  const [announcement, setAnnouncement] = useState('')
  const sessionId = useRef(crypto.randomUUID())
  const messagesRef = useRef(messages)
  const draftRef = useRef(draft)
  const active = useRef(false)
  const mounted = useRef(true)
  const controller = useRef<AbortController | null>(null)
  const failed = useRef<Operation | null>(null)
  const requests = useRef(new Map<string, ChatRequest>())
  const setDraft = useCallback((value: string) => { draftRef.current = value; updateDraft(value) }, [])
  useEffect(() => { messagesRef.current = messages }, [messages])
  useEffect(() => { mounted.current = true; return () => { mounted.current = false; controller.current?.abort() } }, [])

  const perform = useCallback(async ({ request, target }: Operation, appendUser: boolean) => {
    if (active.current) return
    active.current = true
    const abort = new AbortController()
    controller.current = abort
    requests.current.set(request.requestId, request)
    setSending(true)
    setError(null)
    setPendingRequest(request)
    setAnnouncement('Đang xử lý câu hỏi. Bạn vẫn có thể đọc hoặc soạn tin tiếp theo.')
    if (appendUser) {
      setMessages(previous => [...previous, { id: `user-${request.requestId}`, role: 'user', text: request.message,
        createdAt: new Date().toISOString(), requestId: request.requestId, delivery: 'pending' }])
    } else if (!target) {
      setMessages(previous => previous.map(message => message.requestId === request.requestId && message.role === 'user'
        ? { ...message, delivery: 'pending' } : message))
    }
    try {
      const response: ChatResponse = await adapter.send(request, { signal: abort.signal })
      if (!mounted.current || abort.signal.aborted) return
      if (response.requestId !== request.requestId || !response.replyText.trim() ||
          (response.productResult === 'found' && response.products.length === 0)) {
        throw { code: 'INVALID_RESPONSE', message: '', retryable: true } satisfies UiError
      }
      const reply: ChatMessage = { id: target ?? `assistant-${request.requestId}`, role: 'assistant',
        text: response.replyText, createdAt: new Date().toISOString(), requestId: request.requestId,
        products: response.products, productResult: response.productResult, status: response.status }
      setMessages(previous => {
        const delivered = previous.map(message => message.requestId === request.requestId && message.role === 'user'
          ? { ...message, delivery: 'sent' as const } : message)
        return target ? delivered.map(message => message.id === target ? reply : message) : [...delivered, reply]
      })
      failed.current = null
      setPendingRequest(null)
      if (!target && draftRef.current.trim() === request.message) setDraft('')
      setAnnouncement(`Trợ lý đã phản hồi. ${response.replyText.slice(0, 180)}`)
    } catch (cause: unknown) {
      if (!mounted.current || abort.signal.aborted) return
      failed.current = { request, target }
      setError(safeError(cause))
      if (!target) setMessages(previous => previous.map(message => message.requestId === request.requestId && message.role === 'user'
        ? { ...message, delivery: 'failed' } : message))
      setAnnouncement('')
    } finally {
      if (mounted.current && controller.current === abort) {
        active.current = false
        setSending(false)
      }
    }
  }, [adapter, setDraft])

  const send = useCallback(() => {
    const text = draftRef.current.trim()
    if (!text || Array.from(draftRef.current).length > MAX_MESSAGE_CODE_POINTS || active.current) return
    if (failed.current && !failed.current.target && failed.current.request.message === text) {
      void perform(failed.current, false)
      return
    }
    const history = messagesRef.current.filter(message => message.delivery !== 'failed' && message.delivery !== 'pending')
      .slice(-MAX_HISTORY_TURNS).map(({ role, text: content }) => ({ role, content }))
    const request: ChatRequest = { requestId: crypto.randomUUID(), conversationId: sessionId.current, message: text, history }
    void perform({ request }, true)
  }, [perform])
  const retry = useCallback(() => { if (failed.current) void perform(failed.current, false) }, [perform])
  const retryProducts = useCallback((message: ChatMessage) => {
    const request = message.requestId ? requests.current.get(message.requestId) : undefined
    if (request) void perform({ request, target: message.id }, false)
  }, [perform])
  const retryAvailable = !sending && error?.retryable === true && !!failed.current &&
    (!!failed.current.target || draft.trim() === failed.current.request.message)
  return { messages, draft, setDraft, sending, error, pendingRequest, send, retry, retryProducts, retryAvailable, announcement }
}
