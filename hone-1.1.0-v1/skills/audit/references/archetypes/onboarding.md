# App onboarding and first-run — playbook
Activation design, time-to-first-value, progressive disclosure, setup checklists, personalization questions, skip affordances, empty-workspace starts, aha-moment engineering. Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles
1. **Time-to-value beats feature-completeness.** The longer time-to-value, the more likely churn — the first session's job is one real "aha," not a tour of everything the product does [Amplitude 2025].
2. **Progressive disclosure is the highest-leverage onboarding lever.** Contextual, behavior-triggered disclosure lifts completion from ~53% to ~75% vs. dumping every feature upfront, because a new user has no mental model to anchor information to [Chameleon 15M-interaction dataset, via digia.tech 2025].
3. **Uncertainty, not effort, is what makes users quit.** 18% of flow abandonment is users feeling lost/overwhelmed, not the number of steps — so orientation (where am I, what's next) matters as much as brevity [Baymard Institute, baymard.com 2025].
4. **Endowed progress converts.** Users finish tasks they feel they've already started; pre-checking step 1 of a checklist or showing "2 of 5 done" measurably lifts completion — checklist-completers converted 3x more than non-completers in one SaaS case study [Userpilot/Sked Social case study 2025; NN/G Zeigarnik video].
5. **Optional and fast beats mandatory and thorough.** Apple's own guidance: onboarding should be "fast, fun, and optional" — ideally the app teaches itself through use, and forced walkthroughs are a last resort [Apple HIG, developer.apple.com/design/human-interface-guidelines/onboarding, accessed 2026-07-07].
6. **Personalization data must visibly pay off.** Questions asked during setup (goals, role, use-case) are zero-party data — if the app doesn't demonstrably use the answer (copy, defaults, recommended path) within the same session, the questions read as friction, not customization [RevenueCat paywall research 2025].
7. **Empty states are the onboarding surface, not a rendering afterthought.** A blank workspace is the ultimate incomplete state; designed well it creates productive tension toward the first action instead of reading as broken [NN/G, "Designing Empty States in Complex Applications," nngroup.com].
8. **Every step must earn its place against silent drop-off.** Each additional screen, question, or permission prompt has a marginal abandonment cost — cut anything that doesn't change what the user sees or does next.

## Checkable criteria
- **[P0] First meaningful screen renders in ≤2s perceived load** (skeleton/spinner doesn't count as "meaningful") — verify via network/perf trace or visible content timestamp. [Apple HIG "Launch instantly"]
- **[P0] There is a visible path to the product's core action within the first screen** — no dead-end welcome screen requiring >1 tap to reach real functionality.
- **[P1] Every onboarding/tutorial screen has a visible, tappable Skip or "X"** — check top-right/top-left corner at each step; absence is a P1 unless the flow is ≤2 screens and required for account creation.
- **[P1] If a setup checklist exists, it shows numeric or visual progress** (e.g., "2/5 complete," a progress ring/bar) — a checklist with no progress indicator forfeits the endowed-progress effect.
- **[P1] If a checklist item is inherently already done (e.g., account created), it is pre-checked on first render** — verify the first item isn't shown as "to do" when it's already true.
- **[P2] Personalization questions (goal/role/use-case pickers) visibly change subsequent screens** — cross-check that a different answer produces a different next screen, default, or recommended template; if all paths converge to the same generic home, the questions are decorative and should be flagged.
- **[P1] No more than 3-4 personalization questions before first value** — count screens between signup and first real content; >4 sequential questions before any payoff is a friction flag.
- **[P0] Primary CTA on the first screen is fully visible without scrolling at 390×844 (mobile) and 1440×900 (desktop)** — measure CTA bounding box against viewport (sizes match the audit capture matrix).
- **[P2] Empty workspace states include an explicit next action, not just an illustration + generic caption** — check for a labeled button/link, not only decorative art and "Nothing here yet."
- **[P1] Empty state copy names the specific missing thing and the specific fix** (e.g., "No projects yet — create your first project" not "It's empty here") — verify literal copy on screen.
- **[P2] Permission/data-access prompts (camera, contacts, notifications) are preceded by an in-context explanation ("primer") rather than firing on load** — check for a custom screen/modal before the OS-native permission dialog.
- **[P3] Tooltip/coachmark tours are dismissible per-step and don't block interaction with the underlying UI** — verify a click-through or skip exists at every step, not just at the end.
- **[P2] If sample/demo data is used to avoid an empty state, it is visually or textually marked as sample data** — unmarked fake data that looks real is a trust violation; check for a badge, banner, or label.
- **[P0] Signup/setup form fields ask only for data used before the first value moment** — flag fields (e.g., company size, phone number) with no visible downstream effect in the observed flow.
- **[P2] Onboarding flow has a maximum of ~5-7 discrete screens/steps before reaching the core app** — count screens; each additional one needs to be justified by principle 8.

## Named patterns
- **Single hero action** → simple utility apps, single-core-loop products → land the user directly in the empty canvas/editor with one obvious primary action (e.g., "New note," record button) instead of a welcome carousel.
- **Setup checklist with progress meter** → B2B/SaaS tools with multiple integration steps (connect data source, invite team, configure settings) → persistent sidebar or banner checklist, numeric progress, pre-checked first item, dismissible after completion. Case study: Sked Social 3x conversion lift on checklist completers [Userpilot 2025].
- **Personalization quiz → tailored home** → consumer apps with divergent use-cases (fitness, finance, learning) → 2-4 tap-to-select screens (goal, experience level, frequency) that visibly reconfigure the home screen's default content/recommendations immediately after.
- **Progressive feature reveal (contextual coachmarks)** → feature-rich tools where upfront explanation would overwhelm → withhold advanced UI until the user's behavior signals readiness (e.g., show "keyboard shortcuts" tip only after 3rd manual click of the same action), rather than a linear tour. Lifts completion 53%→75% vs. linear tours [Chameleon dataset via digia.tech 2025].
- **Reversible sample workspace** → collaboration/data tools that are useless empty (spreadsheets, boards, CRMs) → pre-populate with clearly labeled sample content the user can edit or one-click-clear, so the first interaction is "explore/modify" rather than "create from nothing."
- **Deferred/optional account creation** → tools where the core value can be demoed before signup → let users perform the core action anonymously first, prompt for account only at the save/share/persist moment (value-first, not gate-first).
- **Just-in-time permission priming** → apps needing camera/location/notifications → a one-screen explanation of *why* right before the OS prompt, framed around the benefit the user just asked for, not a blanket ask at launch.

## Anti-patterns & amateur tells
- A 4-6 screen marketing carousel (logo, "Welcome!", feature list slides) before any real interaction is allowed — reads as a template, not a real product decision.
- Setup checklist with no progress indicator, or one that resets/miscounts on revisit.
- Personalization questions whose answers demonstrably don't change anything downstream (same home screen regardless of answer) — a common AI-generated-app tell.
- Empty state = generic illustration + "No data" with no actionable next step.
- Permission dialogs (camera/notifications/contacts) firing immediately on first launch with no explanation.
- Tutorial overlays that block the real UI and can only be dismissed by clicking through every step (no skip, no "X").
- Sample/placeholder data that isn't visually distinguished from real user data (Lorem ipsum names in a "real" list, fake avatars with no "Sample" badge).
- Forms asking for data unused anywhere in the visible flow (phone number, company size, birthday) before any value delivered.
- A "Get Started" CTA that leads to another intermediate screen instead of the actual first task.
- Checklist items that stay unchecked after the user has clearly already completed the underlying action.

## Copy notes
Onboarding copy has three jobs: orient (where am I / what is this), motivate (why do this now), and instruct (exactly what to tap). Every line should do at least one.

1. Good: "Add your first project to start tracking time." / Bad: "Get started by exploring the dashboard." — the good version names the literal next tap; the bad one is vague enough to fit any screen, a sign it wasn't written for this one.
2. Good: "We'll use your goal to pick the right templates — takes 10 seconds." / Bad: "Tell us about yourself." — the good version states the payoff and cost up front, which is what makes a personalization question feel earned instead of extractive.
3. Good: "No invoices yet — create one to see it here." / Bad: "Nothing to show." — the good version names the missing object and the fix; the bad one leaves the user to guess whether it's broken or just empty.

## Mobile vs desktop deltas
- Mobile: screen real estate forces one decision per screen; desktop can combine steps into a single scrollable or multi-pane setup screen without feeling like a wall.
- Mobile onboarding leans on OS-level permission dialogs (camera, notifications, tracking) that desktop web mostly lacks — primer screens matter more on mobile because the OS prompt is a one-shot, hard-to-reverse ask (especially iOS ATT/notifications).
- Desktop first-runs more often start in a persistent empty workspace (spreadsheet, canvas, inbox) with a setup checklist docked in a sidebar; mobile favors a modal/full-screen checklist that can be dismissed and re-opened from a badge.
- Thumb-reach constrains mobile CTA placement (bottom third); desktop primary CTAs can sit centered or top-right without the same reachability penalty — check mobile CTA position against the bottom-third rule as an added mobile-only criterion.
- Mobile tutorials/coachmarks must tolerate interruption (calls, app-switching) — verify state (checklist progress, quiz answers) persists across a backgrounding event; desktop sessions rarely need this check.

## Sources
- [Progressive Disclosure in Mobile UX: Reduce User Overload](https://www.digia.tech/post/progressive-disclosure-mobile-ux/) — digia.tech, 2025 — Chameleon's 15M-interaction dataset: linear onboarding 53% completion vs. contextual/behavior-triggered disclosure 75%, +30% paid conversion.
- [Progressive Disclosure - NN/G](https://www.nngroup.com/articles/progressive-disclosure/) — nngroup.com, accessed 2026-07-07 — foundational definition and 20-40% task-time reduction from progressive disclosure.
- [114 'Account Configuration & Onboarding' Design Examples](https://baymard.com/ecommerce-design-examples/account-configuration-and-onboarding) — Baymard Institute, accessed 2026-07-07 — 18% of flow abandonment is users feeling lost/overwhelmed; friction reduction via smart defaults/autodetect.
- [3 UX Tips To Make "Aha Moments" Click](https://growth.design/case-studies/too-good-to-go-onboarding) — growth.design, accessed 2026-07-07 — case study on engineering the aha moment via personalization.
- [Time to Value: The Key to Driving User Retention](https://amplitude.com/blog/time-to-value-drives-user-retention) — amplitude.com, 2025 — longer time-to-value correlates with higher churn; TTV as north-star metric.
- [The essential guide to mobile paywalls for subscription apps](https://www.revenuecat.com/blog/growth/guide-to-mobile-paywalls-subscription-apps/) — revenuecat.com, 2025 — onboarding-embedded paywalls drive ~50% of trial starts; zero-party data from onboarding questions personalizes paywall copy.
- [Designing Empty States in Complex Applications: 3 Guidelines](https://www.nngroup.com/articles/empty-state-interface-design/) — NN/G, accessed 2026-07-07 — empty states as onboarding surface; guidance on actionable next-step content.
- [How to Use the Zeigarnik Effect in UX](https://www.nngroup.com/videos/zeigarnik-effect/) — NN/G, accessed 2026-07-07 — progress bars/checklists as the primary application of the Zeigarnik/endowed-progress effect in onboarding.
- [Onboarding | Apple Developer Documentation](https://developer.apple.com/design/human-interface-guidelines/onboarding) — Apple HIG, accessed 2026-07-07 — onboarding should be fast, fun, and optional; ideally the app is self-explanatory.
- [Launching | Apple Developer Documentation](https://developer.apple.com/design/human-interface-guidelines/launching) — Apple HIG, accessed 2026-07-07 — "launch instantly," first screen ready within seconds.
- [How Sked Social Tripled Conversions with a Checklist](https://userpilot.com/blog/improve-conversions-onboarding-checklist/) — userpilot.com, 2025 — checklist completers converted 3x more than non-completers; endowed-progress design detail (pre-checked first step).
