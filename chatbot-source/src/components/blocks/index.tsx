import type { ChatActionServices, ChatBlock } from '../../types/components'
import type { ProductSuggestion } from '../../types/chat'
import { HandoffButton } from './HandoffButton'
import { MeasurementForm } from './MeasurementForm'
import { OrderConfirmation } from './OrderConfirmation'
import { QuotationCard } from './QuotationCard'
import { PolicySource } from './PolicySource'
import { ProductCardBlock } from './ProductCardBlock'
import { SizeResult } from './SizeResult'
import '../blocks.css'

export { QuickReplies } from './QuickReplies'

export interface ChatBlockRendererProps {
  blocks: ChatBlock[]
  disabled: boolean
  onSend: (text: string) => boolean
  onViewProduct: (product: ProductSuggestion) => void
  services?: ChatActionServices
}
/** quick_replies is rendered once in the footer by the host widget. */
export function ChatBlockRenderer({ blocks, disabled, onSend, onViewProduct, services }: ChatBlockRendererProps) {
  return <div className="chat-dynamic-blocks">{blocks.map((block, index) => {
    const identity = block.type === 'order_confirmation' ? block.data.order_id
      : block.type === 'quotation_card' ? block.data.quote_id : ''
    const key = `${index}-${block.type}-${identity}`
    switch (block.type) {
      case 'product_card': return <ProductCardBlock key={key} product={block.data} onViewProduct={onViewProduct} />
      case 'measurement_form': return <MeasurementForm key={key} data={block.data} disabled={disabled} onSend={onSend} />
      case 'size_result': return <SizeResult key={key} data={block.data} services={services} />
      case 'quotation_card': return <QuotationCard key={key} data={block.data} disabled={disabled} onSend={onSend} />
      case 'order_confirmation': return <OrderConfirmation key={key} data={block.data} services={services} />
      case 'policy_source': return <PolicySource key={key} data={block.data} />
      case 'handoff_button': return <HandoffButton key={key} label={block.data.label} services={services} />
      case 'quick_replies': return null
    }
  })}</div>
}
