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
        aria-label={`${text.details}: ${product.name[language]}`}
      >
        <span className="product-badge">{product.badge[language]}</span>
        <img src={product.image} alt={product.name[language]} loading="lazy" />
      </button>

      <div className="product-content">
        <div className="product-card-meta">
          <p className="product-category">{product.category[language]}</p>
          <span>{product.condition[language]}</span>
        </div>
        <h3>{product.name[language]}</h3>
        <p className="product-description">{product.description[language]}</p>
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
