import PolicyCard from '../components/PolicyCard.jsx'
import { policies } from '../data/policies.js'

function PoliciesPage({ language, text }) {
  return (
    <main className="inner-page">
      <section className="page-hero">
        <p className="eyebrow">{text.policiesPage.eyebrow}</p>
        <h1>{text.policiesPage.title}</h1>
        <p>{text.policiesPage.description}</p>
      </section>

      <section className="policy-index" aria-label={text.policiesPage.title}>
        <div className="policy-grid">
          {policies.map((policy) => (
            <PolicyCard
              key={policy.id}
              policy={policy}
              language={language}
              readMoreLabel={text.policiesSection.readMore}
            />
          ))}
        </div>
      </section>
    </main>
  )
}

export default PoliciesPage
