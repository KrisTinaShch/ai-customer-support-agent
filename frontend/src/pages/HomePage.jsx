import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import { getProducts } from '../api/products.js'
import PolicyCard from '../components/PolicyCard.jsx'
import ProductCard from '../components/ProductCard.jsx'
import { policies } from '../data/policies.js'
import { prepareProduct, productCategories } from '../data/productAssets.js'

function HomePage({ language, text, onOpenProduct, onAddToCart }) {
  const [activeCategory, setActiveCategory] = useState('all')
  const [searchQuery, setSearchQuery] = useState('')
  const [products, setProducts] = useState([])
  const [catalogStatus, setCatalogStatus] = useState('loading')

  useEffect(() => {
    let requestIsCurrent = true

    async function loadProducts() {
      setCatalogStatus('loading')

      try {
        const catalogProducts = await getProducts(language)

        if (requestIsCurrent) {
          setProducts(
            catalogProducts.map((product) => prepareProduct(product, language)),
          )
          setCatalogStatus('ready')
        }
      } catch {
        if (requestIsCurrent) {
          setCatalogStatus('error')
        }
      }
    }

    loadProducts()

    return () => {
      requestIsCurrent = false
    }
  }, [language])

  const filteredProducts = useMemo(() => {
    const normalizedQuery = searchQuery.trim().toLocaleLowerCase(language)

    return products.filter((product) => {
      const matchesCategory =
        activeCategory === 'all' || product.category === activeCategory
      const searchableText = [
        product.name,
        product.categoryLabel,
        product.description,
        product.sku,
      ]
        .join(' ')
        .toLocaleLowerCase(language)

      return matchesCategory && searchableText.includes(normalizedQuery)
    })
  }, [activeCategory, language, products, searchQuery])

  const scrollToCatalog = () => {
    document.getElementById('catalog')?.scrollIntoView({ behavior: 'smooth' })
  }

  return (
    <main>
      <section className="hero-section" aria-labelledby="hero-title">
        <div className="hero-content">
          <p className="eyebrow">{text.hero.eyebrow}</p>
          <h1 id="hero-title">{text.hero.title}</h1>
          <p className="hero-description">{text.hero.description}</p>
          <div className="hero-actions">
            <button
              className="primary-link"
              type="button"
              onClick={scrollToCatalog}
            >
              {text.hero.action}
            </button>
            <Link className="secondary-link" to="/policies">
              {text.hero.secondaryAction}
            </Link>
          </div>
        </div>
        <p className="hero-caption">{text.hero.caption}</p>
      </section>

      <section className="benefit-strip" aria-label={text.benefitsLabel}>
        {text.benefits.map((benefit, index) => (
          <article key={benefit.title}>
            <span>0{index + 1}</span>
            <div>
              <strong>{benefit.title}</strong>
              <p>{benefit.description}</p>
            </div>
          </article>
        ))}
      </section>

      <section
        className="products-section"
        id="catalog"
        aria-labelledby="products-title"
      >
        <div className="catalog-header">
          <div className="section-heading">
            <p className="eyebrow">{text.catalog.eyebrow}</p>
            <h2 id="products-title">{text.catalog.title}</h2>
            <p>{text.catalog.description}</p>
          </div>

          <label className="catalog-search">
            <span>{text.catalog.searchLabel}</span>
            <input
              type="search"
              value={searchQuery}
              onChange={(event) => setSearchQuery(event.target.value)}
              placeholder={text.catalog.searchPlaceholder}
            />
          </label>
        </div>

        <div className="catalog-toolbar">
          <div
            className="category-filters"
            aria-label={text.catalog.filtersLabel}
          >
            {productCategories.map((category) => (
              <button
                key={category.id}
                className={activeCategory === category.id ? 'is-active' : ''}
                type="button"
                onClick={() => setActiveCategory(category.id)}
              >
                {category.label[language]}
              </button>
            ))}
          </div>
          <p>
            {filteredProducts.length} {text.catalog.resultCount}
          </p>
        </div>

        {catalogStatus === 'loading' ? (
          <div className="empty-catalog" role="status">
            <h3>{text.catalog.loadingTitle}</h3>
            <p>{text.catalog.loadingDescription}</p>
          </div>
        ) : catalogStatus === 'error' ? (
          <div className="empty-catalog" role="alert">
            <h3>{text.catalog.errorTitle}</h3>
            <p>{text.catalog.errorDescription}</p>
          </div>
        ) : filteredProducts.length > 0 ? (
          <div className="product-grid">
            {filteredProducts.map((product) => (
              <ProductCard
                key={product.slug}
                product={product}
                language={language}
                text={text.catalog}
                onOpen={onOpenProduct}
                onAddToCart={onAddToCart}
              />
            ))}
          </div>
        ) : (
          <div className="empty-catalog">
            <h3>{text.catalog.emptyTitle}</h3>
            <p>{text.catalog.emptyDescription}</p>
          </div>
        )}
      </section>

      <section className="editorial-section">
        <div
          className="editorial-image"
          role="img"
          aria-label={text.editorial.imageAlt}
        />
        <div className="editorial-content">
          <p className="eyebrow">{text.editorial.eyebrow}</p>
          <h2>{text.editorial.title}</h2>
          <p>{text.editorial.description}</p>
          <ul>
            {text.editorial.points.map((point) => (
              <li key={point}>{point}</li>
            ))}
          </ul>
          <Link className="text-link" to="/about">
            {text.editorial.action}
          </Link>
        </div>
      </section>

      <section
        className="policies-section policy-preview-section"
        aria-labelledby="policies-title"
      >
        <div className="section-heading-row">
          <div className="section-heading">
            <p className="eyebrow">{text.policiesSection.eyebrow}</p>
            <h2 id="policies-title">{text.policiesSection.title}</h2>
            <p>{text.policiesSection.description}</p>
          </div>
          <Link className="secondary-link" to="/policies">
            {text.policiesSection.viewAll}
          </Link>
        </div>

        <div className="policy-grid policy-preview-grid">
          {policies.slice(0, 4).map((policy) => (
            <PolicyCard
              key={policy.id}
              policy={policy}
              language={language}
              readMoreLabel={text.policiesSection.readMore}
            />
          ))}
        </div>
      </section>

      <section className="support-cta">
        <div>
          <p className="eyebrow">{text.supportCta.eyebrow}</p>
          <h2>{text.supportCta.title}</h2>
        </div>
        <p>{text.supportCta.description}</p>
        <Link className="primary-link" to="/orders">
          {text.supportCta.action}
        </Link>
      </section>
    </main>
  )
}

export default HomePage
