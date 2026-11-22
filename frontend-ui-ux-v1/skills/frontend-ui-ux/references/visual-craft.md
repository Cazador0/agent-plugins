# Visual Craft: type, space, color, depth, motion

The concrete system. Read this when building or restyling anything, or when a critique reaches
the craft layer. Everything here is a default to depart from deliberately, not a rule to obey.

## Contents
- [The one idea that matters](#the-one-idea-that-matters)
- [Typography](#typography)
- [Space](#space)
- [Color](#color)
- [Depth and elevation](#depth-and-elevation)
- [Shape](#shape)
- [Motion](#motion)
- [Density](#density)
- [Iconography and imagery](#iconography-and-imagery)
- [Dark mode](#dark-mode)
- [Token starter](#token-starter)

## The one idea that matters

**A small set of values, reused everywhere.** Cohesion reads as quality far more than any
individual choice does. Six type sizes used consistently beat twenty sizes each individually
well-chosen. When something looks "off" and you cannot say why, the cause is almost always a
value that came from nowhere — a 13px, a 22px gap, a fourth grey.

Second idea: **hierarchy is contrast in any dimension.** Size, weight, color, space, and
position all encode importance. Beginners use size alone, which forces headings to grow until
the page looks like a poster. Weight and color are quieter and usually better.

## Typography

### Scale
Pick a ratio and generate; do not hand-pick sizes.

| Use | Ratio | Ramp (px) |
|---|---|---|
| Dense app / internal tool | 1.2 | 12, 13, 14, 16, 19, 23, 28 |
| General app | 1.25 | 12, 14, 16, 20, 25, 31, 39 |
| Marketing / editorial | 1.333 | 13, 14, 16, 21, 28, 37, 50 |

Clamp fluid sizes rather than stepping at breakpoints for display text:
`font-size: clamp(2rem, 1.2rem + 3vw, 3.5rem)`.

### Line height
Inverse to size. Body 1.5–1.6; subheads 1.3–1.4; display 1.05–1.15. Long-form reading takes
1.6–1.75. Tight display type is the fastest way to make a hero look designed rather than typed.

### Measure
45–75 characters for body copy (`max-width: 65ch`). Wider loses the return sweep; narrower
fragments. UI labels are exempt.

### Weight
Two or three weights, maximum. 400/500 for body and UI, 600/700 for emphasis. Avoid 300 for body
text — it fails on low-contrast backgrounds and looks thin on Windows. Prefer variable fonts and
set weight numerically.

### Tracking
Negative for display sizes (`-0.02em` at 32px+, `-0.03em` at 48px+); zero for body; slightly
positive for all-caps micro-labels (`0.04em`). Large type set at default tracking is one of the
most common tells of undesigned work.

### Numerals
`font-variant-numeric: tabular-nums` on anything in a column, a timer, or a table. Proportional
figures in a table make the eye re-scan every row.

### Font choice
- Fastest credible default: the system stack (`ui-sans-serif, system-ui, -apple-system,
  "Segoe UI", Roboto, sans-serif`). Zero bytes, native feel, no CLS.
- One family with a wide weight range beats two families. If you use two, pair by contrast, not
  similarity: a distinctive display face plus a workhorse UI face.
- Mono for code, IDs, hashes, and anything the user compares character by character.
- Self-host, subset, `font-display: swap`, and set a metric-matched fallback with
  `size-adjust`/`ascent-override` so the swap does not shift layout.

### Practical polish
- `text-wrap: balance` on headings (Baseline; goes widely available late 2026).
- `text-wrap: pretty` on paragraphs to kill orphans — Chrome/Safari only, degrades harmlessly.
- `hyphens: auto` for narrow columns of justified or long-word text.
- Never center more than about three lines.
- Cap text at ~65ch even inside wide containers.

## Space

### The scale
One 4px-based ramp, used for padding, gaps, and margins alike:

`4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128`

Anything not on the ramp is a bug unless you can name the reason (optical alignment, a border
compensating for a 1px offset).

### Proximity beats borders
Related things sit close; unrelated things sit far apart. If a group is legible from spacing
alone, the border around it is decoration and can go. Most "busy" interfaces are interfaces
where every group was boxed because the spacing was uniform. Space is the cheapest way to look
expensive.

### Rhythm
Vertical spacing should come from a handful of values, not from arbitrary margins per element.
Prefer `gap` on a flex/grid parent over margins on children — margins collapse, fight each
other, and leak across component boundaries. In a stack, one owner sets the spacing.

### Layout containers
- Reading content: 65–75ch.
- App content: 1200–1440px max, with 16–24px gutters on mobile and 32–48px on desktop.
- Dashboards can go full-bleed, but the *content columns* inside still need a max.

### Optical adjustments
Mathematical centering is not always visual centering. Icons with a visual weight bias, text
with descenders, and triangles all need a nudge. Trust the eye over the number.

## Color

### Roles, not names
Define semantic roles once; every component consumes roles. This is what makes theming and dark
mode tractable.

```
--bg              page background
--surface         cards, panels
--surface-raised  popovers, dropdowns, modals
--border          hairlines, dividers
--border-strong   input borders, focus targets
--text            primary text
--text-muted      secondary text, captions
--text-subtle     placeholders, disabled
--accent          primary action
--accent-fg       text on accent
--accent-subtle   accent-tinted background
--success / --warning / --danger  (+ -fg, -subtle for each)
--ring            focus ring
```

### Use OKLCH
`oklch(L C H)` is perceptually uniform: hold L and C, sweep H, and every hue reads at the same
apparent lightness. In HSL it does not — HSL yellow at 50% lightness is far brighter than HSL
blue at 50%, which is why hand-built HSL palettes look uneven. Generate ramps by stepping L on a
consistent curve. Baseline widely available since late 2025.

Relative color syntax makes variants trivial and keeps them in one place:
`--accent-hover: oklch(from var(--accent) calc(l - 0.05) c h);`

### The neutral ramp does the work
Ten to twelve steps of a slightly-tinted grey. Pure `#888` greys look dead; pulling a few points
of chroma toward the accent hue (a warm grey with an amber accent, a cool grey with a blue one)
makes the whole interface feel intentional. Never `#000` on `#fff` — the contrast is harsh and
smears on LCD. `oklch(0.20 0.01 260)` on `oklch(0.99 0.002 260)` is calmer and still exceeds 4.5:1.

### One accent
One accent color, used only for the primary action and for indicating selection or focus. The
moment a second color competes for "most important thing on screen," the hierarchy is gone. Use
neutrals, spacing, and weight for everything else. Semantic colors (success/warning/danger) are
not accents — they are status, and they should appear only when there is status.

### Color is never the only signal
Roughly 1 in 12 men has some form of color vision deficiency. Pair every color signal with text,
an icon, a pattern, or position. A red border alone does not communicate "invalid."

### Contrast targets
Body text 4.5:1. Large text (≥24px, or ≥19px bold) 3:1. Meaningful UI borders and icons 3:1.
Decorative separators are exempt. Check with `python scripts/ui_audit.py contrast "#fff" "#6b7280"`.

## Depth and elevation

Pick **one** language and stay in it:

- **Border-first (flat)** — hairline borders, background steps for grouping, shadows only on
  overlays. Reads modern and dense. Best for tools and dashboards.
- **Shadow-first (soft)** — layered soft shadows, few borders. Reads friendly and marketing-y.

Border *and* shadow *and* a background change on the same card is the classic tell of an
undecided design.

Shadows should be tinted with the surface hue, never pure black, and layered — a tight tight
shadow for contact plus a wide soft one for distance:

```css
--shadow-sm: 0 1px 2px oklch(0.2 0.02 260 / 0.06);
--shadow-md: 0 2px 4px oklch(0.2 0.02 260 / 0.06), 0 4px 12px oklch(0.2 0.02 260 / 0.08);
--shadow-lg: 0 4px 8px oklch(0.2 0.02 260 / 0.06), 0 12px 32px oklch(0.2 0.02 260 / 0.12);
```

Elevation should map to meaning: base < card < sticky header < dropdown < modal < toast. If two
things sit at the same z-level visually, they should behave the same way.

## Shape

Three radii plus full: `4 / 8 / 12 / 9999`. Match the product's voice — small radii read
technical and precise, large radii read friendly and consumer.

**Nested radius:** an inner element inside a padded container should use
`outer_radius − padding`. A 12px-radius card with 8px padding wants a 4px-radius child. Equal
inner and outer radii look wrong in a way people notice without diagnosing.

Border widths: 1px hairlines. 2px only for focus and selection. Use `0.5px`-equivalents via
color rather than sub-pixel widths — a lighter border reads thinner than a fractional one.

## Motion

Motion has one job: **explain what changed and where it came from.** Decorative motion is a tax
on every interaction after the first.

| Kind | Duration | Easing |
|---|---|---|
| Hover / focus / color | 100–150ms | `ease-out` |
| Small element enter | 150–200ms | `cubic-bezier(0.16, 1, 0.3, 1)` |
| Panel / drawer / modal | 200–300ms | `cubic-bezier(0.32, 0.72, 0, 1)` |
| Exit | 120–180ms | `ease-in` |
| Page / route transition | 250–400ms | `ease-in-out` |

Exits are faster than entrances — the user has already decided.

Rules that matter:
- Animate `transform` and `opacity`. Animating `width`, `height`, `top`, or `margin` forces
  layout on every frame and will drop below 60fps on mid-range hardware.
- Overlays should animate *from their trigger's direction* so the origin is legible.
- Nothing that blocks input. Never gate a click behind an animation finishing.
- Stagger lists by 20–40ms per item, and only for the first paint of ≤10 items.
- `@starting-style` + `transition-behavior: allow-discrete` lets you animate `display` and
  popover/dialog entrances in pure CSS (Baseline).
- Spring physics for anything drag-driven; time-based easing for everything else.

Always:
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

## Density

Three tiers, chosen by how often the user is on the screen:

| Tier | Row height | Body | Padding | Use |
|---|---|---|---|---|
| Comfortable | 48–56px | 16px | 16–24px | Consumer, marketing, onboarding, mobile |
| Default | 40–44px | 14–15px | 12–16px | Most app screens |
| Compact | 28–32px | 13px | 6–8px | Power tools, data grids, log views |

Compact only works with real support: keyboard navigation, tight alignment, tabular numerals,
and visible focus. Compact without those is just small.

## Iconography and imagery

- **One icon family**, one stroke weight, one optical size. Lucide, Phosphor, Radix Icons,
  Heroicons — pick one and never mix. Mixed families are instantly visible.
- 16px icons next to 14px text; 20px next to 16px. Match stroke weight to text weight.
- Icon-only buttons need `aria-label` and, usually, a tooltip. Icons alone are ambiguous for
  anything beyond a dozen universal glyphs.
- **Emoji are not icons.** They render differently per platform and read as unfinished.
- Images: always `width`/`height` or `aspect-ratio`, `loading="lazy"` below the fold,
  `fetchpriority="high"` on the LCP image, AVIF/WebP with `srcset`, and `object-fit: cover` with
  a considered `object-position`.

## Dark mode

Dark mode is a second design, not an inversion.

- Don't invert. Elevated surfaces get *lighter*, not darker — the light source metaphor flips.
- Background around `oklch(0.16–0.20)`, not `#000`. Pure black causes halation around light
  text on OLED and eliminates room for elevation steps.
- Reduce chroma on saturated colors by 10–20% and raise lightness; a color tuned for a white
  background vibrates on a dark one.
- Shadows barely work on dark backgrounds. Convey elevation with lighter surfaces and
  low-opacity white top borders instead.
- Text: `oklch(0.95)` rather than pure white, and drop body weight a step — type looks heavier
  on dark.
- Implement with tokens redefined under both `@media (prefers-color-scheme: dark)` and an
  explicit `[data-theme="dark"]` selector, so a manual toggle can win in either direction.
- Images and illustrations may need dark variants; a white-background PNG glows.

## Token starter

Drop-in, framework-agnostic. In Tailwind v4, put the same values inside `@theme`.

```css
:root {
  /* type */
  --font-sans: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --font-mono: ui-monospace, "SF Mono", "Cascadia Code", Menlo, monospace;
  --text-xs: 0.75rem;  --text-sm: 0.875rem; --text-base: 1rem;
  --text-lg: 1.125rem; --text-xl: 1.25rem;  --text-2xl: 1.5rem;
  --text-3xl: 1.875rem; --text-4xl: 2.25rem;

  /* space */
  --space-1: 0.25rem; --space-2: 0.5rem;  --space-3: 0.75rem; --space-4: 1rem;
  --space-5: 1.25rem; --space-6: 1.5rem;  --space-8: 2rem;    --space-10: 2.5rem;
  --space-12: 3rem;   --space-16: 4rem;   --space-20: 5rem;

  /* shape */
  --radius-sm: 0.25rem; --radius-md: 0.5rem; --radius-lg: 0.75rem; --radius-full: 9999px;

  /* motion */
  --dur-fast: 150ms; --dur-normal: 250ms;
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-in: cubic-bezier(0.4, 0, 1, 1);

  /* color roles — light */
  --bg: oklch(0.99 0.002 260);
  --surface: oklch(1 0 0);
  --surface-raised: oklch(1 0 0);
  --border: oklch(0.92 0.004 260);
  --border-strong: oklch(0.85 0.006 260);
  --text: oklch(0.22 0.01 260);
  --text-muted: oklch(0.52 0.012 260);
  --text-subtle: oklch(0.68 0.01 260);
  --accent: oklch(0.55 0.19 262);
  --accent-fg: oklch(0.99 0 0);
  --accent-subtle: oklch(0.96 0.02 262);
  --danger: oklch(0.55 0.20 27);
  --success: oklch(0.55 0.14 155);
  --warning: oklch(0.70 0.15 75);
  --ring: var(--accent);
}

:root:not([data-theme="light"]) { }
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: oklch(0.17 0.008 260);
    --surface: oklch(0.21 0.009 260);
    --surface-raised: oklch(0.25 0.010 260);
    --border: oklch(0.29 0.010 260);
    --border-strong: oklch(0.38 0.012 260);
    --text: oklch(0.95 0.004 260);
    --text-muted: oklch(0.72 0.010 260);
    --text-subtle: oklch(0.55 0.010 260);
    --accent: oklch(0.65 0.17 262);
    --accent-subtle: oklch(0.28 0.05 262);
  }
}
[data-theme="dark"] { /* repeat the dark block so the toggle wins */ }

*:focus-visible {
  outline: 2px solid var(--ring);
  outline-offset: 2px;
  border-radius: var(--radius-sm);
}
```
