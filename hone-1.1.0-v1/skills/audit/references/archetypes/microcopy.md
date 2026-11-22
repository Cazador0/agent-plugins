# UX writing and microcopy — playbook
Button labels, error messages, empty-state copy, tooltips, confirmation dialogs, notification copy, tone, sentence case, i18n-safe phrasing. Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles
1. **Every string has a job: inform, influence, or support.** NN/G's microcopy framework categorizes interface text by primary objective — a string that does none of these (decorative filler) should be cut [NN/G, nngroup.com, accessed 2026-07-07].
2. **Errors are read at the worst moment, so they must be the clearest text on the screen.** The user hitting an error is already frustrated and primed to abandon — the error copy is the last chance to save the task, which is why it gets the strictest clarity bar of any string [NN/G, "Error-Message Guidelines," nngroup.com, accessed 2026-07-07].
3. **Buttons state the outcome, not the mechanism.** Descriptive, verb-led labels ("Delete file" / "Keep file") let users decide consciously; generic "Yes/No" or "OK/Cancel" invite reflexive clicking that defeats the confirmation's purpose [NN/G, "Confirmation Dialogs Can Prevent User Errors," nngroup.com].
4. **Users scan, they don't read.** Only 20-28% of on-screen words get read, so the load-bearing word in any microcopy string must be near the front, not buried in a subordinate clause [NN/G, nngroup.com, accessed 2026-07-07].
5. **Prevention beats explanation.** A validation error on submit is a missed opportunity — the same information delivered inline, before submit, resolves the mistake with far less cost to the user [Baymard Institute, "Usability Testing of Inline Form Validation," baymard.com].
6. **Capitalization is a system decision, applied once, everywhere.** Sentence-style ("Add to cart") reads as casual/modern and is the current default in Material 3 and most 2020s+ products; Title Style ("Add to Cart") reads more formal — mixing both within one product is the tell of unowned copy, not a stylistic choice [Material 3, m3.material.io; Apple HIG, developer.apple.com/design/human-interface-guidelines/writing].
7. **Interpolation, not concatenation, is what makes copy translatable.** Building a sentence out of joined fragments ("You have " + count + " new messages") breaks word order, gender agreement, and plural forms the moment it's localized — the whole sentence, count included, must be one translatable unit [i18next docs, i18next.com; juliadiezlopez.com, 2025].
8. **Own the failure in plain language.** Error copy that blames the user or hides behind a code erodes trust at the exact moment it's most fragile; plain second-person statements of what happened and what to do next are NN/G's consistent guidance [NN/G error-message and microcopy articles, nngroup.com, accessed 2026-07-07].

## Checkable criteria
- **[P0] No error, confirmation, or empty state displays a raw system/HTTP code or stack trace as the primary message** (e.g., "Error 500," "NullPointerException") — read the literal string; a code may appear as secondary/collapsed detail only.
- **[P0] Destructive-action confirm dialogs label both buttons with the specific outcome, not "Yes/No" or "OK/Cancel"** — e.g., "Delete project" / "Keep project"; check literal button text.
- **[P1] Every error message states what went wrong AND what to do next in the same string or an adjacent line** — a message that names the problem but not the fix (or vice versa) fails; verify both are present.
- **[P1] Inline field-level validation exists for at least email/password/required-field errors and fires on blur or after first submit attempt, not only on final form submit** — check whether an invalid field shows an error before the user reaches the submit button a second time.
- **[P1] Capitalization is consistent across all buttons, menu items, and headers visible in the flow** (all sentence-style OR all title-style, not mixed) — spot-check ≥5 labels across ≥2 screens.
- **[P1] Empty-state copy names the specific missing object and the specific action to fill it** (e.g., "No invoices yet — create one to see it here") — generic strings like "Nothing here" / "No data" fail this check.
- **[P2] Tooltips add information not already visible in the adjacent label/icon** — a tooltip that just repeats the button's visible text (e.g., icon "Save" with tooltip "Save") is decorative and should be flagged.
- **[P2] Notification/toast copy identifies the object it refers to when more than one instance could exist** (e.g., "Invoice #4471 sent" not "Sent successfully") — check against a list-view or multi-item context.
- **[P2] No UI string is a template built from concatenated fragments with a raw variable mid-sentence** — inspect via DOM/i18n bundle if available; a giveaway from the screenshot alone is grammatically odd number agreement (e.g., "1 items").
- Placeholder text inside an input is not used as the only label for that field — home criterion: forms.md, where it is judged **P0**; cross-listed here because the string itself is a copy surface.
- **[P1] Success/confirmation toasts that don't require action auto-dismiss or are easily dismissible, and don't block the next action** — check whether the toast blocks a CTA underneath it at the viewport size shown.
- **[P3] Tone is consistent within one flow** (a playful/casual empty state next to a stiff, legalistic error message in the same feature reads as unowned) — compare adjective/contraction usage across ≥2 strings in the same flow.
- **[P2] Permission or destructive-consequence copy states the concrete consequence, not a vague warning** (e.g., "This will permanently delete 12 files" not "This action cannot be undone") — check for a specific count/object when the system can know one.
- **[P3] Button labels use a verb, not a noun** ("Send invite" over "Invitation," "Download report" over "Report download") — spot-check primary CTAs for verb-first phrasing per Apple HIG.

## Named patterns
- **Outcome-labeled confirm** → any destructive or hard-to-reverse action (delete, cancel subscription, remove member) → two buttons, each stating its own outcome in 1-3 words ("Delete project" / "Keep project"), title/message stating scope and irreversibility, default focus on the non-destructive option [NN/G, nngroup.com].
- **Prevent-then-explain validation** → any form with structured fields (email, password, card number) → validate on blur with a specific, field-adjacent message that appears/disappears live as the user corrects it, plus a positive checkmark once valid — not a single error summary at submit [Baymard Institute, baymard.com].
- **Name-the-object empty state** → any list/collection view with zero items (projects, invoices, messages, search results) → icon/illustration + one sentence naming the missing object + one primary action button that creates the first instance.
- **Two-line error (what + fix)** → network failures, permission denials, payment declines → line 1 states what happened in plain language, line 2 states the next step or retry action; avoid stacking more than 2 lines for a transient error.
- **Contextual tooltip for non-obvious controls only** → icon-only buttons whose function isn't inferable from the icon, or fields with a non-obvious constraint (password rules, rate limits) → short (<12 words) tooltip on hover/long-press; skip tooltips on already-labeled controls.
- **Object-identified toast** → any action confirming a system-initiated or async state change (item saved, message sent, sync complete) → include the specific object name/ID when multiple could exist, auto-dismiss after ~3–6s (same band as states.md), offer an "Undo" action inline for reversible operations.
- **ICU MessageFormat / interpolated plural** → any count-bearing string (items in cart, unread messages, days remaining) → single translation key with a `{count, plural, one{...} other{...}}` structure, never string concatenation, so translators can reorder and re-pluralize per locale [i18next.com; phrase.com].

## Anti-patterns & amateur tells
- Raw error codes or exception names as the user-facing message ("Error: undefined is not a function").
- "Are you sure?" with Yes/No buttons on a destructive action — no restatement of what will actually happen.
- Empty states that are pure illustration + "Nothing here yet" with no action.
- Placeholder text used as the only field label, vanishing the instruction the moment the user starts typing.
- Mixed capitalization within the same screen (some buttons Title Case, others sentence case) — a strong AI-generated-app tell, since generation often varies component-by-component.
- Toast/notification copy that's identical regardless of which item triggered it ("Success!" for every action in the app).
- Tooltips that just restate the visible label word-for-word, added reflexively to every icon.
- Numeric strings built by concatenation that break grammar at edge values ("1 items", "0 result found").
- Legalistic, hedge-everything copy in error states ("An unexpected condition may have occurred") instead of naming the actual problem.
- Confirmation dialogs and error banners that use first-person developer language ("We encountered an issue processing your request") when a plain, second-person statement would be clearer and shorter.
- Notification copy that's all-caps or exclamation-heavy across every message, regardless of severity (treating "file saved" and "payment failed" with the same urgency).

## Copy notes
UX writing has three jobs depending on context: orient (where am I / what happened), inform (state the fact precisely), and instruct (state the exact next tap). A string that does none of these should be deleted.

1. Good: "Delete project" / "Keep project" — Bad: "Yes" / "No" — the good pair states the literal consequence of each button; the bad pair forces the user to remember which side of the dialog does what, defeating the confirmation entirely [NN/G, nngroup.com].
2. Good: "We couldn't reach the server. Check your connection and try again." — Bad: "Error 500: Internal Server Error" — the good version is plain-language, states the likely cause and the fix; the bad version exposes an implementation detail the user can't act on.
3. Good: "No invoices yet — create your first one to get paid." — Bad: "No data available." — the good version names the missing object and the fix in one breath; the bad version is generic enough to appear on any empty list in any app, a sign it wasn't written for this screen.

## Mobile vs desktop deltas
- Mobile has less horizontal space for button labels, so outcome-labeled buttons must stay under ~3 words ("Delete file") where desktop dialogs can afford slightly longer phrasing ("Delete this file permanently").
- Mobile error/toast copy needs to be readable at a glance without a hover state — desktop can layer a tooltip on hover for extra detail that mobile has to inline or omit, since there's no hover equivalent (long-press is a poor substitute and shouldn't be the only way to reach essential text).
- Mobile confirmation dialogs commonly use a bottom sheet with stacked full-width buttons (primary on top or bottom per platform convention); desktop dialogs place buttons side-by-side, so check the visual hierarchy/order matches platform convention (iOS: destructive often top / most-recent OS guidance varies — verify against current HIG, not assumption) rather than assuming parity between platforms.
- Push notification copy (mobile OS-level) has a stricter character budget than in-app toasts and can't rely on layout for scannability — the object name must be in the first ~40 characters since notification centers truncate.
- Inline validation on mobile forms should avoid on-keystroke error flashing (small screens amplify perceived jumpiness); prefer on-blur or on-field-exit validation over desktop's more tolerant options.

## Sources
- [Microcopy: The Ultimate Guide](https://www.nngroup.com/articles/microcopy/) and related NN/G error-message research — nngroup.com, accessed 2026-07-07 — microcopy's inform/influence/support framework; plain-language, non-blaming error copy guidance. (Earlier compilation carried 50%/79%/27%/~40% abandonment-and-retention figures attributed to NN/G that could not be traced to an NN/G article — removed 2026-07-07; re-add only with a direct URL.)
- [Confirmation Dialogs Can Prevent User Errors (If Not Overused)](https://www.nngroup.com/articles/confirmation-dialog/) — NN/G, accessed 2026-07-07 — outcome-labeled buttons ("Delete file"/"Keep file") over Yes/No/OK/Cancel; automated-click risk of ambiguous labels.
- [OK-Cancel or Cancel-OK? The Trouble With Buttons](https://www.nngroup.com/articles/ok-cancel-or-cancel-ok/) — NN/G, accessed 2026-07-07 — button order/labeling conventions and platform inconsistency risk.
- [Usability Testing of Inline Form Validation](https://baymard.com/blog/inline-form-validation) — Baymard Institute, accessed 2026-07-07 — 31% of sites lack inline validation, 40% of checkouts skip it; error-on-submit is a missed prevention opportunity; positive/negative inline states.
- [Mobile Form Usability: Never Use Inline Labels](https://baymard.com/blog/mobile-forms-avoid-inline-labels) — Baymard Institute, accessed 2026-07-07 — placeholder-as-label anti-pattern.
- [Style guide – Material Design 3](https://m3.material.io/foundations/content-design/style-guide/grammar-and-punctuation) — m3.material.io, accessed 2026-07-07 — sentence-style capitalization for titles, headings, labels, menu items as the current default.
- [Dialogs – Material Design 3](https://m3.material.io/components/dialogs/guidelines) — m3.material.io, accessed 2026-07-07 — dialog title/button text must let users understand the choice without reading body copy.
- [Writing | Apple Developer Documentation](https://developer.apple.com/design/human-interface-guidelines/writing) — Apple HIG, accessed 2026-07-07 — title-style vs. sentence-style capitalization rules; verb-first button labeling; avoid jargon.
- [Avoid String Concatenation: A Must for i18n-Friendly Code](https://www.juliadiezlopez.com/blog/avoid-string-concatenation-a-must-for-i18n-friendly-code) — juliadiezlopez.com, 2025 — concatenation breaks word order/gender/plural agreement across languages; interpolation as the fix.
- [Plurals | i18next documentation](https://www.i18next.com/translation-function/plurals) — i18next.com, accessed 2026-07-07 — ICU-style plural interpolation as the standard pattern for count-bearing strings.
