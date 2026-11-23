import { useMemo } from 'react'
import { ForHerChatbot, createTask8Adapter } from '@for-her/ai-sales-assistant'
import type { ChatActionServices, ProductSuggestion, Task8Transport } from '@for-her/ai-sales-assistant'
import { createMockActions, createTask8MockAdapter } from '@for-her/ai-sales-assistant/mock'
import '@for-her/ai-sales-assistant/style.css'

export function Task8MockExample({ onViewProduct }: { onViewProduct: (product: ProductSuggestion) => void }) {
  const adapter = useMemo(() => createTask8MockAdapter(), [])
  const actions = useMemo(() => createMockActions(), [])
  return <ForHerChatbot adapter={adapter} actions={actions} dataMode="mock" onViewProduct={onViewProduct} />
}

/** Host supplies a verified Backend transport. No endpoint or AI key is assumed. */
export function Task8ConnectedExample({ transport, actions, onViewProduct }: {
  transport: Task8Transport
  actions: ChatActionServices
  onViewProduct: (product: ProductSuggestion) => void
}) {
  const adapter = useMemo(() => createTask8Adapter(transport), [transport])
  return <ForHerChatbot adapter={adapter} actions={actions} dataMode="connected" onViewProduct={onViewProduct} />
}
