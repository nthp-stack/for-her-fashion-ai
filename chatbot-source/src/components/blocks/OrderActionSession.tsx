import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react'
import type { ChatActionServices, DraftOrderData } from '../../types/components'

type OrderState = 'idle' | 'pending' | 'failed' | 'confirmed'
type Entry = { state: OrderState; requestId: string }
type Confirm = NonNullable<ChatActionServices['confirmOrder']>
interface Session {
  entries: Map<string, Entry>
  confirm: (order: DraftOrderData, callback: Confirm) => void
}
const Context = createContext<Session | null>(null)

/** Shared only by this mounted widget; never persisted or shared across users. */
export function OrderActionSessionProvider({ children }: { children: ReactNode }) {
  const current = useRef(new Map<string, Entry>())
  const controllers = useRef(new Map<string, AbortController>())
  const mounted = useRef(true)
  const [entries, setEntries] = useState(new Map<string, Entry>())
  useEffect(() => {
    mounted.current = true
    return () => { mounted.current = false; controllers.current.forEach(controller => controller.abort()) }
  }, [])
  const publish = useCallback((id: string, entry: Entry) => {
    current.current.set(id, entry)
    if (mounted.current) setEntries(new Map(current.current))
  }, [])
  const confirm = useCallback((order: DraftOrderData, callback: Confirm) => {
    const id = order.order_id
    if (!id || order.status !== 'DRAFT' || !order.expires_at || Date.parse(order.expires_at) <= Date.now() || !Number.isFinite(Date.parse(order.expires_at))) return
    const previous = current.current.get(id)
    if (previous?.state === 'pending' || previous?.state === 'confirmed') return
    const requestId = previous?.requestId ?? `confirm-${crypto.randomUUID()}`
    const controller = new AbortController()
    controllers.current.set(id, controller)
    // Update the ref synchronously before any other card can start this order.
    publish(id, { state: 'pending', requestId })
    void (async () => {
      try {
        const result = await callback(order, { signal: controller.signal, requestId })
        if (result?.status !== 'confirmed' || result.orderId !== id) throw new Error('INVALID_CONFIRMATION')
        if (!controller.signal.aborted) publish(id, { state: 'confirmed', requestId })
      } catch {
        if (!controller.signal.aborted) publish(id, { state: 'failed', requestId })
      } finally { controllers.current.delete(id) }
    })()
  }, [publish])
  return <Context.Provider value={{ entries, confirm }}>{children}</Context.Provider>
}

export function useOrderActionSession(orderId: string | null) {
  const session = useContext(Context)
  return {
    state: (orderId ? session?.entries.get(orderId)?.state : undefined) ?? 'idle',
    available: Boolean(session),
    confirm: session?.confirm,
  }
}
