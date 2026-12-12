import { CheckCircle2, ReceiptText } from 'lucide-react'
import type { QuotationData } from '../../types/components'
import { money } from './shared'

export function QuotationCard({ data, disabled, onSend }: {
  data: QuotationData
  disabled: boolean
  onSend: (text: string) => boolean
}) {
  return <section className="chat-block block-quotation" aria-label="Báo giá chờ xác nhận"
    data-component="quotation_card" data-block-type="quotation_card">
    <h4 className="block-heading"><ReceiptText size={18} aria-hidden="true" />Báo giá chờ xác nhận</h4>
    {data.is_sample_data && <p className="block-sample">Báo giá dùng dữ liệu mẫu, chưa phải giá bán chính thức.</p>}
    <p className="order-name">{data.product_name} ({data.product_code})</p>
    <dl className="order-details">
      <div><dt>Mã biến thể</dt><dd>{data.sku}</dd></div>
      <div><dt>Màu / Size</dt><dd>{data.color || 'Không phân màu'} / {data.size}</dd></div>
      <div><dt>Số lượng</dt><dd>{data.quantity}</dd></div>
      <div><dt>Đơn giá</dt><dd>{money(data.unit_price)}</dd></div>
      <div className="order-total"><dt>Tổng tiền hàng</dt><dd>{money(data.total_price)}</dd></div>
    </dl>
    {data.in_stock === null && <p className="block-secondary">Tồn kho mẫu chưa được xác nhận.</p>}
    {data.in_stock === false && <p className="block-error">Biến thể này đang hết hàng.</p>}
    <p className="block-secondary">Mã báo giá: {data.quote_id} · Phiên bản {data.quote_version}</p>
    <button type="button" className="block-button block-button-primary quotation-confirm-button"
      disabled={disabled || !data.requires_confirmation || data.in_stock === false}
      onClick={() => onSend(data.confirmation_message)}>
      <CheckCircle2 size={17} aria-hidden="true" />XÁC NHẬN BÁO GIÁ NÀY
    </button>
  </section>
}
