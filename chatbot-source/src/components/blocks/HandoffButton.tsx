import { useContext, useEffect, useRef, useState } from 'react'
import { Headset, MessageCircle, Phone } from 'lucide-react'
import type { ChatActionServices, HandoffResult } from '../../types/components'
import { MockDataContext } from '../MockDataContext'
import { BlockDialog, BlockError, safeNavigationUrl } from './shared'

export function HandoffButton({ label, services }: { label: string; services?: ChatActionServices }) {
  const mock = useContext(MockDataContext)
  const [open, setOpen] = useState(false)
  const [pending, setPending] = useState(false)
  const [failed, setFailed] = useState(false)
  const [result, setResult] = useState<HandoffResult | null>(null)
  const active = useRef(false)
  const controller = useRef<AbortController | null>(null)
  const requestId = useRef(`handoff-${crypto.randomUUID()}`)
  useEffect(() => () => controller.current?.abort(), [])
  const phone = services?.contacts?.hotline?.trim()
  const phoneDigits = phone?.replace(/[ ()-]/g, '')
  const phoneHref = phone && /^\+?[\d ()-]{7,24}$/.test(phone) && /^\+?\d{7,15}$/.test(phoneDigits ?? '') ? `tel:${phoneDigits}` : null
  const zalo = safeNavigationUrl(services?.contacts?.zaloUrl)
  async function request() {
    if (active.current || result || !services?.requestHandoff) return
    active.current = true
    const operation = new AbortController()
    controller.current = operation
    setPending(true); setFailed(false)
    try {
      const response = await services.requestHandoff({ signal: operation.signal, requestId: requestId.current })
      if (!response || !['accepted', 'pending'].includes(response.status)) throw new Error('INVALID_HANDOFF')
      if (!operation.signal.aborted) setResult(response)
    } catch {
      if (!operation.signal.aborted) setFailed(true)
    } finally {
      active.current = false
      if (!operation.signal.aborted) setPending(false)
    }
  }
  return <section className="chat-block block-handoff" data-component="handoff_button" data-block-type="handoff_button">
    <button type="button" className="block-button block-button-primary" onClick={() => setOpen(true)}><Headset size={19} aria-hidden="true" />{label || 'Liên hệ nhân viên'}</button>
    <BlockDialog title="Liên hệ nhân viên" open={open} onClose={() => setOpen(false)} testId="handoff-modal">
      {mock && <p className="block-sample">Mẫu mô phỏng, chưa kết nối nhân viên thật.</p>}
      <p className="block-secondary">Bạn có thể liên hệ qua kênh chính thức khi shop bổ sung thông tin.</p>
      <div className="handoff-channels">
        {phoneHref ? <a className="block-button block-button-secondary" href={phoneHref}><Phone size={18} aria-hidden="true" />Hotline: {phone}</a>
          : <p className="handoff-channel-pending"><Phone size={18} aria-hidden="true" /><span>Hotline: chờ shop bổ sung</span></p>}
        {zalo ? <a className="block-button block-button-secondary" href={zalo} target="_blank" rel="noopener noreferrer"><MessageCircle size={18} aria-hidden="true" />Mở Zalo của shop<span className="sr-only"> (mở thẻ mới)</span></a>
          : <p className="handoff-channel-pending"><MessageCircle size={18} aria-hidden="true" /><span>Zalo OA: chờ shop bổ sung</span></p>}
      </div>
      {result ? <p role="status" className="block-secondary">{mock ? 'Mô phỏng: ' : ''}{result.status === 'accepted'
        ? 'yêu cầu hỗ trợ đã được tiếp nhận. Vui lòng chờ nhân viên phản hồi.'
        : 'yêu cầu đang chờ xử lý; chưa có xác nhận từ nhân viên.'}</p>
        : services?.requestHandoff ? <>
          {failed && <BlockError>Chưa gửi được yêu cầu hỗ trợ. Bạn có thể thử lại.</BlockError>}
          <button type="button" className="block-button block-button-primary" onClick={() => void request()} disabled={pending}>
            {pending ? 'Đang gửi yêu cầu…' : failed ? 'Thử gửi yêu cầu lại' : mock ? 'Thử chuyển nhân viên (mô phỏng)' : 'Yêu cầu nhân viên hỗ trợ'}
          </button>
          {pending && <p className="block-secondary" role="status">Đang chờ tiếp nhận yêu cầu…</p>}
        </> : <p className="block-secondary">Chưa cấu hình chuyển phiên chat sang nhân viên.</p>}
    </BlockDialog>
  </section>
}
