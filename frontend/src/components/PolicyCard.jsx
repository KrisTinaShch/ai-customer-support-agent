import { Link } from 'react-router-dom'

function PolicyCard({ policy, language, readMoreLabel }) {
  const content = policy.content[language]

  return (
    <article className="policy-card" data-number={policy.number}>
      <span className="policy-number">{policy.number}</span>
      <h3>{content.title}</h3>
      <p>{content.summary}</p>
      <Link to={`/policies/${policy.id}`}>{readMoreLabel}</Link>
    </article>
  )
}

export default PolicyCard
