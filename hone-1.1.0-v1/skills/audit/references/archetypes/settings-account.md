# Settings, Account & Profile Screens — playbook
Grouping/ordering, destructive actions, billing, notifications, profile editing, danger zones, sign-out. Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles
1. **Frequency beats alphabetization.** Order sections by how often users touch them (profile/account, notifications, billing) with irreversible/rare actions last — settings are a lookup task, not a reading task (NN/G heuristic: match real-world usage patterns).
2. **Cancellation must be at least as easy as signup.** The FTC's click-to-cancel enforcement (Amazon's $2.5B "Iliad" settlement, Sept 2025) established that gating cancellation behind support/chat/phone while signup is self-serve online is a punishable dark pattern, not just bad UX.
3. **Destructive actions need friction proportional to reversibility.** Reversible-with-undo (toast + timer) for low-stakes; confirm dialog for medium; typed-confirmation + re-auth for account/data deletion — matching friction to blast radius, not applying max friction everywhere, is what separates thoughtful design from CYA-modal spam.
4. **Isolate, don't just color, danger.** A "Danger Zone" is a distinct visually-bordered region, not a red button mixed into a normal list — physical separation prevents mis-clicks that color alone doesn't (Smashing Magazine 2024).
5. **Billing must be legible without a support ticket.** Current plan, renewal date, price, and payment method should be answerable by looking at the page, not by opening an invoice PDF (Baymard: self-service research shows unclear billing state drives support contacts).
6. **Notification controls need categories, not one global toggle.** A single on/off switch either spams or silences everything; category-level granularity (transactional vs. marketing vs. social) is the 2024+ baseline expectation.
7. **Sign-out is a low-stakes, high-frequency-adjacent action — keep it reachable, not hidden or over-confirmed.** It belongs at a predictable, consistent location (bottom of account/settings), not buried in a submenu, but also doesn't need a "danger" treatment.
8. **Never let a color alone carry destructive meaning.** ~4.5% of users have some color-vision deficiency; label destructive buttons with explicit text ("Delete account"), not just red fill.

## Checkable criteria
- **P0** — Any subscription/plan cancellation flow reachable in ≤ the same number of clicks/screens as the upgrade flow; if upgrade is 1 click and cancel requires contacting support or a multi-step retention gauntlet, flag as dark pattern (FTC click-to-cancel enforcement precedent).
- **P0** — Account/data-deletion action requires an explicit confirmation step (modal, typed string, or re-auth) before executing; a bare "Delete" button with no confirmation on first tap/click is a P0 data-loss risk.
- **P0** — Destructive button label states the object being destroyed (e.g., "Delete workspace") — not a bare "Delete" or "Confirm" with no context in the visible viewport.
- **P1** — A "Danger Zone" or equivalent destructive-actions region is visually separated (border, background tint, or dedicated card) from normal settings rows, and is positioned at the bottom/end of the settings list, not interleaved with routine toggles.
- **P1** — Billing/subscription screen displays current plan name, price, renewal/next-charge date, and payment method on one screen without an extra click — check DOM/screenshot for all four data points co-located.
- **P1** — Notification settings expose ≥2 independent category toggles (e.g., "product updates" vs. "security alerts") rather than one master switch, unless the product genuinely has only one notification type.
- **P1** — Profile edit fields (name, avatar, email) show a persisted-save indicator (toast, inline checkmark, or disabled-until-dirty Save button) — no silent-save with zero feedback and no perpetually-enabled Save button that never confirms success.
- **P2** — Sign-out control is present in the same location across sessions (not conditionally hidden) and requires at most one confirmation step (or none) — contrast with delete-account which should require more.
- **P2** — Password/email change requires re-entering current password or a fresh auth challenge before the change commits — silent email/password swap with no re-auth is a security-flow gap.
- **P2** — Settings sections use consistent heading hierarchy (e.g., all top-level groups are H2, all rows are label+control pairs) — mixed heading levels or unlabeled icon-only rows fail scannability.
- **P3** — Destructive action confirmation copy names the consequence in plain language ("This deletes 12 projects and cannot be undone") rather than generic "This action cannot be undone."
- **P3** — On mobile (390×844 reference), the primary Save/Done action for a profile edit is reachable without scrolling past the keyboard, or is pinned (sticky footer/nav bar) when the keyboard is open.

## Named patterns
- **Grouped list with trailing danger zone** → default settings layout → sections ordered profile → preferences/notifications → billing → security → (visually separated) danger zone at the very bottom. Used by GitHub, Linear, Vercel.
- **Danger Zone card** → any irreversible/destructive action (delete workspace, transfer ownership, delete account) → bordered card (often red-tinted border, neutral fill) titled "Danger Zone," each row = description + red outline/text button, not filled solid red buttons for everything.
- **Typed-confirmation modal** → highest-stakes actions (delete account/org, irreversible billing changes) → modal restates the object name, requires typing the object's name or the word "DELETE" before the confirm button un-disables (Resend, GitHub repo deletion).
- **Two-step inline confirm** → medium-stakes, reversible-ish actions (remove a team member, delete a draft) → button becomes "Click again to confirm" or similar for ~3–5s, paired with an undo toast after execution rather than a modal.
- **Self-serve billing portal embed** → any recurring-payment product → single screen: plan card (name/price/renewal), payment method row with "update," invoice history table, and a clearly visible "Cancel plan" link that is not buried in support/chat.
- **Category-level notification matrix** → products with >1 notification channel (email/push/SMS) × >1 category (security/social/marketing) → a table/grid or grouped toggle list, with security/transactional notifications either non-optional or defaulted-on and clearly labeled as such.
- **Autosave with inline state** → profile/preference fields with low risk of accidental change (display name, theme) → no explicit Save button; field shows a transient "Saved" checkmark or spinner-then-check on blur/change.
- **Explicit Save with dirty-state gating** → higher-risk or multi-field forms (billing address, security settings) → Save button disabled until a field changes, enabled on edit, shows loading/success state on submit.

## Anti-patterns & amateur tells
- A single "Settings" dump screen with 20+ ungrouped rows in no discernible order — reads as unfinished IA.
- Delete/destroy buttons that are the same visual weight (filled, same size) as primary actions elsewhere on the page, with no red/warning treatment at all.
- "Are you sure?" as the entire confirmation copy, with no mention of what will actually happen.
- Cancel-subscription placed only inside a chat widget or requiring "contact support to cancel" — the single most common giveaway of an unfinished or intentionally hostile billing flow.
- Notification settings with exactly one toggle labeled "Notifications" controlling everything, including security alerts.
- Sign-out inside a deeply nested menu (e.g., Settings → Account → Advanced → Sign out) when nothing else justifies that depth.
- Profile Save button with no loading/success/error state — user has no idea if the click did anything (classic AI-scaffold tell: button exists, handler is a stub).
- Billing page showing only "You are on the Pro plan" with no price, renewal date, or payment method visible anywhere on that screen.
- Red used as the *only* signal for destructive rows (no icon, no label difference) — fails color-blind users and reads as a copy-pasted Tailwind `text-red-500` with no real design pass.
- Account deletion that executes immediately on a single click with a native `confirm()` browser dialog as the only guard.

## Copy notes
Settings copy must (1) name the object and consequence, not just the action, (2) tell the user what state they'll be in after, and (3) avoid legalese-flavored hedging that obscures irreversibility.

- Good: "Delete workspace — This permanently deletes Acme Corp and its 8 projects. This can't be undone." / Bad: "Are you sure you want to do this?"
- Good: "Cancel plan — You'll keep Pro features until Jul 21, 2026, then move to Free." / Bad: "Cancel" (no button-adjacent context on what happens or when)
- Good: "Turn off email notifications for comments (security alerts stay on)" / Bad: "Notifications: On/Off" (implies one global switch, hides that security mail is separate)

## Mobile vs desktop deltas
- Mobile: settings collapse into a single-column drill-down list (row → push to detail screen); desktop typically shows a persistent left-nav of sections with the detail panel on the right — a judge should not penalize mobile for lacking the two-pane layout.
- Mobile: destructive confirmations should be full-screen sheets or modals sized to thumb reach, with the confirm action never adjacent to a cancel/back gesture that could be mis-tapped; desktop can use centered modals with mouse-precision spacing.
- Mobile: sign-out sits at the bottom of the account/profile screen, reachable by scrolling, and should not require a hamburger→submenu→submenu path; desktop commonly places it in an avatar dropdown in the top-right nav bar instead of a dedicated settings row — both are acceptable if consistent.
- Mobile: sticky/pinned Save or Done buttons matter more because the on-screen keyboard can push the primary action off-screen; desktop rarely has this constraint so a footer-fixed button is optional there.

## Sources
- Smashing Magazine, "How To Manage Dangerous Actions In User Interfaces," Sept 2024 — https://www.smashingmagazine.com/2024/09/how-manage-dangerous-actions-user-interfaces/ — confirmation-dialog specificity, danger zones, two-step inline confirm, undo vs. modal tradeoffs, typed-confirmation example (Resend).
- FTC, "Federal Trade Commission Announces Final 'Click-to-Cancel' Rule," Oct 2024, plus Amazon Prime "Iliad" settlement coverage (Sept 2025) — https://www.ftc.gov/news-events/news/press-releases/2024/10/federal-trade-commission-announces-final-click-cancel-rule-making-it-easier-consumers-end-recurring — cancellation must be as easy as signup; multi-step cancellation gauntlets are enforcement targets, not just poor UX.
- Baymard Institute, "Accounts & Self-Service UX Research" — https://baymard.com/research/self-service — self-service account/billing UX pitfalls (unclear order/billing status) drawn from large-scale e-commerce usability testing.
- Nielsen Norman Group, "10 Usability Heuristics for User Interface Design" — https://www.nngroup.com/articles/ten-usability-heuristics/ — match-real-world-usage and error-prevention heuristics underlying grouping-by-frequency and destructive-action friction.
- SaaSFrame / Nicelydone billing UI teardown collections, accessed 2026-07-07 — https://www.saasframe.io/categories/upgrading, https://nicelydone.club/pages/billing — real-product patterns for plan card + payment method + invoice history co-location.
- shadcn.io "Account Danger Zone" block and Surfe Danger Zone teardown (SaaSFrame), accessed 2026-07-07 — https://www.shadcn.io/blocks/account-danger-zone-01, https://www.saasframe.io/examples/surfe-danger-zone — concrete danger-zone card shape (bordered region, outline destructive buttons).
