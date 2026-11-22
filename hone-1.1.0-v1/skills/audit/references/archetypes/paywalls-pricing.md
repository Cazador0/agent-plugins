# Paywalls & Pricing Screens — playbook
Mobile subscription paywalls (hard/soft/trial) and web pricing pages: comparison tables, anchoring, trial UX, cancellation-aware design. Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles
1. **Value before price.** The highest-converting paywalls appear right after a user hits the product's "aha" moment, not on cold open — timing beats copy (Superwall, RevenueCat).
2. **Simple beats exhaustive.** A single hero image + headline + one CTA beat a detailed feature-comparison paywall by 111% in Superwall's own tests — comparison tables belong on web pricing pages, rarely on first-run mobile paywalls.
3. **Transparency is now enforced, not optional.** Apple began rejecting the "free-trial toggle" pattern in Jan 2026 under Guideline 3.1.2 for obscuring the auto-renew commitment — every trial-offer surface must state price, cadence, and cancel terms in plain text, not behind a switch.
4. **Anchoring works because order is information.** Showing a higher reference price/tier first makes the target plan look cheap by comparison; middle-tier "Goldilocks" framing lifts the plan you actually want chosen.
5. **Annual-first reduces churn, not just revenue.** Annual plans run ~5–10% yearly churn vs 30–50% for monthly — defaulting the toggle to annual with the discount stated in both % and $ pays for itself in retention, not just ARPU.
6. **Hard paywalls filter for intent; soft paywalls nurture it.** Hard paywalls post ~12.1% download-to-paid conversion vs ~2.2% for freemium — the tradeoff is volume vs commitment, not one being universally "better."
7. **Cancellation ease is a design surface, not a support-team problem.** "Roach motel" flows (hidden cancel path, forced phone call, multi-step retention gauntlets) are a documented, catalogued dark pattern (CHI 2024) — a screen that hides or buries cancel is a taste failure, not just a legal risk.
8. **The CTA button is the product on this screen.** Everything above it exists to make one tap obvious and low-anxiety; if the eye has to search for what happens next, the paywall has already lost the user.

## Checkable criteria
- P0 — Full price (or "then $X/period") and billing cadence are stated in visible text before the CTA is tappable, not only inside a toggle or fine-print footnote. [Apple Guideline 3.1.2, RevenueCat]
- P0 — If a free trial exists, the trial length, the exact post-trial price, and "cancel anytime" (or equivalent) all appear as plain body/label text on the paywall itself — none of the three is toggle-gated or hidden behind a tap. [RevenueCat "R.I.P. toggle paywall"]
- P0 — No "free trial" toggle/switch UI element controls whether the price/commitment terms shown change silently; if multiple trial lengths exist they are separate selectable plan cards, not a binary switch. [Apple Guideline 3.1.2, rejected pattern as of Jan 2026]
- P0 — Primary CTA button is fully visible within the first viewport at 390×844 (iPhone) and 360×800 (Android) without scrolling.
- P1 — A visible, single-tap "Cancel subscription" or "Manage subscription" entry point exists in account/settings — not requiring contacting support or a phone call to initiate cancellation. [CHI 2024 "Roach Motel" study] (Full cancel-flow criteria live in settings-account.md, where hidden-cancel is judged P0 per FTC click-to-cancel.)
- P1 — Cancellation flow surfaces no more than one retention offer/interstitial before the cancel action can be confirmed (each extra screen is a documented friction dark pattern).
- P1 — On a 3-tier comparison table, one tier is visually marked as recommended/popular (badge, border, or elevated color) — unmarked tables force the user to do the anchoring work themselves.
- P1 — If annual and monthly pricing both exist, the toggle sits above the plan cards, defaults to annual, and states savings as both a percentage and a currency amount (e.g. "Save 20% — $118/yr").
- P1 — Legal/renewal disclosure text is ≥11pt / readable at default zoom — not a rendered-illegible gray-on-gray footer.
- P2 — Feature-comparison rows use consistent iconography (check/x/dash) and identical row order across every plan column — misaligned rows are a common unfinished-build tell.
- P2 — Close/dismiss affordance on a soft paywall (X or "Not now") is present and tappable at ≥44×44pt if the paywall is dismissible; if it is a hard paywall, no dismiss affordance should exist (its absence is intentional, not a bug — confirm against product intent before flagging).
- P2 — Price digits use tabular/monospaced-width numerals across the comparison table so columns align vertically.
- P3 — Currency and locale formatting match the device/browser locale (e.g. no "$" prefix shown to a €-locale user without verification).
- P3 — CTA button copy names the action + timeframe (e.g. "Start my 7-day free trial") rather than a bare generic "Continue" or "Subscribe" with no context restated near the tap target.

## Named patterns
- **Hero paywall (single-offer, minimal)** — when: onboarding-gated hard paywall, app not yet proven its value. Shape: full-bleed product image/animation, one headline benefit, one price line, one CTA. No comparison table. (Superwall: simplicity beat a detailed chart paywall by 111%.)
- **Multi-plan card paywall** — when: 2–4 distinct trial/price options need to coexist without a toggle (post-Jan-2026 Apple compliance). Shape: horizontally stacked selectable cards (e.g. "3-day trial then $9.99/mo", "7-day trial then $59.99/yr — Best Value"), each showing full terms on the card face; one pre-selected by default. (RevenueCat: Flo Health replacement for the toggle paywall.)
- **Timeline paywall** — when: trial mechanics need explaining (what happens on day 0 / day N / day N+1 of a free trial) to reduce trial-abandonment anxiety. Shape: vertical timeline with 3 icon/label steps ("Today: full access", "Day 5: reminder", "Day 7: billing starts"), CTA below.
- **Soft/freemium nudge paywall** — when: product value is discoverable without paying and the goal is nurture over hard gate. Shape: dismissible sheet or inline banner triggered at a specific locked-feature tap, not on app open; includes an X/"Not now" affordance. (RevenueCat: Headspace cut free content from 20%→1% and still saw double-digit lift by making the gate more aggressive but keeping select free "hooks.")
- **3-tier comparison table (web)** — when: buyer needs to self-select between Free/Pro/Team-style plans pre-purchase. Shape: 3 columns, middle tier visually elevated (badge, border, or background shift) as the Goldilocks anchor; feature rows grouped by category with check/x icons; annual/monthly toggle above the table defaulting to annual.
- **Decoy-tier anchoring** — when: you want the buyer choosing tier 2 over tier 1. Shape: tier 1 deliberately omits the one feature most buyers want; that feature appears starting at tier 2, making tier 1 read as the "starter trap" and tier 2 as the rational choice.
- **Self-serve cancel flow** — when: any subscription product, regardless of monetization model. Shape: Settings → Subscription → "Cancel subscription" reachable in ≤2 taps, single confirmation screen, optional (not mandatory) one retention offer, immediate confirmation of cancellation with effective-date stated.

## Anti-patterns & amateur tells
- Free-trial toggle switch that silently swaps the visible price/plan when flipped — the exact pattern Apple began rejecting in Jan 2026.
- Price shown only in tiny gray footer text while the hero number is a normalized "$1.43/week" figure that hides the real $79.99/year charge.
- Comparison table with rows that don't align across columns, or icons that don't share one consistent check/x/dash vocabulary — reads as copy-pasted from a template.
- No visible way to cancel inside the app; cancellation requires finding a web page, emailing support, or calling.
- Middle tier not visually distinguished in a 3+ tier table, leaving the buyer with no anchor.
- CTA button copy that says only "Continue" with no restated price/term near the tap target, forcing the user to scroll back up to confirm what they're committing to.
- Hard paywall with zero context (no image, no headline benefit, just a price and a button) — reads as an unfinished build, not an intentional minimal design.
- Countdown timer or "X people upgraded in the last hour" urgency element with no real backing data — a generic growth-hack tell when paired with a template UI.
- Dismiss "X" so small or so faint (low contrast, <44pt hit target) that it reads as trying to suppress the close action while pretending to offer it.

## Copy notes
The paywall/pricing screen's copy must (1) state the real commitment plainly, (2) sell the outcome not the feature list, (3) make the next tap unambiguous.

- Good: "Try free for 7 days, then $59.99/yr. Cancel anytime." — Bad: "Unlock premium today!" (commitment terms omitted entirely; likely to trigger app-review rejection).
- Good: "Start my free trial" (restates the offer on the tap target) — Bad: "Continue" (generic, forces the user to re-scan the screen to recall what they're agreeing to).
- Good: "Save 20% — that's $118/year" on the annual toggle — Bad: "Best Value!" with no number (unverifiable claim, reads as filler).

## Mobile vs desktop deltas
- Mobile paywalls are near-universally single-column, full-screen, and appear inside a guided flow (onboarding or feature-gate); web pricing pages are usually multi-column tables reachable anytime from nav and must work for a cold, unauthenticated visitor doing side-by-side research.
- Mobile: App Store/Play Store policy directly constrains copy and UI (Guideline 3.1.2 disclosure rules, no deceptive toggles) — this is a hard compliance floor unique to mobile paywalls, not a taste preference.
- Mobile trial-start behavior is front-loaded — 82% of trial starts happen the day of install (RevenueCat) — so mobile paywall timing/placement matters more than desktop, where pricing pages are researched over multiple sessions.
- Desktop/web pricing tables can afford dense feature-comparison grids because visitors are in comparison-shopping mode; the same density on a mobile first-run paywall measurably underperforms a simple hero paywall (Superwall: the simple hero variant converted 111% better).
- Desktop cancellation is typically a dashboard/settings flow the user navigates to deliberately; mobile cancellation is often routed through OS-level subscription management (App Store/Play Store settings) in addition to or instead of in-app — both paths must exist and be discoverable.

## Sources
- RevenueCat, "State of Subscription Apps 2025/2026" (revenuecat.com/state-of-subscription-apps, accessed 2026-07-07) — trial-start benchmarks (p90 20.3% vs median 6.2%), hard-paywall 12.1% vs freemium 2.2% download-to-paid conversion, 82% of trials start same-day as install, 52% of trials run 5–9 days.
- RevenueCat, "Hard paywall vs soft paywall: How much of your app should be locked?" (revenuecat.com/blog/growth/hard-paywall-vs-soft-paywall, accessed 2026-07-07) — hard/soft definitions, Headspace and Lose It! case studies, "aha moment" timing principle.
- RevenueCat, "R.I.P. toggle paywall: We hardly knew ye" (revenuecat.com/blog/growth/r-i-p-toggle-paywall-we-hardly-knew-ye, accessed 2026-07-07) — Apple's Jan 2026 rejection of the trial-toggle pattern under Guideline 3.1.2, Flo Health's multi-plan-card replacement pattern.
- Superwall, "Superwall Best Practices: Winning Paywall Strategies" and "What Is a Mobile App Paywall?" (superwall.com/blog, accessed 2026-07-07) — simplified paywall beating a comparison-chart paywall by 111%, personalization lifting conversion 15%+, "No Payment Due Now" trial-reinforcement microcopy.
- Baymard Institute, "79 'Plan Matrix' Design Examples" (baymard.com/ecommerce-design-examples/plan-matrix, accessed 2026-07-07) — plan comparison table as a primary consideration surface; users abandon consideration if key features aren't quickly locatable.
- getmonetizely.com, "The Anchoring Effect in SaaS Pricing" and related 2026 SaaS pricing-page guides (accessed 2026-07-07) — high-price-first anchoring, decoy-tier framing, Goldilocks middle-tier effect, annual-toggle placement/default and churn-rate comparison (5–10% annual vs 30–50% monthly).
- ACM CHI 2024, "Staying at the Roach Motel: Cross-Country Analysis of Manipulative Subscription and Cancellation Flows" (dl.acm.org/doi/10.1145/3613904.3642881, accessed 2026-07-07) — cancellation dark-pattern taxonomy ("roach motel"), basis for the hidden-cancel and forced-retention-gauntlet anti-patterns.
