---
layout: default
title: Contact
body_class: page-contact
summary: Questions or feedback about the writing — send a message and it reaches me directly.
---

<section class="archive-shell">
  <header class="archive-hero">
    <div>
      <p class="section-kicker">Contact</p>
      <h1>Get in touch</h1>
      <p class="archive-hero__summary">Questions, disagreements, or anything the writing left out — the form below reaches me directly.</p>
    </div>
  </header>

  <section class="feedback-panel" aria-labelledby="contact-form-heading">
    <div class="feedback-panel__intro">
      <p class="section-kicker">Send a message</p>
      <h2 id="contact-form-heading">Questions and feedback</h2>
      <p>Use the form to get in touch. Include an email address if you would like a reply.</p>
    </div>

    {%- comment -%}
    TODO(contact): the action below is a clearly-marked placeholder. Replace it with the
    new Formspree form endpoint from Philip's own account before the form is used for
    real. Do not reuse the Practical Delegation Test endpoint (mvkgbwab).
    {%- endcomment -%}
    <form class="feedback-form" action="https://formspree.io/f/REPLACE-WITH-CONTACT-FORM-ENDPOINT" method="post">
      <div class="feedback-form__field">
        <label for="contact-message">Your message</label>
        <textarea id="contact-message" name="message" rows="7" required></textarea>
      </div>

      <div class="feedback-form__field">
        <label for="contact-email">Email address <span>(optional, if you would like a reply)</span></label>
        <input id="contact-email" name="email" type="email" autocomplete="email">
      </div>

      <div class="feedback-form__trap" aria-hidden="true">
        <label for="contact-company">Company</label>
        <input id="contact-company" name="company" type="text" tabindex="-1" autocomplete="off">
      </div>

      <button class="feedback-form__button" type="submit">Send message</button>
    </form>
  </section>
</section>