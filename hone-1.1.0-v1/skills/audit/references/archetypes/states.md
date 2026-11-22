# In-between states — playbook
Empty, loading, error, success, and offline states — the moments between "nothing" and "the real UI." Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles
1. **Every state must answer "what's happening right now?"** — a blank screen reads as broken, not empty; NN/g found unlabeled blank space causes users to assume the system failed. [NN/g 2024]
2. **First-use, cleared, and error-empty are three different states, not one "empty" template** — first-use teaches, cleared confirms intent, error-empty explains and offers recovery.
3. **Skeletons beat spinners for perceived speed on structured content** — same load time, but skeletons cut perceived wait because they set a shape expectation before content lands. [NN/g 2024]
4. **Below ~1s, show nothing; a flashed skeleton/spinner reads as jank**, not helpfulness — instant response needs no loading affordance at all. [NN/g / Apple HIG]
5. **Error messages must name the field, the reason, and the fix** — "invalid input" forces the user to debug your form for you; adaptive, specific messages don't. [Baymard 2023]
6. **Success needs a visible artifact, not just an implication** — if the only evidence of success is the modal closing, users re-click to check.
7. **Offline is a mode, not an error** — tell the user what still works, not just what broke. [Material Design]
8. **Recovery path > apology copy** — an error state without a next action (retry, undo, contact) is a dead end regardless of how polite the copy is.

## Checkable criteria
- **[P0] No state is a blank white/gray screen with zero text or icon** — every empty/loading/error/offline state has at least one line of copy or a visible affordance.
- **[P0] Loading states that exceed ~1s show a progress affordance** (skeleton, spinner, or progress bar) — check via network throttling or DOM inspection for a loading node between request start and content paint.
- **[P0] Error states include a specific cause and at least one recovery action** (retry button, edit-field link, contact/support link) — generic "Something went wrong" with no button is a fail.
- **[P1] First-use empty states differ in copy/CTA from cleared/filtered empty states** — e.g., "Create your first project" vs. "No results for 'query' — clear filters" are not the same string.
- **[P1] Skeletons match the real content's layout (line count, avatar/image blocks, aspect ratios)** within one visual pass — a single generic gray box standing in for a rich card is a partial fail.
- **[P1] Success confirmations persist ≥1.5s or until dismissed** — a toast/checkmark that flashes for <500ms before the UI moves on is not verifiable by the user in real time.
- **[P1] Primary CTA in an empty state is fully visible without scrolling at 390×844** — first-use empty states are often pushed below the fold on mobile viewports.
- **[P2] Offline banner/indicator is visible within 2s of connectivity loss and clears within 2s of reconnect** — check by toggling network in devtools.
- **[P2] Destructive or multi-step success (checkout, delete, send) shows a confirmation screen/toast with a summary of what happened**, not just a redirect — "Order #4821 placed" beats a silent redirect to the homepage.
- **[P2] Retry actions in error states re-attempt the same operation, not a full page reload** — verify via network tab that retry fires the original request, not a hard navigation.
- **[P3] Loading skeletons use a subtle shimmer/pulse (not a static gray block) to signal "still working" vs. "stuck."**
- Inline validation timing (on blur, never on first keystroke or on untouched fields) — home criterion: forms.md, where it is judged **P1**; listed here only because premature errors are a state-rendering bug too.

## Named patterns
- **Skeleton screen** → structured content lists/cards/feeds with a predictable shape → gray placeholder blocks matching final layout's line/image geometry, subtle shimmer, replaced in place (no layout shift) when data arrives. Used by LinkedIn, YouTube, Slack.
- **Determinate progress bar** → quantifiable, longer operations (upload, file conversion, multi-step import) → numeric or bar progress with % or ETA, updates monotonically, never fakes progress. [Apple HIG]
- **Indeterminate spinner** → short, unquantifiable waits (auth check, quick API call) → spinner + optional short label ("Signing in…"), never bare with no context text if wait could exceed 3s.
- **First-use empty state** → zero data because the user hasn't acted yet → illustration/icon + one-sentence value explainer + single primary CTA ("Create your first board"). Teaches, doesn't apologize.
- **Cleared/filtered empty state** → zero results from a user's own filter/search/delete-all action → states the applied filter/query back to the user + a "clear filters" or "reset search" action, not a generic empty graphic.
- **Error-empty state** → zero data because a fetch/permission/system failure occurred → explicit "couldn't load X" + retry button + (optional) error code/support link. Never visually identical to first-use empty.
- **Adaptive/specific validation error** → form field fails a rule → message names the field and the exact rule violated ("Phone number needs 10 digits, you entered 7") inline next to the field, not only in a top-of-form banner. [Baymard 2023]
- **Toast/inline success confirmation** → lightweight, non-blocking success (saved, copied, added to cart) → transient toast (3–6s) or inline checkmark/label change, positioned near the triggering action, doesn't steal focus.
- **Full confirmation screen/receipt** → high-stakes or irreversible success (payment, submission, send) → dedicated screen or modal summarizing what happened (order #, amount, recipient) + next-step CTA, persists until dismissed.
- **Offline banner + degraded mode** → connectivity lost mid-session → persistent top/bottom banner ("You're offline — changes will sync when reconnected") + disabled/grayed affordances for network-only actions, queued actions with a visible pending indicator.
- **Optimistic UI with rollback** → fast actions where success is near-certain (like, follow, reorder) → apply the change instantly, silently reconcile on server response, show an inline error + revert only if it actually fails.

## Anti-patterns & amateur tells
- Blank white screen with no spinner, skeleton, or text during a fetch — reads as frozen/broken.
- One generic "No data" or "Nothing here" empty-state string reused for first-use, filtered, and error cases — a dead giveaway of unstyled scaffolding.
- Spinner that never resolves into content or an error after a timeout (no fallback after ~10–15s).
- Toast that vanishes in <1s or stacks 3+ toasts illegibly on top of each other.
- "Error: undefined" or raw stack traces/status codes shown to end users with no plain-language translation.
- Success state indistinguishable from the idle state (button just stops spinning, nothing else changes).
- Skeleton shapes that don't resemble the eventual content (a single gray rectangle standing in for an entire rich card grid).
- Offline state that silently fails requests with no banner — user only discovers it when data doesn't save.
- Validation errors that appear on every field the instant the form loads, before the user has typed anything.
- Retry button that just reloads the whole page instead of retrying the failed request.

## Copy notes
The words on these screens must state facts (what happened), not apologize performatively, and always hand the user a next action.

1. Good: "No projects yet. Create your first one to get started." / Bad: "Nothing to see here!" — the good version names the object and gives a next step; the bad one is cute but actionless.
2. Good: "Couldn't load your messages. Check your connection and retry." / Bad: "Oops! Something went wrong." — the good version states cause and offers a specific recovery; the bad one is vague and gives no lever to pull.
3. Good: "Order #4821 placed — confirmation sent to alex@ex.com." / Bad: "Success!" — the good version gives a receipt-grade artifact the user can act on or reference; the bad one gives no proof anything happened.

## Mobile vs desktop deltas
- Mobile empty/error states must fit primary CTA above the fold at common viewports (375–430px wide) without scrolling; desktop has more room for secondary explainer text and illustrations.
- Loading skeletons on mobile should match single-column card/list layouts; desktop skeletons often need multi-column/grid placeholder shapes to avoid a jarring reflow when content loads.
- Offline banners on mobile should be a slim top/bottom bar (not a modal that blocks the screen); desktop can afford a persistent sidebar/toast-corner indicator.
- Toast confirmations on mobile should avoid the thumb-reach zone at the very bottom edge (behind nav bars); desktop toasts commonly anchor bottom-right without that conflict.
- Pull-to-refresh loading affordances are mobile-only; desktop equivalents use a refresh icon/button with its own spinner state.

## Sources
- [NN/G — Skeleton Screens 101](https://www.nngroup.com/articles/skeleton-screens/) (2024) — skeleton vs spinner perceived-speed effect, when not to use skeletons (<1s loads, video buffering, long file operations).
- [NN/G — Skeleton Screens vs. Progress Bars vs. Spinners (video)](https://www.nngroup.com/videos/skeleton-screens-vs-progress-bars-vs-spinners/) (2024) — waits with feedback feel 11–15% faster; attention drifts after 1s of dead time.
- [NN/G — Designing Empty States in Complex Applications: 3 Guidelines](https://www.nngroup.com/articles/empty-state-interface-design/) (2024) — communicate system status, provide learning cues, offer direct pathways; never leave space blank.
- [Baymard Institute — How to Improve Validation Errors](https://baymard.com/blog/adaptive-validation-error-messages) (2023) — adaptive, field-specific error messages vs. generic "invalid" messages.
- [Baymard Institute — Mobile Form Usability: Never Use Inline Labels](https://baymard.com/blog/mobile-forms-avoid-inline-labels) (2023) — mobile validation-error space constraints.
- [Material Design 3 — States](https://m3.material.io/foundations/interaction/states/applying-states) (2024) — placeholder UI with subtle animation for loading; higher perceived response time than blank waits.
- [Material Design 2 — Offline States](https://m2.material.io/design/communication/offline-states.html) (2023) — offline as a mode with degraded-feature indication, not a dead end; "cloud off" iconography.
- [Apple Human Interface Guidelines — Loading](https://developer.apple.com/design/human-interface-guidelines/loading) (2024) — show the screen immediately with placeholders; determinate vs. indeterminate indicators; never fake progress accuracy.
- [Apple Human Interface Guidelines — Progress Indicators](https://developer.apple.com/design/human-interface-guidelines/progress-indicators) (2024) — favor progress bars over spinners when activity is quantifiable; keep indicators moving, label context.
