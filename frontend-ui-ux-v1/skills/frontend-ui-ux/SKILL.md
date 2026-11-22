---
name: frontend-ui-ux
description: >-
  Elite front-end design and engineering: builds production UI, reverse-engineers any web or
  desktop interface, critiques UX, and picks the right pattern and framework. Use whenever work
  touches user interface or user experience: building or restyling a page, screen, component,
  dashboard, form, landing page, table, modal, or nav; choosing between React/Next, Vue, Svelte,
  Angular, Astro, or plain HTML/CSS; working with Tailwind, shadcn/ui, Radix, Base UI, CSS, or
  design tokens; making something look more polished, more professional, or less AI-generated;
  reviewing a design, mockup, or screenshot; auditing accessibility, WCAG, keyboard nav, or
  contrast; fixing layout, responsive, or Core Web Vitals problems; deconstructing, cloning, or
  documenting the UI/UX of an existing site or desktop app; or deciding on navigation, form,
  empty-state, loading, or interaction patterns. Trigger it even when the user just says 'build me
  a page/app/dashboard' and never mentions design - front-end work is design work.
---

# Front-End: UI, UX, and Reverse Engineering

## Why this exists

Most front-end output fails in one of two directions. It is **undesigned** — framework defaults,
no hierarchy, arbitrary spacing, a shadow on everything — or it is **overdesigned** — gradients
and glass and motion decorating a screen whose job nobody named. Both come from the same root
cause: building components before deciding what the screen is *for*.

The work here is to make deliberate choices and be able to say why each one was made. A senior
front-end person can point at any pixel and give the reason. That is the bar. Everything below is
in service of hitting it fast.

## Pick the mode first

Read what is actually being asked and pick one. Most requests are one mode, some chain (critique
→ build, reverse-engineer → build).

| Signal | Mode | Section |
|---|---|---|
| "build / make / add / restyle / redesign X" | **Build** | [Mode: Build](#mode-build) |
| screenshot, URL, app name, "how does X do this", "clone", "match" | **Reverse-engineer** | [Mode: Reverse-engineer](#mode-reverse-engineer) |
| "review / critique / audit / what's wrong with / improve" | **Critique** | [Mode: Critique](#mode-critique) |
| "should I use / which pattern / how should I structure" | **Advise** | [Mode: Advise](#mode-advise) |

Then load only the reference files the task needs. They are deep; reading all of them wastes the
context that should go to the work.

| Need | Read |
|---|---|
| Type, space, color, depth, motion — how to make it look designed | `references/visual-craft.md` |
| Which component/layout pattern, and where it breaks | `references/ui-patterns.md` |
| Flows, states, forms, nav, feedback, heuristics | `references/ux-patterns.md` |
| WCAG 2.2 AA in operational terms, ARIA, keyboard | `references/accessibility.md` |
| Tearing down a web app or a desktop app | `references/reverse-engineering.md` |
| React 19 / Next 16 / Tailwind v4 / shadcn / Radix / Base UI | `references/react.md` |
| Vue 3.5+, Svelte 5, Angular 22, Solid, Astro, Qwik | `references/vue-svelte-angular.md` |
| Modern CSS, Baseline support, no-framework builds | `references/vanilla-css.md` |
| LCP/INP/CLS, bundle, render cost, images, fonts | `references/performance.md` |
| Node/Bun/Deno, SSR/streaming, data fetching, form actions | `references/backend-runtime.md` |

`scripts/ui_audit.py` mechanically catches the boring defects (missing labels, div-as-button,
killed focus rings, contrast failures, hardcoded values). Run it before declaring UI work done —
it is faster and more reliable than re-reading the file, and it frees attention for the judgment
calls a script cannot make.

---

## Mode: Build

### 1. Name the job before naming a component

Answer these in one line each. If the user did not supply them, infer the most probable answer
from context and state the assumption — do not stall a build on a questionnaire, and do not
silently guess either.

- **Who** is looking at this, and are they in a hurry?
- **What single action or answer** are they here for?
- **What must be legible in three seconds** if they read nothing else?
- **Device and context** — phone in one hand, or a 27" monitor with the app open all day?
- **How often** — once ever (onboarding, checkout) or two hundred times a day (internal tool)?

Frequency drives density more than anything else. A screen someone sees once should be spacious,
guided, and forgiving. A screen someone lives in should be dense, keyboard-driven, and quiet —
the same generous padding that feels premium on a landing page feels like an obstacle course to
someone on their ninetieth row of the day.

### 2. Steal structure from something real

Before inventing a layout, name a shipped product that solved the same problem — Linear for dense
task UI, Stripe for financial dashboards and docs, Vercel for deploy/log views, Notion for
document editing, Figma for canvas tools, Airbnb for search-and-filter, GitHub for diff and
review. Take the *structure* (where nav lives, what the primary object is, how detail opens) and
the *density*. Do not take the brand. Novel layouts have to earn their novelty, and almost none
do; users arrive with expectations already installed and every deviation spends some of their
patience.

### 3. Set the system before the first component

This is the single highest-leverage step and the one most often skipped. Write the tokens first,
in one place, then build only from them:

- **Type scale** — a ratio, not arbitrary numbers. 1.2 (minor third) for dense UI, 1.25 for
  apps, 1.333 for marketing.
- **Space scale** — one 4px-based ramp: 4, 8, 12, 16, 24, 32, 48, 64. Everything snaps to it.
- **Color roles** — `bg`, `surface`, `surface-raised`, `border`, `border-strong`, `text`,
  `text-muted`, `accent`, `accent-fg`, `success`, `warning`, `danger`. Roles, not names.
- **Radius scale** — usually three values, plus `full`.
- **Elevation** — pick *one* language: borders, or shadows. Not both on the same element.
- **Motion** — two durations (fast ~150ms, normal ~250ms) and two easings (out for entering, in
  for exiting).

Cohesion is what "professional" actually looks like. Cohesion comes from a small number of
values reused everywhere, not from any one value being correct. `references/visual-craft.md` has
the concrete scales and the reasoning behind each.

### 4. Build the states, not the happy path

The happy path is maybe 30% of the screen's real life. Every data-bearing surface needs an
answer for: **empty** (first-run vs filtered-to-nothing — these are different screens),
**loading** (skeleton matching final layout, not a spinner, so nothing shifts), **partial**
(some fields null), **error** (what happened, what to do next, and a way to retry), **too much**
(200 rows, a 90-character name, a 4000px-wide table), and **restricted** (no permission).

Being asked for these later is the most common review comment on front-end work. Building them
up front costs minutes; retrofitting them costs a refactor.

### 5. Clear the craft floor

Non-negotiable, because each one is a defect a user will actually hit:

- Every interactive element has **hover, focus-visible, active, disabled**, and **loading** where
  it triggers async work.
- **Focus is never removed.** `outline: none` without a replacement `:focus-visible` ring is a
  bug, not a style choice.
- Real semantics: `<button>` for actions, `<a>` for navigation, real `<label>`s, one `<h1>`,
  headings that descend without skipping.
- **Touch targets ≥ 44×44px** (WCAG 2.5.8 requires 24×24 minimum; 44 is what actually works).
- Body text ≥ 16px on mobile — smaller triggers iOS input zoom and fails most readers.
- **Contrast ≥ 4.5:1** for body text, 3:1 for large text and UI borders that carry meaning.
- Nothing shifts after load: dimensions on images/embeds, `font-display: swap` with a metric-
  matched fallback, space reserved for anything async.
- `prefers-reduced-motion` respected — animate opacity only, or not at all.
- Works at 320px wide and at 200% zoom without horizontal scroll.

Then run `python scripts/ui_audit.py <paths>` and fix what it finds.

### 6. Escape the default look

There is a recognizable house style that generated UI falls into, and users read it instantly as
low-effort. Concretely, avoid:

- Purple-to-blue (or teal-to-purple) gradients on the hero and the primary button.
- `rounded-xl shadow-lg` on every card, with a border *and* a shadow *and* a hover lift.
- Three feature cards in a row under a centered headline, each with an emoji as its icon.
- Every heading at the same weight, so hierarchy comes only from size.
- Pure black text on pure white, or `#fff` cards floating on `#f9fafb`, with no considered
  neutral ramp.
- Icons from three different families at three different stroke weights.
- Lorem ipsum, "John Doe", and `$1,234.56` — placeholder content hides real layout problems
  (long names wrap, empty fields collapse, big numbers overflow).
- Animating everything on scroll.

The fix is not "add more design." It is: fewer effects, more considered ones. One accent color
doing real work. Neutrals carrying the layout. Type hierarchy built from weight and color as
well as size. Spacing that groups related things and separates unrelated ones so borders become
mostly unnecessary. Content that is plausibly real.

---

## Mode: Reverse-engineer

The goal is a spec faithful enough that someone could rebuild the interface without seeing the
original. Work in layers and do not skip to code — the reason a UI works is usually two layers
above the CSS.

1. **Capture** — screenshots at 375 / 768 / 1440, plus interaction states. For a live page, use
   the browser tools if available; computed styles beat guessing from a screenshot every time.
2. **Information architecture** — what objects exist, how they relate, what the nav model is
   (top / sidebar / hybrid / command-driven), what the primary object of each screen is.
3. **Layout system** — container max-width, grid columns and gutters, breakpoints, density.
4. **Tokens** — pull computed type sizes, spacing, colors, radii, shadows; then *cluster them
   into a scale*. The raw list is not the system; the underlying ramp is. Report the ramp.
5. **Component inventory** — each recurring component with its variants and states.
6. **Interaction and motion** — durations, easings, what animates, what is optimistic, what
   blocks, how errors surface.
7. **Stack fingerprint** — framework, styling approach, component library, data-fetch pattern.
8. **Rebuild and diff** — reconstruct, screenshot both at the same width, compare, iterate.

`references/reverse-engineering.md` has the full methodology, the fingerprinting tables, and the
desktop-application path — Electron/Tauri apps expose DevTools, while native Win32/WinUI, Cocoa,
Qt, and GTK apps are read through accessibility inspectors and platform HIG knowledge instead.

**Scope note:** reverse-engineer to learn, to interoperate, to migrate, to document, or to
rebuild something in your own product. Do not lift proprietary assets — logos, icon sets,
photography, licensed fonts, copy — or reproduce trade dress so closely that the result would be
mistaken for the original. Say so plainly if a request crosses that line, and offer the version
that does not.

---

## Mode: Critique

Review in this order, because a fix at the top invalidates half the notes below it:

1. **Outcome** — can the user do the thing? What blocks or delays them?
2. **Information architecture** — is the primary object obvious, is nav predictable?
3. **Hierarchy** — does the eye land on the right thing first? Squint: what survives?
4. **Flow and states** — what happens on empty, slow, failed, restricted, overflowing?
5. **Accessibility** — keyboard path, focus visibility, contrast, semantics, labels.
6. **Craft** — spacing rhythm, type scale, alignment, consistency, motion.
7. **Performance** — LCP element, layout shift, interaction latency.

Deliver **ranked by impact, each with the specific fix**, not a flat list of observations.
"Contrast on the secondary button is 2.9:1 — take the text to `#475569` for 4.6:1" is useful.
"Consider improving contrast" is not. Lead with the two or three things that matter most; a
40-item list gets skimmed and none of it gets done. And say what is working — knowing which
parts to preserve is as actionable as knowing what to change.

---

## Mode: Advise

Give a decision, not a menu. The useful shape is: **the recommendation**, the one-line reason,
the trade-off being accepted, and the specific condition under which the other choice wins.

> Use a slide-over panel, not a modal. The user needs the list visible while editing, and a
> modal would force them to memorize the row. Trade-off: less focus, and it is cramped under
> 640px — drop to a full-screen sheet there. Use a modal instead if the action is destructive
> and you want to interrupt.

Hedging is the failure mode. Everything is a trade-off, so listing trade-offs without picking a
side pushes the work back onto the person who asked. Pick, and be explicit about what would
change your mind. `references/ui-patterns.md` and `references/ux-patterns.md` carry the
selection criteria and the failure mode of each pattern.

---

## Verify before declaring done

- Run `python scripts/ui_audit.py <files>` and resolve findings.
- Tab through the whole thing. Focus visible at every stop, order matches visual order, no traps,
  Escape closes overlays and returns focus where it came from.
- Check 320px, 768px, 1440px, and 200% zoom.
- Check dark mode if it exists — it is a separate design, not an inversion.
- Replace placeholder content with plausible real content and see what breaks.
- For anything visual you can render, screenshot it and actually look at it. Reading your own
  markup is not the same as seeing the result, and the gap between them is where most defects
  live.
