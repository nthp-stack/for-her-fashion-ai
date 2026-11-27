import { ExternalLink, FileText } from 'lucide-react'
import { safeNavigationUrl } from './shared'

export function PolicySource({ data }: { data: { title: string; content: string | null; source: string | null } }) {
  const href = safeNavigationUrl(data.source)
  return <section className="chat-block block-policy" aria-label={data.title} data-component="policy_source" data-block-type="policy_source">
    <h4 className="block-heading"><FileText size={18} aria-hidden="true" />{data.title}</h4>
    {data.content && <blockquote>{data.content}</blockquote>}
    {href ? <a className="block-source" href={href} target="_blank" rel="noopener noreferrer">Xem nguồn chính sách <ExternalLink size={16} aria-hidden="true" /><span className="sr-only"> (mở thẻ mới)</span></a>
      : <p className="block-secondary">Chưa có đường dẫn nguồn chính sách.</p>}
  </section>
}
