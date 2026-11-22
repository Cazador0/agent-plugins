# Modern CSS and no-framework builds (Baseline status, August 2026)

Plain HTML/CSS/JS is genuinely the right answer more often than it gets picked: landing pages,
docs, email templates, embeddable widgets, admin pages, anything that must load fast on bad
networks, and anything that has to still work in five years without a dependency audit. The
platform absorbed most of what frameworks were invented to paper over.

## Contents
- [Baseline status](#baseline-status)
- [Layout](#layout)
- [Selectors and scoping](#selectors-and-scoping)
- [Color and theming](#color-and-theming)
- [Components without JavaScript](#components-without-javascript)
- [Animation](#animation)
- [The starter](#the-starter)

## Baseline status

**Widely available** — use freely, no fallback needed:
container queries (size), `:has()`, cascade layers, nesting, subgrid, `<dialog>`, `color-mix()`,
`oklch()`, `aspect-ratio`, logical properties, `clamp()`, `gap` everywhere, `:is()`/`:where()`.

**Newly available** — safe for most audiences, degrade gracefully:
`@starting-style`, `transition-behavior: allow-discrete`, relative color syntax,
`text-wrap: balance`, the `popover` attribute, `::details-content`, same-document view
transitions, invoker commands (`command`/`commandfor`), `@scope`, container **style** queries,
`field-sizing`.

**Limited — needs a fallback or a feature query:**
anchor positioning (all three engines ship it but Baseline still flags Limited; ~84% global),
cross-document view transitions (no Firefox), `text-wrap: pretty` (no Firefox), scroll-driven
animations (no Firefox), CSS carousel primitives `::scroll-marker`/`::scroll-button` (Chromium
only), `if()` inline conditionals (Chromium only), `@function` custom functions (Chromium only).

Guard the limited ones:

```css
@supports (anchor-name: --x) { /* anchored positioning */ }
@supports not (anchor-name: --x) { /* absolute-positioned fallback */ }
```

## Layout

Reach for intrinsic sizing before breakpoints. Most responsive layouts do not need media queries
at all.

```css
/* Responsive grid, no media queries */
.grid { display: grid; gap: var(--space-6);
        grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr)); }

/* Sidebar that collapses on its own when there isn't room */
.with-sidebar { display: flex; flex-wrap: wrap; gap: var(--space-8); }
.with-sidebar > .side { flex: 1 1 16rem; }
.with-sidebar > .main { flex: 999 1 30rem; }

/* Full-bleed content inside a constrained column */
.prose { display: grid; grid-template-columns:
  1fr min(65ch, 100%) 1fr; }
.prose > * { grid-column: 2; }
.prose > .bleed { grid-column: 1 / -1; }

/* Consistent vertical rhythm without margin math */
.stack > * + * { margin-block-start: var(--flow-space, var(--space-4)); }
```

**Container queries are the important one for components.** A card that responds to the viewport
cannot be reused in a narrow sidebar; a card that responds to its container can.

```css
.card-wrap { container-type: inline-size; container-name: card; }
@container card (min-width: 30rem) {
  .card { display: grid; grid-template-columns: 8rem 1fr; }
}
```

Use logical properties (`margin-inline`, `padding-block`, `inset-inline-start`) so RTL works
without a second stylesheet.

## Selectors and scoping

`@layer` ends specificity wars by making order explicit — later layers win regardless of
specificity, so a utility can override a component without `!important`:

```css
@layer reset, tokens, base, layout, components, utilities;
```

`:has()` is the parent selector and unlocks a lot of previously-JS behavior:

```css
.field:has(input:invalid:not(:placeholder-shown)) .label { color: var(--danger); }
.card:has(img) { grid-template-rows: auto 1fr; }
body:has(dialog[open]) { overflow: hidden; }
.form:has(:focus-visible) { outline: 1px solid var(--border-strong); }
```

`@scope` limits styles to a subtree with a donut hole, which is the platform's answer to CSS
Modules:

```css
@scope (.card) to (.card__content) { img { border-radius: var(--radius-md); } }
```

`:is()` and `:where()` group selectors; `:where()` contributes zero specificity, which makes it
right for resets and defaults.

## Color and theming

```css
:root { --accent: oklch(0.55 0.19 262); }

.btn {
  background: var(--accent);
  /* derive variants in place instead of maintaining five hex values */
  &:hover  { background: oklch(from var(--accent) calc(l - 0.05) c h); }
  &:active { background: oklch(from var(--accent) calc(l - 0.10) c h); }
}
.btn-subtle { background: color-mix(in oklch, var(--accent) 12%, var(--surface)); }
```

Theme by redefining tokens, never by re-declaring components. Define the light palette on bare
`:root`, redefine only what changes under `@media (prefers-color-scheme: dark)` guarded with
`:root:not([data-theme="light"])`, and again under `:root[data-theme="dark"]` so a manual toggle
wins in both directions. Set `color-scheme: light dark` so form controls and scrollbars follow.

## Components without JavaScript

A surprising amount no longer needs a library:

**Dialog** — `<dialog>` + `showModal()` gives focus trapping, focus return, Escape, and inert
background for free.

**Popover / dropdown / tooltip** — the `popover` attribute plus anchor positioning:

```html
<button popovertarget="menu" style="anchor-name: --menu-btn">Options</button>
<div id="menu" popover style="position-anchor: --menu-btn;
     position-area: bottom span-right; position-try-fallbacks: flip-block;">…</div>
```

Popover gives light-dismiss, Escape, and top-layer stacking. Anchor positioning is Limited —
wrap in `@supports` with an absolute-positioned fallback.

**Accordion** — `<details>`/`<summary>`, now animatable:

```css
details::details-content {
  block-size: 0; overflow: clip;
  transition: block-size var(--dur-normal) var(--ease-out), content-visibility var(--dur-normal) allow-discrete;
}
details[open]::details-content { block-size: auto; }
```

**Invoker commands** let a button drive a dialog or popover declaratively, no JS:

```html
<button commandfor="confirm" command="show-modal">Delete</button>
```

**Tabs, comboboxes, date pickers, drag-and-drop reordering** still need JavaScript or a library —
the keyboard model is beyond what CSS can express.

## Animation

```css
/* Entry animation for elements that appear, in pure CSS */
.toast {
  transition: opacity var(--dur-normal) var(--ease-out),
              transform var(--dur-normal) var(--ease-out),
              display var(--dur-normal) allow-discrete;
}
@starting-style { .toast { opacity: 0; transform: translateY(8px); } }
```

**View transitions** (same-document is Baseline):

```js
if (!document.startViewTransition) { update(); }
else { document.startViewTransition(() => update()); }
```

Give elements that persist across the transition a `view-transition-name` so they morph instead
of cross-fading. Cross-document transitions (`@view-transition { navigation: auto; }`) work in
Chromium and Safari only.

Only animate `transform`, `opacity`, and `filter`. Anything else forces layout or paint on every
frame. Always honor `prefers-reduced-motion`.

## The starter

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>…</title>
  <meta name="description" content="…">
  <meta name="color-scheme" content="light dark">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header>…</header>
  <main id="main">…</main>
  <footer>…</footer>
</body>
</html>
```

```css
@layer reset, tokens, base, components, utilities;

@layer reset {
  *, *::before, *::after { box-sizing: border-box; }
  * { margin: 0; }
  html { -webkit-text-size-adjust: 100%; }
  body { min-block-size: 100dvh; line-height: 1.5; -webkit-font-smoothing: antialiased; }
  img, picture, video, canvas, svg { display: block; max-inline-size: 100%; }
  input, button, textarea, select { font: inherit; color: inherit; }
  p, h1, h2, h3, h4 { overflow-wrap: break-word; }
  :target { scroll-margin-block-start: 5rem; }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
      animation-duration: .01ms !important; animation-iteration-count: 1 !important;
      transition-duration: .01ms !important; scroll-behavior: auto !important;
    }
  }
}

@layer base {
  /* tokens from visual-craft.md go in @layer tokens */
  body { background: var(--bg); color: var(--text); font-family: var(--font-sans); }
  h1, h2, h3 { text-wrap: balance; line-height: 1.15; letter-spacing: -0.02em; }
  p { text-wrap: pretty; }
  :focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }
  .skip { position: absolute; inset-inline-start: -100vw; }
  .skip:focus { inset-inline-start: var(--space-4); inset-block-start: var(--space-4); }
}
```

Progressive enhancement, briefly: server-render or ship real HTML, then enhance. A form should
submit without JS; a link should navigate without JS. This is not nostalgia — it is what makes
the page work on a flaky connection, during a bundle failure, and for a crawler.
