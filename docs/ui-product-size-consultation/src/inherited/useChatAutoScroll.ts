import { useCallback, useLayoutEffect, useRef, useState } from 'react'

interface ScrollMessage {
  id: string
  role: 'user' | 'assistant'
  delivery?: 'pending' | 'sent' | 'failed'
}

/** Follow this transcript only; never scroll the page that hosts the widget. */
export function useChatAutoScroll(messages: readonly ScrollMessage[], sending: boolean, open: boolean) {
  const viewport = useRef<HTMLDivElement>(null)
  const content = useRef<HTMLDivElement>(null)
  const following = useRef(true)
  const previousUser = useRef<ScrollMessage | undefined>(undefined)
  const [showScrollToLatest, setShowScrollToLatest] = useState(false)
  const hasMessages = messages.length > 0

  const scrollToLatest = useCallback(() => {
    following.current = true
    const node = viewport.current
    if (node) node.scrollTop = node.scrollHeight
    setShowScrollToLatest(false)
  }, [])

  const onScroll = useCallback(() => {
    const node = viewport.current
    if (!open || !node || node.clientHeight === 0) return
    following.current = node.scrollHeight - node.scrollTop - node.clientHeight < 56
    setShowScrollToLatest(hasMessages && !following.current)
  }, [open, hasMessages])

  useLayoutEffect(() => {
    const latestUser = messages.reduce<ScrollMessage | undefined>((last, message) =>
      message.role === 'user' ? message : last, undefined)
    const outgoing = latestUser && (latestUser.id !== previousUser.current?.id ||
      (latestUser.delivery === 'pending' && previousUser.current?.delivery !== 'pending'))
    previousUser.current = latestUser
    if (!hasMessages) {
      following.current = true
      setShowScrollToLatest(false)
      return
    }

    // A deliberate send/retry resumes following even when reading older messages.
    if (outgoing) following.current = true
    if (!open) return
    if (following.current) scrollToLatest()
    else onScroll()
  }, [messages, sending, open, hasMessages, scrollToLatest, onScroll])

  useLayoutEffect(() => {
    const node = viewport.current
    const body = content.current
    if (!open || !hasMessages || !node || !body || typeof ResizeObserver === 'undefined') return
    let frame: number | undefined
    const observer = new ResizeObserver(() => {
      if (frame !== undefined) cancelAnimationFrame(frame)
      frame = requestAnimationFrame(() => {
        frame = undefined
        if (following.current) scrollToLatest()
        else onScroll()
      })
    })
    // Cards/images can grow later; the composer or keyboard can shrink the viewport.
    observer.observe(body)
    observer.observe(node)
    return () => {
      observer.disconnect()
      if (frame !== undefined) cancelAnimationFrame(frame)
    }
  }, [open, hasMessages, scrollToLatest, onScroll])

  return { viewport, content, onScroll, showScrollToLatest, scrollToLatest }
}
