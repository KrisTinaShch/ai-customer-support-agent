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
          <span className="product-badge">{product.badge[language]}</span>
          <img src={product.image} alt={product.name[language]} />
        </div>

        <div className="product-modal-content">
          <p className="product-category">{product.category[language]}</p>
          <h2 id="product-modal-title">{product.name[language]}</h2>
          <p className="product-sku">
            {text.sku}: {product.sku}
          </p>
          <p className="modal-description">{product.description[language]}</p>

          <div className="modal-purchase-row">
            <p className="product-price">{formattedPrice}</p>
            <span className="stock-indicator">
              {text.inStock}: {product.stock}
            </span>
          </div>

          <div className="product-detail-grid">
            <section>
              <h3>{text.condition}</h3>
              <p>
                <strong>{product.condition[language]}.</strong>{' '}
                {product.conditionDetails[language]}
              </p>
            </section>
            <section>
              <h3>{text.included}</h3>
              <p>{product.included[language]}</p>
            </section>
            <section>
              <h3>{text.compatibility}</h3>
              <p>{product.compatibility[language]}</p>
            </section>
            <section>
              <h3>{text.warranty}</h3>
              <p>{product.warranty[language]}</p>
            </section>
          </div>

          <section className="specification-section">
            <h3>{text.specifications}</h3>
            <dl>
              {product.specs[language].map(([label, value]) => (
                <div key={label}>
                  <dt>{label}</dt>
                  <dd>{value}</dd>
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
          <p className="demo-purchase-note">{text.demoNote}</p>
        </div>
      </article>
    </div>
  )
}

export default ProductModal
