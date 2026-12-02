import recordings from '../sources/recorded-responses.json'
import { normalizeTask8Response } from '@chatbot/adapters/task8Adapter'
import type { ConsultationResult, CustomerDraft, DisplayError, FieldErrors, Measure, ResponseProvider, SampleProduct } from './types'
import { measureLabels, measureLimits } from './types'

export function activeMeasures(draft: CustomerDraft, product?: SampleProduct): Measure[] {
  if (draft.goal !== 'size' || !product) return []
  return product.strictSizeLimits
    ? (['chest', 'waist', 'hip'] as const).filter(key => product.requiredFields.includes(key))
    : [draft.referenceMeasure]
}

/** UI proposal: serialize the visible fields into the existing Task 8 message. */
export function buildMessage(draft: CustomerDraft, product?: SampleProduct): string {
  const base = draft.goal === 'size' ? `Tư vấn size ${draft.productCode}` : `Cho mình xem ${draft.productCode}`
  const measures = activeMeasures(draft, product).filter(key => draft[key].trim())
    .map(key => `${measureLabels[key]} ${draft[key].trim()} cm.`)
  const details = measures.length ? `. ${measures.join(' ')}` : ''
  return `${base}${details}${draft.note.trim() ? ` Ghi chú: ${draft.note.trim()}` : ''}`.trim()
}

export function validateDraft(draft: CustomerDraft, product?: SampleProduct): FieldErrors {
  const errors: FieldErrors = {}
  if (!product) errors.productCode = 'Chọn một sản phẩm mẫu để bắt đầu tư vấn.'
  if (Array.from(draft.note).length > 1200) errors.note = 'Ghi chú tối đa 1.200 ký tự để chừa chỗ cho số đo trong yêu cầu.'
  for (const key of activeMeasures(draft, product)) {
    const value = draft[key].trim()
    if (!value && product?.strictSizeLimits) errors[key] = `Bổ sung ${measureLabels[key].toLowerCase()} theo bảng của ${product.code}.`
    else if (value && !/^\d{2,3}$/.test(value)) errors[key] = 'Nhập số nguyên theo cm, ví dụ 68; không nhập đơn vị hoặc dấu thập phân.'
    else if (value && (Number(value) < measureLimits[key][0] || Number(value) > measureLimits[key][1])) {
      errors[key] = `Kiểm tra đơn vị cm. Phạm vi nhập thử nghiệm: ${measureLimits[key][0]}–${measureLimits[key][1]} cm.`
    }
  }
  return errors
}

function delay(ms: number, signal: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    if (signal.aborted) return reject(new DOMException('Aborted', 'AbortError'))
    const done = () => { signal.removeEventListener('abort', abort); resolve() }
    const timer = window.setTimeout(done, ms)
    const abort = () => { window.clearTimeout(timer); reject(new DOMException('Aborted', 'AbortError')) }
    signal.addEventListener('abort', abort, { once: true })
  })
}

export const displayErrors: Record<DisplayError['code'], DisplayError> = {
  network: { code: 'network', title: 'Chưa kết nối được để nhận tư vấn', message: 'Thông tin đã nhập vẫn được giữ. Kiểm tra kết nối rồi chọn “Thử lại”. Đây là lỗi mạng mô phỏng.' },
  timeout: { code: 'timeout', title: 'Chưa nhận được phản hồi trong thời gian chờ', message: 'Thông tin đã nhập vẫn được giữ. Bạn có thể thử lại yêu cầu này. Đây là timeout mô phỏng.' },
  invalid_response: { code: 'invalid_response', title: 'Phản hồi chưa có đủ nội dung hợp lệ', message: 'Không dùng phản hồi này để đề xuất size. Bạn có thể thử lại; nếu vẫn lỗi, cần nhóm kỹ thuật kiểm tra dữ liệu.' },
}

export const recordedResponseProvider: ResponseProvider = {
  async send(message, productCode, { signal, fault, retry }) {
    await delay(fault === 'loading' ? 30_000 : 650, signal)
    if (!retry && (fault === 'network' || fault === 'timeout')) throw displayErrors[fault]
    if (!retry && fault === 'invalid_response') {
      try { normalizeTask8Response({ status: 'success', ui_components: [] }, 'invalid-fixture') }
      catch { throw displayErrors.invalid_response }
    }
    const record = recordings.records.find(item => item.request.message === message && item.request.history.length === 0)
    if (!record) {
      // A missing recorded example must never become a fabricated recommendation.
      return {
        normalized: { requestId: 'unrecorded', replyText: 'Chưa đủ dữ liệu để đề xuất kích cỡ. Bộ phản hồi mẫu chưa có kết quả cho thông tin này. Bạn có thể chỉnh lại theo ví dụ hoặc chờ nhóm cung cấp phản hồi tương ứng.', products: [], productResult: 'not_requested', status: 'need_more_info', handoff: false },
        kind: 'unrecorded', productCode, size: null, rule: null, missingFields: [], products: [], recordId: 'none', message,
      }
    }
    let normalized
    try { normalized = normalizeTask8Response(record.response, record.request.request_id) }
    catch { throw displayErrors.invalid_response }
    const sizeBlock = normalized.components?.find(block => block.type === 'size_result')
    const size = sizeBlock?.type === 'size_result' ? sizeBlock.data.recommended_size ?? null : null
    const rule = sizeBlock?.type === 'size_result' ? sizeBlock.data.rule_applied ?? null : null
    const raw = record.response as { missing_fields?: string[] }
    const kind = record.request.message === 'Tìm đầm dưới 1 nghìn' ? 'no_result'
      : normalized.status === 'need_more_info' ? 'need_info'
      : sizeBlock ? size ? 'size' : 'out_of_range'
      : normalized.products.length ? 'product' : 'insufficient'
    return { normalized, kind, productCode, size, rule, missingFields: raw.missing_fields ?? [], products: normalized.products, recordId: record.id, message } satisfies ConsultationResult
  },
}
