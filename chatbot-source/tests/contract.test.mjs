import test from 'node:test'
import assert from 'node:assert/strict'
import { normalizeTask8Response, createTask8Adapter } from '../dist/index.js'

const requestId = 'qa-request-001'
const response = (patch = {}) => ({ request_id: requestId, status: 'success', reply_text: 'Phản hồi công khai.', handoff: false, ui_components: [], ...patch })
const request = { requestId, conversationId: 'qa-session', message: 'Tư vấn mẫu D01', history: [{ role: 'user', content: 'Tin cũ' }] }
const options = () => ({ signal: new AbortController().signal })

test('Normalizes seven actual Task8 shapes without fabricating product image or price', () => {
  const result = normalizeTask8Response(response({ ui_components: [
    { type: 'product_card', data: { code: 'D01', name: 'Đầm D01', price: 550000, in_stock: true, colors: ['Đen'], sizes: ['M'] } },
    { type: 'size_result', data: { product_code: 'D01', recommended_size: 'M', rule_applied: 'waist', show_size_chart: true } },
    { type: 'measurement_form', data: { missing_fields: ['weight', 'body_measurement'], invalid_fields: [], prefill: { product_code: 'D01', height: 160 } } },
    { type: 'order_confirmation', data: { order_id: 'DRAFT-1', status: 'DRAFT', product_code: 'D01', quantity: 1, subtotal: 550000, shipping_fee: null, total: null, hold_minutes: 15, confirm_action: '/api/orders/confirm' } },
    { type: 'policy_source', data: { title: 'Đổi trả', source: 'https://example.com/policy' } },
    { type: 'handoff_button', data: { label: 'Liên hệ nhân viên' } },
    { type: 'quick_replies', data: { options: ['Tư vấn size', 'Xem mẫu mới'] } },
  ] }), requestId)
  assert.deepEqual(result.components.map(block => block.type), ['product_card', 'size_result', 'measurement_form', 'order_confirmation', 'policy_source', 'handoff_button', 'quick_replies'])
  const product = result.components[0].data
  assert.equal(product.imageUrl, null)
  assert.equal(product.price, 550000)
  const order = result.components.find(block => block.type === 'order_confirmation').data
  assert.equal(order.shipping_fee, null)
  assert.equal(order.total, null)
  assert.equal(order.expires_at, null)
  assert.equal(result.components.find(block => block.type === 'policy_source').data.content, null)
})

test('Keeps explicit stock false, unknown stock null and unknown prices null', () => {
  const result = normalizeTask8Response(response({ ui_components: [
    { type: 'product_card', data: { code: 'A', price: null, in_stock: false } },
    { type: 'product_card', data: { code: 'B', price: -1, in_stock: null } },
  ] }), requestId)
  assert.equal(result.components[0].data.inStock, false)
  assert.equal(result.components[1].data.inStock, null)
  assert.equal(result.components[0].data.price, null)
  assert.equal(result.components[1].data.price, null)
})

test('Parses a validated quotation card and rejects inconsistent totals', () => {
  const quote = {
    quote_id: 'BG-0123456789ABCDEF', quote_version: 2, quote_status: 'PENDING_CONFIRMATION',
    product_code: 'AO0839', product_name: 'Áo kiểu AO0839', sku: 'AO0839C063M',
    color: 'Trắng', size: 'M', quantity: 2, unit_price: 350000, total_price: 700000,
    currency: 'VND', in_stock: true, is_sample_data: true, requires_confirmation: true,
    confirmation_message: 'Xác nhận báo giá BG-0123456789ABCDEF',
  }
  const valid = normalizeTask8Response(response({
    ui_components: [{ type: 'quotation_card', data: quote }],
  }), requestId)
  assert.equal(valid.components[0].type, 'quotation_card')
  assert.equal(valid.components[0].data.total_price, 700000)
  const invalid = normalizeTask8Response(response({
    ui_components: [{ type: 'quotation_card', data: { ...quote, total_price: 1 } }],
  }), requestId)
  assert.deepEqual(invalid.components, [])
  assert.equal(invalid.replyText, 'Phản hồi công khai.')
})

test('Unsafe links and image URLs are not navigation or image sources', () => {
  const result = normalizeTask8Response(response({ ui_components: [
    { type: 'product_card', data: { code: 'D01', url: 'javascript:alert(1)', image_url: 'data:text/html,<script>alert(1)</script>' } },
    { type: 'policy_source', data: { title: 'Policy', source: '//evil.example/path' } },
    { type: 'order_confirmation', data: { status: 'DRAFT', product_code: 'D01', quantity: 1, confirm_action: 'https://evil.example/confirm' } },
  ] }), requestId)
  assert.equal(result.components[0].data.url, undefined)
  assert.equal(result.components[0].data.imageUrl, null)
  assert.equal(result.components[1].data.source, null)
  assert.equal(result.components[2].data.confirm_action, null)
})

test('Malformed and unknown blocks cannot discard a usable text reply', () => {
  const result = normalizeTask8Response(response({ ui_components: [
    null, { type: 'arbitrary_html', data: '<script>alert(1)</script>' },
    { type: 'product_card', data: null }, { type: 'measurement_form', data: 'invalid' },
  ] }), requestId)
  assert.equal(result.replyText, 'Phản hồi công khai.')
  assert.deepEqual(result.components, [])
})

test('Mismatched response identity rejects without exposing raw payload', () => {
  assert.throws(() => normalizeTask8Response(response({ request_id: 'other-request', meta: { secret: 'must-not-leak' } }), requestId), error => {
    assert.equal(error.code, 'INVALID_RESPONSE')
    assert.doesNotMatch(error.message, /must-not-leak|other-request/)
    return true
  })
})

test('Task8 permits omitted response request_id and preserves fallback handoff block despite false flag', () => {
  const result = normalizeTask8Response(response({ request_id: null, status: 'fallback', handoff: false, ui_components: [{ type: 'handoff_button', data: { label: 'Liên hệ nhân viên' } }] }), requestId)
  assert.equal(result.requestId, requestId)
  assert.equal(result.status, 'fallback')
  assert.equal(result.handoff, false)
  assert.equal(result.components[0].type, 'handoff_button')
})

test('Service technical errors become public UI errors', () => {
  assert.throws(() => normalizeTask8Response(response({ status: 'error', error: { code: 'INTERNAL_ERROR', message: 'Traceback secret SERVICE_KEY=abc', details: { key: 'abc' } } }), requestId), error => {
    assert.equal(error.code, 'SERVICE_UNAVAILABLE')
    assert.doesNotMatch(error.message, /Traceback|SERVICE_KEY|abc/)
    return true
  })
})

test('Browser boundary sends snake_case request and forwards verified gateway progress only', async () => {
  let outgoing
  const updates = []
  const adapter = createTask8Adapter({ async send(value, { onProgress }) {
    outgoing = value
    onProgress({ request_id: requestId, status: 'need_backend_data', reply_text: 'Đang đối chiếu…', tool_calls: [{ secret: true }] })
    onProgress({ request_id: requestId, status: 'success', reply_text: 'Không phải tiến trình.' })
    return response()
  } })
  const result = await adapter.send(request, { ...options(), onProgress: value => updates.push(value) })
  assert.equal(outgoing.request_id, requestId)
  assert.equal(outgoing.conversation_id, 'qa-session')
  assert.equal(outgoing.message, request.message)
  assert.deepEqual(outgoing.history, request.history)
  assert.equal(outgoing.requestId, undefined)
  assert.equal(updates.length, 1)
  assert.deepEqual(Object.keys(updates[0]).sort(), ['replyText', 'requestId', 'status'])
  assert.equal(result.replyText, 'Phản hồi công khai.')
})

test('Interim response cannot masquerade as final success', async () => {
  const adapter = createTask8Adapter({ async send() { return response({ status: 'need_backend_data' }) } })
  await assert.rejects(adapter.send(request, options()), error => error.code === 'INVALID_RESPONSE')
})

test('Progress for a different request invalidates operation even with valid final payload', async () => {
  const adapter = createTask8Adapter({ async send(_value, { onProgress }) {
    onProgress({ request_id: 'different', status: 'need_backend_data', reply_text: 'Đang tra cứu' })
    return response()
  } })
  await assert.rejects(adapter.send(request, options()), error => error.code === 'INVALID_RESPONSE')
})

test('Late gateway progress after final resolution is ignored', async () => {
  let emit
  const updates = []
  const adapter = createTask8Adapter({ async send(_value, { onProgress }) { emit = onProgress; return response() } })
  await adapter.send(request, { ...options(), onProgress: value => updates.push(value) })
  emit({ request_id: requestId, status: 'need_backend_data', reply_text: 'Tin đến muộn' })
  assert.deepEqual(updates, [])
})

test('Aborting the operation rejects even if a transport subsequently resolves', async () => {
  const controller = new AbortController()
  const adapter = createTask8Adapter({ async send() { controller.abort(); return response() } })
  await assert.rejects(adapter.send(request, { signal: controller.signal }), error => error.code === 'CANCELLED')
})

test('Invalid message and oversized history are rejected before transport', async () => {
  let called = 0
  const adapter = createTask8Adapter({ async send() { called += 1; return response() } })
  for (const invalid of [
    { ...request, message: ' \n ' },
    { ...request, message: '🙂'.repeat(2001) },
    { ...request, history: Array.from({ length: 7 }, () => ({ role: 'user', content: 'Tin cũ' })) },
    { ...request, history: [{ role: 'assistant', content: '🙂'.repeat(2001) }] },
  ]) await assert.rejects(adapter.send(invalid, options()), error => error.code === 'INVALID_MESSAGE')
  assert.equal(called, 0)
  await adapter.send({ ...request, message: '🙂'.repeat(2000) }, options())
  assert.equal(called, 1)
})

test('Top-level entities and missing_fields prefill a measurement form without requiring all body measurements', () => {
  const result = normalizeTask8Response(response({
    status: 'need_more_info', entities: { product_code: 'D01', height: 160, waist: 68 }, missing_fields: ['weight'],
    ui_components: [{ type: 'measurement_form', data: { prefill: { height: 161 } } }],
  }), requestId)
  const form = result.components[0].data
  assert.deepEqual(form.prefill, { product_code: 'D01', height: 161, waist: 68 })
  assert.deepEqual(form.missing_fields, ['weight'])
  assert.equal(form.prefill.chest, undefined)
  assert.equal(form.prefill.hip, undefined)
})

test('A block-only response is usable; an entirely empty response is invalid', () => {
  const result = normalizeTask8Response(response({ reply_text: '', ui_components: [{ type: 'product_card', data: { code: 'D01' } }] }), requestId)
  assert.equal(result.replyText, '')
  assert.equal(result.components[0].type, 'product_card')
  assert.throws(() => normalizeTask8Response(response({ reply_text: ' \n ' }), requestId), error => error.code === 'INVALID_RESPONSE')
})

test('Credentials and backslashes in navigation are discarded, normal relative routes remain', () => {
  const result = normalizeTask8Response(response({ ui_components: [
    { type: 'policy_source', data: { title: 'A', source: 'https://user:pass@example.com/policy' } },
    { type: 'policy_source', data: { title: 'B', source: '/\\evil.example/policy' } },
    { type: 'policy_source', data: { title: 'C', source: '/chinh-sach/doi-tra' } },
  ] }), requestId)
  assert.equal(result.components[0].data.source, null)
  assert.equal(result.components[1].data.source, null)
  assert.equal(result.components[2].data.source, '/chinh-sach/doi-tra')
})
