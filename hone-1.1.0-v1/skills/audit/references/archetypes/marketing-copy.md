# Marketing and landing copy craft — playbook

Hero headlines, subheads, benefit-vs-feature, positioning, voice, and what
separates Stripe/Linear/Apple-grade copy from generic SaaS. Compiled
2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles

1. **The headline's only job is the descriptiveness test.** If a visitor
   reads *only* the H1, they must know exactly what the product is and who
   it's for — a slogan that requires the subhead to explain it has already
   failed (Julian Shapiro, julian.com).
2. **Positioning comes before copywriting, not after.** Words are downstream
   of five decisions made in order — competitive alternatives, unique
   attributes, value they enable, target segment, market category — skip the
   order and the copy is decorating a guess (April Dunford, *Obviously
   Awesome*).
3. **Specificity is the persuasion mechanism, not a stylistic garnish.** "700x
   reach" and "closing 33% of cold pitches" convert because a number cannot
   be generic; "revolutionary" and "seamless" can be pasted onto any product
   unchanged, which is exactly why readers discount them (Marketing
   Examples).
4. **Benefits sell, features tell — but only after the alternative is named.**
   "Get in shape in 4 weeks" beats "we specialize in cardio training"
   because it names the outcome; the strongest version also implies what the
   reader was doing before ("say goodbye to traffic, parking, and long
   lines") (Julian Shapiro; NN/g benefits-vs-features convergent finding).
5. **Voice is a trust signal calibrated to the buyer, not a brand
   personality layered on top.** Stripe's flat, hype-free, numeric register
   ("99.999% historical uptime" not "incredibly reliable") reads as
   credible specifically to developers who've been oversold to before —
   the same register would read as cold on a consumer wellness app
   (Stripe voice teardown, 2025).
6. **Every unsupported superlative is a withdrawal from a trust account
   the copy hasn't earned.** "Best-in-class," "world-class," "cutting-edge"
   ask the reader to take the claim on faith; a number, name, or mechanism
   asks for nothing.
7. **The subhead's job is to make the headline's claim believable, not to
   repeat it.** It either explains the mechanism ("how") or names the proof
   feature — restating the headline in different words is wasted real
   estate (julian.com hero formula).
8. **Concreteness beats cleverness under skim conditions.** Users spend the
   large majority of page time above the fold and decide to keep scrolling
   in seconds — a pun or wordplay headline that requires a beat to parse
   loses to a plain descriptive one at that speed (NN/g attention-above-fold
   research).

## Checkable criteria

**P0 — blocks comprehension**
- H1 answers "what is this and who is it for" without requiring the subhead,
  nav, or a scroll — cover the rest of the page and the H1 alone must pass
  the test.
- No H1 is a content-free slogan (verb-less abstraction like "Supercharge
  your workflow," "Unlock your potential") with zero noun naming the actual
  product category.
- Primary CTA button text is a concrete verb+object ("Start free trial,"
  "Book a demo") — not a bare "Learn more," "Submit," or "Click here" with
  no object.
- Headline and subhead are both present and visible without scrolling at
  390×844 (mobile) and at 1440×900 (desktop, matching landing-pages.md and
  the audit capture matrix) — check both breakpoints independently.

**P1 — measurable weakness**
- At least one specific, falsifiable number (percentage, time, dollar
  amount, count) appears in the hero headline or subhead, OR a named
  customer/logo substitutes for it — a hero with zero numbers and zero
  proof is a finding on any page selling a quantifiable outcome.
- Scan the hero + first screen of copy for hollow superlatives —
  "revolutionary," "seamless," "best-in-class," "cutting-edge," "world-class,"
  "game-changing," "next-generation," "10x," "unlock," "empower," "elevate,"
  "supercharge," "unleash" — flag if ≥1 appears with no adjacent number,
  name, or mechanism backing it up.
- Subhead does not simply reword the headline (compare the two sentences: if
  a benefit or noun in the subhead is a synonym-swap of one in the headline
  with no new information added, it's a finding).
- CTA copy is unique to context — a page with 3+ distinct CTAs (hero,
  pricing, footer) does not repeat the identical generic string ("Get
  started") at every instance when a more specific action is available
  ("Start with the free plan," "Talk to sales"). Exception: a single-offer
  landing page deliberately repeating one *specific* verb-phrase CTA
  ("Start free trial") down the scroll is the repeated-CTA rhythm pattern
  (landing-pages.md), not a finding — flag only generic strings.
- Value proposition names what the visitor was doing *before* (the
  competitive alternative — status quo, spreadsheet, competitor, manual
  process) rather than only describing the product in a vacuum — this is
  the single most checkable Dunford-positioning tell in hero copy.
- Exclamation marks in body/hero copy: more than one on the same screen is a
  finding (compare to Stripe/Linear/Apple hero copy, which uses zero).

**P2 — polish**
- Headline word count is in the 6–14 word range for hero H1s — much longer
  reads as scared to commit to one claim; much shorter often fails the
  descriptiveness test.
- Reading level: hero copy scores at or below a 9th-grade reading level
  (run a Flesch–Kincaid check on extracted text) — jargon-dense hero copy on
  a broad-audience product is a finding.
- Product/feature nouns in the hero match the nouns used in the nav and
  first feature section — a hero that says "workflow automation" while the
  nav says "playbooks" signals unedited copy drift.
- Social proof (logos, testimonial, star rating, user count) appears within
  the first two screens, not only in a footer band.

**P3 — nice to have**
- Voice is consistent in sentence rhythm and formality across hero,
  features, and footer CTA — a breezy hero followed by legalese-dense
  feature copy reads as multiple authors.
- At least one sentence in the page uses a concrete sensory or narrative
  detail (a name, a scene, a specific workflow step) rather than only
  abstract category language — this is the "full-time pizza influencer"
  effect: one vivid particular does more than five adjectives.

## Named patterns

- **Alternative-then-better** → use when the reader already has a known
  workaround (spreadsheet, competitor, manual process). Shape: "[what they
  do now, named specifically]. [Your product], [in fewer/faster/cheaper
  terms]." e.g. Shapiro's example: "Groceries delivered in 1 hour. Say
  goodbye to traffic, parking, and long lines."
- **Definition + proof mechanism** → use for category-defining or unfamiliar
  products where the reader doesn't know what to call this yet. Shape: H1
  states plainly what the product is ("Visually design and develop sites
  from scratch"), subhead adds the disqualifying proof ("No coding.").
- **Outcome-first, metric-anchored** → use when the product's value is a
  measurable number (time saved, revenue lifted, error rate cut). Shape:
  lead the H1 with the number, not the feature: "Automated email campaigns
  that boost sales by 30%" beats "Smarter email."
- **Objection pre-empt** → use when the single biggest reason people don't
  buy is knowable and nameable (price, trust, setup effort, lock-in). Shape:
  name the objection in the subhead and answer it in the same breath — "No
  credit card required," "Cancel anytime," "Migrate in one afternoon."
- **Deadpan technical register (Stripe/Linear school)** → use when the buyer
  is technical and has been oversold to before. Shape: zero adjectives that
  aren't load-bearing, numeric proof points instead of qualitative ones,
  lowercase sentence-case CTAs, no exclamation marks. Signals credibility by
  refusing to perform enthusiasm.
- **Category-collapse positioning** → use when the product spans what used
  to be 2–3 separate tools/roles. Per Dunford: name the old category the
  reader already understands, then state the specific attribute that makes
  the old category insufficient — don't invent a new category name in the
  H1 before the reader has a reason to accept it.
- **Single vivid particular** → use anywhere the copy risks reading as
  generic-industry boilerplate. Shape: swap one abstract claim for one
  concrete, specific, slightly unusual detail (a real number, a named
  persona, a scene) — it does the differentiation work a paragraph of
  adjectives can't.

## Anti-patterns & amateur tells

- Hero headline is a mission statement ("Empowering teams to do their best
  work") with no product noun and no named buyer — reads as a placeholder
  a founder meant to replace.
- Three or more of the hollow-superlative words (see P1 list) stacked in one
  hero paragraph — the single fastest "this is unedited/AI-drafted" tell.
- Subhead that's a comma-separated feature dump ("with real-time sync,
  advanced analytics, and enterprise-grade security") instead of one
  believable claim — reads as a spec sheet pasted under a slogan.
- Every CTA on the page says the identical generic string with no variation
  by context or funnel stage.
- Headline making a bold claim with zero adjacent evidence anywhere above
  the fold (no logo, number, testimonial, or named mechanism) — the reader
  has no reason to believe it and no way to verify it.
- Copy that never names who it's for or what the reader was doing before —
  positioning-free copy that could be relabeled with a competitor's logo and
  still read as coherent is the clearest sign no positioning work happened.
- Title-case-with-exclamation-marks house style on a page otherwise trying
  to read as premium/technical (mismatched register between visual design
  quality and copy energy level).
- Numbers present but unsourced and suspiciously round with no proof link
  ("Trusted by 10,000+ companies" with no logos, no link, no methodology) —
  worse than no number at all once a reader notices.

## Copy notes

What the words on a landing hero must do: pass the descriptiveness test
standalone, name the prior alternative or pain, carry at least one concrete
proof point, and hand the reader an unambiguous next action — all before any
scrolling.

1. Bad: *"Supercharge your workflow with next-gen collaboration."*
   Good: *"Visually design and develop sites from scratch. No coding."*
   Why: the bad version has no product noun and could belong to any SaaS in
   any category; the good version passes the standalone-descriptiveness
   test and pre-empts the obvious objection (do I need to code?).

2. Bad: *"We help businesses grow with smarter email."*
   Good: *"Automated email campaigns that boost sales by 30%."*
   Why: "smarter" is unfalsifiable; "30%" is a claim a reader can hold the
   company to, which is precisely what makes it persuasive.

3. Bad: *"The all-in-one platform for seamless team collaboration!"*
   Good: *"Groceries delivered in 1 hour. Say goodbye to traffic, parking,
   and long lines."*
   Why: the bad version stacks two hollow words ("all-in-one," "seamless")
   and an exclamation mark with no proof; the good version names the
   competitive alternative (driving to the store) it's replacing, in the
   Dunford sense, and states a concrete time bound.

## Mobile vs desktop deltas

- On mobile (390×844), the H1 + subhead + primary CTA must all clear without
  scroll; on desktop the same trio can be paired with a supporting visual,
  but the CTA still should not require a scroll on a 1440×900 viewport —
  check both independently, they fail at different lengths.
- Mobile hero copy should trend to the shorter end of the 6–14 word range
  (nearer 6–9) because wrapped headlines on narrow viewports read as walls
  of text at the same character count that looks fine on desktop — audit
  the actual rendered line count, not just character count.
- Objection-preempt microcopy near the CTA ("No credit card required") is
  more load-bearing on mobile, where the reader can't easily hover/scan
  ahead to a pricing page in another tab — verify it survives onto the
  mobile hero rather than being cut for space.
- Multi-CTA heroes (primary + secondary link, e.g. "Start free" / "Watch
  demo") commonly collapse to a single CTA on mobile — verify the one kept
  is the higher-intent action, not whichever button happened to render
  first in source order.

## Sources

- Julian Shapiro, "Startup Handbook: Landing Page Copywriting,"
  julian.com/guide/startup/landing-pages (fetched 2026-07-07) — hero
  headline/subhead formula, descriptiveness test, benefit-vs-feature
  framing, alternative-then-better pattern.
- April Dunford, *Obviously Awesome* (book) and aprildunford.com (fetched
  2026-07-07) — five-component positioning sequence (competitive
  alternatives → unique attributes → value → target segment → market
  category), order-dependency principle.
- Marketing Examples, marketingexamples.com (fetched 2026-07-07) —
  specificity-over-vagueness rule, "single vivid particular" pattern,
  concrete-number headline examples.
- Stripe voice/tone teardown (industry analysis piece on Stripe's homepage,
  docs, and error-message copy), web search result 2026-07-07 — deadpan
  technical register pattern, numeric-proof-over-adjective principle,
  zero-exclamation-mark house style as a checkable tell.
- Nielsen Norman Group, convergent findings on above-the-fold attention and
  concise/scannable copy (cited via secondary sources, 2026-07-07) —
  above-the-fold time allocation, benefits-vs-features usability lift.
