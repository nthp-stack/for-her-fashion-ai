import { useEffect, useRef, useState } from 'react'
import { RotateCcw } from 'lucide-react'
import catalog from '../sources/products.json'
import { Conversation, CustomerInfoForm, CustomerInfoSummary, ProductContext, SizeAdviceResult } from './components'
import { buildMessage, displayErrors, recordedResponseProvider, validateDraft } from './provider'
import type { CompletedConsultation, ConversationTurn, CustomerDraft, DisplayError, FaultMode, FieldErrors, SampleProduct } from './types'
import { emptyDraft } from './types'

const products = catalog.products as SampleProduct[]
const sample: CustomerDraft = { ...emptyDraft, productCode: 'QUA0109', goal: 'size', waist: '68' }
export const scenarios = [
  ['initial', 'Ban đầu'], ['unselected', 'Chưa chọn sản phẩm'], ['valid', 'Thông tin hợp lệ'],
  ['missing_required', 'Thiếu trường bắt buộc'], ['need_info', 'AI yêu cầu bổ sung'], ['invalid', 'Sai định dạng / đơn vị'],
  ['loading', 'Đang xử lý'], ['success', 'Có kết quả sản phẩm & size'], ['product_only', 'Chỉ tư vấn sản phẩm'],
  ['reference_only', 'Bảng tham khảo, chưa chọn size'], ['missing_chart', 'Thiếu bảng size (mô phỏng)'],
  ['no_results', 'Không tìm được sản phẩm'], ['out_of_range', 'Ngoài phạm vi bảng size'],
  ['invalid_response', 'Phản hồi không hợp lệ (mô phỏng)'], ['network', 'Lỗi mạng (mô phỏng)'],
  ['timeout', 'Timeout (mô phỏng)'], ['retry', 'Thử lại'], ['edited', 'Sửa thông tin sau kết quả'],
  ['partial_product', 'Sản phẩm thiếu trường (mô phỏng)'], ['long_content', 'Nội dung dài'],
] as const
type Scenario = typeof scenarios[number][0]
function isScenario(value: string | null): value is Scenario { return scenarios.some(item => item[0] === value) }
function selectedProduct(draft: CustomerDraft) { return products.find(product => product.code === draft.productCode) }
interface Attempt { draft: CustomerDraft; revision: number; message: string; turnId: string }

export function ConsultationPanel() {
  const [draft, setDraft] = useState<CustomerDraft>({ ...emptyDraft })
  const [revision, setRevision] = useState(0)
  const revisionRef = useRef(0)
  const [errors, setErrors] = useState<FieldErrors>({})
  const [busy, setBusy] = useState(false)
  const busyRef = useRef(false)
  const [retrying, setRetrying] = useState(false)
  const [error, setError] = useState<DisplayError | null>(null)
  const [completed, setCompleted] = useState<CompletedConsultation | null>(null)
  const [submitted, setSubmitted] = useState<{ draft: CustomerDraft; revision: number } | null>(null)
  const [turns, setTurns] = useState<ConversationTurn[]>([])
  const [fault, setFault] = useState<FaultMode>('none')
  const [scenario, setScenario] = useState<Scenario>('initial')
  const [requestCount, setRequestCount] = useState(0)
  const [announcement, setAnnouncement] = useState('')
  const active = useRef<AbortController | null>(null)
  const generation = useRef(0)
  const lastAttempt = useRef<Attempt | null>(null)
  const measurementInput = useRef<HTMLInputElement>(null)
  const resultHeading = useRef<HTMLHeadingElement>(null)
  const initialized = useRef(false)
  const product = selectedProduct(draft)
  const stale = Boolean(completed && completed.revision !== revision)

  function cancelPending() {
    generation.current += 1
    active.current?.abort()
    active.current = null
    busyRef.current = false
    setBusy(false)
    setRetrying(false)
  }

  function changeDraft(patch: Partial<CustomerDraft>) {
    const wasBusy = busyRef.current
    cancelPending()
    revisionRef.current += 1
    setRevision(revisionRef.current)
    setDraft(previous => ({ ...previous, ...patch }))
    setErrors({})
    setError(null)
    if (wasBusy) {
      setTurns(previous => previous.map(turn => turn.delivery === 'pending' ? { ...turn, delivery: 'failed' } : turn))
      setAnnouncement('Đã dừng lượt chờ vì thông tin thay đổi. Xác nhận thông tin mới để tư vấn lại.')
    }
  }

  function editInformation() {
    const target = measurementInput.current ?? document.getElementById('product-code')
    target?.focus()
  }

  function viewResult() {
    resultHeading.current?.focus({ preventScroll: true })
    resultHeading.current?.scrollIntoView({ block: 'start', behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' })
  }

  async function submit(currentDraft = draft, options: { retry?: boolean; incomplete?: boolean; message?: string; forcedFault?: FaultMode } = {}) {
    if (busyRef.current) return false
    const currentProduct = selectedProduct(currentDraft)
    const validation = validateDraft(currentDraft, currentProduct)
    const replayUnchangedSearch = completed?.result.kind === 'no_result'
      && completed.result.recordId === 'no-results'
      && completed.revision === revisionRef.current
      && !currentDraft.productCode
      && currentDraft.note === completed.draft.note
    if (replayUnchangedSearch) delete validation.productCode
    if (!options.incomplete && Object.keys(validation).length) {
      setErrors(validation)
      setAnnouncement('Thông tin chưa hợp lệ. Kiểm tra các trường được ghi lỗi.')
      requestAnimationFrame(() => {
        document.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus()
      })
      return false
    }
    const currentFault = options.forcedFault ?? fault
    if (currentFault === 'missing_chart') {
      setSubmitted({ draft: { ...currentDraft }, revision: revisionRef.current })
      setAnnouncement('Chưa có bảng size trong tình huống mô phỏng này. Chưa đủ dữ liệu để đề xuất kích cỡ.')
      return false
    }
    const message = options.message ?? (replayUnchangedSearch ? completed.result.message : buildMessage(currentDraft, currentProduct))
    if (!message.trim() || Array.from(message).length > 2000) return false
    const previousAttempt = options.retry && lastAttempt.current?.revision === revisionRef.current ? lastAttempt.current : null
    const attempt: Attempt = previousAttempt ?? { draft: { ...currentDraft }, revision: revisionRef.current, message, turnId: crypto.randomUUID() }
    lastAttempt.current = attempt
    const requestGeneration = ++generation.current
    active.current?.abort()
    const controller = new AbortController()
    active.current = controller
    busyRef.current = true
    setBusy(true)
    setRetrying(Boolean(options.retry))
    setError(null)
    setErrors({})
    setSubmitted({ draft: attempt.draft, revision: attempt.revision })
    setRequestCount(count => count + 1)
    setTurns(previous => previousAttempt
      ? previous.map(turn => turn.id === attempt.turnId ? { ...turn, delivery: 'pending' } : turn)
      : [...previous, { id: attempt.turnId, role: 'user', text: attempt.message, delivery: 'pending' }])
    setAnnouncement(options.retry ? 'Đang thử lại cùng yêu cầu.' : 'Đang xử lý tư vấn mẫu.')
    try {
      const result = await recordedResponseProvider.send(attempt.message, attempt.draft.productCode, { signal: controller.signal, fault: currentFault, retry: Boolean(options.retry) })
      // Both guards are intentional: a transport may finish after cancellation.
      if (controller.signal.aborted || requestGeneration !== generation.current || attempt.revision !== revisionRef.current) return false
      setCompleted({ result, draft: attempt.draft, revision: attempt.revision, turnId: attempt.turnId })
      setTurns(previous => [...previous.map(turn => turn.id === attempt.turnId ? { ...turn, delivery: 'sent' as const } : turn),
        { id: `${attempt.turnId}-reply`, role: 'assistant', text: result.normalized.replyText }])
      setAnnouncement(result.size ? `Đã có gợi ý tham khảo size ${result.size} cho ${result.productCode}.` : 'Đã có phản hồi mẫu. Xem kết quả và thông tin cần bổ sung.')
      resultHeading.current?.focus({ preventScroll: true })
      return true
    } catch (caught) {
      if (controller.signal.aborted || requestGeneration !== generation.current) return false
      const candidate = caught as Partial<DisplayError>
      const safeError = candidate.code && candidate.code in displayErrors ? displayErrors[candidate.code] : displayErrors.invalid_response
      setError(safeError)
      setTurns(previous => previous.map(turn => turn.id === attempt.turnId ? { ...turn, delivery: 'failed' } : turn))
      setAnnouncement(safeError.title)
      return false
    } finally {
      if (requestGeneration === generation.current) {
        busyRef.current = false
        active.current = null
        setBusy(false)
        setRetrying(false)
      }
    }
  }

  function loadScenario(next: Scenario) {
    cancelPending()
    revisionRef.current += 1
    setRevision(revisionRef.current)
    setCompleted(null); setSubmitted(null); setTurns([]); setError(null); setErrors({})
    setAnnouncement(''); setRequestCount(0); lastAttempt.current = null
    setScenario(next)
    const url = new URL(window.location.href)
    url.searchParams.set('scenario', next)
    window.history.replaceState(null, '', url)
    let seeded: CustomerDraft = { ...sample }
    let selectedFault: FaultMode = 'none'
    let run = false
    let incomplete = false
    let message: string | undefined
    if (next === 'initial') seeded = { ...emptyDraft }
    else if (next === 'unselected') seeded = { ...emptyDraft, goal: 'size' }
    else if (next === 'missing_required') seeded = { ...sample, productCode: 'DA0831', chest: '85', waist: '' }
    else if (next === 'need_info') { seeded = { ...sample, productCode: 'DA0831', chest: '85', waist: '' }; run = true; incomplete = true }
    else if (next === 'invalid') seeded.waist = '68cm'
    else if (next === 'loading') { selectedFault = 'loading'; run = true }
    else if (next === 'success' || next === 'edited') run = true
    else if (next === 'product_only') { seeded.goal = 'product'; run = true }
    else if (next === 'reference_only') { seeded = { ...sample, productCode: 'AO0474', chest: '86', waist: '' }; run = true }
    else if (next === 'missing_chart') selectedFault = 'missing_chart'
    else if (next === 'no_results') { seeded = { ...emptyDraft, note: 'Tìm đầm dưới 1 nghìn (dữ liệu thử nghiệm)' }; message = 'Tìm đầm dưới 1 nghìn'; run = true; incomplete = true }
    else if (next === 'out_of_range') { seeded.waist = '74'; run = true }
    else if (next === 'network' || next === 'timeout' || next === 'invalid_response') { selectedFault = next; run = true }
    else if (next === 'retry') { selectedFault = 'network'; run = true }
    else if (next === 'partial_product') { selectedFault = 'partial_product'; seeded.goal = 'product'; run = true }
    else if (next === 'long_content') { seeded.note = 'Ghi chú thử nghiệm để kiểm tra nội dung dài. '.repeat(24); run = true }
    setFault(selectedFault)
    setDraft(seeded)
    if (next === 'missing_required' || next === 'invalid') setErrors(validateDraft(seeded, selectedProduct(seeded)))
    if (run) {
      const scenarioGeneration = generation.current
      void submit(seeded, { incomplete, message, forcedFault: selectedFault, retry: next === 'retry' }).then(success => {
        if (next === 'edited' && success && generation.current === scenarioGeneration + 1) changeDraft({ waist: '69' })
      })
    }
  }

  useEffect(() => {
    if (initialized.current) return
    initialized.current = true
    const query = new URL(window.location.href).searchParams.get('scenario')
    loadScenario(isScenario(query) ? query : 'initial')
    return () => { generation.current += 1; active.current?.abort() }
    // The initial scenario is deliberately loaded once; editing never reloads it.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const summary = completed ? { draft: completed.draft, revision: completed.revision } : submitted
  return <div className="consultation-app">
    <a className="skip-link" href="#consultation-form">Đến phần nhập thông tin</a>
    <header className="page-header"><a className="brand" href="./" aria-label="For Her, đặt lại bản thử">For Her<span>FASHION</span></a><span className="sample-label">Bản thử nghiệm độc lập · Dữ liệu mẫu</span></header>
    <main className="page-main">
      <div className="page-intro"><div><h1>Tư vấn sản phẩm & kích cỡ</h1><p>Chọn mẫu bạn quan tâm, xem lại thông tin và nhận gợi ý có căn cứ.</p></div></div>
      <div className="consultation-layout grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)]">
        <div className="input-column min-w-0">
          <ProductContext products={products} product={product} code={draft.productCode} error={errors.productCode} fault={fault} searchContext={!stale && completed?.result.kind === 'no_result' ? completed.result.message : undefined} onChange={code => changeDraft({ productCode: code })} />
          <CustomerInfoForm draft={draft} product={product} errors={errors} busy={busy} hasRequest={Boolean(draft.productCode || draft.note.trim())} hasFeedback={busy || Boolean(error || completed) || fault === 'missing_chart'} onChange={changeDraft} onSubmit={() => void submit()} onViewResult={viewResult} inputRef={measurementInput} />
        </div>
        <div className="output-column min-w-0">
          {retrying && <p className="retry-status" role="status">Đang thử lại cùng yêu cầu, giữ nguyên thông tin đã nhập…</p>}
          <SizeAdviceResult completed={completed} stale={stale} loading={busy} error={error} fault={fault} onRetry={() => void submit(lastAttempt.current?.draft ?? draft, { retry: true })} onEdit={editInformation} headingRef={resultHeading} />
          {summary && <CustomerInfoSummary draft={summary.draft} product={selectedProduct(summary.draft)} stale={summary.revision !== revision} onEdit={editInformation} />}
          <Conversation turns={turns} busy={busy} />
        </div>
      </div>
      <aside className="review-tools" aria-label="Điều khiển review, không thuộc giao diện khách hàng">
        <details open><summary>Chọn tình huống để review</summary><div className="review-controls"><div><label htmlFor="scenario-picker">Tình huống minh họa</label><select id="scenario-picker" value={scenario} onChange={event => loadScenario(event.target.value as Scenario)}>{scenarios.map(([value, label]) => <option value={value} key={value}>{label}</option>)}</select></div><button className="secondary-button" type="button" onClick={() => loadScenario('initial')}><RotateCcw size={17} aria-hidden="true" />Đặt lại</button></div>
          <p className="caption">Điều khiển dành cho nhóm review. Phản hồi phát lại, độ trễ và lỗi có kiểm soát; không phải kết nối AI thật.</p>
          <p className="caption" data-testid="request-count">Lượt gửi trong tình huống: {requestCount}{completed && completed.result.recordId !== 'none' ? ` · Nguồn phản hồi: ${completed.result.recordId}` : ''}</p>
        </details>
      </aside>
      <footer className="page-footer">Nguyễn Đặng Xuân Phát · Frontend/UI · Task 10<br />Kế thừa Task 8.2–9. Phương án thiết kế chờ nhóm xác nhận.</footer>
    </main>
    <div className="sr-only" role="status" aria-live="polite" aria-atomic="true">{announcement}</div>
  </div>
}
