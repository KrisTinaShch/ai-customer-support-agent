function AboutPage({ text }) {
  return (
    <main className="inner-page">
      <section className="page-hero about-hero">
        <p className="eyebrow">{text.aboutPage.eyebrow}</p>
        <h1>{text.aboutPage.title}</h1>
        <p>{text.aboutPage.description}</p>
      </section>

      <section className="about-story">
        <div
          className="about-story-image"
          role="img"
          aria-label={text.aboutPage.imageAlt}
        />
        <div>
          <p className="eyebrow">{text.aboutPage.storyEyebrow}</p>
          <h2>{text.aboutPage.storyTitle}</h2>
          {text.aboutPage.story.map((paragraph) => (
            <p key={paragraph}>{paragraph}</p>
          ))}
        </div>
      </section>

      <section className="about-values">
        {text.aboutPage.values.map((value, index) => (
          <article key={value.title}>
            <span>0{index + 1}</span>
            <h2>{value.title}</h2>
            <p>{value.description}</p>
          </article>
        ))}
      </section>
    </main>
  )
}

export default AboutPage
