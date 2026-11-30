import { useContext, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'
import type { KeyboardEvent, RefObject } from 'react'
import type { ChatAdapter, ChatMessage as Message, ProductSuggestion, UiError } from '../types/chat'
import { MAX_MESSAGE_CODE_POINTS } from '../types/chat'
import { useChat } from '../chat/useChat'
import { MockDataContext } from './MockDataContext'
import { ArrowUp, Check, ChevronDown, MessageCircle, Shirt, TriangleAlert, X } from 'lucide-react'
import type { ChatActionServices } from '../types/components'
import { ChatBlockRenderer, QuickReplies } from './blocks'

type IconName = 'chat' | 'close' | 'send' | 'shirt' | 'check' | 'alert' | 'down'
export function Icon({ name, size = 20 }: { name: IconName; size?: number }) {
  const Component = { chat: MessageCircle, close: X, send: ArrowUp, shirt: Shirt, check: Check, alert: TriangleAlert, down: ChevronDown }[name]
  return <Component size={size} strokeWidth={1.65} aria-hidden="true" />
}

export const formatPrice = (price: number | null) => price === null
  ? 'Chưa có giá xác thực' : new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND', maximumFractionDigits: 0 }).format(price)

export function ProductImage({ product }: { product: ProductSuggestion }) {
  const [broken, setBroken] = useState(false)
  useEffect(() => setBroken(false), [product.imageUrl])
  return product.imageUrl && !broken
    ? <img className="product-image" src={product.imageUrl} alt={product.imageAlt} width="180" height="225" loading="lazy" onError={() => setBroken(true)} />
    : <div className="product-image image-placeholder" role="img" aria-label={`${product.name} — chưa có hình ảnh`}><Icon name="shirt" size={28} /><span>Chưa có ảnh</span></div>
}

function ProductCard({ product, onViewProduct }: { product: ProductSuggestion; onViewProduct: (product: ProductSuggestion) => void }) {
  const mockData = useContext(MockDataContext)
  return <article className="product-card" aria-label={product.name}>
    <ProductImage product={product} />
    <div className="fh:min-w-0 fh:flex-1">
      <h4 className="product-name">{product.name}</h4>
      <p className="product-price">{formatPrice(product.price)}</p>
      {product.description && <p className="product-description">{product.description}</p>}
      {(product.colors?.length || product.sizes?.length) ? <p className="product-attributes">{product.colors?.length ? `Màu: ${product.colors.join(', ')}` : ''}{product.colors?.length && product.sizes?.length ? ' · ' : ''}{product.sizes?.length ? `Size: ${product.sizes.join(', ')}` : ''}</p> : null}
      {typeof product.inStock === 'boolean' && <p className="product-attributes">{product.inStock ? (mockData ? 'Còn hàng trong dữ liệu mô phỏng' : 'Còn hàng') : (mockData ? 'Tạm hết hàng trong dữ liệu mô phỏng' : 'Tạm hết hàng')}</p>}
      <button className="product-action" onClick={() => onViewProduct(product)} aria-label={`Xem sản phẩm: ${product.name}`}>Xem sản phẩm</button>
    </div>
  </article>
}

function ProductSuggestionList({ message, sending, onViewProduct, onRetryProducts }: {
  message: Message; sending: boolean; onViewProduct: (product: ProductSuggestion) => void; onRetryProducts: (message: Message) => void
}) {
  const mockData = useContext(MockDataContext)
  if (message.productResult === 'empty') return <div className="result-notice"><Icon name="shirt" /><div><strong>Chưa tìm thấy sản phẩm phù hợp</strong><p>Thử thay đổi kiểu dáng, màu sắc hoặc khoảng ngân sách nhé.</p></div></div>
  if (message.productResult === 'error') return <div className="result-notice result-error"><Icon name="alert" /><div><strong>Chưa tải được phần sản phẩm</strong><p>Phần tư vấn vẫn ở trên. Bạn có thể tải lại danh sách.</p><button className="text-action" disabled={sending} onClick={() => onRetryProducts(message)}>Thử tải lại sản phẩm</button></div></div>
  if (message.productResult !== 'found') return null
  return <div className="suggestion-list" aria-label="Sản phẩm được gợi ý"><p className="sample-label">{mockData ? 'Sản phẩm và giá minh họa' : 'Sản phẩm được gợi ý'}</p>{message.products?.map(product => <ProductCard key={product.id} product={product} onViewProduct={onViewProduct} />)}</div>
}

function ChatMessage({ message, actions, onSend, ...props }: { message: Message; sending: boolean; actions?: ChatActionServices; onSend: (text: string) => boolean; onViewProduct: (product: ProductSuggestion) => void; onRetryProducts: (message: Message) => void }) {
  const mockData = useContext(MockDataContext)
  return <li className={`chat-message ${message.role}`} data-role={message.role} data-request-id={message.requestId} data-message-id={message.id}>
    <p className="message-author">{message.role === 'user' ? 'Bạn' : 'Trợ lý For Her'}</p>
    {message.text && <div className="message-text">{message.text}</div>}
    {message.phase === 'pending_backend' && <div className="backend-wait" role="status"><span className="backend-dots" aria-hidden="true"><i /><i /><i /></span>Đang đối chiếu dữ liệu…</div>}
    {message.phase === 'interrupted' && <p className="fallback-notice">Tra cứu bị gián đoạn. Bạn có thể thử lại bên dưới.</p>}
    {message.role === 'user' && message.delivery === 'failed' && <span className="delivery-label">Chưa gửi thành công</span>}
    {message.role === 'user' && message.delivery === 'pending' && <span className="delivery-label">Đang gửi</span>}
    {message.role === 'assistant' && <>{message.components?.length
      ? <ChatBlockRenderer blocks={message.components} disabled={props.sending} onSend={onSend} onViewProduct={props.onViewProduct} services={actions} />
      : <ProductSuggestionList message={message} {...props} />}{message.status === 'fallback' && <p className="fallback-notice">Đang dùng câu trả lời dự phòng{mockData ? ' · mô phỏng' : ''}</p>}</>}
  </li>
}

const SUGGESTIONS = ['Gợi ý váy đi làm.', 'Tìm sản phẩm trong ngân sách của tôi.', 'Gợi ý cách phối đồ.']

function MessageList({ messages, sending, open, onChoose, onViewProduct, onRetryProducts, actions, onSend }: {
  messages: Message[]; sending: boolean; open: boolean; onChoose: (text: string) => void;
  onViewProduct: (product: ProductSuggestion) => void; onRetryProducts: (message: Message) => void; actions?: ChatActionServices; onSend: (text: string) => boolean
}) {
  const mockData = useContext(MockDataContext)
  const viewport = useRef<HTMLDivElement>(null)
  const follow = useRef(true)
  const [hasUnreadBelow, setHasUnreadBelow] = useState(false)
  const previousReplies = useRef(new Map<string, string>())
  useLayoutEffect(() => {
    const node = viewport.current
    if (!node) return
    if (open && follow.current && messages.length > 0) node.scrollTop = node.scrollHeight
    else if (messages.some(message => message.role === 'assistant' &&
      previousReplies.current.get(message.id) !== `${message.phase ?? 'complete'}:${message.text}`)) setHasUnreadBelow(true)
    previousReplies.current = new Map(messages.filter(message => message.role === 'assistant')
      .map(message => [message.id, `${message.phase ?? 'complete'}:${message.text}`]))
  }, [messages, sending, open])
  const scrollToLatest = () => {
    const node = viewport.current
    if (node) node.scrollTop = node.scrollHeight
    follow.current = true
    setHasUnreadBelow(false)
  }
  return <div className="transcript-shell">
    <div className="message-viewport" ref={viewport} tabIndex={0} aria-label="Nội dung hội thoại" onScroll={() => {
      const node = viewport.current
      if (node) { follow.current = node.scrollHeight - node.scrollTop - node.clientHeight < 56; if (follow.current) setHasUnreadBelow(false) }
    }}>
      {!messages.length && <div className="welcome-state">
        <div className="welcome-mark"><Icon name="chat" size={26} /></div>
        <h3>Hôm nay, bạn muốn<br />tìm điều gì?</h3>
        <p>Một chiếc váy đi làm hay một cách phối mới? Mình cùng bắt đầu từ nhu cầu của bạn.</p>
        <div className="quick-replies" aria-label="Câu hỏi gợi ý">{SUGGESTIONS.map(text => <button key={text} onClick={() => onChoose(text)}>{text}</button>)}</div>
        {mockData && <p className="welcome-disclosure">Bản mẫu sử dụng dữ liệu giả lập.<br />Không thực hiện đặt hàng hoặc thanh toán.</p>}
      </div>}
      <ol className="message-list" role="log" aria-label="Tin nhắn" aria-live="off">{messages.map(message => <ChatMessage key={message.id} message={message} sending={sending} onViewProduct={onViewProduct} onRetryProducts={onRetryProducts} actions={actions} onSend={onSend} />)}</ol>
      {sending && !messages.some(message => message.phase === 'pending_backend') && <div className="loading-row" aria-hidden="true"><span className="loading-pulse" /><span>Đang xử lý câu hỏi…</span></div>}
    </div>
    {hasUnreadBelow && <button className="latest-button" onClick={scrollToLatest}><Icon name="down" size={16} />Xem phản hồi mới</button>}
  </div>
}

function ChatStatus({ error, sending, retryAvailable, onRetry }: { error: UiError | null; sending: boolean; retryAvailable: boolean; onRetry: () => void }) {
  if (!error) return null
  return <div className="chat-error" role="alert"><Icon name="alert" /><div><p>{error.message}</p>{retryAvailable ? <button className="text-action" disabled={sending} onClick={onRetry}>Thử lại tin nhắn</button> : <p className="error-hint">Nội dung đã đổi hoặc chưa thể thử lại. Bạn có thể gửi câu hỏi mới.</p>}</div></div>
}

function ChatComposer({ value, sending, onChange, onSubmit, inputRef }: {
  value: string; sending: boolean; onChange: (value: string) => void; onSubmit: () => void; inputRef: RefObject<HTMLTextAreaElement | null>
}) {
  const inputId = useId()
  const helpId = useId()
  const validationId = useId()
  const composing = useRef(false)
  const length = Array.from(value).length
  const tooLong = length > MAX_MESSAGE_CODE_POINTS
  useLayoutEffect(() => {
    const node = inputRef.current
    if (node) { node.style.height = 'auto'; node.style.height = `${Math.min(node.scrollHeight, 120)}px` }
  }, [value, inputRef])
  const onKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing && !composing.current && event.keyCode !== 229) {
      event.preventDefault()
      onSubmit()
    }
  }
  return <form className="chat-composer" onSubmit={event => { event.preventDefault(); onSubmit() }}>
    <label htmlFor={inputId}>Tin nhắn của bạn</label>
    <div className={`composer-field ${tooLong ? 'invalid' : ''}`}>
      <textarea id={inputId} ref={inputRef} value={value} rows={1} placeholder="Bạn đang tìm gì hôm nay?" aria-describedby={`${helpId} ${validationId}`} aria-invalid={tooLong || undefined}
        onChange={event => onChange(event.target.value)} onKeyDown={onKeyDown} onCompositionStart={() => { composing.current = true }} onCompositionEnd={() => { composing.current = false }} />
      <button className="send-button" type="submit" disabled={sending || !value.trim() || tooLong} aria-label="Gửi tin nhắn"><Icon name="send" /></button>
    </div>
    <div className="composer-help"><p id={helpId}>Enter để gửi · Shift+Enter xuống dòng</p><span aria-label={`${length} trên ${MAX_MESSAGE_CODE_POINTS} ký tự`}>{length >= 1800 ? `${length}/2000` : ''}</span></div>
    <p id={validationId} className="validation-copy" aria-live="polite">{tooLong ? 'Tin nhắn vượt 2.000 ký tự. Bạn rút ngắn một chút nhé.' : ''}</p>
  </form>
}

export function SalesAssistantWidget({ adapter, actions, open, mobile, onOpenChange, onViewProduct, notice }: {
  adapter: ChatAdapter; actions?: ChatActionServices; open: boolean; mobile: boolean; onOpenChange: (open: boolean) => void; onViewProduct: (product: ProductSuggestion) => void; notice?: string
}) {
  const mockData = useContext(MockDataContext)
  const panelId = useId()
  const titleId = useId()
  const roleId = useId()
  const chat = useChat(adapter)
  const launcher = useRef<HTMLButtonElement>(null)
  const input = useRef<HTMLTextAreaElement>(null)
  const heading = useRef<HTMLHeadingElement>(null)
  const panel = useRef<HTMLElement>(null)
  const [unread, setUnread] = useState(0)
  const completedIds = useRef(new Set<string>())
  const latestAssistant = [...chat.messages].reverse().find(message => message.role === 'assistant' && message.phase !== 'pending_backend' && message.phase !== 'interrupted')
  const quickOptions = latestAssistant?.components?.flatMap(block => block.type === 'quick_replies' ? block.data.options : []) ?? []
  useEffect(() => {
    const complete = chat.messages.filter(message => message.role === 'assistant' && message.phase !== 'pending_backend' && message.phase !== 'interrupted')
    const added = complete.filter(message => !completedIds.current.has(message.id)).length
    if (added && !open) setUnread(value => value + added)
    if (open) setUnread(0)
    completedIds.current = new Set(complete.map(message => message.id))
  }, [chat.messages, open])
  useEffect(() => {
    if (!open) return
    const frame = requestAnimationFrame(() => (mobile ? heading.current : input.current)?.focus({ preventScroll: true }))
    return () => cancelAnimationFrame(frame)
  }, [open, mobile])
  useEffect(() => {
    if (!open || !mobile) return
    const previous = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    const update = () => {
      const viewport = window.visualViewport
      panel.current?.style.setProperty('--visual-height', `${viewport?.height ?? innerHeight}px`)
      panel.current?.style.setProperty('--visual-top', `${viewport?.offsetTop ?? 0}px`)
    }
    update()
    window.visualViewport?.addEventListener('resize', update)
    window.visualViewport?.addEventListener('scroll', update)
    return () => {
      document.body.style.overflow = previous
      window.visualViewport?.removeEventListener('resize', update)
      window.visualViewport?.removeEventListener('scroll', update)
      panel.current?.style.removeProperty('--visual-height')
      panel.current?.style.removeProperty('--visual-top')
    }
  }, [open, mobile])
  const close = () => { onOpenChange(false); requestAnimationFrame(() => launcher.current?.focus({ preventScroll: true })) }
  const choose = (text: string) => { chat.setDraft(text); input.current?.focus() }
  const onPanelKeyDown = (event: KeyboardEvent<HTMLElement>) => {
    if (event.nativeEvent.isComposing || event.keyCode === 229) return
    if (event.target instanceof Element && event.target.closest('dialog[open]')) return
    if (event.key === 'Escape') { event.preventDefault(); close() }
    if (!mobile || event.key !== 'Tab') return
    const focusable = Array.from(panel.current?.querySelectorAll<HTMLElement>('button:not([disabled]),textarea,input:not([disabled]),select:not([disabled]),a[href],[tabindex="0"]') ?? []).filter(node => node.offsetParent !== null)
    const first = focusable[0]; const last = focusable.at(-1)
    if (event.shiftKey && (document.activeElement === first || document.activeElement === heading.current)) { event.preventDefault(); last?.focus() }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first?.focus() }
  }
  return <>
    <button className={`chat-launcher ${open && mobile ? 'mobile-hidden' : ''}`} ref={launcher} aria-label={open ? 'Thu gọn trợ lý tư vấn' : 'Mở trợ lý tư vấn'} aria-expanded={open} aria-controls={panelId} onClick={() => open ? close() : onOpenChange(true)}>
      <Icon name={open ? 'close' : 'chat'} /><span>{open ? 'Thu gọn' : 'Tư vấn cùng AI'}</span>{unread > 0 && <span className="unread-count" aria-label={`${unread} phản hồi mới`}>{unread}</span>}
    </button>
    <section id={panelId} className="chat-panel" ref={panel} role="dialog" aria-labelledby={titleId} aria-describedby={roleId} aria-modal={mobile || undefined} hidden={!open} onKeyDown={onPanelKeyDown}>
      <header className="chat-header"><div className="assistant-symbol"><Icon name="chat" size={24} /></div><div className="fh:min-w-0 fh:flex-1"><h2 id={titleId} ref={heading} tabIndex={-1}>AI Sales Assistant</h2><p id={roleId}>Tư vấn sản phẩm &amp; phong cách</p></div><button className="icon-button" onClick={close} aria-label="Đóng trò chuyện"><Icon name="close" /></button></header>
      {(notice || mockData) && <div className="demo-strip">{notice ?? 'Bản mẫu Task 8.2 · dữ liệu giả lập'}</div>}
      <MessageList messages={chat.messages} sending={chat.sending} open={open} onChoose={choose} onViewProduct={onViewProduct} onRetryProducts={chat.retryProducts} actions={actions} onSend={chat.sendText} />
      <QuickReplies options={quickOptions} disabled={chat.sending} onSend={chat.sendText} />
      <ChatStatus error={chat.error} sending={chat.sending} retryAvailable={chat.retryAvailable} onRetry={chat.retry} />
      <ChatComposer value={chat.draft} sending={chat.sending} onChange={chat.setDraft} onSubmit={chat.send} inputRef={input} />
    </section>
    <div className="sr-only" role="status" aria-live="polite" aria-atomic="true">{open ? chat.announcement : unread ? 'Có phản hồi mới từ trợ lý.' : ''}</div>
  </>
}
