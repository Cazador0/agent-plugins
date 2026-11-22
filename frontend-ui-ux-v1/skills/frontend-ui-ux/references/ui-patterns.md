# UI Pattern Catalog

Selection criteria and failure modes for the recurring structural decisions. The point of a
pattern catalog is not the list — it is knowing *when each one breaks*, because that is what
turns a menu of options into a decision.

## Contents
- [Navigation](#navigation)
- [Disclosure: where does detail open](#disclosure-where-does-detail-open)
- [Data display](#data-display)
- [Selection and input](#selection-and-input)
- [Actions and commands](#actions-and-commands)
- [Feedback](#feedback)
- [Layout](#layout)
- [Search and filter](#search-and-filter)
- [Loading strategies](#loading-strategies)

## Navigation

| Pattern | Use when | Breaks when |
|---|---|---|
| Top bar | ≤7 destinations, marketing or shallow apps | Deep hierarchy; runs out of room by ~7 items |
| Sidebar | 7–20 destinations, app with sections | Mobile (needs a drawer); >20 items needs grouping + collapse |
| Sidebar + top bar | Sections in the sidebar, account/global in the top | Both compete for "where am I" — top bar must be thin and global-only |
| Tabs | 2–6 peer views of the *same object* | Used for unrelated destinations; not linkable if not URL-backed |
| Bottom nav (mobile) | 3–5 top-level destinations, thumb reach | >5 items; desktop |
| Command palette (⌘K) | Power users, many actions, an escape hatch | As the *only* path — it is discoverable only to those who know it exists |
| Breadcrumbs | Genuine hierarchy ≥3 deep | Flat structures, where they are noise |

Rules that hold across all of them: the current location is always visibly marked; nav is
identical on every page (moving items destroys the spatial memory people build); every
destination has a URL; nothing important lives only behind a hover.

## Disclosure: where does detail open

This is the highest-leverage UI decision in most apps and the one most often made by reflex.

| Pattern | Use when | Breaks when |
|---|---|---|
| **Navigate to a page** | Detail is substantial, deep-linkable, or the user will stay a while | Losing list context is expensive |
| **Slide-over / drawer** | Editing one item while keeping the list visible; medium detail | Deep nested flows; below 640px (switch to a full sheet) |
| **Modal** | A short, focused, interrupting decision — confirm, single-field, destructive | Anything with its own sub-flows; anything where the user needs the underlying data; anything long enough to scroll |
| **Inline expand** | Small supplementary detail, comparing several at once | Long content pushing everything below it off-screen |
| **Popover** | Tiny contextual detail or a small menu | Anything requiring more than a couple of interactions |
| **Split view (master–detail)** | High-frequency review of many items — mail, tickets, logs | Narrow screens; detail heavier than the list |

Modals are overused. Before reaching for one, ask what the user loses by not seeing the page
behind it. If they need that context, a modal is the wrong container. If you do use one: it
traps focus, Escape closes it, focus returns to the trigger, the backdrop click is a close only
when nothing is unsaved, and nested modals are always a redesign signal.

## Data display

| Pattern | Use when | Breaks when |
|---|---|---|
| Table | Comparing across many attributes; scanning columns | Mobile; >8 columns without column control |
| Card grid | Visual items; ≤4 attributes each | Comparison matters — cards make aligned scanning impossible |
| List | One-dimensional sequence, a title plus a little metadata | Multi-attribute comparison |
| Definition list / key-value | Single-record detail views | More than ~15 pairs without grouping |
| Timeline | Event sequences where order carries meaning | Non-chronological data |
| Tree | Genuine nesting, filesystem-like | >3 levels; flat data made to look hierarchical |
| Kanban | Items moving through discrete states | Many states; large volumes; when order within a column is meaningless |

Table craft, because tables are where most data UI fails:
- Left-align text, **right-align numbers**, and use `tabular-nums`.
- Sticky header, and sticky first column when horizontally scrollable.
- Row height by density tier, not by content.
- Row hover, and a visibly distinct selected state.
- Row actions in a trailing column or a `⋯` menu — not on hover only, which is invisible on
  touch and to keyboard users.
- Sort state announced, not just an arrow glyph.
- Give the empty and loading states the same column layout so nothing shifts.
- Mobile: transpose each row into a stacked card, or pick 2–3 columns and hide the rest behind
  detail — never a horizontally scrolling table as the only mobile answer.

## Selection and input

Choose by option count and mutual exclusivity — this is nearly deterministic:

| Options | Single choice | Multiple choice |
|---|---|---|
| 2 | Toggle / switch (if instant), radio pair (if part of a form) | Checkbox |
| 3–5 | Radio group, or segmented control if the options are short | Checkbox group |
| 6–15 | Select | Multi-select with chips |
| 15+ | Combobox with type-ahead | Combobox multi-select |
| Unbounded | Autocomplete against a data source | Token/tag input |

- **Switch** = takes effect immediately. **Checkbox** = takes effect on submit. Using a switch
  inside a form with a Save button is a lie about when the change happens.
- Segmented controls need short, parallel labels and ≤5 options.
- Native `<select>` is genuinely better on mobile. Only build a custom one when you need
  multi-select, search, rich rows, or grouping — and then use a real headless primitive
  (Radix/Base UI/React Aria), because keyboard and screen-reader behavior for a listbox is
  substantial and easy to get subtly wrong.
- Date input: native `type="date"` for a birthdate, a picker for a range in a booking flow, plain
  text with parsing for power users.

## Actions and commands

Hierarchy per screen: **one** primary action (filled), some secondary (outline or ghost),
tertiary (text link), destructive (danger, and never adjacent to the primary). Two filled buttons
side by side means the hierarchy has not been decided.

- Button labels are verbs describing the outcome: "Save changes", "Delete project", not "OK" /
  "Submit" / "Yes".
- Destructive confirmations restate the object by name; require typing the name only when the
  action is irreversible *and* high-value. Prefer undo over confirm wherever the action can be
  reversed — a 5-second undo toast is less friction and fewer errors than a dialog.
- Async buttons: disable, swap the label for a spinner *plus* text, keep the width fixed so
  nothing jumps.
- Bulk actions appear in a bar when a selection exists, state the count ("Delete 12 items"), and
  offer "select all matching filter" separately from "select all on page."
- Right-click context menus are an accelerator, never the only path.

## Feedback

| Mechanism | For |
|---|---|
| Inline validation | Field-level errors, on blur, cleared on correcting input |
| Inline banner | Page-level state that persists — expired trial, degraded service |
| Toast | Transient confirmation of something the user just did |
| Modal alert | Something requiring a decision before proceeding |
| Progress | Anything over ~1s; determinate if you can compute it |
| Empty state | No data yet, or a filter matched nothing — different copy, different action |

Toasts are for confirmation, not errors that need action — they vanish, and a vanished error is
a lost error. Never validate a field on every keystroke before first blur; do re-validate on
keystroke once the field has already errored, so the user sees it clear. Error copy names what
happened and what to do: "Card declined — try another card or contact your bank," not "Error."

## Layout

- **Grid** for two-dimensional relationships, **flex** for one-dimensional flow. `subgrid` lets
  card internals align across a grid, which is the fix for ragged card content.
- **Container queries over media queries** for components. A component should respond to its
  container, not the viewport, or it cannot be reused in a sidebar and a main column.
- Intrinsic sizing beats breakpoints: `grid-template-columns: repeat(auto-fit, minmax(280px, 1fr))`
  handles more cases than three media queries.
- Sticky headers cost vertical space — worth it on long scrolling content, not on short pages.
- Reserve space for anything that arrives late. Layout shift after load is a defect, and CLS
  measures it.
- Test at 320px. It is still the narrowest real device width and the fastest way to find broken
  layouts.

## Search and filter

- Search inside a known dataset: filter as you type, debounced ~200–300ms.
- Search across a large corpus: submit on Enter, show a results page, keep the query in the URL.
- Filters belong in the URL. A filtered view that cannot be shared or bookmarked is broken.
- Show applied filters as removable chips with a "Clear all". Users routinely forget a filter is
  on and conclude the data is missing.
- Zero results is a designed state: echo the query, suggest a correction, offer to clear filters.

## Loading strategies

| Wait | Show |
|---|---|
| <100ms | Nothing — a flashed spinner is worse than the wait |
| 100ms–1s | Skeleton matching the final layout |
| 1–10s | Skeleton or determinate progress, with what is happening |
| >10s | Progress with an estimate, and let the user leave and be notified |

Skeletons beat spinners because they communicate structure and prevent shift. Make them match
the real layout — a generic grey block that resolves into a different shape is its own kind of
jank. Optimistic updates for actions that nearly always succeed (like, favorite, reorder), with
a clear rollback and message on failure. Never optimistically confirm money movement.
