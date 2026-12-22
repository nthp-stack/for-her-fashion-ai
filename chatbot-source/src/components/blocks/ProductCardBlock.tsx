import { useState } from 'react'
import { ImageOff, ArrowUpRight } from 'lucide-react'
import type { ProductSuggestion } from '../../types/chat'
import { money } from './shared'

export function ProductCardBlock({ product, onViewProduct }: {
  product: ProductSuggestion; onViewProduct: (product: ProductSuggestion) => void
}) {
  const [failedImage, setFailedImage] = useState<string | null>(null)
  const imageOk = Boolean(product.imageUrl && failedImage !== product.imageUrl)
  return <article className="block-product" aria-label={product.name} data-component="product_card" data-block-type="product_card">
    {imageOk ? <img className="block-product-image" src={product.imageUrl!} alt={product.imageAlt || product.name}
      loading="lazy" onError={() => setFailedImage(product.imageUrl)} />
      : <div className="block-product-image block-image-fallback" role="img" aria-label={`Chưa có ảnh ${product.name}`}><ImageOff size={24} aria-hidden="true" /><span>Chưa có ảnh</span></div>}
    <div className="block-product-info"><h4>{product.name}</h4>
      {product.code && <p className="block-secondary">Mã SP: {product.code}</p>}
      <p className="block-price">{money(product.price)}</p>
      {product.description && <p className="block-secondary">{product.description}</p>}
      {typeof product.inStock === 'boolean' && <p className="block-stock">{product.inStock ? 'Còn hàng' : 'Hết hàng'}</p>}
      {Boolean(product.colors?.length) && <p className="block-secondary">Màu: {product.colors!.join(', ')}</p>}
      {Boolean(product.sizes?.length) && <p className="block-secondary">Size: {product.sizes!.join(', ')}</p>}
      <button type="button" className="block-button block-button-secondary" onClick={() => onViewProduct(product)}>Xem sản phẩm <ArrowUpRight size={16} aria-hidden="true" /></button>
    </div>
  </article>
}
