import { useEffect, useId, useRef, type ReactNode } from 'react'
import { AlertCircle, X } from 'lucide-react'

/** Only user-navigation links are accepted. Data never supplies an action endpoint. */
export function safeNavigationUrl(value: string | null | undefined): string | null {
  if (!value || /[\u0000-\u0020\u007f\\]/.test(value)) return null
  if (value.startsWith('/') && !value.startsWith('//')) return value
  try {
    const parsed = new URL(value)
    return (parsed.protocol === 'https:' || parsed.protocol === 'http:') && !parsed.username && !parsed.password ? parsed.href : null
  } catch { return null }
}

export function money(value: number | null | undefined): string {
  return typeof value === 'number' && Number.isFinite(value) && value >= 0
    ? `${new Intl.NumberFormat('vi-VN').format(value)}đ`
    : 'Chưa có giá'
}

export function BlockError({ children }: { children: ReactNode }) {
  return <p className="block-error" role="alert"><AlertCircle size={17} aria-hidden="true" /><span>{children}</span></p>
}

export function BlockDialog({ title, open, onClose, children, testId }: {
  title: string; open: boolean; onClose: () => void; children: ReactNode; testId?: string
}) {
  const titleId = useId()
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const dialog = ref.current
    if (!dialog || !open) return
    const previous = document.activeElement instanceof HTMLElement ? document.activeElement : null
    dialog.showModal()
    return () => {
      dialog.close()
      if (previous?.isConnected && !previous.closest('[hidden]')) previous.focus({ preventScroll: true })
    }
  }, [open])
  return <dialog className="block-dialog" ref={ref} aria-labelledby={titleId} data-testid={testId}
    onCancel={event => { event.preventDefault(); onClose() }}
    onKeyDown={event => { if (event.key === 'Escape' || event.key === 'Tab') event.stopPropagation() }}>
    <div className="block-dialog-header"><h3 id={titleId}>{title}</h3>
      <button type="button" className="icon-button" aria-label={`Đóng ${title.toLocaleLowerCase('vi')}`} onClick={onClose}><X size={20} aria-hidden="true" /></button>
    </div>
    <div className="block-dialog-body">{children}</div>
  </dialog>
}
