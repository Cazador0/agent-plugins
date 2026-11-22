# App shells & navigation — playbook

Tab bars vs sidebars vs top-nav, IA, mobile/desktop nav models, breadcrumbs,
search placement, item-count limits, active-state clarity. Compiled 2026-07-07
from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles

- **The shell is chosen by content depth, not taste**: flat, ≤5-section apps
  fit a tab bar/nav bar; deep or growing IA needs a sidebar — horizontal nav
  doesn't scale with product complexity, vertical sidebars do (Navbar
  Gallery/Lollypop teardowns, 2025).
- **Never hide primary navigation**: hiding it behind a hamburger cuts
  discoverability roughly in half and increases task time — visible nav beats
  hidden nav on every usability metric NN/g has measured (NN/g, "Hamburger
  Menus and Hidden Navigation Hurt UX Metrics").
- **One destination = one tab/item, always visible**: tabs that appear/disappear
  based on state make the app feel unstable (Apple HIG, Tab Bars, 2025).
- **Fewer top-level destinations beats more**: complexity added by each nav
  item makes everything else harder to find (Apple HIG; Material 3 Navigation
  Bar guidelines cap at 5).
- **"More" is an IA failure, not a feature**: a catch-all tab is usually a sign
  the structure needs rethinking, not a wider tab bar (Setproduct, "Tab UI
  design rules," 2024).
- **Users bring expectations from every other app they use (Jakob's Law)**:
  matching platform convention (bottom tabs on iOS/Android, left sidebar on
  desktop SaaS) removes a whole category of confusion for free.
- **The user must always know where they are**: 66% of sites fail to highlight
  current navigation scope — this is the single most common navigation defect
  Baymard finds (Baymard Institute, "Highlight the User's Current Scope").
- **Search location signals its scope**: global search lives in the shell
  (top bar/header), scoped search lives inside the section it searches —
  conflating the two makes users search the wrong corpus.

## Checkable criteria

P0 = broken/unusable, P1 = clear defect, P2 = polish gap, P3 = nit.

- **[P0]** At the smallest supported viewport (375–390px wide), every
  top-level nav item is reachable without horizontal scroll or clipping —
  screenshot the shell and count visible items vs items in code/DOM.
- **[P0]** Exactly one nav item shows an active/selected state at any time;
  never zero, never more than one — check current-route screenshot.
- **[P1]** Mobile tab bar has ≤5 destinations; sidebar (desktop) has no upper
  visual limit but groups >7 flat items into labeled sections (Miller's Law) —
  count top-level entries.
- **[P1]** Active tab/item is distinguishable by ≥2 independent visual signals
  (e.g., fill+color, not color alone) — verify a grayscale screenshot still
  shows which item is active; color-only active state is a finding (WCAG
  1.4.1, non-text contrast).
- **[P1]** Tap targets in the nav shell are ≥44×44pt (iOS) / ≥48×48dp
  (Material) with visible gaps — measure item height/width in the screenshot.
- **[P1]** No nav item is emoji-as-icon while siblings use a real icon set —
  mixed icon language in the shell is an instant unfinished-scaffold tell.
- **[P1]** If a hamburger/overflow menu is used on mobile in place of visible
  tabs, there is a documented reason (content genuinely >7 unrelated
  sections, or a marketing site not an app-shell) — otherwise it's a finding
  per NN/g's hidden-nav research.
- **[P2]** Breadcrumbs (when present) show the full hierarchy path on desktop;
  on mobile they may truncate to parent+current but never drop straight to
  "Home > Current" for a ≥3-level-deep page without an ellipsis affordance
  (Baymard, mobile breadcrumb research).
- **[P2]** Sidebar/rail has a persistent collapse/expand control, and the
  collapsed state still exposes item identity via icon + tooltip on hover,
  not icon-only guessing.
- **[P2]** Global search (if present) sits in the shell header/top bar and is
  reachable from every screen with one tap/click, not buried in a submenu.
- **[P2]** Nav labels are 1–2 words, sentence case or title case consistently
  across all items — no mixed casing within one nav.
- **[P3]** Icon + label pairing is consistent shell-wide: either all items
  have both, or all items have icon-only with tooltip — never a mix.
- **[P3]** Nav scroll position/expanded-group state persists across a
  navigation-and-back round trip (state loss on return is a common bug tell).

## Named patterns

- **Bottom tab bar** → flat consumer/mobile apps, 3–5 core destinations,
  each independently important → fixed bottom bar, filled icon + label for
  active, outlined for inactive (Material 3); persists across all screens in
  that destination's stack.
- **Left sidebar (fixed)** → desktop SaaS/dashboard with deep or growing IA
  → full-height left rail, logo/workspace switcher top, primary nav middle,
  account/settings pinned bottom; expands to show labels, collapses to icons
  with hover tooltips (Linear, Notion, HubSpot pattern per 2025 teardowns).
- **Navigation rail** → tablet/mid-width (600–839dp) transitional layout →
  same items as the mobile bar or desktop sidebar but vertical + icon-first,
  never run simultaneously with a bottom bar or full sidebar (Material 3).
- **Top nav bar** → marketing sites and shallow ≤5-page apps with no nested
  hierarchy → horizontal links in the header, active state as underline or
  weight change; do not use for apps expected to grow past ~7 sections.
- **Hierarchical tree sidebar** → content that nests arbitrarily deep (docs,
  wikis, file systems) → expandable/collapsible tree nodes, indentation shows
  depth, current-page node highlighted and auto-expanded on load (Notion
  pattern).
- **Flat task-oriented sidebar** → project/workspace tools where items are
  siblings not children → single-level list grouped by category headers, no
  nesting (Linear pattern).
- **Breadcrumb trail** → any screen reached through ≥3 levels of hierarchy
  (category > subcategory > item) → history+hierarchy hybrid: shows the path
  AND preserves filter/scroll state on back-navigation (Baymard's
  best-performing pattern).
- **Command palette / global search** → power-user tools with large flat
  content spaces → invoked by a persistent search affordance in the shell
  header or a keyboard shortcut (⌘K), never hidden behind a settings menu.

## Anti-patterns & amateur tells

- Hamburger menu as the *only* nav on an app with ≤5 sections that would fit
  a visible tab bar — reads as an unstyled default, not a considered choice.
- A tab bar with 6+ items crammed to fit, causing label truncation or
  icon-only fallback that wasn't the original design.
- "More" tab as a dumping ground for anything that didn't fit — the #1 sign
  the IA wasn't planned before the shell was built.
- Active state indicated by color alone (especially a subtle color shift)
  with no secondary signal — fails at a glance and fails contrast checks.
- Sidebar and bottom tab bar both present and both showing overlapping
  destinations — Material 3 explicitly bans running rail/bar simultaneously.
- Breadcrumbs that repeat the page title as the last crumb with nothing
  actionable above it (a single-crumb "breadcrumb" is not one).
- Nav items that reorder or appear/disappear depending on app state — breaks
  muscle memory and Apple HIG explicitly warns against it.
- Icon-only nav with no labels and no tooltips, forcing users to guess
  (common in v0/AI-scaffolded shells that copy an icon set without a legend).
- Search box sitting inside a specific list view rather than the shell chrome
  — reads like it was bolted on for one feature, not designed as global.
- Logo/home affordance not clickable back to the app root — breaks the one
  universal web convention every user assumes works.

## Copy notes

Nav labels must name the destination's *content*, not the mechanism, and stay
short enough to never truncate at the smallest supported width.

- Good: "Projects" / Bad: "My Stuff" — names what's inside, not a vague
  possessive that could mean anything.
- Good: "Settings" / Bad: "Manage" — a verb alone doesn't say what's managed;
  users scan nav labels as nouns naming a place, not actions.
- Good: "Inbox (3)" for a badge-worthy unread count / Bad: "New!" — a
  qualitative label doesn't help users decide whether to interrupt their task,
  a count does.

## Mobile vs desktop deltas

- Mobile: bottom tab bar, ≤5 items, thumb-reachable (bottom third), full-width
  equal-spaced targets. Desktop: left sidebar, no hard item cap but grouped
  past 7, mouse-reachable anywhere, collapsible for content width.
- Mobile: breadcrumbs truncate or are dropped in favor of a back button +
  screen title; desktop: full breadcrumb trail is standard and expected
  (Baymard mobile-breadcrumb research).
- Mobile: search is a dedicated tab or a persistent icon in the top bar that
  expands full-screen; desktop: search is an inline field in the shell header,
  often with a visible keyboard-shortcut hint (⌘K).
- Mobile: secondary/overflow items collapse into a profile or "more" sheet
  only after the primary 5 are exhausted; desktop: secondary items live as
  a visually de-emphasized lower group in the same sidebar, no separate sheet
  needed.
- Mobile: nav rail/tablet layout is a *transitional* state (600–839dp) — don't
  design it as a permanent target; it exists to bridge phone↔desktop.

## Sources

- [NN/g — Hamburger Menus and Hidden Navigation Hurt UX Metrics](https://www.nngroup.com/articles/hamburger-menus/) (retrieved 2026-07-07) — hidden nav roughly halves discoverability and increases task time; core justification for visible-nav-by-default.
- [NN/g — Basic Patterns for Mobile Navigation: A Primer](https://www.nngroup.com/articles/mobile-navigation-patterns/) (retrieved 2026-07-07) — mobile nav must be discoverable, accessible, low screen-space.
- [Apple HIG — Tab Bars](https://developer.apple.com/design/human-interface-guidelines/tab-bars) (retrieved 2026-07-07) — 3–5 tabs on iOS, tabs must stay visible/stable even when content unavailable.
- [Material Design 3 — Navigation bar guidelines](https://m3.material.io/components/navigation-bar/guidelines) (retrieved 2026-07-07) — 3–5 destinations for nav bar; >5 use a different pattern.
- [Material Design 3 — Navigation rail guidelines](https://m3.material.io/components/navigation-rail/guidelines) (retrieved 2026-07-07) — rail for 600–839dp mid-size, 3–7 destinations, never simultaneous with a nav bar.
- [Baymard Institute — Highlight the User's Current Scope in Main Navigation](https://baymard.com/blog/highlight-users-navigation-scope) (retrieved 2026-07-07) — 66% of sites fail to show current nav scope; the most common navigation defect Baymard documents.
- [Setproduct — Tab UI design rules: When tabs work and when they fail](https://www.setproduct.com/blog/tabs-ui-design) (retrieved 2026-07-07) — practical mobile tab ceiling of 4–5; "More" tab as an IA-failure signal.
- [Navbar Gallery / Lollypop — SaaS sidebar navigation pattern teardowns](https://www.navbar.gallery/blog/best-side-bar-navigation-menu-design-examples) (retrieved 2026-07-07) — collapsible sidebar as dominant 2025–2026 SaaS pattern (Notion tree model vs Linear flat model); horizontal nav doesn't scale with product complexity.
- [WCAG 2.2 — 1.4.1 Use of Color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) — active nav state must not rely on color alone (used as basis for the ≥2-signal active-state criterion; general WCAG knowledge, not separately fetched this session).
