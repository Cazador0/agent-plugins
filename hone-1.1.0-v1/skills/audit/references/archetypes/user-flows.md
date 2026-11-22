# User flows and journey design — playbook
Taps-to-value budgets, funnel shape, checkout flow, invite/share loops, momentum, peak-end structure, dead-end elimination, cross-screen continuity. Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles
1. **Every flow is judged by its peak and its end, not its average.** People retroactively rate an experience by its most intense moment and its final moment — a strong finish (confirmation, receipt, success state) buys forgiveness for a mediocre middle, and a weak end erases a strong middle [Laws of UX, lawsofux.com/peak-end-rule, accessed 2026-07-07].
2. **Linear beats clever.** Never show the same screen twice, never let a step-count silently change mid-flow — disorientation, not step count, is what a user can't route around [Baymard Institute, baymard.com/learn/checkout-flow-ux-optimization, accessed 2026-07-07].
3. **A disrupted workflow is worse than a slow one.** Isolated usability annoyances users route around; a workflow that strands them mid-task (forced restart, lost context, an interstitial with no way back) they usually can't fix themselves — so return-to-task after any interruption is a correctness requirement, not polish [NN/G, "Disruptive Workflow Design," nngroup.com, accessed 2026-07-07].
4. **Form fields and steps are the tax, and the tax is regressive.** Completion drops measurably with every field beyond the minimum needed to fulfill the task — the average checkout carries 11.3 fields against a workable minimum of 7-8, costing roughly 4-6% completion per extra field [Baymard Institute, baymard.com/blog/checkout-flow-average-form-fields, accessed 2026-07-07].
5. **Value must be visible before commitment is asked.** Gate registration, payment, and permission asks behind a demonstrated benefit, not in front of it — forced account creation ahead of any payoff is a top-cited cause of abandonment [Baymard Institute, baymard.com/learn/checkout-flow-ux-optimization, accessed 2026-07-07].
6. **Every screen needs a way forward and a way back that isn't "start over."** A dead end (no next action, no back path, a broken/looping redirect) forces the user to rebuild lost context or quit; both are failures the flow owns, not the user.
7. **Invite loops work when the invited-to state is more valuable than solo state, not because sharing is incentivized.** WhatsApp and Slack grew because the product got *more useful per additional member*; the mechanic is a byproduct of that shape, and bolting a referral reward onto a flow that isn't intrinsically multiplayer rarely reproduces it [growth loop pattern literature, see Sources].
8. **Continuity is a visible thread, not a transition effect.** Users should be able to point at what persisted across a screen change (an object that moved, a state that carried over, a breadcrumb that still makes sense) — motion alone (a fade, a slide) doesn't establish continuity if the underlying state resets.

## Checkable criteria
- **[P0] The primary conversion action (buy, sign up, send, submit) is reachable in ≤3 taps/clicks from the entry screen for a first-time user** — count taps from landing to the point of commitment; >3 without a clear reason (e.g., regulatory step) is a flag.
- **[P0] No screen in the observed flow is a dead end** — every screen has either a forward action or a working back/cancel affordance; check for terminal screens with no button, only a logo or generic "Done" that doesn't route anywhere.
- **[P0] Multi-step flows show a 1:1 progress indicator that matches the actual step count** — if the UI shows "Step 2 of 4" verify there really are 4 steps reachable in this session; a static or decorative progress bar that doesn't move is a correctness bug, not a style choice.
- **[P0] Checkout/purchase flows disclose total cost (incl. shipping/fees/tax) before the final payment step, not on the confirmation screen** — check that no new line item appears for the first time after "Place order" is visible.
- **[P1] Checkout/signup forms expose ≤8 required fields per completed flow** — count required (not optional) fields; each field past 8 needs a stated reason (legal, fulfillment) or is a flag [Baymard 7-8 field benchmark].
- **[P1] Guest/no-account path exists for value-delivering actions that don't inherently require identity (browse, add to cart, calculate, preview)** — verify account creation is deferred to the actual commitment point, not gating exploration.
- **[P1] Back navigation (hardware back, browser back, in-app back button) returns to the prior state with entered data intact** — re-enter a partially filled multi-step form, navigate back one step, confirm fields aren't wiped.
- **[P1] The flow's final/confirmation screen contains a specific next action or specific confirmation detail (order number, what happens next, when), not a generic "Success!"** — verify literal copy.
- **[P1] Interruptions (permission prompts, forced app-switch, auth timeout, error modal) return the user to the exact step they left, not to the flow's start** — test by triggering an interrupt mid-flow (e.g., background the app on a form) and checking resume state.
- **[P2] If an invite/share mechanic exists, the shared artifact (link, invite, referral) leads the recipient directly to the relevant context, not to a generic app home/download page** — click a generated invite link and verify landing context matches what was shared.
- **[P2] Cross-screen state (cart contents, filters, scroll position, draft input) persists when navigating away and back within the same session** — navigate forward then back and check for state loss.
- **[P2] Funnel steps are ordered easy-to-hard / low-commitment-to-high-commitment** — flag flows that front-load the highest-friction step (e.g., payment details) before lower-friction ones (e.g., item selection).
- **[P3] The flow's emotional peak (the moment of maximum value delivered) is visually or motion-distinguished from routine steps** — check for a deliberate beat (animation, confirmation state, milestone) rather than every step rendering with identical visual weight.
- **[P3] Loading/transition states between flow steps stay under ~1s or show explicit progress** — a step that silently blocks for multiple seconds with no spinner/skeleton reads as broken.

## Named patterns
- **Single-page linear funnel** → short, low-field flows (lead-gen forms, single-item checkout) → one scrollable page, fields grouped by logical section, submit at the bottom; avoids the disorientation cost of a multi-step wizard when total fields ≤8.
- **Wizard with honest step counter** → flows with genuinely distinct phases (shipping → payment → review) → a numbered/labeled progress bar that is a literal map of the steps ahead, each step reachable via back without data loss.
- **Guest-first, account-later** → e-commerce, tools with a real free action → let the user reach and complete the core action unauthenticated; prompt for account creation only at persist/save/track-order, pre-filled with data already entered.
- **Review-before-commit summary** → any flow with financial or destructive consequence (checkout, delete, send-to-many) → a final screen that restates cost/effect using only facts already shown upstream — no new numbers, no new fields.
- **Multiplayer-value invite loop** → collaboration or communication products where more participants = more utility (chat, docs, boards) → invite mechanic surfaces naturally when the user hits the "I need someone else here" moment (empty collaborator list, @mention of a non-member), not as a separate marketing screen.
- **Milestone peak + strong end** → any multi-step flow with a clear reward moment → deliberately design one visual/motion high point at the point of maximum value (first successful action, purchase complete) and a specific, warm final screen — per the peak-end rule, these two moments dominate recall of the whole flow [Laws of UX].
- **Persistent object continuity** → flows that move a specific item across screens (product → cart → checkout, draft → published) → carry the actual object (thumbnail, name, id) visibly forward at each step rather than re-summarizing generically, so the user can visually track "the thing I'm doing this to."
- **Resumable interrupted flow** → any flow touching OS-level interruptions (payment auth, permission prompts, deep links, notifications) → persist flow state (step, entered data) server-side or in durable local storage, and reopen exactly where the user left off.

## Anti-patterns & amateur tells
- A "success" screen with no next action, order detail, or way back to the app's main surface — just a checkmark and "Done."
- Step count that changes mid-flow (progress bar jumps from "3 of 5" to "3 of 4") or a wizard that loops back to a step already completed.
- Payment/checkout fields (card number, address) requested before the user has seen a price or selected what they're buying.
- New fees, shipping cost, or terms appearing for the first time on the final confirm screen.
- An invite/share link that lands the recipient on a generic homepage or app-store page instead of the specific content/context that was shared.
- Back button that clears entered form data, forcing a full restart of a multi-step flow.
- A permission prompt (camera, notifications, location) firing mid-task with no path back to what the user was doing if they deny it.
- Every step in a flow rendered with identical visual weight — no distinguishable "this is the important moment" beat anywhere, including at completion.
- A funnel that front-loads its hardest, highest-friction step (e.g., detailed profile form) before any value or context is shown.
- Dead-end error states: a failed action shows an error message with no retry button and no path back to the prior working state.

## Copy notes
Flow copy has one job per screen: tell the user what just happened (if anything), what this screen is for, and exactly what to do next. Never let a transitional screen speak in generalities.

1. Good: "Order #48213 confirmed — arriving Thu, Jul 9. We'll email tracking when it ships." / Bad: "Thank you for your order!" — the good version gives the specific facts that make the peak-end moment feel earned and answers the user's actual next question (when will it arrive); the bad one is interchangeable across every checkout in existence.
2. Good: "Invite a teammate to comment on this doc" (shown when the user @mentions someone not yet a member) / Bad: "Invite your friends and get rewards!" (shown as a standalone promo screen) — the good version ties the ask to a need the user just expressed; the bad one asks for a favor with no context, which reads as growth-hacking rather than product need.
3. Good: "Payment failed — your card was declined. Try a different card, or contact your bank." / Bad: "Something went wrong. Please try again." — the good version tells the user what happened and gives two concrete recovery paths; the bad one leaves them guessing whether retrying will even work, which is how dead ends happen inside a single screen.

## Mobile vs desktop deltas
- Mobile funnels should favor a wizard (one logical group per screen) over a single long scrollable form; desktop can compress the same fields into fewer, denser screens since scanning a full-width form costs less on a bigger viewport.
- Interruption risk is structurally higher on mobile (calls, app switching, OS permission dialogs, spotty connectivity) — resumable state (criterion above) is a P0-level mobile concern and only P2 on desktop web, where sessions rarely get killed mid-flow.
- Mobile checkout benefits disproportionately from digital wallets (Apple Pay/Google Pay) that collapse the form-field tax to near-zero taps; desktop still leans on autofill but doesn't have an equivalent single-tap identity+payment shortcut [Baymard Institute].
- Back navigation semantics differ: mobile has a hardware/gesture back that can exit the flow entirely if not intercepted, while desktop back is browser-level and more forgiving (state often survives via history); test mobile back behavior explicitly rather than assuming desktop testing covers it.
- Invite/share loops on mobile route through native share sheets and deep links (tap-to-open into exact context); desktop shares more often resolve to a copied URL opened in a fresh tab with no session context — verify the desktop landing page still identifies the inviter/context in copy since there's no app-level continuity to lean on.

## Sources
- [Ecommerce Checkout UX Guide - Optimize Your Order Flow](https://baymard.com/learn/checkout-flow-ux-optimization) — baymard.com, accessed 2026-07-07 — linear-process rule, guest checkout priority, no new costs at review, causes of abandonment.
- [Checkout Optimization: Minimize Form Fields](https://baymard.com/blog/checkout-flow-average-form-fields) — baymard.com, accessed 2026-07-07 — average checkout has 11.3 fields vs. 7-8 optimum; ~4-6% completion drop per extra field; average 5.1 checkout steps since 2012.
- [Peak-End Rule](https://lawsofux.com/peak-end-rule/) — lawsofux.com, accessed 2026-07-07 — definition, design guidance to intentionally craft the value peak and the final moment; negative peaks recalled more strongly than positive.
- [Disruptive Workflow Design](https://www.nngroup.com/articles/disruptive-workflow-design/) — nngroup.com, accessed 2026-07-07 — disrupted workflows are harder for users to self-correct than isolated UI problems; interruptions should return users to the interrupted task, not force a restart.
- [User Journeys vs. User Flows (And When to Use Each)](https://www.nngroup.com/videos/user-journeys-vs-user-flows/) — nngroup.com, accessed 2026-07-07 — workflow-level design (the totality of screens) matters more to success than any single screen's polish.
- [Growth Loops: The Ultimate Hack for Building Killer UX in Your Product](https://medium.com/design-bootcamp/growth-loops-the-ultimate-hack-for-building-killer-ux-in-your-product-dd14d229c803) — medium.com, accessed 2026-07-07 — viral/growth loop structure (discover value → share → convert → repeat); Dropbox 35% of signups via referral, Slack 15k→500k DAU via team-invite loop, WhatsApp/LinkedIn utility-driven invite mechanics.
- [Transitions – Material Design 3](https://m3.material.io/styles/motion/transitions/applying-transitions) — m3.material.io, accessed 2026-07-07 — container transform and shared-axis transition patterns as the mechanism for expressing cross-screen continuity and hierarchy via motion.
