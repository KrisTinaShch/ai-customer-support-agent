function ProductCard({ product, language, text, onOpen, onAddToCart }) {
  const locale = language === 'bg' ? 'bg-BG' : 'en-IE'

  const formattedPrice = new Intl.NumberFormat(locale, {
    style: 'currency',
    currency: product.currency,
  }).format(product.price)
  return (
    <article className="product-card">
      <button
        className="product-visual"
        type="button"
        onClick={() => onOpen(product)}
        aria-label={`${text.details}: ${product.name}`}
      >
        <span className="product-badge">{product.badge}</span>
        <img src={product.image} alt={product.name} loading="lazy" />
      </button>

      <div className="product-content">
        <div className="product-card-meta">
          <p className="product-category">{product.categoryLabel}</p>
          <span>{product.condition}</span>
        </div>
        <h3>{product.name}</h3>
        <p className="product-description">{product.description}</p>
        <p className="product-price">{formattedPrice}</p>
        <div className="product-actions">
          <button type="button" onClick={() => onOpen(product)}>
            {text.details}
          </button>
          <button type="button" onClick={() => onAddToCart(product)}>
            {text.buyButton}
          </button>
        </div>
      </div>
    </article>
  )
}
export default ProductCard
