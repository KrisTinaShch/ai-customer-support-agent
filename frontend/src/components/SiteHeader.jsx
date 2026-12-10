import { NavLink } from 'react-router-dom'

function SiteHeader({ language, text, cartCount, onLanguageChange }) {
  return (
    <>
      <div className="announcement-bar">
        <p>{text.announcement}</p>
      </div>

      <header className="site-header">
        <NavLink className="brand" to="/" aria-label={text.navigation.home}>
          <span className="brand-mark">L</span>
          <span>
            Luma
            <small>Camera store</small>
          </span>
        </NavLink>

        <nav className="main-navigation" aria-label={text.navigation.label}>
          <NavLink to="/">{text.navigation.products}</NavLink>
          <NavLink to="/policies">{text.navigation.policies}</NavLink>
          <NavLink to="/about">{text.navigation.about}</NavLink>
          <NavLink to="/contact">{text.navigation.contact}</NavLink>
          <NavLink to="/orders">{text.navigation.trackOrder}</NavLink>
        </nav>

        <div className="header-actions">
          <span className="store-badge">{text.storeBadge}</span>
          <button
            className="language-toggle"
            type="button"
            onClick={onLanguageChange}
            aria-label={text.switchLanguage}
          >
            {language === 'en' ? 'BG' : 'EN'}
          </button>
          <button
            className="cart-button"
            type="button"
            aria-label={text.cartLabel}
          >
            <span aria-hidden="true">{text.cartShortLabel}</span>
            <strong>{cartCount}</strong>
          </button>
        </div>
      </header>
    </>
  )
}

export default SiteHeader
