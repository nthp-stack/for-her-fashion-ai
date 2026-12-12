import type { ChatAdapter, ChatRequest, ChatResponse, ChatStatus, ProductSuggestion, UiError, UiErrorCode } from '../types/chat'
import { MAX_HISTORY_TURNS, MAX_MESSAGE_CODE_POINTS } from '../types/chat'
import type { ChatBlock, MeasurementValues, QuotationData, SizeChart } from '../types/components'
import type { Task8Request, Task8Transport } from '../types/task8'

type JsonObject = Record<string, unknown>
const record = (value: unknown): JsonObject | null => value !== null && typeof value === 'object' && !Array.isArray(value) ? value as JsonObject : null
const text = (value: unknown): string | null => typeof value === 'string' && value.trim() ? value.trim() : null
const strings = (value: unknown): string[] => Array.isArray(value) ? value.flatMap(item => text(item) ? [text(item)!] : []) : []
const amount = (value: unknown): number | null => typeof value === 'number' && Number.isSafeInteger(value) && value >= 0 ? value : null
const stock = (value: unknown): boolean | null => typeof value === 'boolean' ? value : null

/** Only ordinary web links and host-relative routes can become UI links. */
function safeUrl(value: unknown): string | null {
  const candidate = text(value)
  if (!candidate || /[\u0000-\u001f\u007f\\]/.test(candidate)) return null
  if (!/^https?:\/\//i.test(candidate) && !/^\/(?!\/)/.test(candidate)) return null
  try {
    const url = new URL(candidate, 'https://for-her.invalid')
    if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password) return null
    return candidate
  } catch { return null }
}

function uiError(code: UiErrorCode, requestId: string, retryable = false): UiError {
  const copy: Record<UiErrorCode, string> = {
    INVALID_MESSAGE: 'Nội dung gửi chưa hợp lệ. Vui lòng kiểm tra và gửi lại.',
    NETWORK_ERROR: 'Không thể kết nối. Vui lòng kiểm tra mạng rồi thử lại.',
    TIMEOUT: 'Phản hồi mất nhiều thời gian hơn dự kiến. Bạn có thể thử lại.',
    SERVICE_UNAVAILABLE: 'Trợ lý tạm thời chưa thể hoàn tất yêu cầu. Bạn có thể thử lại.',
    RATE_LIMITED: 'Có nhiều yêu cầu cùng lúc. Vui lòng chờ một chút rồi thử lại.',
    UNAUTHORIZED: 'Phiên kết nối chưa được xác thực. Vui lòng tải lại trang.',
    FORBIDDEN: 'Không thể thực hiện yêu cầu này trong phiên hiện tại.',
    INVALID_RESPONSE: 'Phản hồi chưa hợp lệ hoặc chưa hoàn tất. Bạn có thể thử lại.',
    CANCELLED: 'Yêu cầu đã được hủy.',
    UNKNOWN_ERROR: 'Chưa thể hoàn tất yêu cầu. Vui lòng thử lại.',
  }
  return { code, message: copy[code], retryable, requestId }
}

function checkRequestId(value: unknown, expected: string): void {
  if (value !== undefined && value !== null && value !== expected) throw uiError('INVALID_RESPONSE', expected, true)
}

function parseMeasurements(value: unknown): MeasurementValues {
  const data = record(value) ?? {}
  const result: MeasurementValues = {}
  const code = text(data.product_code)
  if (code) result.product_code = code
  for (const key of ['height', 'weight', 'chest', 'waist', 'hip'] as const) {
    const value = data[key]
    if (typeof value === 'number' && Number.isFinite(value)) result[key] = value
  }
  return result
}

function parseChart(value: unknown): SizeChart | undefined {
  const data = record(value)
  if (!data || !text(data.title) || !Array.isArray(data.rows)) return undefined
  const rows: SizeChart['rows'] = data.rows.flatMap(value => {
    const row = record(value)
    if (!row || !text(row.size)) return []
    const parsed: SizeChart['rows'][number] = { size: text(row.size)! }
    for (const key of ['height', 'weight', 'chest', 'waist', 'hip'] as const) {
      const value = text(row[key])
      if (value) parsed[key] = value
    }
    return [parsed]
  })
  if (!rows.length) return undefined
  const sourceUrl = safeUrl(data.sourceUrl ?? data.source_url)
  return { title: text(data.title)!, rows, ...(sourceUrl ? { sourceUrl } : {}) }
}

function parseBlock(value: unknown, entities: unknown, missingFields: unknown): ChatBlock | null {
  const block = record(value)
  const data = record(block?.data)
  if (!block || !data) return null
  switch (block.type) {
    case 'product_card': {
      const code = text(data.code)
      if (!code) return null
      const name = text(data.name) ?? `Mẫu ${code}`
      const url = safeUrl(data.url)
      const product: ProductSuggestion = {
        id: text(data.id) ?? code,
        code,
        name,
        // Image fields are optional gateway extensions, not guaranteed Task8 fields.
        imageUrl: safeUrl(data.image_url ?? data.imageUrl),
        imageAlt: text(data.image_alt ?? data.imageAlt) ?? name,
        currency: 'VND',
        price: amount(data.price),
        description: text(data.description),
        colors: strings(data.colors),
        sizes: strings(data.sizes),
        inStock: stock(data.in_stock),
        ...(url ? { url } : {}),
      }
      return { type: 'product_card', data: product }
    }
    case 'size_result': {
      const code = text(data.product_code)
      if (!code || (data.recommended_size !== undefined && data.recommended_size !== null && typeof data.recommended_size !== 'string')) return null
      const chart = parseChart(data.chart ?? data.size_chart)
      return { type: 'size_result', data: {
        product_code: code,
        recommended_size: text(data.recommended_size),
        rule_applied: text(data.rule_applied),
        in_stock: stock(data.in_stock),
        show_size_chart: data.show_size_chart === true,
        ...(chart ? { chart } : {}),
      } }
    }
    case 'measurement_form':
      return { type: 'measurement_form', data: {
        missing_fields: strings(data.missing_fields ?? missingFields),
        invalid_fields: strings(data.invalid_fields),
        prefill: { ...parseMeasurements(entities), ...parseMeasurements(data.prefill) },
      } }
    case 'quotation_card': {
      const quoteId = text(data.quote_id)
      const version = data.quote_version
      const code = text(data.product_code)
      const name = text(data.product_name)
      const sku = text(data.sku)
      const size = text(data.size)
      const quantity = data.quantity
      const unitPrice = amount(data.unit_price)
      const totalPrice = amount(data.total_price)
      const confirmation = text(data.confirmation_message)
      if (!quoteId || !/^BG-[A-F0-9]{16}$/i.test(quoteId)
          || typeof version !== 'number' || !Number.isSafeInteger(version) || version < 1
          || !code || !name || !sku || !size
          || typeof quantity !== 'number' || !Number.isSafeInteger(quantity) || quantity < 1
          || unitPrice === null || totalPrice === null
          || !Number.isSafeInteger(unitPrice * quantity)
          || unitPrice * quantity !== totalPrice
          || data.quote_status !== 'PENDING_CONFIRMATION'
          || data.currency !== 'VND' || typeof data.is_sample_data !== 'boolean'
          || data.requires_confirmation !== true
          || confirmation !== `Xác nhận báo giá ${quoteId}`) return null
      const parsed: QuotationData = {
        quote_id: quoteId,
        quote_version: version,
        quote_status: 'PENDING_CONFIRMATION',
        product_code: code,
        product_name: name,
        sku,
        color: text(data.color),
        size,
        quantity,
        unit_price: unitPrice,
        total_price: totalPrice,
        currency: 'VND',
        in_stock: stock(data.in_stock),
        is_sample_data: data.is_sample_data,
        requires_confirmation: true,
        confirmation_message: confirmation,
      }
      return { type: 'quotation_card', data: parsed }
    }
    case 'order_confirmation': {
      const code = text(data.product_code)
      const quantity = data.quantity === undefined ? 1 : amount(data.quantity)
      const status = data.status === undefined ? 'DRAFT' : data.status
      if (!code || quantity === null || quantity < 1 || !['DRAFT', 'OUT_OF_STOCK', 'FAILED'].includes(String(status))) return null
      const expiry = text(data.expires_at)
      const expiresAt = expiry && /^\d{4}-\d\d-\d\dT.+(?:Z|[+-]\d\d:\d\d)$/.test(expiry) && Number.isFinite(Date.parse(expiry)) ? expiry : null
      const hold = amount(data.hold_minutes)
      const productName = text(data.product_name)
      return { type: 'order_confirmation', data: {
        order_id: text(data.order_id),
        status: status as 'DRAFT' | 'OUT_OF_STOCK' | 'FAILED',
        product_code: code,
        ...(productName ? { product_name: productName } : {}),
        color: text(data.color),
        size: text(data.size),
        quantity,
        subtotal: amount(data.subtotal),
        shipping_fee: amount(data.shipping_fee),
        total: amount(data.total),
        hold_minutes: hold,
        expires_at: expiresAt,
        confirm_action: data.confirm_action === '/api/orders/confirm' ? '/api/orders/confirm' : null,
      } }
    }
    case 'policy_source': {
      const title = text(data.title)
      if (!title) return null
      return { type: 'policy_source', data: { title, content: text(data.content ?? data.excerpt), source: safeUrl(data.source) } }
    }
    case 'handoff_button':
      return { type: 'handoff_button', data: { label: text(data.label) ?? 'Liên hệ nhân viên' } }
    case 'quick_replies': {
      const options = [...new Set(strings(data.options))].filter(value => Array.from(value).length <= MAX_MESSAGE_CODE_POINTS)
      return options.length ? { type: 'quick_replies', data: { options } } : null
    }
    default: return null
  }
}

/** Normalize the actual snake_case Task8 response without executing its tool calls. */
export function normalizeTask8Response(value: unknown, requestId: string): ChatResponse {
  const response = record(value)
  if (!response) throw uiError('INVALID_RESPONSE', requestId, true)
  checkRequestId(response.request_id, requestId)
  if (response.status === 'error') {
    const error = record(response.error)
    const code = error?.code === 'INVALID_SERVICE_KEY' ? 'UNAUTHORIZED' : error?.code === 'INVALID_REQUEST' || error?.code === 'REQUEST_ID_MISMATCH' ? 'INVALID_MESSAGE' : 'SERVICE_UNAVAILABLE'
    throw uiError(code, requestId, code === 'SERVICE_UNAVAILABLE' && error?.retryable === true)
  }
  // A final intermediate response would leave the user waiting forever.
  if (response.status === 'need_backend_data') throw uiError('INVALID_RESPONSE', requestId, true)
  const status = response.status ?? 'success'
  if (!['success', 'need_more_info', 'out_of_scope', 'rejected', 'fallback'].includes(String(status)) || typeof response.reply_text !== 'string') throw uiError('INVALID_RESPONSE', requestId, true)
  const components = (Array.isArray(response.ui_components) ? response.ui_components : []).flatMap(value => {
    const block = parseBlock(value, response.entities, response.missing_fields)
    return block ? [block] : []
  })
  const handoff = response.handoff === true
  if (handoff && !components.some(block => block.type === 'handoff_button')) components.push({ type: 'handoff_button', data: { label: 'Liên hệ nhân viên' } })
  const replyText = response.reply_text.trim()
  if (!replyText && !components.length) throw uiError('INVALID_RESPONSE', requestId, true)
  const products = components.flatMap(block => block.type === 'product_card' ? [block.data] : [])
  const quickReplies = [...new Set(components.flatMap(block => block.type === 'quick_replies' ? block.data.options : []))]
  return {
    requestId, replyText, components, products,
    productResult: products.length ? 'found' : 'not_requested',
    status: status as ChatStatus,
    handoff,
    ...(quickReplies.length ? { quickReplies } : {}),
    ...(status === 'fallback' && record(response.error) ? { error: uiError('SERVICE_UNAVAILABLE', requestId, false) } : {}),
  }
}

function toTask8Request(request: ChatRequest): Task8Request {
  const message = request.message.trim()
  if (!/^[A-Za-z0-9._-]{1,128}$/.test(request.requestId) || !request.conversationId.trim() || Array.from(request.conversationId.trim()).length > 128 || !message || Array.from(message).length > MAX_MESSAGE_CODE_POINTS || request.history.length > MAX_HISTORY_TURNS) throw uiError('INVALID_MESSAGE', request.requestId)
  const history = request.history.map(turn => {
    const content = turn.content.trim()
    if (!['user', 'assistant'].includes(turn.role) || !content || Array.from(content).length > MAX_MESSAGE_CODE_POINTS) throw uiError('INVALID_MESSAGE', request.requestId)
    return { role: turn.role, content }
  })
  return { request_id: request.requestId, conversation_id: request.conversationId.trim(), message, history, ...(request.context ? { context: request.context } : {}) }
}

/** The host owns HTTP/auth and the NestJS tool loop. No AI key or fetch is embedded here. */
export function createTask8Adapter(transport: Task8Transport): ChatAdapter {
  return { async send(request, options) {
    if (options.signal.aborted) throw uiError('CANCELLED', request.requestId)
    const payload = toTask8Request(request)
    let active = true
    let progressError: UiError | null = null
    try {
      const response = await transport.send(payload, { signal: options.signal, onProgress(value) {
        if (!active || options.signal.aborted || progressError) return
        const progress = record(value)
        if (!progress || progress.status !== 'need_backend_data' || typeof progress.reply_text !== 'string' || !progress.reply_text.trim()) return
        try { checkRequestId(progress.request_id, request.requestId) } catch { progressError = uiError('INVALID_RESPONSE', request.requestId, true); return }
        options.onProgress?.({ requestId: request.requestId, status: 'need_backend_data', replyText: progress.reply_text.trim() })
      } })
      if (options.signal.aborted) throw uiError('CANCELLED', request.requestId)
      if (progressError) throw progressError
      return normalizeTask8Response(response, request.requestId)
    } catch (error) {
      if (options.signal.aborted || record(error)?.name === 'AbortError') throw uiError('CANCELLED', request.requestId)
      const code = record(error)?.code
      const supported: UiErrorCode[] = ['INVALID_MESSAGE', 'NETWORK_ERROR', 'TIMEOUT', 'SERVICE_UNAVAILABLE', 'RATE_LIMITED', 'UNAUTHORIZED', 'FORBIDDEN', 'INVALID_RESPONSE', 'CANCELLED', 'UNKNOWN_ERROR']
      if (typeof code === 'string' && supported.includes(code as UiErrorCode)) throw uiError(code as UiErrorCode, request.requestId, record(error)?.retryable === true)
      throw uiError('NETWORK_ERROR', request.requestId, true)
    } finally { active = false }
  } }
}
