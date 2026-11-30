import { useMemo } from 'react'
import { ForHerChatbot } from '@for-her/ai-sales-assistant'
import type { ProductSuggestion } from '@for-her/ai-sales-assistant'
import { createMockAdapter } from '@for-her/ai-sales-assistant/mock'
import '@for-her/ai-sales-assistant/style.css'

/** Put this component in the existing website app shell, once. */
export function WebsiteChatbot({ onViewProduct }: {
  onViewProduct: (product: ProductSuggestion) => void
}) {
  const adapter = useMemo(() => createMockAdapter(() => 'auto', () => 650), [])

  return <ForHerChatbot
    adapter={adapter}
    onViewProduct={onViewProduct}
    dataMode="mock"
    launcherOffset={{ desktopBottom: 24, mobileBottom: 88 }}
    zIndex={1000}
  />
}
