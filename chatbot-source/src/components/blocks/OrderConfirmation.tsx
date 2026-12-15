import { useContext, useEffect, useState } from 'react'
import { CheckCircle2, Clock3, PackageCheck } from 'lucide-react'
import type { ChatActionServices, DraftOrderData } from '../../types/components'
import { MockDataContext } from '../MockDataContext'
import { BlockError, money } from './shared'
import { useOrderActionSession } from './OrderActionSession'

function amountValid(value: number | null): value is number {
  return value !== null && Number.isSafeInteger(value) && value >= 0
}
export function OrderConfirmation({ data, services }: { data: DraftOrderData; services?: ChatActionServices }) {
  const mock = useContext(MockDataContext)
  const [now, setNow] = useState(Date.now)
  const action = useOrderActionSession(data.order_id)
  const state = action.state
  const expiresAt = data.expires_at ? Date.parse(data.expires_at) : NaN
  const hasExpiry = Number.isFinite(expiresAt)
  const remaining = hasExpiry ? Math.max(0, Math.ceil((expiresAt - now) / 1000)) : 0
  useEffect(() => {
    if (!Number.isFinite(expiresAt) || expiresAt <= Date.now() || state === 'confirmed') return
    const timer = window.setInterval(() => setNow(Date.now()), 1000)
    return () => window.clearInterval(timer)
  }, [expiresAt, state])
  const complete = Boolean(data.order_id?.trim() && data.product_code?.trim() && data.color?.trim() && data.size?.trim()
    && Number.isSafeInteger(data.quantity) && data.quantity >= 1 && amountValid(data.subtotal)
    && amountValid(data.shipping_fee) && amountValid(data.total) && data.subtotal! + data.shipping_fee! === data.total)
  let blocked: string | null = null
  if (data.status !== 'DRAFT') blocked = 'Đơn nháp chưa ở trạng thái có thể xác nhận.'
  else if (!complete) blocked = 'Thông tin đơn hoặc chi phí chưa đầy đủ. Vui lòng bổ sung trước khi xác nhận.'
  else if (!hasExpiry) blocked = 'Chưa có mốc hết hạn giữ hàng từ hệ thống. Chưa thể xác nhận đơn.'
  else if (remaining === 0) blocked = 'Đã hết thời gian giữ hàng. Vui lòng yêu cầu kiểm tra lại sản phẩm.'
  else if (!services?.confirmOrder || !action.available) blocked = 'Chưa cấu hình kết nối xác nhận đơn. Nhóm Web sẽ bổ sung sau.'
  function confirm() {
    if (state === 'pending' || state === 'confirmed' || blocked || !services?.confirmOrder || expiresAt <= Date.now()) return
    action.confirm?.(data, services.confirmOrder)
  }
  return <section className="chat-block block-order" aria-label="Tóm tắt đơn nháp" data-component="order_confirmation" data-block-type="order_confirmation">
    <h4 className="block-heading"><PackageCheck size={18} aria-hidden="true" />Tóm tắt đơn nháp</h4>
    {mock && <p className="block-sample">Mô phỏng đơn và giữ hàng; không tạo đơn thật.</p>}
    <p className="order-name">{data.product_name || data.product_code}</p>
    <dl className="order-details">
      <div><dt>Mã SP</dt><dd>{data.product_code || 'Chưa có'}</dd></div>
      <div><dt>Màu / Size</dt><dd>{data.color || 'Chưa có'} / {data.size || 'Chưa có'}</dd></div>
      <div><dt>Số lượng</dt><dd>{Number.isSafeInteger(data.quantity) && data.quantity > 0 ? data.quantity : 'Chưa có'}</dd></div>
      <div><dt>Tiền hàng</dt><dd>{money(data.subtotal)}</dd></div>
      <div><dt>Phí vận chuyển</dt><dd>{data.shipping_fee === null ? 'Chưa có phí' : money(data.shipping_fee)}</dd></div>
      <div className="order-total"><dt>Tổng thanh toán</dt><dd>{money(data.total)}</dd></div>
    </dl>
    {state !== 'confirmed' && hasExpiry && remaining > 0 && <p className="order-timer" aria-live="off"><Clock3 size={17} aria-hidden="true" />
      {mock ? 'Giữ hàng mô phỏng' : 'Thời gian giữ hàng còn lại'}: <strong>{`${Math.floor(remaining / 60).toString().padStart(2, '0')}:${(remaining % 60).toString().padStart(2, '0')}`}</strong>
    </p>}
    {!hasExpiry && data.hold_minutes !== null && <p className="block-secondary">Phản hồi đề cập giữ hàng {data.hold_minutes} phút; chưa có thời điểm hết hạn được xác nhận.</p>}
    {state === 'confirmed' ? <p className="block-success" role="status"><CheckCircle2 size={18} aria-hidden="true" />{mock ? 'Đã xác nhận đơn mô phỏng.' : 'Đã nhận xác nhận đơn từ hệ thống.'}</p> : <>
      {blocked && <p className="block-secondary" role={hasExpiry && remaining === 0 ? 'status' : undefined}>{blocked}</p>}
      {state === 'failed' && <BlockError>Chưa xác nhận được đơn. Thông tin đơn được giữ nguyên để thử lại.</BlockError>}
      <button type="button" className="block-button block-button-primary order-confirm-button" data-testid="order-confirm" disabled={Boolean(blocked) || state === 'pending'} onClick={() => void confirm()}>
        {state === 'pending' ? 'Đang xác nhận…' : state === 'failed' ? 'Thử xác nhận lại' : 'XÁC NHẬN ĐẶT HÀNG'}
      </button>
      {state === 'pending' && <p role="status" className="block-secondary">Đang chờ kết quả xác nhận{mock ? ' mô phỏng' : ''}…</p>}
    </>}
  </section>
}
