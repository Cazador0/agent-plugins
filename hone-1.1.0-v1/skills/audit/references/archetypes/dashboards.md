# Dashboards & data-dense screens — playbook

Metrics dashboards, admin panels, analytics/reporting screens, data tables with
filters. Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles

- **F-pattern scanning drives placement.** Eye-tracking shows users spend
  ~80% of viewing time on the left half and top of the screen — the single
  most important KPI belongs top-left, not buried mid-grid (NN/g).
- **Preattentive attributes over decoration.** Length and 2D position (bars,
  lines, scatter) are read accurately in milliseconds; area and angle (pie,
  donut, gauge) are not — reserve the latter for "one number dominates
  everything else" moments only (NN/g).
- **Progressive disclosure beats one giant dashboard.** Show the top-level
  KPIs first; push segment/drill-down detail behind a click. Overwhelming a
  first-time viewer with every metric at once is why dashboards get
  abandoned (NN/g, IxDF).
- **A dashboard answers "how am I doing," not "here is all my data."** If a
  user can't state the one decision this screen supports, the layout has no
  organizing principle — expect a wall of equally-weighted cards.
- **Information scent must survive the click.** A filter, tab, or drill-down
  label has to predict what's behind it — specific labels ("Filter by
  region") cut navigation time 30-50% vs generic ones ("Filters") (NN/g
  information-scent research).
- **Loading and empty are designed states, not defaults.** A blank dashboard
  or a spinner with no context reads as broken; both need explicit,
  context-specific messaging (NN/g).
- **Tables for comparison, cards for triage.** Tables let users compare many
  rows on shared columns; cards suit heterogeneous, glanceable items where
  ranking across a shared axis isn't the point — picking the wrong one is a
  structural (not stylistic) mistake.
- **Every chart earns its pixels.** If removing a chart changes no decision,
  it's decoration — functional minimalism is a stated best practice for
  dashboards specifically (unlike marketing pages, where decoration has a
  job).

## Checkable criteria

**Hierarchy & layout**
- [P1] The single most important metric is in the top-left quadrant or is
  visually ≥1.5× the size/weight of any other metric on first view.
- [P2] No more than 5-9 top-level KPI tiles are visible without scrolling or
  expanding — count them; more than that has no organizing hierarchy (Miller
  chunking).
- [P1] Metric tiles/cards align to a shared grid — edges line up across rows
  and columns; measure on the screenshot.
- [P2] Related metrics (same category/time period) are visually grouped
  (shared card, background, or divider) — not just placed near each other by
  accident.

**Chart & data choice**
- [P1] No pie/donut chart is used to compare more than 2-3 categories, and
  none is used where a bar chart would let users compare values more
  precisely (NN/g preattentive-attributes finding).
- [P2] No 3D chart styling (3D bars, 3D pies) anywhere — distorts value
  perception and is a dated-tool tell.
- [P2] Every chart has an axis label, unit, or legend — a bare unlabeled
  chart is a finding regardless of how good it looks.
- [P3] Color is not the sole encoding for a categorical distinction relevant
  to color-blind users (~4.5% of users) — check for a second cue (icon,
  pattern, label).
- [P1] Every KPI number has a comparison point (vs. last period, vs. target,
  trend arrow/sparkline) — a bare number with no context is not
  interpretable and is a finding.

**Table vs card fit**
- [P2] If the data has ≥5 comparable columns per item (price, status, date,
  owner...), it's rendered as a table, not a card grid — cards for that
  shape force N clicks to compare N items.
- [P2] If items are heterogeneous (mixed content types, no shared columns),
  it's rendered as cards, not a table forcing empty cells.
- [P1] Tables >15 rows are paginated, virtualized, or lazy-loaded — an
  unbounded table render is a finding on both craft and performance grounds.
- [P2] Table headers stay pinned/sticky on scroll for tables taller than one
  viewport.

**Filters & date pickers**
- [P2] Visible filter option lists longer than 4-8 items are truncated with
  a "show more" rather than dumped in full (Baymard: 32% of sites mishandle
  long filter lists).
- [P1] Active filters are shown as visible, removable chips/pills near the
  results — not hidden inside a closed panel with no indication anything is
  applied.
- [P2] A date-range picker offers named presets (Today / 7d / 30d / This
  quarter / Custom) rather than forcing manual start+end entry for common
  ranges.
- [P1] Applying a filter updates the results (or shows a clear "Apply"
  action) within 1s or shows a loading state — silent, indefinite waits are
  a finding.
- [P3] Clearing filters is a single one-click action ("Clear all"), not
  per-filter only.

**Loading, empty, and error states**
(General state criteria live in states.md — the home file; the rows below are
the dashboard-specific applications.)
- [P0] First paint shows skeleton placeholders or a labeled loading state
  for any fetch >1s — a blank white screen with no feedback is a P0 (reads
  as broken, not loading).
- [P1] An empty dashboard (new account, zero data) shows an explanatory
  message + a specific next action ("Connect your first data source"), not
  a bare "No data" or a silently empty grid (NN/g empty-state guidelines).
- [P1] A zero-results filtered state ("no rows match your filters") is
  visually distinct from a true empty/new-account state and offers "clear
  filters" as the recovery action.
- [P2] Charts that failed to load show an inline error + retry, not a
  permanently blank card indistinguishable from "no data."

**Density & responsiveness**
- [P2] Dense/compact and comfortable row-height table modes exist for tables
  with >8 columns, or the table scrolls horizontally without breaking layout.
- [P3] Numeric columns are right-aligned and use tabular/monospaced figures
  so digits line up for scanning.

## Named patterns

- **Hero metric + supporting grid** — when one number is the north-star
  metric (MRR, DAU). Large hero card top-left (2-3× size of neighbors) with a
  trend line/sparkline inline; 4-8 secondary metric tiles below/beside it in
  a uniform grid.
- **Overview → drill-down** — when the audience ranges from execs to
  analysts. Top-level page = 5-9 KPI tiles with sparklines only; clicking any
  tile navigates to (or expands into) a detail view with full charts,
  filters, and tables for that metric.
- **Command bar filter row** — when a table/chart set needs 2-5 filter
  dimensions. Single horizontal row above the content: search, 2-3 dropdown
  filters, date-range picker, right-aligned "Clear"/export — filters never
  float unattached above unrelated content.
- **Segmented control tabs for time grain** — when a chart supports multiple
  time windows. Day/Week/Month/Quarter as a segmented control directly above
  the chart it controls, not a global setting affecting the whole page
  invisibly.
- **Card grid for heterogeneous entities** — when items differ in shape
  (projects, campaigns, integrations). Uniform card template (title, status
  badge, 1-2 key stats, action) in a responsive grid; status conveyed by
  badge/icon+text, not color alone.
- **Data table with row actions** — when items share columns and users
  compare/sort/bulk-act. Sortable column headers, sticky header on scroll,
  row-hover reveals actions (not always-visible icon clutter), checkbox
  column for bulk select appears only when a row is checked.
- **Skeleton-then-stagger load** — critical KPIs render first from cache or a
  fast summary endpoint; secondary charts and tables stream in after,
  each replacing its own skeleton independently rather than blocking on one
  big spinner.

## Anti-patterns & amateur tells

- Every metric tile is the exact same visual weight — no hierarchy, so
  nothing tells the eye where to look first.
- A wall of small numbers with no trend, comparison, sparkline, or unit —
  "1,204" alone answers nothing.
- Pie charts for 6+ categories, or 3D bar/pie charts — reads as a 2010s BI
  tool, not a real product.
- Filter panel with 20 checkboxes fully expanded by default, no grouping, no
  search-within-filter.
- A "Loading..." spinner with zero skeleton structure sitting for >3s with no
  fallback or timeout message.
- Empty dashboard on first login with nothing but a headline and
  whitespace — no CTA, no sample data, no explanation.
- Mismatched icon sets or ad-hoc emoji standing in for status icons next to
  a real icon set (carries over from the base rubric — extra visible on
  status columns in dense tables).
- A date picker that requires typing exact dates with no calendar affordance
  and no presets.
- Charts with unlabeled axes, no legend, and no units — looks generated, not
  designed.
- Numbers with inconsistent decimal precision/formatting across the same
  screen (1,204.5 next to 89 next to 3.00000).
- Table with unbounded rows and no pagination/virtualization — scrolls for
  ages, no row count shown anywhere.

## Copy notes

The words on a dashboard must (1) label what a number *is* including its
unit/period, (2) explain *why* something is empty/loading/zero, and (3) name
the *next action* precisely enough that the label alone predicts the
destination.

- Good: "Revenue (last 30 days)" · Bad: "Revenue" — no period means the
  number is unfalsifiable; a viewer can't tell if it's today, all-time, or
  this quarter.
- Good: "No campaigns match these filters — Clear filters" · Bad: "No
  results" — the bad version doesn't distinguish "you filtered too hard"
  from "you have zero data," so users don't know whether to act.
- Good: "Filter by region, plan, and signup date" · Bad: "Filters" — the
  specific version lets users predict what's behind the click and reduces
  hesitation to open it (NN/g information-scent finding, 30-50% faster
  navigation with specific labels).

## Mobile vs desktop deltas

- Desktop can sustain a multi-column KPI grid (3-4 across); mobile collapses
  to one metric per row or a horizontally-swipeable tile carousel — stacking
  4+ columns into a squeezed mobile grid is a finding.
- Tables on mobile either become card-per-row (label: value stacked pairs) or
  scroll horizontally with a frozen first column (identifier) — a table
  shrunk to unreadable font size to fit is a finding.
- Filters collapse to a single "Filters" sheet/modal on mobile rather than an
  inline row; the trigger must show an active-filter count badge.
- Date pickers go full-screen or bottom-sheet on mobile rather than a small
  popover calendar that's hard to tap accurately.
- Charts on mobile default to fewer simultaneous series/data points and
  larger tap targets on data points/legend items (≥44×44pt) than desktop
  hover targets need.

## Sources

- [Dashboards: Making Charts and Graphs Easier to Understand](https://www.nngroup.com/articles/dashboards-preattentive/) — NN/g, retrieved 2026-07-07: preattentive attributes (length/position > area/angle), pie/donut/gauge/3D chart cautions, color-blindness (~4.5%) note.
- [Designing Empty States in Complex Applications: 3 Guidelines](https://www.nngroup.com/articles/empty-state-interface-design/) — NN/g, retrieved 2026-07-07: communicate system status, provide learning cues, offer direct pathways for empty states.
- [Skeleton Screens 101](https://www.nngroup.com/articles/skeleton-screens/) — NN/g, referenced via search 2026-07-07: skeletons reduce perceived load cognitive burden for full-page loads; skip for <1s loads.
- [Information Scent: How Users Decide Where to Go Next](https://www.nngroup.com/articles/information-scent/) — NN/g, retrieved 2026-07-07: specific labels vs generic labels materially change navigation confidence/speed.
- [75 "Date Picker" Design Examples](https://baymard.com/ecommerce-design-examples/date-picker) and associated filter research — Baymard Institute, retrieved 2026-07-07: 32% of sites mishandle long filter lists; truncate at 4-8 options with "show more."
- F-pattern eye-tracking scanning behavior — NN/g research, cited via aggregated 2025 dashboard-design summaries, retrieved 2026-07-07: users spend ~80% of time on left half/top of screen, informing top-left KPI placement.
- Progressive disclosure for dashboard filters/detail layers — IxDF ("What is Progressive Disclosure?", updated 2026) and Lollypop Design ("The Power of Progressive Disclosure in SaaS UX Design", 2025), retrieved 2026-07-07: show essentials first, gate advanced options behind "More filters."
