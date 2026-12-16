import { useEffect } from 'react'

function ProductModal({ product, language, text, onClose, onAddToCart }) {
  const locale = language === 'bg' ? 'bg-BG' : 'en-IE'
  const formattedPrice = new Intl.NumberFormat(locale, {
    style: 'currency',
    currency: product.currency,
  }).format(product.price)

  useEffect(() => {
    const handleKeyDown = (event) => {
      if (event.key === 'Escape') onClose()
    }

    const previousOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    window.addEventListener('keydown', handleKeyDown)

    return () => {
      document.body.style.overflow = previousOverflow
      window.removeEventListener('keydown', handleKeyDown)
    }
  }, [onClose])

  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={onClose}>
      <article
        className="product-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="product-modal-title"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <button
          className="modal-close"
          type="button"
          onClick={onClose}
          aria-label={text.close}
        >
          ×
        </button>

        <div className="product-modal-visual">
          <span className="product-badge">{product.badge}</span>
          <img src={product.image} alt={product.name} />
        </div>

        <div className="product-modal-content">
          <p className="product-category">{product.categoryLabel}</p>
          <h2 id="product-modal-title">{product.name}</h2>
          <p className="product-sku">
            {text.sku}: {product.sku}
          </p>
          <p className="modal-description">{product.description}</p>

          <div className="modal-purchase-row">
            <p className="product-price">{formattedPrice}</p>
            <span className="stock-indicator">
              {text.inStock}: {product.stock_quantity}
            </span>
          </div>

          <div className="product-detail-grid">
            <section>
              <h3>{text.condition}</h3>
              <p>
                <strong>{product.condition}.</strong>{' '}
                {product.condition_details}
              </p>
            </section>
            <section>
              <h3>{text.included}</h3>
              <p>{product.included}</p>
            </section>
            <section>
              <h3>{text.compatibility}</h3>
              <p>{product.compatibility}</p>
            </section>
            <section>
              <h3>{text.warranty}</h3>
              <p>{product.warranty}</p>
            </section>
          </div>

          <section className="specification-section">
            <h3>{text.specifications}</h3>
            <dl>
              {product.specs.map((specification) => (
                <div key={specification.label}>
                  <dt>{specification.label}</dt>
                  <dd>{specification.value}</dd>
                </div>
              ))}
            </dl>
          </section>

          <button
            className="modal-cart-button"
            type="button"
            onClick={() => onAddToCart(product)}
          >
            {text.addToCart}
          </button>
          <p className="purchase-note">{text.deliveryNote}</p>
        </div>
      </article>
    </div>
  )
}

export default ProductModal
