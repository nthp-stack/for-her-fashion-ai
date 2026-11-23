import { createTask8Adapter } from '../adapters/task8Adapter'
import type { ChatAdapter } from '../types/chat'
import type { ChatActionServices, SizeChart } from '../types/components'
import type { Task8Request, Task8Response } from '../types/task8'

export type Task8MockScenario = 'auto' | 'all_components' | 'measurement' | 'backend_size' | 'order' |
  'order_expired' | 'order_no_expiry' | 'policy' | 'handoff' | 'fallback' | 'network_error' | 'partial'
export const TASK8_SCENARIOS: { value: Task8MockScenario; label: string }[] = [
  { value: 'auto', label: 'Hội thoại có kiểm soát' },
  { value: 'all_components', label: 'Đủ 7 loại component' },
  { value: 'measurement', label: 'Bổ sung số đo còn thiếu' },
  { value: 'backend_size', label: 'Tra cứu hai chặng → kết quả size' },
  { value: 'order', label: 'Đơn nháp và xác nhận mô phỏng' },
  { value: 'order_expired', label: 'Đơn đã hết thời gian giữ' },
  { value: 'order_no_expiry', label: 'Đơn chưa có thời điểm hết hạn' },
  { value: 'policy', label: 'Nguồn chính sách minh họa' },
  { value: 'handoff', label: 'Liên hệ nhân viên (chưa có kênh thật)' },
  { value: 'fallback', label: 'Phản hồi dự phòng và nút hỗ trợ' },
  { value: 'network_error', label: 'Lỗi mạng lần đầu, thử lại thành công' },
  { value: 'partial', label: 'Sản phẩm thiếu dữ liệu' },
]

const chart: SizeChart = {
  title: 'Bảng số đo mẫu D01 · dữ liệu mô phỏng',
  rows: [
    { size: 'S', height: '150–159', weight: '40–49', waist: '60–65' },
    { size: 'M', height: '160–169', weight: '50–59', waist: '66–71' },
    { size: 'L', height: '170–179', weight: '60–69', waist: '72–77' },
  ],
}
const product = { type: 'product_card', data: { code: 'D01', name: 'Đầm đi làm D01 · mẫu minh họa',
  price: 550000, in_stock: true, colors: ['Đen', 'Kem'], sizes: ['S', 'M', 'L'],
  description: 'Sản phẩm, giá và tình trạng chỉ phục vụ thử giao diện. Chưa có ảnh trong contract Task 8.' } }
const measurement = { type: 'measurement_form', data: { missing_fields: ['weight', 'body_measurement'],
  invalid_fields: [], prefill: { product_code: 'D01', height: 160 } } }
const size = { type: 'size_result', data: { product_code: 'D01', recommended_size: 'M',
  rule_applied: 'Quy tắc minh họa: chọn size theo bảng số đo mẫu; không phải kết quả tư vấn thật.',
  in_stock: true, show_size_chart: true } }
const policy = { type: 'policy_source', data: { title: 'Chính sách đổi trả · mẫu tượng trưng',
  content: 'Nội dung giả lập để kiểm tra cách hiển thị trích đoạn. Nhóm Web cần thay bằng điều khoản đã xác minh.',
  source: 'https://example.com/' } }
const handoff = { type: 'handoff_button', data: { label: 'Liên hệ nhân viên' } }
const quick = { type: 'quick_replies', data: { options: ['Tư vấn size', 'Xem mẫu mới', 'Chính sách đổi trả'] } }

/** Abortable local delay; no external service is used. */
function pause(ms: number, signal: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    if (signal.aborted) { reject(new DOMException('Aborted', 'AbortError')); return }
    const abort = () => { clearTimeout(timer); signal.removeEventListener('abort', abort); reject(new DOMException('Aborted', 'AbortError')) }
    const timer = setTimeout(() => { signal.removeEventListener('abort', abort); resolve() }, Math.max(0, ms))
    signal.addEventListener('abort', abort, { once: true })
  })
}
function orderBlock(scenario: Task8MockScenario) {
  return { type: 'order_confirmation', data: { order_id: 'DEMO-DRAFT-001', status: 'DRAFT', product_code: 'D01',
    product_name: 'Đầm đi làm D01 · mẫu minh họa', color: 'Đen', size: 'M', quantity: 1,
    subtotal: 550000, shipping_fee: 30000, total: 580000, hold_minutes: 15,
    expires_at: scenario === 'order_no_expiry' ? null : new Date(Date.now() + (scenario === 'order_expired' ? -1000 : 15 * 60000)).toISOString(),
    confirm_action: '/api/orders/confirm' } }
}
function chooseScenario(request: Task8Request, selected: Task8MockScenario): Task8MockScenario {
  if (selected !== 'auto' && selected !== 'measurement') return selected
  const text = request.message.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').toLowerCase()
  if (/cao\s+\d/.test(text) && /nang\s+\d/.test(text) && /vong/.test(text)) return 'backend_size'
  if (selected === 'measurement' || /size|so do/.test(text)) return 'measurement'
  if (/don|dat hang/.test(text)) return 'order'
  if (/chinh sach|doi tra/.test(text)) return 'policy'
  if (/nhan vien|ho tro/.test(text)) return 'handoff'
  return 'partial' // Controlled demonstration, not an NLU or recommendation model.
}
function fixture(request: Task8Request, scenario: Task8MockScenario): Task8Response {
  const response: Task8Response = { request_id: request.request_id, reply_text: 'Dạ, đây là kết quả minh họa cho giao diện Task 8.2.',
    status: 'success', handoff: false, ui_components: [] }
  switch (scenario) {
    case 'all_components': response.reply_text = 'Bản mẫu hiển thị 7 loại khối dữ liệu của Task 8. Mọi thông tin bên dưới đều là mô phỏng.';
      response.ui_components = [product, size, measurement, orderBlock(scenario), policy, handoff, quick]; break
    case 'measurement': response.reply_text = 'Mình đã có mã D01 và chiều cao 160 cm. Bạn bổ sung cân nặng và ít nhất một số đo vòng nhé.';
      response.status = 'need_more_info'; response.ui_components = [measurement, quick]; break
    case 'backend_size': response.reply_text = 'Mình đã đối chiếu xong với bảng mẫu. Kết quả dưới đây là mô phỏng.';
      response.ui_components = [size, quick]; break
    case 'order': case 'order_expired': case 'order_no_expiry': response.reply_text = 'Bạn xem lại đơn nháp mô phỏng trước khi thử thao tác xác nhận.';
      response.ui_components = [orderBlock(scenario), quick]; break
    case 'policy': response.reply_text = 'Đây là cách hiển thị nguồn chính sách. Nội dung mẫu chưa phải chính sách của cửa hàng.';
      response.ui_components = [policy, quick]; break
    case 'handoff': response.reply_text = 'Bạn có thể thử mở hộp thoại hỗ trợ. Hotline và Zalo chính thức đang chờ bổ sung.';
      response.handoff = true; response.ui_components = [handoff]; break
    case 'fallback': response.reply_text = 'Mình chưa thể hoàn tất tư vấn này. Bạn có thể thử kênh hỗ trợ bên dưới.';
      response.status = 'fallback'; response.handoff = false; response.ui_components = [handoff, quick]; break
    case 'partial': response.ui_components = [product, { type: 'product_card', data: { code: 'D02', name: 'Mẫu tên dài để kiểm tra xuống dòng trên điện thoại khi sản phẩm chưa có ảnh, giá, màu hoặc size',
      price: null, in_stock: null, colors: [], sizes: [] } }, quick]; break
    default: response.ui_components = [product, quick]
  }
  return structuredClone(response)
}

/** Uses genuine Task8 snake_case envelopes; all data and actions are synthetic. */
export function createTask8MockAdapter(getScenario: () => Task8MockScenario = () => 'auto', getDelay: () => number = () => 700): ChatAdapter {
  const snapshots = new Map<string, Task8MockScenario>()
  const attempts = new Map<string, number>()
  const completed = new Map<string, Task8Response>()
  return createTask8Adapter({ async send(request, options) {
    const selected = snapshots.get(request.request_id) ?? chooseScenario(request, getScenario())
    snapshots.set(request.request_id, selected)
    const attempt = (attempts.get(request.request_id) ?? 0) + 1
    attempts.set(request.request_id, attempt)
    if (completed.has(request.request_id)) return structuredClone(completed.get(request.request_id)!)
    await pause(getDelay(), options.signal)
    if (selected === 'network_error' && attempt === 1) throw { code: 'NETWORK_ERROR', retryable: true }
    if (selected === 'backend_size') {
      options.onProgress?.({ request_id: request.request_id, status: 'need_backend_data',
        reply_text: 'Dạ em đã nhận đủ số đo, em đang đối chiếu với bảng size của mẫu D01 ạ…' })
      await pause(Math.max(350, getDelay()), options.signal)
    }
    const response = fixture(request, selected)
    completed.set(request.request_id, response)
    return structuredClone(response)
  } })
}

/** Replace these callbacks with project Backend services after its contract is agreed. */
export function createMockActions({ failOrderOnce = false, failHandoffOnce = false, delayMs = 450 }:
  { failOrderOnce?: boolean; failHandoffOnce?: boolean; delayMs?: number } = {}): ChatActionServices {
  const orderAttempts = new Map<string, number>()
  const handoffAttempts = new Map<string, number>()
  return {
    async loadSizeChart(_productCode, { signal }) { await pause(delayMs, signal); return structuredClone(chart) },
    async confirmOrder(order, { signal, requestId }) {
      const attempt = (orderAttempts.get(requestId) ?? 0) + 1
      orderAttempts.set(requestId, attempt)
      await pause(delayMs, signal)
      if (failOrderOnce && attempt === 1) throw new Error('Simulated order failure')
      return { status: 'confirmed', orderId: order.order_id ?? 'DEMO-ORDER' }
    },
    async requestHandoff({ signal, requestId }) {
      const attempt = (handoffAttempts.get(requestId) ?? 0) + 1
      handoffAttempts.set(requestId, attempt)
      await pause(delayMs, signal)
      if (failHandoffOnce && attempt === 1) throw new Error('Simulated handoff failure')
      return { status: 'accepted', referenceId: `DEMO-${requestId.slice(0, 8)}` }
    },
    // No guessed Hotline or Zalo OA. Host can supply contacts later.
  }
}
