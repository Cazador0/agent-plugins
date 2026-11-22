# UI-audit rubric — checkable criteria only

Every criterion is answerable from a screenshot, a DOM probe, or a short
interaction (motion criteria: from a burst sequence). Authority order: the
app's own design system → archetype playbook (references/archetypes/) → this
rubric → auditor taste.
Sources: NN/g heuristics · Laws of UX · Apple HIG · Material 3 · WCAG 2.2 ·
"Juice it or Lose it" (GDC 2012) · viral-app teardowns. Compiled 2026-07-07.
This rubric is the GENERIC floor. Where a criterion has an archetype home
(tap targets → mobile-patterns.md, contrast → visual-foundations.md, empty
states → states.md, …), the playbook's number and severity win on conflict —
see archetypes/INDEX.md's home-file table.

## Contents

1 Usability foundations · 2 Platform guidelines · 3 Visual craft ·
4 Motion & juice · 5 Engagement & conversion · 6 State integrity & trust ·
7 Scroll economy & density · Severity anchors · TOP-13 amateur signals

## Severity anchors (one real exemplar each — calibrate before judging)

- **P0** — UI contradicts system truth: "Tap to enable camera & mic" banner
  while both toggles read on and the tracks are live.
- **P1** — UX friction: a failed join renders its error card below the fold —
  the user taps and sees nothing happen.
- **P2** — visual craft: the trust line at 12px / 50% opacity on a tinted
  board ≈ 3:1 contrast.
- **P3** — delight: the narrator's tagline sits static where a typewriter
  reveal is designed, built, and one prop away.

## 1 · Usability foundations (Nielsen / Laws of UX)

- Every state-changing action produces a visible status change within 1s
  (spinner, disabled state, toast).
- Every screen has a tappable way back/out — no dead ends.
- Identical icons/labels/colors mean the same thing on every screen.
- The next action is recognizable without instructions (labeled buttons over
  bare icons).
- Destructive actions (delete/leave/end) have a confirm step or undo window.
- The most-needed action is the most visually prominent element on screen.
- Errors say what went wrong AND how to fix it — never a raw code.
- Fitts: primary tap targets ≥44×44pt, within thumb reach (bottom third) on
  mobile.
- Hick: ≤5–7 primary choices per screen; the rest behind "more".
- Jakob: back gesture, tab bar, pull-to-refresh match OS convention.
- Miller: lists chunked into groups ≤7, not one undifferentiated column.
- Peak-End: each core flow has one designed emotional high point and a clean
  end screen.

## 2 · Platform guidelines (HIG / Material / WCAG)

- Tap targets ≥44×44pt (iOS) / ≥48×48dp (Material); visible gaps between them.
- Body text ≥17pt equivalent on mobile (≥15–16px is normal for desktop web);
  sizes come from a defined scale (title/headline/body/caption), not ad-hoc
  values.
- Spacing on a consistent grid (8pt multiples: 8/16/24/32/40) — measure the
  screenshot; arbitrary values are a finding.
- Elevation (cards, sheets, FABs) uses consistent shadow/tonal levels — mixed
  shadow styles on one screen is a finding.
- Interactive components show distinct pressed/hover/disabled state layers.
- Text contrast ≥4.5:1 (normal) / ≥3:1 (large 18pt+); non-text UI (icons,
  borders, focus rings) ≥3:1 — verify with a color pick on the screenshot.
- Safe areas respected: nothing clipped by or overlapping system chrome.

## 3 · Visual craft

- ≤2 typefaces app-wide (display + body/mono); type scale on a modular ratio
  (~1.125–1.333), not scattered 12/13/15/17px.
- Palette reducible to 1 primary + 1–2 accents + neutrals + semantic
  (success/warn/error); ≤6 distinct hues on any one screen.
- ALL icons from one set with one stroke weight. Emoji standing in for icons
  next to real glyphs = instant finding (the #1 unstyled-scaffold tell).
- Edges align across cards/sections — draw guide lines on the screenshot.
- One clear focal point per screen (~2× the visual weight of anything else);
  everything competing equally is a finding.
- Borders/dividers: one consistent weight and color.

## 4 · Motion & juice

- Tap feedback within 100ms (color/scale/ripple) — a dead-feeling button is
  a finding even when it works.
- Operations >1s show progress; >10s show elapsed/remaining or cancel.
- Transitions are eased (ease-out/spring), never linear or zero-duration
  snaps — scrub a recording.
- Success/error/unlock get a distinct micro-animation, not just a color swap.
- Button press has scale/squash feedback (anticipation + follow-through).
- List/card entrances stagger in rather than popping all at once.
- Motion is purposeful (guides attention, explains cause→effect); decorative
  motion on everything is itself a finding.

## 5 · Engagement & conversion

- Exactly ONE obvious primary CTA per screen; competing equal-weight buttons
  are a finding.
- Progress toward a goal is visible (bar, streak, step X of Y).
- Time/scarcity elements (countdowns, "ends in") legible at a glance.
- Completing the core loop triggers a celebratory moment distinct from
  routine feedback.
- Empty states teach: illustration + one clear next action, never a void or
  raw "no data".
- Others' presence/activity surfaced where the product is social (avatars,
  live counts, "your turn").

## 6 · State integrity & trust

- **P0 lives here and only here:** the UI claims a status the system
  contradicts (banner says off while it's on; "connected" while the socket is
  closed). Probe by toggling. Everything else in this section grades P1.
- For every async action: loading, success, empty, AND error states exist
  and are screenshot-able — happy-path-only is a finding per missing state.
- Affected UI updates immediately after an action — no manual refresh needed.
- Skeletons match the shape of real content; a generic spinner for a
  structured list is a finding.
- Every error state has a visible retry — no dead ends.
- Optimistic updates roll back visibly on server rejection.

## 7 · Scroll economy & density

- The single most important action/info is visible without scrolling.
- No screen needs >2 full scrolls to reach a primary action.
- Secondary detail sits behind progressive disclosure (accordion/"see more"),
  not dumped inline. Debug/log panels visible to end users = finding.
- Grouping survives a 3-second glance: you can name the screen's sections
  fast, or density has collapsed hierarchy.
- Carousels show a peek/dots affordance so they're discoverable.

## TOP 13 — the amateur-scaffold signals (check every screen against these)

1. Emoji-as-icons mixed with real glyphs.
2. Tap targets <44pt or touching with no gap.
3. >6 hues with no semantic system.
4. No tap feedback within 100ms.
5. Missing loading/empty/error states.
6. Type sizes off any scale.
7. Multiple equal-weight primary CTAs.
8. Stale/ghost state: UI contradicts system truth.
9. Zero micro-animation — snap cuts everywhere.
10. Primary action below the fold.
11. Contrast under 4.5:1 / 3:1.
12. No celebratory peak anywhere in the core loop.
13. Action feedback rendering off-screen or below the fold — the action
    "works" but the user sees nothing happen.
