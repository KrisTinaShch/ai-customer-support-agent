function ContactPage({ text }) {
  return (
    <main className="inner-page">
      <section className="page-hero compact-page-hero">
        <p className="eyebrow">{text.contactPage.eyebrow}</p>
        <h1>{text.contactPage.title}</h1>
        <p>{text.contactPage.description}</p>
      </section>

      <section className="contact-layout">
        <div className="contact-details">
          {text.contactPage.details.map((detail) => (
            <article key={detail.label}>
              <span>{detail.label}</span>
              <strong>{detail.value}</strong>
              <p>{detail.note}</p>
            </article>
          ))}
        </div>

        <form
          className="contact-form"
          onSubmit={(event) => event.preventDefault()}
        >
          <div>
            <label htmlFor="contact-name">{text.contactPage.form.name}</label>
            <input
              id="contact-name"
              type="text"
              placeholder={text.contactPage.form.namePlaceholder}
            />
          </div>
          <div>
            <label htmlFor="contact-email">{text.contactPage.form.email}</label>
            <input
              id="contact-email"
              type="email"
              placeholder="name@example.com"
            />
          </div>
          <div>
            <label htmlFor="contact-message">
              {text.contactPage.form.message}
            </label>
            <textarea
              id="contact-message"
              rows="6"
              placeholder={text.contactPage.form.messagePlaceholder}
            />
          </div>
          <button type="submit">{text.contactPage.form.submit}</button>
          <p>{text.contactPage.form.demoNote}</p>
        </form>
      </section>
    </main>
  )
}

export default ContactPage
