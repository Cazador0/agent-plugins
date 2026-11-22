# Motion and micro-interaction craft — playbook
Duration/easing standards, choreography, entrance/exit rules, and when motion helps vs. hurts. Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles
1. **Duration must scale with the size/distance of what's moving** — a small icon toggling and a full-screen sheet sliding in should not share a duration; Material 3 ties duration tokens to the area/traversal an element covers, from 50ms micro-feedback to 500ms+ large-surface transitions. [Material 3 2024]
2. **Ease out on entrance, ease in on exit — never linear** — linear motion reads as mechanical because nothing in the physical world starts or stops instantly; standard/emphasized easing curves decelerate into rest so the eye can track the landing. [Material 3 2024]
3. **A microinteraction is a trigger→feedback pair, not a decoration** — it must be attached to a specific user action or system-state change; motion with no trigger and no feedback purpose is just noise. [NN/g 2024]
4. **Below ~100ms feels instant, 100–500ms feels responsive, beyond ~1s needs its own loading affordance** — motion is also a perceived-performance tool: a well-timed transition can mask a wait, but past ~1s users need progress feedback, not more animation. [NN/g 2024]
5. **Stagger delay should sit at roughly 30–70% of each element's own animation duration** — too little stagger reads as one clump moving together; too much makes a list feel like scattered, disconnected fragments. [Aninix/Motion.dev 2024]
6. **Reduce, don't just disable, motion for users who ask for it** — if the motion itself carries meaning (a hierarchy change, a status transition), replace it with a crossfade or highlight instead of deleting all feedback. [Apple HIG 2024]
7. **Spend your motion budget on trigger moments, not on ambient decoration** — onboarding, first success, and key conversions deserve a signature animation; list scrolling and routine toggles should stay fast and quiet.
8. **Motion must never block or outlast the input it responds to** — an animation that queues behind a user's next tap, or that re-triggers on every re-render, erodes trust in the UI faster than no animation at all.

## Checkable criteria
- **[P0] No animation duration exceeds ~500ms for anything gating user input** (modal open, page transition, button response) — verify via devtools performance trace or CSS `transition-duration`/`animation-duration` inspection; longer durations make the UI feel unresponsive, not premium.
- **[P0] No animation runs indefinitely with no resolution** (an infinite spinner/pulse with no timeout or fallback state) — check for a completion event or a fallback error/timeout state after ~10–15s.
- **[P0] `prefers-reduced-motion: reduce` is honored** — inspect CSS/JS for a media-query or OS-setting check that removes or replaces parallax, autoplay, and large-scale transform animations; verify by toggling the OS setting and re-loading the screen.
- **[P0] Motion never delays or blocks the user's next action** — a button/form must accept the next input immediately after an animated confirmation starts, not wait for the animation to finish; verify by rapid-clicking/tabbing through a flow during its animation.
- **[P1] Entrance and exit use distinct easing (ease-out in, ease-in or accelerate out), not a shared linear curve** — inspect the `cubic-bezier`/`ease` value; a flat `linear` timing function on a UI element transition is a fail.
- **[P1] List/grid item stagger delay is present when 3+ items enter together, and is ≤ ~70% of each item's own duration** — measure via devtools frame-by-frame or motion trace; a synchronized "pop" of 5+ cards with zero stagger reads as unfinished.
- **[P1] Loading/transition motion beyond ~1s pairs with a determinate or indeterminate progress affordance**, not motion alone — a 2s+ wait masked only by a bouncing icon with no percentage/spinner context is a fail.
- **[P1] Signature/hero moments (first success, onboarding completion, purchase confirmation) have a distinct, named animation** different from routine state changes — screenshot/video review should show at least one moment that doesn't reuse the generic toast/fade.
- **[P2] Hover/press feedback fires within ~100ms of the input event** — verify via performance trace between pointer event and first visual change; anything slower reads as laggy rather than tactile.
- **[P2] Animated elements don't cause layout shift after motion settles** (CLS-relevant) — check that a card's final resting position/size matches its pre-animation reserved space.
- **[P2] Repeated/ambient animations (loading dots, background gradients) run at low visual amplitude and don't compete with foreground content for attention.**
- **[P3] Duration and easing values are consistent within one design system** (e.g., all modals share one entrance duration, not three different ones across screens) — spot-check 2–3 similar components for matching timing.

## Named patterns
- **Micro-feedback (50–150ms)** → button press, checkbox toggle, icon state flip → instant scale/color/opacity change, ease-out, no stagger — confirms the tap registered before the user's finger lifts.
- **Standard transition (200–300ms)** → tab switch, dropdown open, card expand → ease-out entrance / ease-in exit, single easing curve, no bounce — Material 3's "medium" duration band. [Material 3 2024]
- **Full-screen/sheet transition (300–500ms)** → modal, bottom sheet, page navigation → slide/fade combined with a scrim fade-in, slightly longer duration because more screen area moves, still ease-out.
- **Skeleton-to-content crossfade** → data finishes loading after a skeleton was shown → 150–250ms crossfade/opacity swap in place, no layout shift, replaces shimmer rather than popping content in on top of it.
- **Staggered list entrance** → 3+ items appearing together (search results, feed, onboarding checklist) → each item's own 200–300ms fade/slide-up, offset by ~30–70% of that duration per item, capped total stagger under ~600ms so the last item isn't stale by the time it appears. [Aninix 2024]
- **Optimistic action feedback** → like, follow, add-to-cart, reorder → instant visual change (before server confirms) + silent reconciliation, with a brief revert-and-explain animation only on actual failure.
- **Signature/hero moment** → first successful action, onboarding completion, purchase success, milestone reached → a one-off, more elaborate animation (confetti, character reaction, custom illustration) that appears once per meaningful event, budgeted deliberately rather than reused everywhere — the emotional payoff moment.
- **Reduced-motion fallback** → user has `prefers-reduced-motion` set → replace slides/parallax/scale with a plain crossfade or instant state change; keep functional feedback (e.g., a color change on success) rather than removing all indication. [Apple HIG 2024]
- **Spring/physics-based motion** → drag interactions, reorderable lists, elements that should feel "grabbed" and released → velocity-aware easing (spring curve) instead of a fixed-duration curve, since it responds naturally to how fast the user let go. [Material 3 "expressive" motion 2024]

## Anti-patterns & amateur tells
- Every element (modal, button, list item) animating with the exact same generic 300ms ease-in-out fade — no differentiation by size or purpose signals an unconsidered "add transition: all 0.3s" pass.
- Bounce/elastic easing applied to routine UI state changes (menus, tooltips, form fields) rather than reserved for a genuine playful moment — overuse reads as amateurish, not delightful.
- Page or modal transitions that exceed 600ms–1s, making the app feel sluggish rather than smooth.
- Animations that block input — a user taps a button mid-transition and nothing happens until the animation finishes.
- List items popping in simultaneously with zero stagger, or with a stagger so long (500ms+ between items) that the list feels like it's crawling in one at a time.
- Parallax, auto-playing background video, or large continuous motion with no way to turn it off and no `prefers-reduced-motion` handling.
- Spinners or loading animations that never resolve into content or an error, with no timeout.
- Motion used to compensate for missing information hierarchy — flashy transitions on a screen that's otherwise unclear about what happened.
- Hover effects that only work on desktop pointer but leave mobile taps with zero feedback (no active/pressed state at all).
- A "signature" animation (confetti, mascot, etc.) triggered on every minor action, cheapening it until it reads as noise rather than a milestone.

## Copy notes
Motion doesn't carry words directly, but the copy paired with a transition must match its pacing and confirm what the motion implied.

1. Good: a checkmark animation completes alongside "Saved" appearing in the same beat / Bad: the checkmark animates then a full second of silence passes before any text confirms what happened — the good version times text and motion together so the state change reads as one event, not two disconnected signals.
2. Good: an onboarding-complete animation is paired with a specific next step, "You're all set — let's create your first project" / Bad: the same animation with only "Woo!" — the good version uses the emotional beat to also move the user forward; the bad one spends the moment on nothing.
3. Good: a multi-step progress animation labels the step, "Step 2 of 3 — verifying details" / Bad: an unlabeled progress bar animating with no text at all — the good version tells the user how much motion is left to sit through; the bad one leaves them guessing whether it's almost done or stuck.

## Mobile vs desktop deltas
- Mobile has no native hover state, so tap/press feedback (scale-down, color shift) must fire on touchstart within ~100ms; desktop can layer a separate, subtler hover transition before the click/press state.
- Mobile page transitions commonly use slide-in-from-edge (matching OS navigation conventions on iOS/Android); desktop web more often uses fade/scale since there's no directional "back" gesture metaphor to reinforce.
- Reduced-motion settings are OS-level on both, but mobile users hit motion-sickness triggers (parallax, large scale/rotation) more often due to closer viewing distance — audit mobile screens more strictly for parallax and full-screen zoom transitions.
- Stagger animations on mobile should use fewer, shorter-duration steps (limited viewport shows fewer items at once) versus desktop grids, which can stagger across more visible items without feeling slow.
- Desktop can afford slightly longer transitions (up to ~400–500ms) for large multi-column layout changes; the same duration on a small mobile viewport reads as sluggish because less visual area is actually changing.

## Sources
- [Material Design 3 — Easing and duration](https://m3.material.io/styles/motion/easing-and-duration/tokens-specs) (2024) — duration token scale from short1 (50ms) through extra-long (700ms+), standard/emphasized/accelerate/decelerate easing curve definitions, duration scaling with element size/traversal distance.
- [Material Design 3 — Motion overview](https://m3.material.io/styles/motion/overview/specs) (2024) — physics/spring-based "expressive" motion system replacing fixed easing curves for drag and touch-responsive interactions.
- [Apple Human Interface Guidelines — Motion](https://developer.apple.com/design/human-interface-guidelines/motion) (2024) — balancing fluid motion with accessibility; Reduce Motion should replace (crossfade/highlight) rather than fully strip meaningful animation; avoid scaling/spinning/peripheral motion that can trigger motion sensitivity.
- [NN/g — Microinteractions in User Experience](https://www.nngroup.com/articles/microinteractions/) (2024) — trigger-feedback pair definition; microinteractions must have a distinct trigger and narrowly targeted feedback; static always-present elements and multi-step flows don't qualify.
- [NN/g — Skeleton Screens vs. Progress Bars vs. Spinners](https://www.nngroup.com/videos/skeleton-screens-vs-progress-bars-vs-spinners/) (2024) — feedback-bearing waits feel measurably faster than dead time; ~1s threshold before users need a progress affordance.
- [Aninix — Mastering UI Animation: The Art of Stagger Techniques](https://www.aninix.com/wiki/how-to-create-a-good-stagger-in-the-ui-animation) (2024) — stagger delay should be roughly 30–70% of each element's own animation duration; too little reads as one clump, too much reads as disconnected fragments.
- [Josh W. Comeau — An Interactive Guide to CSS Transitions](https://www.joshwcomeau.com/animation/css-transitions/) (2023) — timing functions describe the rate of change, not total speed; give enter and exit transitions distinct easing (quick/snappy in, relaxed out) rather than reusing one curve both ways.
