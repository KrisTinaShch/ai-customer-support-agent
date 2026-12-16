import { useEffect, useState } from 'react'
import { HashRouter, Link, Route, Routes, useLocation } from 'react-router-dom'

import ChatWidget from './components/ChatWidget.jsx'
import ProductModal from './components/ProductModal.jsx'
import SiteHeader from './components/SiteHeader.jsx'
import { translations } from './data/translations.js'
import AboutPage from './pages/AboutPage.jsx'
import ContactPage from './pages/ContactPage.jsx'
import HomePage from './pages/HomePage.jsx'
import OrderPage from './pages/OrderPage.jsx'
import PoliciesPage from './pages/PoliciesPage.jsx'
import PolicyDetailPage from './pages/PolicyDetailPage.jsx'
import './App.css'

function ScrollToTop() {
  const { pathname } = useLocation()

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' })
  }, [pathname])

  return null
}

function StoreApp() {
  const [language, setLanguage] = useState('bg')
  const [selectedProduct, setSelectedProduct] = useState(null)
  const [cartCount, setCartCount] = useState(0)
  const [cartMessage, setCartMessage] = useState('')
  const text = translations[language]

  useEffect(() => {
    document.documentElement.lang = language
  }, [language])

  const handleLanguageChange = () => {
    setSelectedProduct(null)
    setLanguage((currentLanguage) => (currentLanguage === 'en' ? 'bg' : 'en'))
  }

  const handleAddToCart = (product) => {
    setCartCount((currentCount) => currentCount + 1)
    setCartMessage(`${product.name} — ${text.cartAdded}`)

    window.setTimeout(() => setCartMessage(''), 2600)
  }

  return (
    <div className="app">
      <ScrollToTop />
      <SiteHeader
        language={language}
        text={text}
        cartCount={cartCount}
        onLanguageChange={handleLanguageChange}
      />

      <Routes>
        <Route
          path="/"
          element={
            <HomePage
              language={language}
              text={text}
              onOpenProduct={setSelectedProduct}
              onAddToCart={handleAddToCart}
            />
          }
        />
        <Route
          path="/policies"
          element={<PoliciesPage language={language} text={text} />}
        />
        <Route
          path="/policies/:policyId"
          element={<PolicyDetailPage language={language} text={text} />}
        />
        <Route path="/orders" element={<OrderPage text={text} />} />
        <Route path="/about" element={<AboutPage text={text} />} />
        <Route path="/contact" element={<ContactPage text={text} />} />
      </Routes>

      <footer className="site-footer">
        <div>
          <Link className="footer-brand" to="/">
            Luma Camera
          </Link>
          <p>{text.footer.note}</p>
        </div>
        <div>
          <strong>{text.footer.store}</strong>
          <Link to="/">{text.navigation.products}</Link>
          <Link to="/about">{text.navigation.about}</Link>
          <Link to="/contact">{text.navigation.contact}</Link>
        </div>
        <div>
          <strong>{text.footer.support}</strong>
          <Link to="/policies">{text.navigation.policies}</Link>
          <Link to="/orders">{text.navigation.trackOrder}</Link>
        </div>
        <div className="footer-meta">
          <span>{text.storeBadge}</span>
          <p>© 2026 Luma Camera</p>
        </div>
      </footer>

      {selectedProduct && (
        <ProductModal
          product={selectedProduct}
          language={language}
          text={text.productModal}
          onClose={() => setSelectedProduct(null)}
          onAddToCart={handleAddToCart}
        />
      )}

      {cartMessage && (
        <div className="cart-toast" role="status">
          <span>✓</span>
          {cartMessage}
        </div>
      )}

      <ChatWidget language={language} text={text.chatWidget} />
    </div>
  )
}

function App() {
  return (
    <HashRouter>
      <StoreApp />
    </HashRouter>
  )
}

export default App
