export function QuickReplies({ options, disabled, onSend }: {
  options: string[]; disabled: boolean; onSend: (text: string) => boolean
}) {
  const values = Array.from(new Set(options.map(value => value.trim()).filter(Boolean)))
  if (!values.length) return null
  return <nav className="block-quick-replies" aria-label="Câu trả lời nhanh" data-component="quick_replies" data-block-type="quick_replies">
    {values.map(value => <button type="button" key={value} disabled={disabled} onClick={() => onSend(value)}>{value}</button>)}
  </nav>
}
