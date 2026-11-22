import { useEffect, useState } from 'react'
import type { CSSProperties } from 'react'
import { createPortal } from 'react-dom'
import type { ChatAdapter, ProductSuggestion } from './types/chat'
import { SalesAssistantWidget } from './components/SalesAssistantWidget'
import { MockDataContext } from './components/MockDataContext'

export interface ForHerChatbotProps {
  /** Keep the adapter instance stable, for example with useMemo. */
  adapter: ChatAdapter
  /** The website owns product navigation. Receives this card's exact data. */
  onViewProduct: (product: ProductSuggestion) => void
  defaultOpen?: boolean
  onOpenChange?: (open: boolean) => void
  notice?: string
  /** Keep mock labels unless a real, verified Backend adapter is supplied. */
  dataMode?: 'mock' | 'connected'
  launcherOffset?: { desktopBottom?: number; mobileBottom?: number }
  zIndex?: number
}

/** Mount once. Closing keeps the React session in memory; unmounting clears it. */
export function ForHerChatbot({ adapter, onViewProduct, defaultOpen = false,
  onOpenChange, notice, dataMode = 'mock', launcherOffset, zIndex = 1000 }: ForHerChatbotProps) {
  const [open, setOpen] = useState(defaultOpen)
  const [mobile, setMobile] = useState(false)
  const [portal, setPortal] = useState<HTMLDivElement | null>(null)
  useEffect(() => {
    const element = document.createElement('div')
    element.dataset.forHerChatbot = ''
    document.body.appendChild(element)
    setPortal(element)
    return () => { element.remove() }
  }, [])
  useEffect(() => {
    const query = window.matchMedia('(max-width: 639px)')
    const update = () => setMobile(query.matches)
    update()
    query.addEventListener('change', update)
    return () => query.removeEventListener('change', update)
  }, [])
  useEffect(() => {
    if (!portal || !open || !mobile) return
    const original = new Map<HTMLElement, boolean>()
    const protectBackground = () => {
      for (const node of Array.from(document.body.children)) {
        if (!(node instanceof HTMLElement) || node === portal || /^(SCRIPT|STYLE|LINK)$/.test(node.tagName)) continue
        if (!original.has(node)) original.set(node, node.inert)
        node.inert = true
      }
    }
    protectBackground()
    const observer = new MutationObserver(protectBackground)
    observer.observe(document.body, { childList: true })
    return () => {
      observer.disconnect()
      original.forEach((inert, node) => { node.inert = inert })
    }
  }, [portal, open, mobile])
  const changeOpen = (value: boolean) => { setOpen(value); onOpenChange?.(value) }
  const style = {
    '--fh-launcher-bottom': `${launcherOffset?.desktopBottom ?? 24}px`,
    '--fh-mobile-bottom': `${launcherOffset?.mobileBottom ?? 88}px`,
    '--fh-z-index': zIndex,
  } as CSSProperties
  return portal ? createPortal(<div className="fh-chatbot" style={style}>
    <MockDataContext.Provider value={dataMode === 'mock'}>
      <SalesAssistantWidget adapter={adapter} open={open} mobile={mobile}
        onOpenChange={changeOpen} onViewProduct={onViewProduct} notice={notice} />
    </MockDataContext.Provider>
  </div>, portal) : null
}
