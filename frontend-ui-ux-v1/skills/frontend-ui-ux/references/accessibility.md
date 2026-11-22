# Accessibility, operationally

WCAG 2.2 AA is the practical bar, and in the EU it is now a legal one (European Accessibility
Act obligations applied 28 June 2025; the harmonized standard EN 301 549 maps to WCAG). This
file is the working checklist, not the spec.

Two framing facts worth carrying: automated tools catch roughly 30–40% of real issues, so a
clean axe run is a floor and not a pass; and most accessibility work is just correct HTML, which
means it is cheapest at build time and expensive to retrofit.

## Contents
- [The five-minute pass](#the-five-minute-pass)
- [Semantics first](#semantics-first)
- [Keyboard](#keyboard)
- [Focus](#focus)
- [Screen readers and ARIA](#screen-readers-and-aria)
- [Forms](#forms)
- [Color and contrast](#color-and-contrast)
- [Motion, timing, and zoom](#motion-timing-and-zoom)
- [WCAG 2.2 additions](#wcag-22-additions)
- [Component-specific requirements](#component-specific-requirements)
- [Testing](#testing)

## The five-minute pass

Do these before anything else; they find most of what matters.

1. **Unplug the mouse.** Tab through the whole flow. Can you reach and operate everything? Is
   focus always visible? Does Escape close overlays? Does focus return sensibly?
2. **Zoom to 200%** and to 320px width. Horizontal scroll or clipped content?
3. **Run the audit script**: `python scripts/ui_audit.py <files>`.
4. **Check the headings outline.** One `<h1>`, no skipped levels, headings describe sections.
5. **Turn off CSS** (or read the DOM). Does the content still read in a sensible order?

## Semantics first

Native elements come with keyboard behavior, focus management, states, and screen-reader roles
for free. Every hand-rolled replacement is a re-implementation of behavior you will get subtly
wrong.

| Instead of | Use |
|---|---|
| `<div onClick>` | `<button>` |
| `<div class="link">` | `<a href>` |
| `<div class="checkbox">` | `<input type="checkbox">` |
| Custom tooltip container | `popover` attribute (Baseline) or a real primitive |
| Custom modal | `<dialog>` with `showModal()` (Baseline) |
| Custom accordion | `<details>`/`<summary>` (animatable via `::details-content`) |
| `<div>` soup for layout | `<header> <nav> <main> <aside> <footer>`, one `<main>` per page |

The distinction that matters most: **`<button>` does something on this page; `<a>` goes
somewhere.** Space activates a button, Enter activates a link, and users rely on the difference.

`<img>` needs `alt` — descriptive when the image carries information, `alt=""` when it is
decorative. `alt` describing the *function* for an image inside a link ("Home", not
"company logo").

## Keyboard

Everything operable by mouse must be operable by keyboard:

| Key | Expected |
|---|---|
| Tab / Shift+Tab | Move through interactive elements in visual order |
| Enter | Activate link, submit form, activate button |
| Space | Activate button, toggle checkbox, scroll page |
| Escape | Close overlay/menu/dialog, cancel edit |
| Arrows | Move within a composite widget: menu, listbox, tabs, radio group, grid |
| Home / End | First / last item within a widget |
| Type-ahead | Jump to matching option in listbox/menu |

The composite-widget rule people miss: a menu, tab list, radio group, or toolbar is **one tab
stop**, and arrows move within it. Making each item its own tab stop forces a keyboard user
through twenty presses to leave a menu. That is roving `tabindex` (or `aria-activedescendant`),
and it is the main reason to use a headless primitive library rather than building your own.

Never `tabindex` greater than 0 — it breaks the natural order globally. `tabindex="-1"` for
programmatic focus targets is fine and useful.

Provide a skip link as the first focusable element when there is repeated nav.

## Focus

- **Never** `outline: none` without an equivalent `:focus-visible` style. This is the single
  most common accessibility defect in styled UI.
- `:focus-visible` rather than `:focus` so mouse clicks do not paint rings, but keyboard does.
- Ring needs 3:1 contrast against adjacent colors, and `outline-offset` so it is not swallowed by
  the component's own border.
- Opening a dialog moves focus into it; closing returns focus to the trigger.
- Focus is trapped inside a modal dialog and nowhere else. `<dialog showModal()>` does this
  natively.
- After deleting a row, move focus to a sane neighbor — not to `<body>`, which dumps the user at
  the top of the page.
- WCAG 2.2 adds **2.4.11 Focus Not Obscured**: sticky headers and footers must not cover the
  focused element. `scroll-margin-top` on focusable elements fixes this.

## Screen readers and ARIA

**The first rule of ARIA is not to use ARIA.** Bad ARIA is worse than none, because it overrides
the correct native semantics. ARIA 1.2 is the current Recommendation; 1.3 is still a Working
Draft.

The genuinely useful pieces:

- `aria-label` / `aria-labelledby` — names for icon-only buttons, landmarks, and regions.
- `aria-describedby` — links help text and error messages to a field.
- `aria-expanded` — on any trigger that opens a disclosure, menu, or combobox.
- `aria-current="page"` — the active nav item.
- `aria-live="polite"` — for async status: search result counts, save confirmations, toasts.
  `assertive` only for genuine interruptions. The live region must exist in the DOM *before* the
  message is written into it.
- `aria-invalid` + `aria-describedby` on errored fields.
- `aria-hidden="true"` on decorative icons that sit beside a text label.
- `role="status"` / `role="alert"` for lightweight announcements.

Anti-patterns: `aria-label` on an element that already has visible text (it replaces it, and
voice-control users then cannot say what they see); `role="button"` on a div instead of using a
button; `aria-hidden` on anything focusable; redundant roles (`<nav role="navigation">`).

## Forms

- Every input has a `<label for>` — or `aria-label` where a visible label genuinely cannot exist
  (a search field with an adjacent icon-only button).
- Group related inputs in `<fieldset>` with a `<legend>` — required for radio groups.
- Required fields marked in text, not asterisk-only, and `required` on the element.
- Errors: `aria-invalid="true"`, message linked via `aria-describedby`, text not color alone.
- Focus the first invalid field on submit failure.
- `autocomplete` tokens on personal-data fields — WCAG 1.3.5 Identify Input Purpose.
- WCAG 2.2 **3.3.8 Accessible Authentication**: do not require a cognitive test (puzzle, memory
  task, transcription) to log in. Allow paste into password and OTP fields.
- WCAG 2.2 **3.3.7 Redundant Entry**: do not ask twice for the same information within a flow.

## Color and contrast

| Target | Ratio |
|---|---|
| Body text | 4.5:1 |
| Large text (≥24px, or ≥18.66px bold) | 3:1 |
| UI components, meaningful borders, icons | 3:1 |
| Focus indicator vs adjacent colors | 3:1 |
| Disabled elements | exempt, but still make them legible |

Check with `python scripts/ui_audit.py contrast "#ffffff" "#6b7280"`.

Color is never the sole carrier of meaning (WCAG 1.4.1). A red border needs an icon and a
message; a green dot needs a label; a chart needs direct labels or distinguishable patterns, not
a color-only legend.

Text must reflow at 400% zoom / 320px without horizontal scroll (1.4.10), and stay legible when
users override spacing (1.4.12) — so avoid fixed-height containers around text.

## Motion, timing, and zoom

- Honor `prefers-reduced-motion`, and `prefers-contrast`/`forced-colors` where feasible.
- Nothing flashes more than three times per second (2.3.1).
- Anything auto-playing, auto-scrolling, or auto-updating for more than 5 seconds needs a pause
  control (2.2.2).
- Time limits are adjustable, extendable, or absent (2.2.1). A session timeout with no warning
  and no extension is a failure.
- Parallax and scroll-jacking break at zoom and on reduced motion — if used, they need a real
  fallback.

## WCAG 2.2 additions

New since 2.1, all worth checking because they are easy to miss:

| SC | Level | What it means |
|---|---|---|
| 2.4.11 Focus Not Obscured (Min) | AA | Sticky UI must not hide the focused element |
| 2.5.7 Dragging Movements | AA | Anything draggable also works with a single pointer (buttons, a menu) |
| 2.5.8 Target Size (Min) | AA | 24×24 CSS px minimum, with spacing exceptions. Aim for 44. |
| 3.2.6 Consistent Help | A | Help/contact in the same relative place on every page |
| 3.3.7 Redundant Entry | A | Don't re-ask for info already given in the same process |
| 3.3.8 Accessible Authentication | AA | No cognitive-function test required to log in |

Note: 4.1.1 Parsing was removed in 2.2 — duplicate IDs and malformed markup are no longer a
conformance failure on their own, though they still break things in practice.

## Component-specific requirements

**Modal** — `role="dialog" aria-modal="true"`, accessible name, focus moves in on open and back
to the trigger on close, focus trapped, Escape closes, background inert. Native `<dialog>` with
`showModal()` gives you all of this.

**Menu** — trigger has `aria-haspopup="menu"` and `aria-expanded`; menu is `role="menu"` with
`role="menuitem"` children; one tab stop; arrows navigate; Escape closes and returns focus.

**Tabs** — `role="tablist"` / `role="tab"` / `role="tabpanel"`, `aria-selected`, `aria-controls`,
one tab stop with arrow navigation, panel labelled by its tab.

**Combobox** — `role="combobox"`, `aria-expanded`, `aria-controls`, `aria-activedescendant`
tracking the highlighted option, results count announced in a live region. This one is genuinely
hard; use a primitive.

**Toast** — live region already present in the DOM, `polite` for confirmations, and never the
only way to see an error. Give the user time or a dismiss control.

**Table** — real `<table>` with `<th scope>`, `<caption>` or an `aria-labelledby` heading, sort
state via `aria-sort`.

**Carousel** — pause control, keyboard-reachable prev/next, slide count announced, not
auto-advancing without a pause.

## Testing

1. `axe-core` (4.12+) via `@axe-core/playwright` in CI, or the browser extension for a spot
   check. Catches contrast, missing labels, ARIA misuse, landmark issues.
2. Lighthouse accessibility category for a quick smoke signal.
3. **Keyboard-only pass by hand.** No tool substitutes for this.
4. Screen reader spot check: VoiceOver (⌘F5) on macOS, NVDA on Windows. Listen to one full flow.
5. Zoom to 200% and 400%.
6. `forced-colors: active` (Windows High Contrast) — check nothing disappears; borders drawn with
   `background` vanish there, so use `border` or `outline` for anything structural.
