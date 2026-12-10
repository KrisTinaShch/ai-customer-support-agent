import { Link, Navigate, useParams } from 'react-router-dom'

import { findPolicy } from '../data/policies.js'

function PolicyDetailPage({ language, text }) {
  const { policyId } = useParams()
  const policy = findPolicy(policyId)

  if (!policy) return <Navigate to="/policies" replace />

  const content = policy.content[language]

  return (
    <main className="inner-page policy-detail-page">
      <section className="page-hero policy-page-hero">
        <p className="eyebrow">
          {text.policiesPage.documentLabel} {policy.number}
        </p>
        <h1>{content.title}</h1>
        <p>{content.lead}</p>
        <span>{text.policiesPage.updated}</span>
      </section>

      <div className="policy-document-layout">
        <aside>
          <Link to="/policies">← {text.policiesPage.back}</Link>
          <p>{text.policiesPage.helpText}</p>
          <Link to="/contact">{text.navigation.contact}</Link>
        </aside>

        <article className="policy-document">
          {content.sections.map((section) => (
            <section key={section.heading}>
              <h2>{section.heading}</h2>
              {section.paragraphs?.map((paragraph) => (
                <p key={paragraph}>{paragraph}</p>
              ))}
              {section.bullets && (
                <ul>
                  {section.bullets.map((bullet) => (
                    <li key={bullet}>{bullet}</li>
                  ))}
                </ul>
              )}
            </section>
          ))}
        </article>
      </div>
    </main>
  )
}

export default PolicyDetailPage
