# Visual craft foundations — playbook
Type scales, spacing grids, color-token systems, elevation, iconography, borders, and density — the substrate every other screen archetype sits on. Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles
1. **Every numeric design value comes from a constrained scale, never an arbitrary pick** — spacing, type size, radius, and shadow values chosen ad hoc ("this looks about right at 21px") are what make a UI feel hand-wired instead of systemized. [Refactoring UI, 2023 summary]
2. **Color is assigned by role (semantic tokens), not by raw hex** — `surface`, `on-surface`, `primary-container` map to different literal values in light/dark; components that reference raw hex can't retheme and often break contrast when the mode flips. [Material 3, 2024]
3. **Hierarchy comes from weight, size, and color together, not size alone** — two or three font weights plus a muted-vs-primary text color do more disambiguating work than five font sizes. [Refactoring UI, 2023]
4. **8pt (or 4pt) base unit keeps every spacing/sizing decision divisible and crisp at @1x/@2x/@3x** — arbitrary values like 13px or 22px cause sub-pixel rendering and make dev handoff a negotiation instead of a lookup. [designsystems.com, 2023]
5. **Elevation encodes z-order meaning, not decoration** — a shadow should tell the user "this is above that" (modal over page, card hover over grid); shadows applied uniformly everywhere convey nothing. [Material 3 Elevation, 2024]
6. **Icons are a typeface, not individual illustrations** — one stroke weight, one corner style, one grid size across the whole icon set; mixing outline and filled styles in the same view reads as multiple people building the same app. [NN/g Icon Usability, 2024]
7. **Borders and dividers are a last resort for separation, not a default** — spacing and background-color contrast should do the separating first; a UI where every card/row/section has a 1px border is compensating for missing whitespace rhythm. [Refactoring UI, 2023]
8. **Density is a deliberate mode choice tied to task and audience, not an accident of cramped padding** — comfortable is the default for mixed/casual audiences, compact is an opt-in for power users scanning high-volume data. [Material Design 2/3, 2023–2024]

## Checkable criteria
- **[P0] Body text and UI labels meet 4.5:1 contrast against their background; large text (≥18.66px bold or ≥24px regular) meets 3:1** — verify with a contrast checker on the actual rendered hex pair, not the design-file swatch. [WCAG 2.2 SC 1.4.3, 2023]
- **[P0] Non-text UI components (icon buttons, input borders, focus rings, chart segments) meet 3:1 contrast against adjacent colors** — a borderless input on a near-white background that fails 3:1 is a fail even if body text passes. [WCAG 2.2 SC 1.4.11]
- **[P0] Every color used for meaning (error red, success green, warning amber) resolves to a real, distinct token in both light and dark mode** — inspect the DOM/CSS for the same semantic class in each mode; if dark mode's "error" text is indistinguishable from body text, fail.
- **[P1] All spacing values in a screen's computed styles (margin, padding, gap) are members of one arithmetic scale** (e.g., 4/8/12/16/24/32/48/64) — sample 8-10 elements' computed spacing; more than one off-scale value (e.g., 13px, 21px) is a fail.
- **[P1] Font sizes on screen belong to a bounded type scale of ≤6-8 steps** — sample headings, body, and captions; a screen using 11 distinct font-size values signals no scale exists.
- **[P1] Hierarchy is legible with color removed (grayscale test)** — desaturate the screenshot; if primary vs. secondary actions or heading vs. body become indistinguishable, weight/size alone weren't doing enough work.
- **[P1] Icon set is visually uniform: one stroke weight (±10%), one corner-radius style, consistent optical size** across every icon visible in a single screen — outline icons mixed with filled/glyph icons in the same nav or toolbar is a fail.
- **[P1] Elevation/shadow strength correlates with stated z-order** — a modal or popover has a visibly stronger shadow (larger blur/offset or higher M3 elevation level) than the base-layer cards behind it; equal or inverted shadow strength is a fail.
- **[P2] Dark mode is not merely inverted light mode** — surfaces at higher elevation are lighter (not darker), and no pure-black (#000) full-bleed background sits behind long text blocks (harsh/glare-prone). [Material 3 dark theme guidance]
- **[P2] Dividers/borders are used only where adjacent regions share the same background color** — a bordered card sitting on a differently-shaded background (double separation: border + fill contrast) is redundant and flagged.
- **[P2] Corner radius is consistent within a component family** (buttons all share one radius token, cards share another) — measure 3+ instances of the same component type; mismatched radii (e.g., 4px and 8px buttons on one screen) fail.
- **[P2] A stated density mode (comfortable/compact) is applied consistently within one view** — row height and internal padding shouldn't vary between rows of the same table/list without a user-triggered density toggle.
- **[P3] Focus rings/outlines use a token distinct from selection/hover states and are visible against every background the component can appear on.**
- **[P3] Shadow color is not pure black at full opacity** — a shadow tinted toward the surface's hue at low opacity (e.g., 10-20%) reads as soft/realistic; flat `#000` at high alpha reads as a default/unstyled box-shadow.

## Named patterns
- **Modular type scale (1.125-1.333 ratio)** → any product needing a small, predictable set of text sizes → pick a base (16px) and a ratio (e.g., Major Third 1.25), generate 6-8 steps, round to clean pixel values; used by nearly every modern design system (Tailwind's default scale, Material 3 type scale).
- **8pt spacing scale with a 4pt half-step** → general-purpose spacing/sizing → base tokens at 4/8/12/16/24/32/48/64/96; the 4pt half-step exists for icon padding and dense components where 8 is too coarse. [designsystems.com, 2023]
- **Three-tier semantic token architecture (reference → system → component)** → any product needing light/dark or multi-brand theming → raw palette values ("blue-500") feed system-role tokens ("primary", "on-primary", "surface") which feed component-specific tokens ("button-primary-bg"); only the middle layer changes between themes. [Material 3, 2024]
- **Tonal elevation (color-shift, not shadow) for dark surfaces** → dark-mode layering (dialogs, sheets, nav drawers over content) → each elevation level overlays the primary color at increasing low opacity onto the base dark surface, making higher layers visibly lighter instead of relying on shadows that don't read on black. [Material 3 Elevation]
- **Single-weight icon typeface (16/20/24px grid, 1.5-2px stroke)** → any product with more than ~10 icons → source one family (Lucide, Phosphor, SF Symbols, Material Symbols) and never hand-mix in a second family for "just one icon."
- **Border-as-fallback separation** → list/table rows or card grids where background contrast against the page is insufficient → use a hairline (1px, low-contrast token, e.g., 8-12% opacity of the text color) only after spacing and fill-contrast have been tried.
- **Two-tier density toggle (comfortable default, compact opt-in)** → data-dense views (tables, inbox lists, admin panels) → comfortable ships as default with generous row padding (~16px vertical); compact is a persisted user preference cutting padding roughly in half (~8px), never the reverse.
- **Elevation level ladder (0-5, Material 3 style)** → any layered UI (cards, app bars, dialogs, tooltips) → assign each layer a level (0 = flat, 1 = card, 3 = nav drawer/FAB, 5 = dialog/modal) and let shadow/tint strength scale monotonically with level, never skip or reuse a level for unrelated meaning.

## Anti-patterns & amateur tells
- Ten-plus distinct font sizes on one screen with no discernible scale (13px, 14.5px, 16px, 17px, 19px, 22px all present).
- Spacing values that don't share a common divisor — 13px, 18px, 27px gaps sitting next to each other signal "eyeballed," not systemized.
- Raw hex colors hardcoded in components instead of semantic tokens — dark mode built by literally inverting/darkening every light-mode color rather than remapping roles, producing muddy grays and blown-out saturated accents.
- Every card, row, input, and section wrapped in its own 1px border, creating a "grid of boxes" look with no breathing room.
- Icon set mixing outline and filled icons, or icons pulled from two different libraries with visibly different stroke weights, in the same toolbar or nav.
- Drop shadows applied uniformly to every element (buttons, cards, text, avatars) regardless of whether it's meant to feel "above" anything — the default-browser-shadow look.
- Pure black (#000000) shadows at high opacity, or default browser `box-shadow: 0 0 5px black` untouched from framework defaults.
- Dark mode that is light mode's colors run through a naive filter — text still low-contrast gray-on-gray, error red too saturated/glowing against black.
- Corner radii that don't match between sibling components (an 8px-radius button next to a 4px-radius input in the same form).
- Table/list rows with inconsistent heights within the same view because padding wasn't set on a shared component.

## Copy notes
Visual-foundations screens rarely have their own copy — the discipline is in labels for tokens/settings (e.g., a density toggle, a theme switcher) staying literal and scannable.
1. Good: "Compact" / "Comfortable" (density toggle labels) / Bad: "Cozy" / "Spacious" — the good pair are single unambiguous words used consistently across the industry (Material, Gmail, Notion); the bad pair invents new vocabulary the user has to learn.
2. Good: "Dark" / "Light" / "System" (theme setting) / Bad: "Night mode" / "Day mode" / "Auto-magic" — the good set matches OS-level conventions users already know; the bad set adds friction by renaming a solved concept.
3. Good: "Match system appearance" / Bad: "Sync with your vibe" — the good copy states the mechanism plainly; the bad copy is filler that doesn't tell the user what will actually happen to their screen.

## Mobile vs desktop deltas
- Mobile type scales typically compress the top end (desktop H1 36-48px shrinks to 24-28px on mobile) to avoid multi-line headline wrapping on narrow viewports; the ratio between steps should stay the same, only the base/cap shifts.
- Touch targets on mobile need ≥44×44pt (Apple HIG) / ≥48×48dp (Material) regardless of the visual icon size — a 16px icon can still sit inside a 44pt tap target via padding, which is invisible in a screenshot but must be checked in the DOM/accessibility tree.
- Density defaults differ by input mode: mobile defaults to comfortable/spacious (finger-precision constraints) while desktop data tables can default to compact for mouse-precision, keyboard-heavy power users.
- Elevation shadows read more clearly on desktop's larger, higher-contrast displays; mobile OLED screens with true blacks make tonal elevation (color-shift) more effective than shadow-only elevation, per Material 3's dark-mode guidance.
- Borders/dividers are used more heavily on mobile lists (single-column, limited spacing budget) while desktop can rely on wider gutters and card-grid backgrounds to separate content without hairlines.

## Sources
- [designsystems.com — Spacing, grids, and layouts](https://www.designsystems.com/space-grids-and-layouts/) (2023) — 8pt base-unit rationale, divisibility across @1x/@2x/@3x density, team handoff benefits.
- [Refactoring UI — book summary by S. Glavoie](https://www.sglavoie.com/posts/2023/09/09/book-summary-refactoring-ui/) (2023) — constrained spacing/type/shadow scales, hierarchy via weight+color not size alone, borders as last-resort separation.
- [Material Design 3 — Elevation](https://m3.material.io/styles/elevation/tokens) (2024) — elevation level tokens (0-5), tonal-overlay dark-mode elevation, shadow-vs-tint mechanics.
- [Material Design 3 — Understanding Layout: Density](https://m3.material.io/foundations/layout/understanding-layout/density) (2024) — density scale (default/comfortable/compact), row height/padding tradeoffs.
- [Material Design 2 — Applying Density](https://m2.material.io/design/layout/applying-density.html) (2023) — negative density scale steps, 52dp baseline row height, 56dp header row.
- [NN/g — Icon Usability](https://www.nngroup.com/articles/icon-usability/) (2024) — consistent stroke thickness/corner handling, 5-second recognizability rule, always pair icons with labels.
- [NN/g — Maintain Consistency and Adhere to Standards](https://www.nngroup.com/articles/consistency-and-standards/) (2024) — consistent iconography/imagery as a core usability heuristic.
- [W3C — Understanding SC 1.4.3 Contrast (Minimum)](https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html) (2023) — 4.5:1 normal text / 3:1 large text thresholds, large-text size definition.
- [WCAG 2.2 / testparty.ai — Color Contrast Requirements](https://testparty.ai/blog/color-contrast-requirements) (2025) — 3:1 non-text/UI-component contrast (SC 1.4.11) applied to borders, icons, focus indicators.
- [Josh Cusick — Exploring design tokens](https://joshcusick.substack.com/p/exploring-design-tokens) (2024) — reference/system/component three-tier token architecture, role-based (not literal) token naming for theming.
