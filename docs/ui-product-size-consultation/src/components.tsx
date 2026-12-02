import { useRef, useState } from 'react'
import type { FormEvent, ReactNode, RefObject } from 'react'
import { ArrowDown, ArrowUpRight, Check, CircleAlert, ImageOff, MessageCircle, Pencil, Ruler, RotateCcw, Shirt } from 'lucide-react'
import { ProductCardBlock } from '@chatbot/components/blocks/ProductCardBlock'
import { useChatAutoScroll } from './inherited/useChatAutoScroll'
import type { ProductSuggestion } from '@chatbot/types/chat'
import type { CompletedConsultation, ConversationTurn, CustomerDraft, DisplayError, FaultMode, FieldErrors, Measure, SampleProduct } from './types'
import { measureLabels } from './types'
import { activeMeasures } from './provider'

export function toSuggestion(product: SampleProduct, partial = false): ProductSuggestion {
  return { id: product.code, code: product.code, name: product.name, price: partial ? null : product.price,
    currency: 'VND', description: partial ? null : product.material, imageUrl: product.imageUrl,
    imageAlt: product.imageAlt, colors: product.colors, sizes: product.sizes, inStock: null }
}

export function ProductContext({ products, product, code, error, fault, searchContext, onChange }: {
  products: SampleProduct[]; product?: SampleProduct; code: string; error?: string; fault: FaultMode; searchContext?: string; onChange: (code: string) => void
}) {
  const [expanded, setExpanded] = useState(false)
  const detail = useRef<HTMLHeadingElement>(null)
  const missingChart = fault === 'missing_chart'
  const partial = fault === 'partial_product'
  return <section className="product-context region" aria-labelledby="product-title">
    <div className="section-title"><Shirt size={20} aria-hidden="true" /><h2 id="product-title">Sản phẩm đang tư vấn</h2></div>
    <label htmlFor="product-code">Chọn sản phẩm mẫu <span className={searchContext ? 'optional' : 'required'}>{searchContext ? 'Tùy chọn để tư vấn tiếp' : 'Bắt buộc'}</span></label>
    <select id="product-code" value={code} aria-required={!searchContext} aria-invalid={Boolean(error)} aria-describedby={error ? 'product-error' : 'product-hint'} onChange={event => { setExpanded(false); onChange(event.target.value) }}>
      <option value="">Chưa chọn sản phẩm</option>
      {products.map(item => <option key={item.code} value={item.code}>{item.code} · {item.name}</option>)}
    </select>
    <p id="product-hint" className="caption">{searchContext ? `Đã tìm theo yêu cầu: “${searchContext}”. Chưa có sản phẩm khớp.` : '3 mẫu minh họa từ bộ dữ liệu 15 sản phẩm của nhóm.'}</p>
    {error && <p className="field-error" id="product-error"><CircleAlert size={16} aria-hidden="true" />{error}</p>}
    {product ? <>
      <div className="fh-chatbot product-slot" data-testid="product-context">
        <ProductCardBlock product={toSuggestion(product, partial)} onViewProduct={() => {
          setExpanded(value => !value)
          requestAnimationFrame(() => detail.current?.focus({ preventScroll: true }))
        }} />
      </div>
      {partial && <p className="notice subtle"><CircleAlert size={17} aria-hidden="true" />Minh họa dữ liệu thiếu giá và mô tả; bản ghi nguồn không bị sửa.</p>}
      <p className="source-note">Giá và thuộc tính là dữ liệu mẫu. Chưa có ảnh cục bộ; không dùng ảnh của sản phẩm khác. Tồn kho mẫu không xác nhận khả năng mua thực tế.</p>
      {expanded && <section className="source-details" aria-label="Thông tin mẫu mở rộng">
        <h3 ref={detail} tabIndex={-1}>Thông tin tham chiếu · {product.code}</h3>
        {!partial && <p className="description">{product.descriptionExcerpt || 'Chưa có mô tả được xác minh.'}</p>}
        <p className="caption">Nguồn: bộ sản phẩm v2.10 · Mã sản phẩm {product.code}.</p>
      </section>}
      <details className="chart-details">
        <summary><Ruler size={18} aria-hidden="true" />Xem bảng số đo tham khảo</summary>
        {missingChart ? <p className="notice">Chưa nhận được bảng size trong tình huống mô phỏng này.</p> : <>
          <p className="caption chart-note">{product.strictSizeLimits
            ? 'Giới hạn số đo cơ thể theo mô tả nguồn, đơn vị cm. Dấu “dưới” là giới hạn nghiêm ngặt; không gồm dòng XL ước tính.'
            : 'Đây là số đo của áo, đơn vị cm. Không dùng để tự suy ra size vừa cơ thể.'}</p>
          <div className="table-wrap"><table><caption>Bảng tham khảo {product.code}</caption><thead><tr><th scope="col">Size sản phẩm</th><th scope="col">Thông số nguồn (cm)</th></tr></thead>
            <tbody>{product.chartRows.map(row => <tr key={row.id}><th scope="row">{row.sizeCode}</th><td>{Object.entries(row.measurements).map(([key, value]) => <span className="chart-value" key={key}>{key}: {value} cm</span>)}</td></tr>)}</tbody>
          </table></div>
        </>}
      </details>
    </> : <div className="empty-product"><ImageOff size={30} aria-hidden="true" /><p>{searchContext ? 'Chưa tìm được sản phẩm phù hợp' : 'Chọn mẫu bạn đang quan tâm'}</p><span>{searchContext ? 'Không có mẫu khớp trong lần tìm kiếm đã ghi nhận. Có thể chọn mẫu khác để tiếp tục.' : 'Thông tin và bảng size sẽ xuất hiện tại đây.'}</span></div>}
  </section>
}

export function CustomerInfoForm({ draft, product, errors, busy, hasRequest, hasFeedback, onChange, onSubmit, onViewResult, inputRef }: {
  draft: CustomerDraft; product?: SampleProduct; errors: FieldErrors; busy: boolean; hasRequest: boolean
  hasFeedback: boolean; onChange: (patch: Partial<CustomerDraft>) => void; onSubmit: () => void; onViewResult: () => void; inputRef: RefObject<HTMLInputElement | null>
}) {
  const fields = activeMeasures(draft, product)
  const submit = (event: FormEvent) => { event.preventDefault(); onSubmit() }
  return <section className="customer-info region" aria-labelledby="customer-title">
    <div className="section-title"><Ruler size={20} aria-hidden="true" /><h2 id="customer-title">Thông tin bạn cung cấp</h2></div>
    <p className="caption">Chỉ nhập số đo cần cho sản phẩm đã chọn. Dữ liệu minh họa, không dùng thông tin cá nhân thật.</p>
    <form id="consultation-form" onSubmit={submit} noValidate>
      <fieldset className="goal-options"><legend>Bạn cần hỗ trợ gì?</legend>
        <label><input type="radio" name="goal" value="product" checked={draft.goal === 'product'} onChange={() => onChange({ goal: 'product' })} />Thông tin sản phẩm</label>
        <label><input type="radio" name="goal" value="size" checked={draft.goal === 'size'} onChange={() => onChange({ goal: 'size' })} />Tư vấn kích cỡ</label>
      </fieldset>
      {draft.goal === 'size' && !product && <p className="notice subtle">Chọn sản phẩm để biết cần bổ sung số đo nào.</p>}
      {draft.goal === 'size' && product && !product.strictSizeLimits && <>
        <p className="notice subtle">Mẫu này chưa có quy tắc chọn size theo cơ thể. Bạn có thể cung cấp một số đo để xem phản hồi tham khảo.</p>
        <label htmlFor="reference-measure">Số đo muốn đối chiếu <span className="optional">Tùy chọn</span></label>
        <select id="reference-measure" value={draft.referenceMeasure} onChange={event => onChange({ referenceMeasure: event.target.value as Measure })}>
          {(['chest', 'waist', 'hip'] as const).map(key => <option value={key} key={key}>{measureLabels[key]}</option>)}
        </select>
      </>}
      <div className="measure-grid">
        {fields.map((key, index) => <div className="measure-field" key={key}>
          <label htmlFor={`measure-${key}`}>{measureLabels[key]} (cm) <span className={product?.strictSizeLimits ? 'required' : 'optional'}>{product?.strictSizeLimits ? 'Bắt buộc' : 'Tùy chọn'}</span></label>
          <div className={`unit-field ${errors[key] ? 'is-invalid' : ''}`}><input id={`measure-${key}`} ref={index === 0 ? inputRef : undefined} type="text" inputMode="numeric" autoComplete="off" value={draft[key]}
            aria-required={Boolean(product?.strictSizeLimits)} aria-invalid={Boolean(errors[key])} aria-describedby={errors[key] ? `${key}-error measure-hint` : 'measure-hint'} onChange={event => onChange({ [key]: event.target.value })} /><span aria-hidden="true">cm</span></div>
          {errors[key] && <p id={`${key}-error`} className="field-error"><CircleAlert size={16} aria-hidden="true" />{errors[key]}</p>}
        </div>)}
      </div>
      {fields.length > 0 && <p className="caption" id="measure-hint">Số đo cơ thể theo cm; nhập số nguyên. Ví dụ review: {product?.code === 'DA0831' ? 'ngực 85 cm, eo 69 cm' : product?.code === 'QUA0109' ? 'eo 68 cm' : 'ngực 86 cm'}.</p>}
      <label htmlFor="customer-note">Ghi chú nhu cầu <span className="optional">Tùy chọn</span></label>
      <textarea id="customer-note" rows={2} value={draft.note} placeholder="Ví dụ: cần xem chất liệu hoặc có câu hỏi thêm…" aria-invalid={Boolean(errors.note)} aria-describedby={errors.note ? 'note-error' : 'note-hint'} onChange={event => onChange({ note: event.target.value })} />
      <p className="caption" id="note-hint">Bản mẫu chỉ phát lại các tình huống đã ghi nhận. Ghi chú mới cần phản hồi bổ sung từ nhóm.</p>
      {errors.note && <p className="field-error" id="note-error">{errors.note}</p>}
      <div className="form-actions"><button className="primary-button" type="submit" disabled={busy || !hasRequest} data-testid="submit-consultation">
        {busy ? 'Đang nhận tư vấn…' : 'Xác nhận & nhận tư vấn'}{!busy && <ArrowUpRight size={19} aria-hidden="true" />}
      </button><p className="caption">Xác nhận bộ thông tin hiện tại trước khi nhận kết quả.</p></div>
      {hasFeedback && <button className="text-button result-jump" type="button" onClick={onViewResult}><ArrowDown size={17} aria-hidden="true" />{busy ? 'Xem trạng thái tư vấn' : 'Đến kết quả tư vấn'}</button>}
      {busy && <p className="caption">Sửa thông tin sẽ dừng lượt đang chờ để kết quả cũ không áp dụng nhầm.</p>}
    </form>
  </section>
}

export function CustomerInfoSummary({ draft, product, stale, onEdit }: {
  draft: CustomerDraft; product?: SampleProduct; stale: boolean; onEdit: () => void
}) {
  return <section className="info-summary" aria-label="Thông tin đã xác nhận">
    <div className="summary-heading"><h3>{stale ? 'Thông tin của kết quả trước' : 'Thông tin đã xác nhận'}</h3><button type="button" className="text-button" onClick={onEdit}><Pencil size={16} aria-hidden="true" />Sửa thông tin</button></div>
    <dl><div><dt>Sản phẩm</dt><dd>{draft.productCode || 'Chưa chọn'}</dd></div><div><dt>Nhu cầu</dt><dd>{draft.goal === 'size' ? 'Tư vấn kích cỡ' : 'Thông tin sản phẩm'}</dd></div>
      {activeMeasures(draft, product).filter(key => draft[key]).map(key => <div key={key}><dt>{measureLabels[key]}</dt><dd>{draft[key]} cm</dd></div>)}
      {draft.note && <div className="wide-summary"><dt>Ghi chú</dt><dd>{draft.note}</dd></div>}
    </dl>
  </section>
}

export function FeedbackState({ title, children, tone = 'neutral' }: { title: string; children?: ReactNode; tone?: 'neutral' | 'error' }) {
  return <div className={`feedback-state ${tone}`}><CircleAlert size={22} aria-hidden="true" /><div><h3>{title}</h3>{children}</div></div>
}

export function SizeAdviceResult({ completed, stale, loading, error, fault, onRetry, onEdit, headingRef }: {
  completed: CompletedConsultation | null; stale: boolean; loading: boolean; error: DisplayError | null; fault: FaultMode
  onRetry: () => void; onEdit: () => void; headingRef: RefObject<HTMLHeadingElement | null>
}) {
  const result = completed?.result
  return <section className="result-region region" aria-labelledby="result-title" aria-busy={loading} data-testid="result-region" data-stale={stale}>
    <div className="section-title result-heading"><MessageCircle size={20} aria-hidden="true" /><h2 id="result-title" tabIndex={-1} ref={headingRef}>Kết quả tư vấn</h2><span className="status-label">{loading ? 'Đang xử lý' : stale ? 'Cần cập nhật' : result ? 'Đã có phản hồi mẫu' : 'Chưa có kết quả'}</span></div>
    {stale && <div className="stale-notice" role="status"><RotateCcw size={19} aria-hidden="true" /><div><strong>Thông tin đã thay đổi — cần tư vấn lại</strong><p>Kết quả bên dưới thuộc bộ thông tin trước, chưa áp dụng cho thông tin hiện tại.</p></div></div>}
    {loading ? <div className="loading-state" role="status"><p><span className="waiting-dots" aria-hidden="true"><i /><i /><i /></span>Đang đối chiếu phản hồi mẫu…</p><div className="loading-line" /><div className="loading-line short" /></div>
      : error ? <div role="alert"><FeedbackState title={error.title} tone="error"><p>{error.message}</p></FeedbackState><button className="secondary-button" type="button" onClick={onRetry}><RotateCcw size={17} aria-hidden="true" />Thử lại</button></div>
      : fault === 'missing_chart' ? <FeedbackState title="Chưa đủ dữ liệu để đề xuất kích cỡ"><p>Chưa nhận được bảng size cho sản phẩm đang chọn. Cần nhóm dữ liệu bổ sung bảng tương ứng trước khi tư vấn.</p><p className="caption">Minh họa lỗi thiếu bảng; không kết luận bản ghi nguồn đang thiếu.</p></FeedbackState>
      : result ? <div className={stale ? 'previous-result' : 'current-result'} data-testid="advice-result">
        {result.kind === 'size' && <div className="size-advice"><div><span className="caption">Size tham khảo</span><strong className="size-letter" data-testid="recommended-size">{result.size}</strong></div><div><h3>Gợi ý cho {result.productCode}</h3><p>Áp dụng cho thông tin đã xác nhận bên dưới.</p><span className="result-tag"><Check size={15} aria-hidden="true" />Có căn cứ trong bảng mẫu</span></div></div>}
        {result.kind === 'need_info' && <FeedbackState title="Cần bổ sung thông tin"><p>{result.missingFields.map(field => field === 'product_code' ? 'Sản phẩm đang quan tâm' : field === 'body_measurement' ? 'Một số đo cơ thể để tham khảo' : measureLabels[field as Measure] || field).join(', ')}.</p></FeedbackState>}
        {result.kind === 'no_result' && <FeedbackState title="Không tìm được sản phẩm phù hợp"><p>Không có mẫu khớp trong lần tìm kiếm đã ghi nhận. Bạn có thể đổi tiêu chí và tư vấn lại.</p></FeedbackState>}
        {result.kind === 'out_of_range' && <FeedbackState title="Thông tin nằm ngoài phạm vi bảng size"><p>Chưa có size thỏa giới hạn trong bảng mẫu. Không tự chọn size gần nhất; cần bổ sung dữ liệu hoặc nhờ nhân viên đối chiếu.</p></FeedbackState>}
        {(result.kind === 'insufficient' || result.kind === 'unrecorded') && <FeedbackState title="Chưa đủ dữ liệu để đề xuất kích cỡ"><p>{result.kind === 'insufficient' ? 'Chỉ có thông tin tham khảo; chưa có kết quả size được xác nhận.' : 'Bộ phản hồi mẫu chưa ghi nhận tổ hợp thông tin này. Chọn ví dụ review hoặc chờ bổ sung phản hồi.'}</p></FeedbackState>}
        {result.kind === 'product' && <div className="product-advice"><Shirt size={28} aria-hidden="true" /><div><h3>Đã có thông tin sản phẩm</h3><p>Đây là tư vấn sản phẩm; chưa có đề xuất kích cỡ theo cơ thể.</p></div></div>}
        <p className="reply-text" data-testid="reply-text">{result.normalized.replyText}</p>
        {result.products.length > 0 && <ul className="suggested-products" aria-label="Sản phẩm được đề xuất">{result.products.map(item => <li key={item.id}><strong>{item.code}</strong><span>{item.name}</span></li>)}</ul>}
        <p className="source-note">Phản hồi được ghi lại từ AI Service ở chế độ dữ liệu mẫu, không gọi AI trực tiếp. Kết quả không bảo đảm độ vừa thực tế.</p>
        <button className="secondary-button" type="button" onClick={onEdit}><Pencil size={17} aria-hidden="true" />{stale ? 'Kiểm tra thông tin mới' : 'Sửa thông tin & tư vấn lại'}</button>
      </div> : <div className="result-empty"><Ruler size={36} aria-hidden="true" /><h3>Cùng tìm thông tin phù hợp với bạn</h3><p>Chọn sản phẩm, bổ sung thông tin cần thiết rồi xác nhận để xem phản hồi tư vấn.</p><p className="caption">Không tự chọn size khi chưa có căn cứ.</p></div>}
  </section>
}

export function Conversation({ turns, busy }: { turns: ConversationTurn[]; busy: boolean }) {
  const { viewport, content, onScroll, showScrollToLatest, scrollToLatest } = useChatAutoScroll(turns, busy, true)
  if (!turns.length) return null
  return <section className="conversation-region" aria-label="Hội thoại trong phiên thử nghiệm">
    <h3>Hội thoại trong phiên</h3><div className="conversation-shell">
      <div ref={viewport} className="conversation-viewport" tabIndex={0} aria-label="Nội dung hội thoại" onScroll={onScroll}>
        <div ref={content}><ol className="conversation-list" role="log" aria-live="off">{turns.map(turn => <li key={turn.id} className={`conversation-turn ${turn.role}`}><span className="caption">{turn.role === 'user' ? 'Bạn · Thông tin thử nghiệm' : 'Trợ lý · Phản hồi mẫu'}</span><p>{turn.text}</p>{turn.delivery === 'failed' && <span className="field-error">Chưa nhận được phản hồi cho lượt này</span>}</li>)}</ol></div>
      </div>
      {showScrollToLatest && <button className="scroll-latest" type="button" aria-label="Cuộn xuống tin nhắn mới nhất" onClick={() => { scrollToLatest(); viewport.current?.focus({ preventScroll: true }) }}><ArrowDown size={20} aria-hidden="true" /></button>}
    </div>
  </section>
}
