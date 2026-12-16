import { prepareProduct } from '../data/productAssets.js'

function ChatProductCard({ product, language, text }) {
  const preparedProduct = prepareProduct(product, language)
  const catalogUrl = `${import.meta.env.BASE_URL}#catalog`
  const locale = language === 'bg' ? 'bg-BG' : 'en-IE'
  const formattedPrice = new Intl.NumberFormat(locale, {
    style: 'currency',
    currency: preparedProduct.currency,
  }).format(preparedProduct.price)
  const isInStock = preparedProduct.stock_quantity > 0

  return (
    <a className="chat-product-card" href={catalogUrl}>
      <img
        src={preparedProduct.image}
        alt={preparedProduct.name}
        loading="lazy"
      />
      <div>
        <span>{preparedProduct.categoryLabel}</span>
        <strong>{preparedProduct.name}</strong>
        <p>{formattedPrice}</p>
        <small className={isInStock ? 'is-available' : 'is-unavailable'}>
          {isInStock
            ? `${text.inStock}: ${preparedProduct.stock_quantity}`
            : text.outOfStock}
        </small>
      </div>
      <b aria-hidden="true">↗</b>
    </a>
  )
}

export default ChatProductCard
