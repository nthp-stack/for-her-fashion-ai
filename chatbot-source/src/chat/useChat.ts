import { useCallback, useEffect, useRef, useState } from 'react'
import type { ChatAdapter, ChatMessage, ChatRequest, ChatResponse, UiError } from '../types/chat'
import { MAX_HISTORY_TURNS, MAX_MESSAGE_CODE_POINTS } from '../types/chat'

type Operation = { request: ChatRequest; target?: string; source?: 'composer' | 'component'; draftVersion?: number }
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
  const draftVersion = useRef(0)
  const active = useRef(false)
  const mounted = useRef(true)
  const controller = useRef<AbortController | null>(null)
  const failed = useRef<Operation | null>(null)
  const requests = useRef(new Map<string, ChatRequest>())
  const setDraft = useCallback((value: string) => { draftVersion.current++; draftRef.current = value; updateDraft(value) }, [])
  useEffect(() => { messagesRef.current = messages }, [messages])
  useEffect(() => { mounted.current = true; return () => { mounted.current = false; controller.current?.abort() } }, [])

  const perform = useCallback(async (operation: Operation, appendUser: boolean) => {
    const { request, target } = operation
    if (active.current) return
    active.current = true
    const abort = new AbortController()
    let acceptingProgress = true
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
      const response: ChatResponse = await adapter.send(request, { signal: abort.signal, onProgress: progress => {
        if (!acceptingProgress || !mounted.current || abort.signal.aborted || controller.current !== abort || progress.requestId !== request.requestId ||
          progress.status !== 'need_backend_data' || !progress.replyText?.trim()) return
        const interim: ChatMessage = { id: target ?? `assistant-${request.requestId}`, role: 'assistant',
          text: progress.replyText, createdAt: new Date().toISOString(), requestId: request.requestId, phase: 'pending_backend' }
        setMessages(previous => previous.some(message => message.id === interim.id)
          ? previous.map(message => message.id === interim.id ? interim : message) : [...previous, interim])
        setAnnouncement(progress.replyText)
      } })
      acceptingProgress = false
      if (!mounted.current || abort.signal.aborted) return
      if (response.requestId !== request.requestId || (!response.replyText.trim() && !response.components?.length) ||
          (response.productResult === 'found' && response.products.length === 0)) {
        throw { code: 'INVALID_RESPONSE', message: '', retryable: true } satisfies UiError
      }
      const reply: ChatMessage = { id: target ?? `assistant-${request.requestId}`, role: 'assistant',
        text: response.replyText, createdAt: new Date().toISOString(), requestId: request.requestId,
        products: response.products, productResult: response.productResult, status: response.status,
        components: response.components, handoff: response.handoff, phase: 'complete' }
      setMessages(previous => {
        const delivered = previous.map(message => message.requestId === request.requestId && message.role === 'user'
          ? { ...message, delivery: 'sent' as const } : message)
        return delivered.some(message => message.id === reply.id)
          ? delivered.map(message => message.id === reply.id ? reply : message) : [...delivered, reply]
      })
      failed.current = null
      setPendingRequest(null)
      if (!target && operation.source !== 'component' && draftRef.current.trim() === request.message &&
          (operation.draftVersion === undefined || operation.draftVersion === draftVersion.current)) setDraft('')
      setAnnouncement(`Trợ lý đã phản hồi. ${response.replyText.slice(0, 180)}`)
    } catch (cause: unknown) {
      if (!mounted.current || abort.signal.aborted) return
      failed.current = operation
      setError(safeError(cause))
      setMessages(previous => previous.map(message => message.requestId !== request.requestId ? message
        : message.role === 'user' && !target ? { ...message, delivery: 'failed' }
        : message.phase === 'pending_backend' ? { ...message, phase: 'interrupted' } : message))
      setAnnouncement('')
    } finally {
      acceptingProgress = false
      if (mounted.current && controller.current === abort) {
        active.current = false
        setSending(false)
      }
    }
  }, [adapter, setDraft])

  const sendText = useCallback((value: string, source: 'composer' | 'component' = 'component'): boolean => {
    const text = value.trim()
    if (!text || Array.from(value).length > MAX_MESSAGE_CODE_POINTS || active.current) return false
    if (failed.current && !failed.current.target && failed.current.request.message === text) {
      void perform({ ...failed.current, source, draftVersion: draftVersion.current }, false)
      return true
    }
    const history = messagesRef.current.filter(message => message.delivery !== 'failed' && message.delivery !== 'pending' &&
      message.phase !== 'pending_backend' && message.phase !== 'interrupted' && message.text.trim())
      .slice(-MAX_HISTORY_TURNS).map(({ role, text }) => ({ role, content: Array.from(text).slice(0, MAX_MESSAGE_CODE_POINTS).join('') }))
    const request: ChatRequest = { requestId: crypto.randomUUID(), conversationId: sessionId.current, message: text, history }
    void perform({ request, source, draftVersion: draftVersion.current }, true)
    return true
  }, [perform])
  const send = useCallback(() => { sendText(draftRef.current, 'composer') }, [sendText])
  const retry = useCallback(() => { if (failed.current) void perform(failed.current, false) }, [perform])
  const retryProducts = useCallback((message: ChatMessage) => {
    const request = message.requestId ? requests.current.get(message.requestId) : undefined
    if (request) void perform({ request, target: message.id }, false)
  }, [perform])
  const retryAvailable = !sending && error?.retryable === true && !!failed.current &&
    (!!failed.current.target || failed.current.source === 'component' || draft.trim() === failed.current.request.message)
  return { messages, draft, setDraft, sending, error, pendingRequest, send, sendText, retry, retryProducts, retryAvailable, announcement }
}
