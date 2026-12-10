import OrderLookup from '../components/OrderLookup.jsx'

function OrderPage({ text }) {
  return (
    <main className="inner-page order-page">
      <section className="page-hero compact-page-hero">
        <p className="eyebrow">{text.orderPage.eyebrow}</p>
        <h1>{text.orderPage.title}</h1>
        <p>{text.orderPage.description}</p>
      </section>
      <OrderLookup text={text.orderLookup} />
    </main>
  )
}

export default OrderPage
