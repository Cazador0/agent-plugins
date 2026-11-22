# Mobile-specific patterns — playbook

iOS HIG vs Material 3 deltas, thumb zones, gestures, safe areas, sheet/modal/page
choice, pull-to-refresh, haptics, and native-feel tells for web apps on mobile.
Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles

1. **Design for the thumb, not the eye.** ~75% of interactions are one-thumb;
   the average thumb covers ~72% of the screen and only the bottom-center
   "green zone" is reached without a grip shift (Steven Hoober, 1,333-user
   field study).
2. **The platform has a native muscle memory — don't fight it.** iOS puts
   primary navigation and destructive/confirm actions bottom-anchored with
   depth/blur; Android/Material 3 favors flatter surfaces and has an OS-level
   back gesture your in-app back button must not fight.
3. **Match the interruption weight to the stakes.** A bottom sheet reads as
   casual and dismissible; a full-screen modal reads as serious/blocking.
   Using the casual pattern for a high-stakes action (delete account, large
   transfer) undersells the gravity and creates anxiety (NN/g, Digia).
4. **Safe areas are a contract, not a suggestion.** `env(safe-area-inset-*)`
   only resolves once you opt in via `viewport-fit=cover` — skip it and iOS
   silently letterboxes or lets system chrome (notch/Dynamic Island/home
   indicator) overlap your content.
5. **Gestures must not collide with OS gestures.** Edge-swipe-to-go-back
   (iOS), swipe-up-home, and pull-down-notification-center are reserved;
   any custom horizontal/vertical swipe living within ~20px of a screen edge
   will lose to the OS gesture unintentionally.
6. **Vibration ≠ haptics on the web.** WebKit ships no `navigator.vibrate`
   and no public haptic API on iPhone/iPad in any browser (all iOS browsers
   are WebKit) — a web app cannot produce iOS haptic feedback at all; treat
   haptic-feel claims for a web app as Android-only and optional-degrading.
7. **Refresh affordance must match content order.** Pull-to-refresh only
   reads as intuitive on chronologically-descending, frequently-changing
   feeds; on oldest-first, low-frequency, or non-ordered content it's either
   invisible or actively wrong (NN/g / UX Planet convergent finding).
8. **Native-feel is a hundred small frame-budget decisions, not one big
   framework choice.** Instant tap feedback (<100ms), momentum scrolling,
   no 300ms tap delay, and system-matched font smoothing separate an
   app-grade web experience from a "webpage in a frame" one.

## Checkable criteria

**P0 — blocks or breaks the flow**
- Fixed headers/footers/floating buttons do not sit under the notch, Dynamic
  Island, or home indicator — verify via DOM/CSS probe that
  `viewport-fit=cover` is set and critical fixed UI has `padding`/`margin`
  using `env(safe-area-inset-*)`. (The probe is the checkable part in an
  emulated audit; simulators/emulators don't reliably reproduce the visual
  overlap, so treat a missing probe result as the finding, and flag
  physical-device verification as a follow-up.)
- No custom gesture (swipe-to-dismiss, swipe-to-delete, custom carousel)
  is bound within ~24px of the left/right screen edge where it will
  conflict with the iOS/Android system back-swipe.
- Primary actionable content — not just a nav bar — is reachable in the
  green/yellow thumb zone (roughly the bottom 60% of a 390×844 viewport);
  a critical CTA marooned in the top 20% with no bottom-anchored duplicate
  is a finding on any screen used one-handed (e.g. checkout, send, confirm).
- Tap targets are ≥44×44pt (iOS HIG) / ≥48×48dp (Material 3) with visible
  gaps — measure directly on the screenshot at 1x scale.
- A destructive or high-stakes action (delete, pay, send, cancel
  subscription) is never confirmed inside a plain bottom sheet that can be
  swipe-dismissed without an explicit "are you sure" step.

**P1 — measurable friction**
- Sheets/modals used for confirmation dialogs have no swipe-to-dismiss
  affordance active on high-stakes content — casual dismissal must not
  equal irreversible commit.
- Bottom sheet vs full-screen distinction is respected: quick,
  glanceable, dismissible content (filters, a share sheet, an item preview)
  is a partial-height sheet; multi-field forms or content requiring full
  focus is a full-screen page/modal, not a cramped half-height sheet.
- Pull-to-refresh (if present) appears only on strictly-descending,
  frequently-updating list/feed content — its presence on a settings page,
  gallery, or oldest-first thread is a finding.
- Scroll containers use native momentum scrolling (`-webkit-overflow-
  scrolling: touch` equivalent / CSS `overscroll-behavior` set
  deliberately) — janky, non-momentum scroll on an inner list reads as
  broken, not "custom."
- Tap response (color/scale change, ripple, or highlight) appears within
  ~100ms of touchstart — a tap that produces no visible feedback until the
  action completes reads as unresponsive even if it's fast underneath.
- On iOS-styled surfaces, navigation is tab-bar-first (bottom, persistent,
  ≤5 items) for top-level sections; on Material-3-styled surfaces, a
  Navigation Bar (bottom, 3–5 destinations) or Navigation Rail is used
  consistently rather than mixing a hamburger drawer with a bottom tab bar
  on the same information tier.
- Any web-app haptic claim ("feels tactile," success buzz) is backed only
  by `navigator.vibrate` on Android/Chrome — if the screenshot/flow is
  iOS Safari, no such feedback can exist and copy/motion must carry the
  "confirmation" job instead.

**P2 — polish**
- Segmented controls (option/view switching) are used per-platform
  correctly: iOS Tab Views switch views only, Segmented Controls switch
  options; Material 3 replaced Tabs-for-selection with Segmented Buttons —
  a Material surface using Tabs to toggle a boolean filter is a mismatch.
- Icon language matches platform convention where the surface claims to be
  "native-feeling": SF Symbols outline-weight icons read iOS-native;
  Material Symbols filled/rounded read Android-native; mixing the two icon
  families on one bottom nav bar is a tell.
- Long-press / context-menu affordances exist for secondary actions instead
  of overloading a single tap target with a tiny inline icon-button menu.
- Sheet drag handle (small pill, top-center) is present on any
  swipe-to-dismiss sheet so the gesture is discoverable without trial and
  error.
- Status bar style (light/dark content) is set to contrast the screen's
  top background — a light status bar over a light hero image (or vice
  versa) is a finding.

**P3 — nice to have**
- Optional vibration (Android web) is user-toggleable and used sparingly —
  per accessibility guidance, vestibular/sensory-sensitive users can be
  upset by unexpected vibration.
- Dark-mode parity holds through sheets/modals, not just the base screen.
- Orientation lock or graceful landscape layout is handled intentionally,
  not left to accidental reflow.

## Named patterns

- **Bottom tab bar (persistent nav)** → top-level app sections (3–5 items),
  always visible → iOS: translucent/blurred bar, SF Symbol + label, bottom-
  anchored, safe-area-aware; Material 3: Navigation Bar, filled/outline icon
  swap on select, same bottom placement.
- **Bottom sheet (non-modal)** → paired, glanceable info alongside the main
  view (map + place card, cart preview) → partial height, drag handle,
  background remains interactive, swipe or scroll-to-expand.
- **Bottom sheet (modal)** → focused single-purpose action (filter, share,
  quick-edit) that still feels lightweight → partial height, dimmed
  scrim, background non-interactive, swipe-down or scrim-tap to dismiss.
- **Full-screen modal/page** → multi-step or multi-field task (compose,
  checkout, onboarding) or destructive confirmation → covers 100% of the
  viewport, explicit close/back control (not just swipe), own nav bar.
- **Pull-to-refresh** → strictly time-descending feed/list the user
  expects to be stale (social feed, inbox, order status) → rubber-band
  drag, spinner/brand-mark reveal, snap-back release threshold ~60–80px.
- **Swipe actions on list rows** → per-row secondary actions (archive,
  delete, pin) on a long, scannable list → reveal on horizontal swipe,
  color-coded action background, full-swipe commit shortcut.
- **Edge-anchored FAB / bottom-anchored primary CTA** → single dominant
  action on a content-heavy screen → fixed position inside the safe area,
  thumb-zone reachable, never obscured by the keyboard when it appears.
- **Segmented control / Segmented Buttons** → switching between 2–5 mutually
  exclusive views or filters on the same screen → full-width or content-
  width row, single selection, immediate view swap (no submit step).

## Anti-patterns & amateur tells

- Content or interactive controls hidden under the notch, Dynamic Island,
  or home indicator — the single fastest "this wasn't tested on a real
  phone" tell.
- A hover-dependent affordance (tooltip-only label, hover-reveal menu) as
  the *only* way to discover a mobile action — there is no hover on touch.
- Desktop-density hit targets ported straight to mobile (tiny icon-only
  buttons packed edge to edge) with no size bump for touch.
- A back button in the app header that duplicates/fights the OS back
  gesture instead of matching its direction and result.
- Modal stacking three deep (sheet opens a modal opens a dialog) with no
  clear way to get back to the base screen except closing all of them.
- Pull-to-refresh spinner on a page where nothing time-sensitive could have
  changed (a static settings screen, a single item detail).
- A claimed "haptic" or "buzz" interaction on an iOS Safari/PWA screenshot
  — technically impossible, and a sign the design wasn't verified on device.
- Fixed-position elements that jump/reflow when the on-screen keyboard
  opens, or a submit button the keyboard permanently covers.
- 300ms-feeling tap lag on primary buttons — usually a missed
  `touch-action: manipulation` / fast-click fix, reads as "web app," not app.
- Text set below 16px in form inputs, which causes iOS Safari to
  auto-zoom the viewport on focus — an involuntary zoom on every tap into
  a field is one of the strongest "not native, not even tested" tells.

## Copy notes

Mobile copy must survive a thumb-obscured, glance-length read: front-load
the verb/decision, keep confirmation-sheet copy to one sentence plus two
button labels, and never make the user scroll a sheet to find the action
button.

- Good: "Delete this photo? This can't be undone." / Bad: "Are you sure you
  want to proceed with this action, which is irreversible and will remove
  the item from your account permanently?" — same stakes, one is scannable
  one-handed, one demands a careful desktop-style read.
- Good: sheet title "Filter results" with buttons "Apply" / "Clear all" /
  Bad: sheet title "Filter Options Panel" with buttons "Submit" / "Reset
  Form" — the bad version reads as a ported desktop form, not a mobile
  sheet.
- Good: pull-to-refresh empty state "You're all caught up" / Bad: silent
  spinner with no end-state message — mobile users need explicit closure
  since they can't hover to check a loading indicator's tooltip.

## Mobile vs desktop deltas

- **Input model**: touch/thumb vs mouse+keyboard — hover states are
  meaningless on mobile; every hover-only affordance needs a tap-visible
  equivalent.
- **Navigation depth**: mobile favors flat, bottom-anchored primary nav
  (tab bar / Navigation Bar) over desktop's persistent sidebar — a ported
  sidebar becomes a hamburger drawer, which measurably reduces discovery
  vs a visible tab bar.
- **Interruption patterns**: desktop uses centered modals/dropdowns almost
  exclusively; mobile has a whole vocabulary (bottom sheet, action sheet,
  full-screen page) desktop doesn't need — reusing a desktop centered-modal
  pattern verbatim on mobile is a common port-over tell.
- **System chrome**: mobile must actively account for safe areas, the
  on-screen keyboard's occlusion, and OS-reserved gesture zones; desktop
  has none of these constraints.
- **Feedback channel**: mobile has haptics (native apps) and larger
  motion/color feedback as substitutes for the precision hover/cursor
  feedback desktop gets for free; web apps on iOS lose the haptic channel
  entirely and must lean harder on motion + immediate visual state change.
- **Viewport truth**: desktop layout is closer to WYSIWYG; mobile requires
  testing on physical devices — simulators do not reliably reproduce
  safe-area and gesture-conflict behavior.

## Sources

- Steven Hoober field study on thumb-zone usage, via Parachute Design /
  UX/UI Principles summaries (2026) — one-thumb %, reach-zone framework.
- NN/g, "Bottom Sheets: Definition and UX Guidelines," nngroup.com (2023–26)
  — modal vs non-modal sheet criteria, stakes-mismatch warning.
- Digia, "Bottom Sheets vs Modals," digia.tech (2025–26) — interruption-
  weight framing, promo-in-modal anti-pattern.
- Design for Native, "Bottom Sheets vs Fullscreen Modals," designfornative
  .com (2025) — full-screen-modal use cases.
- Jip Frijlink, "Adding support for iOS' safe areas in your web app,"
  jipfr.nl (2024–26) — `viewport-fit=cover`/`env(safe-area-inset-*)`
  mechanics, Dynamic Island inset magnitudes.
- Polypane, "Using safe-area-inset to build mobile-safe layouts," (2025) —
  fixed-element placement, simulator vs physical-device caveat.
- MDN, "Vibration API" (2025–26) + TestMu AI/agunechemba.name.ng summaries
  (2025–26) — confirms no `navigator.vibrate`/haptic API on iOS Safari
  (all iOS browsers are WebKit).
- Apple, "Human Interface Guidelines — Playing Haptics," developer.apple
  .com (accessed 2026) — native haptic pairing guidance (native apps only).
- freecardsort.com, Rocket Farm Studios, UXPin "iOS vs. Android UI Design"
  (2026) — Tab View vs Segmented Control split, Material 3 Segmented
  Buttons replacing Tabs-for-selection, depth-vs-flat philosophy.
- ui-patterns.com / UX Planet + JavaScript in Plain English, "Why You
  Shouldn't Implement Pull-to-Refresh in Web Apps" (2024–25) — ordering/
  frequency criteria for pull-to-refresh appropriateness.
