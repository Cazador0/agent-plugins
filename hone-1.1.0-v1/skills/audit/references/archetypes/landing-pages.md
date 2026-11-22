# Marketing landing pages — playbook

Hero anatomy, above-the-fold priority, social proof, CTA hierarchy, section
order, trust signals, conversion patterns. Compiled 2026-07-07 from cited
sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles

1. **The fold gets 57% of viewing time, the second screen ~17%** — put the
   single most important business/user goal in the first screen; everything
   else competes for a shrinking remainder (NN/g, 2018).
2. **One page, one primary CTA, repeated verbatim** — every design choice
   (contrast, size, position) should route attention toward the same action,
   not split it across competing offers (Landingi/SaaS Hero CTA research,
   2026).
3. **Desire minus labor minus confusion = conversion** — Shapiro's formula:
   raise perceived value, lower perceived effort, remove ambiguity about what
   happens next (Julian Shapiro, Startup Handbook).
4. **The header alone must fully describe the offer** — if a visitor reads
   only the H1 and bounces, they should still know exactly what's being sold;
   vague slogans ("Improve your workflow") fail this test (Shapiro).
5. **Social proof works hardest right next to the CTA**, not off in its own
   testimonials graveyard — it's an objection-handler at the exact decision
   moment (Instapage/Leadpages social-proof research, 2026).
6. **Trust erosion is a leading cause of hero-fold abandonment** — resolve
   shopper uncertainty (who is this, is it credible, what does it cost)
   before optimizing CTA color (Baymard, 2025-26 product-page pitfalls note).
7. **Page speed is a conversion feature** — sub-1s loads convert 2.5-5x
   better than 5-10s loads; heavy hero video/carousels are a tax on the
   fold's own effectiveness (Baymard-cited above-the-fold research, 2025).
8. **Section order tells a persuasion story, not a filing system**: hero →
   proof → value/features → objection-handling → repeated CTA → minimal
   footer. Each section should answer the question the previous one raised
   (Shapiro; involve.me landing-page structure, 2025).

## Checkable criteria

**P0 — will tank conversion or reads as broken**
- Primary CTA button is visible in the first viewport at 390×844 (mobile)
  and 1440×900 (desktop) without scrolling.
- There is exactly one visually dominant CTA style on the page; any
  secondary CTA (e.g., "Watch demo") is visually subordinate (outline/ghost,
  smaller, or lower contrast) — count competing high-contrast buttons in the
  hero; >1 is a finding.
- The H1 states what the product/service is or does in ≤12 words, without
  relying on the logo or nav to disambiguate.
- CTA button copy is a verb phrase describing the outcome ("Start free
  trial," "Get my quote") — not a bare "Submit" or "Click here."
- No autoplaying video/carousel with audio in the hero; if a hero video
  exists, it is muted and doesn't block the CTA from rendering.
- Page has a working, non-broken primary action path (form fields present,
  button not disabled-looking, link href set).

**P1 — measurable conversion tax**
- CTA reappears at least twice more below the fold: once after the
  value/feature block, once near the page end — same label/color as the
  hero CTA (verify by scrolling and screenshotting each instance).
- At least one trust/social-proof element (logo bar, rating, testimonial,
  customer count) appears within one scroll of the hero CTA, not only in a
  separate "Testimonials" section buried mid-page.
- Hero subheader is ≤2 sentences and answers "how does this work" or "why
  should I believe the H1 claim" — not a restatement of the H1.
- Total distinct sections ≤8-10 for a single-offer page; count H2-level
  section boundaries — more than that without internal nav is a scroll-
  fatigue finding.
- Footer contains only utility links (legal, contact, sitemap) — no new
  marketing claims or unaddressed CTAs competing with the primary action.
- FAQ or objection-handling content exists somewhere on the page before the
  final CTA — either a named FAQ section, or explicit objection-answer lines
  (price, security, setup effort, lock-in, cancellation) findable verbatim
  in the feature/proof copy.

**P2 — polish/craft gaps**
- Hero image/screenshot shows the actual product in use (real UI, real
  data) rather than generic stock photography or abstract shapes — for
  software products specifically.
- Numbers used as proof (customer counts, ratings, %) are specific
  ("12,400 teams," "4.8/5 from 2,100 reviews") not rounded vague claims
  ("thousands of happy customers").
- Visual hierarchy in the hero follows H1 > subhead > CTA > supporting image
  in either size or contrast — measure relative font-size/weight on the
  screenshot.
- Above-the-fold content resolves within 2 lines of primary text +1 CTA +
  1 supporting visual — not stacked with 3+ competing value props.

**P3 — nice-to-have**
- Sticky/persistent CTA on scroll for pages longer than ~3 screens (common
  on pricing-forward pages).
- Social proof includes at least one recognizable brand logo or named
  person, not only anonymous stats.
- Page includes a risk-reversal element (free trial, money-back guarantee,
  "no credit card required") near the primary CTA.

## Named patterns

- **Value-prop hero** → default for SaaS/B2B → H1 states the outcome, 1-2
  sentence subhead states the mechanism, single CTA button, product
  screenshot/GIF to the side or below. (Shapiro framework; Stripe, Linear
  homepages.)
- **Bad-alternative hero** → category-creation or crowded-market products →
  H1 names the old broken way, subhead names the new way, CTA frames the
  switch ("Ditch spreadsheets" → "Try [product] free"). Built from Shapiro's
  bad-alternative/better-solution/action-statement table.
- **Logo bar under hero** → B2B trust-building → thin strip of 4-8 recognized
  customer logos directly beneath the hero CTA, before any feature content;
  answers "is this credible" in under 1 second (Wrike pattern, cited by
  Instapage).
- **Urgency-pair CTA** → limited inventory/time offers (ecommerce, event
  signups) → one CTA button, paired with a proximate urgency cue ("Only 12
  left," "Doors close Friday") instead of two competing CTA buttons
  (Baymard-cited convertcart research).
- **Objection-handling feature grid** → considered-purchase B2B/SaaS →
  3-6 feature blocks, each pairs a claim with the specific proof/mechanism
  that makes it believable, ordered by the objections a skeptical buyer
  would raise first.
- **Repeated-CTA rhythm** → any page >3 screens long → identical CTA button
  reappears after hero, after proof, after features, and at page end —
  same copy, same color, so scroll position never loses the action.
- **Sticky pricing CTA** → pricing-forward landing pages → CTA/tier buttons
  pinned to viewport on scroll so the action is always one tap away
  (involve.me pricing-page pattern).

## Anti-patterns & amateur tells

- Carousel/slider in the hero rotating multiple "equally important" messages
  — dilutes the single value prop and the first slide is often missed
  entirely (classic "carousel blindness").
- Three or more same-weight buttons in the hero ("Sign Up," "Learn More,"
  "Contact Sales," "Watch Video") with no visual hierarchy between them.
- Generic stock photography of people smiling at laptops standing in for an
  actual product screenshot — reads as templated/unfinished instantly.
- H1 that's a clever tagline with zero concrete noun ("Reimagine Together.")
  and no subhead to disambiguate what's being sold.
- Testimonials with only first names + no company/role/photo, or visibly
  fake-looking 5-star ratings with no review count.
- Wall-of-logos "as seen in" strip using outlets nobody's heard of, sized to
  look like recognizable press badges.
- Hero navbar hiding the CTA (hamburger-only nav with no visible primary
  action) on desktop widths that have room for it.
- Autoplaying background hero video that pushes the H1/CTA down or delays
  content paint.
- Footer stuffed with a second full sitemap and duplicate marketing copy —
  signals the page was never actually pruned down from a full site template.
- Pricing hidden behind "Contact us" with zero anchor numbers anywhere on
  the page, for a product that isn't genuinely enterprise-custom.

## Copy notes

The words on this screen must (1) make the offer instantly legible, (2)
make the claim believable, (3) make the next action unambiguous. Every line
either advances legibility, believability, or action — cut anything that
does none of the three.

1. Good: "Track your team's spend in real time — no spreadsheets."
   Bad: "Empowering the future of financial visibility."
   *(Good names the concrete outcome and the alternative it beats; bad is
   abstract enough to fit any product.)*
2. Good CTA: "Start my free trial" — Bad CTA: "Submit"
   *(Good states the specific outcome in first person; bad is a form-field
   default that gives no reason to click.)*
3. Good proof line: "Trusted by 12,400 teams, rated 4.8/5 from 2,100
   reviews." — Bad proof line: "Loved by thousands of happy customers."
   *(Good is falsifiable and specific; bad is unverifiable filler that
   reads as invented.)*

## Mobile vs desktop deltas

- Mobile hero stacks vertically: H1 → subhead → CTA → image, in that order,
  since horizontal split-hero layouts collapse poorly; verify the CTA is
  still inside the first viewport (390×844) after stacking, not pushed below
  it by an oversized hero image.
- Mobile CTA buttons need full-width or near-full-width touch targets
  (≥44pt height) — a desktop-sized inline button becomes a mis-tap risk.
- Desktop can afford a side-by-side hero (copy left, product screenshot
  right) since both fit one viewport; mobile cannot — check that this isn't
  naively reflowed into image-above-copy, which buries the H1.
- Sticky CTAs are more load-bearing on mobile (no persistent nav bar with a
  visible CTA) — a mobile page without a sticky/re-appearing CTA in a long
  page loses the action once the user scrolls away from the hero.
- Logo/social-proof bars that fit 6-8 logos in one desktop row need to
  either scroll horizontally or drop to 3-4 logos on mobile — cropped or
  wrapped logo grids are a common mobile-specific tell.

## Sources

- [Scrolling and Attention (NN/g)](https://www.nngroup.com/articles/scrolling-and-attention/) — 2018 update confirming above-the-fold gets 57% of viewing time, second screen ~17%; basis for fold-priority principle.
- [Julian Shapiro — Startup Handbook: Landing Pages](https://www.julian.com/guide/startup/landing-pages) — hero anatomy (header/subheader/image), value-prop framework (bad alternative → better solution → action statement), standard section order, CTA copy rules.
- [Instapage — Why Landing Page Social Proof Sells](https://instapage.com/blog/landing-page-social-proof-marketing) (2026) — social proof placed near CTAs and objection points converts better than isolated testimonial sections; Wrike logo-bar-near-CTA example.
- [Landingi — 20 Best CTA on Landing Page Examples](https://landingi.com/blog/cta-on-landing-pages-playbook-examples/) (2026) — single-primary-CTA hierarchy, repeated CTA placement across hero/mid-page/end.
- [involve.me — Landing Page Structure: Anatomy & Best Practices](https://www.involve.me/blog/landing-page-structure) (2025) — recommended section order (hero → value prop → social proof → CTA → features/FAQ → final CTA → minimal footer); sticky pricing CTA pattern.
- [ConvertCart — eCommerce Above The Fold Optimization](https://www.convertcart.com/blog/above-the-fold-content) (citing Baymard-adjacent research) — hero clutter/urgency-pair CTA guidance, page-speed-to-conversion figures (sub-1s vs 5-10s load).
- [Baymard Institute — Product Page UX 2025 pitfalls](https://www.linkedin.com/posts/baymard-institute_product-page-ux-2025-15-pitfalls-and-active-7285002885770182656-N_YX) (2025) — trust/credibility as a top fold-abandonment driver, resolving shopper uncertainty before CTA/hero-image testing.
