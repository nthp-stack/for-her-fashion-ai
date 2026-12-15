import { useContext, useEffect, useRef, useState } from 'react'
import { ExternalLink, Ruler } from 'lucide-react'
import type { ChatActionServices, SizeChart, SizeResultData } from '../../types/components'
import { MockDataContext } from '../MockDataContext'
import { BlockDialog, BlockError, safeNavigationUrl } from './shared'

const columns = [
  ['size', 'Size'], ['height', 'Cao (cm)'], ['weight', 'Nặng (kg)'],
  ['chest', 'Ngực (cm)'], ['waist', 'Eo (cm)'], ['hip', 'Mông (cm)'],
] as const
function chartValid(value: SizeChart): boolean {
  return Boolean(value && typeof value.title === 'string' && Array.isArray(value.rows) && value.rows.length > 0
    && value.rows.every(row => row && typeof row.size === 'string' && columns.every(([key]) => row[key] === undefined || typeof row[key] === 'string')))
}
export function SizeResult({ data, services }: { data: SizeResultData; services?: ChatActionServices }) {
  const mock = useContext(MockDataContext)
  const [open, setOpen] = useState(false)
  const [chart, setChart] = useState<SizeChart | null>(data.chart && chartValid(data.chart) ? data.chart : null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(false)
  const active = useRef(false)
  const controller = useRef<AbortController | null>(null)
  useEffect(() => () => controller.current?.abort(), [])
  async function load() {
    if (!services?.loadSizeChart || active.current) return
    active.current = true
    const operation = new AbortController()
    controller.current?.abort()
    controller.current = operation
    setLoading(true); setError(false)
    try {
      const result = await services.loadSizeChart(data.product_code, { signal: operation.signal })
      if (!chartValid(result)) throw new Error('INVALID_CHART')
      if (!operation.signal.aborted) setChart(result)
    } catch {
      if (!operation.signal.aborted) setError(true)
    } finally {
      active.current = false
      if (!operation.signal.aborted) setLoading(false)
    }
  }
  function show() { setOpen(true); if (!chart) void load() }
  const shownColumns = columns.filter(([key]) => key === 'size' || chart?.rows.some(row => row[key]))
  const source = safeNavigationUrl(chart?.sourceUrl)
  return <section className="chat-block block-size" aria-label="Kết quả tư vấn size" data-component="size_result" data-block-type="size_result">
    <h4 className="block-heading"><Ruler size={18} aria-hidden="true" />Size cho mẫu {data.product_code}</h4>
    <p className="size-recommendation">{data.recommended_size ? <>Size đề xuất: <strong>{data.recommended_size}</strong></> : 'Chưa có size đề xuất.'}</p>
    {data.rule_applied && <p className="block-secondary">Quy tắc áp dụng: {data.rule_applied}</p>}
    {typeof data.in_stock === 'boolean' && <p className="block-secondary">{data.in_stock ? 'Size này còn hàng theo dữ liệu phản hồi.' : 'Size này hiện hết hàng theo dữ liệu phản hồi.'}</p>}
    {data.show_size_chart && <button type="button" className="block-button block-button-secondary" onClick={show}>Mở bảng số đo chuẩn</button>}
    <BlockDialog title="Bảng số đo chuẩn" open={open} onClose={() => setOpen(false)} testId="size-chart">
      {mock && <p className="block-sample">Bảng size mô phỏng, chờ shop xác nhận.</p>}
      {loading && <p role="status" className="block-secondary">Đang tải bảng số đo…</p>}
      {error && <><BlockError>Chưa tải được bảng số đo. Bạn có thể thử lại.</BlockError><button type="button" className="block-button block-button-secondary" onClick={() => void load()} disabled={loading}>Thử tải lại</button></>}
      {chart && <><p className="chart-title">{chart.title}</p>
        <div className="chart-scroll" role="region" aria-label="Bảng số đo, có thể cuộn ngang" tabIndex={0}>
          <table><caption className="sr-only">{chart.title}</caption><thead><tr>{shownColumns.map(([key, label]) => <th key={key} scope="col">{label}</th>)}</tr></thead>
            <tbody>{chart.rows.map((row, index) => <tr key={`${row.size}-${index}`}>{shownColumns.map(([key]) => key === 'size'
              ? <th key={key} scope="row">{row[key]}</th> : <td key={key}>{row[key] || '—'}</td>)}</tr>)}</tbody>
          </table>
        </div>
        {source && <a className="block-source" href={source} target="_blank" rel="noopener noreferrer">Nguồn bảng số đo <ExternalLink size={16} aria-hidden="true" /><span className="sr-only"> (mở thẻ mới)</span></a>}
      </>}
      {!loading && !error && !chart && <p className="block-secondary">Chưa có bảng số đo được xác nhận cho mẫu {data.product_code}. Nhóm Web sẽ bổ sung nguồn dữ liệu.</p>}
    </BlockDialog>
  </section>
}
