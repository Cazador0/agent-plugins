# Forms & input UX — playbook

Field design, labels, validation timing, multi-step, mobile keyboards, autofill, error summaries, submit states. Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles
1. **Labels live outside the field, always** — placeholders vanish on focus and force users to hold instructions in short-term memory; a label above the field stays visible the whole time. (NN/g, Placeholders in Form Fields Are Harmful, 2024)
2. **Validate on blur, not on keystroke** — flagging an error while the user is mid-type reads as scolding before they've finished; the field's "finished" moment is when focus leaves it. (NN/g, Error-Message Guidelines, 2024)
3. **Fewer fields beats fewer steps** — the average checkout has 11.3 fields against a Baymard-recommended 8; cut fields before you decide how to paginate them. (Baymard Institute, Checkout Usability Research, 2024)
4. **Split only past ~7 fields** — under that threshold a single page is faster to scan and commit to; over it, chunked steps with visible progress reduce the perceived-effort cliff. (Zuko Analytics, cited via Reform, "Research: How Layout Affects Form Completion Rates," 2024)
5. **Match the keyboard to the data** — an email field that doesn't summon the `@`-equipped keyboard is a tax on every mobile user, paid once per keystroke. (Apple HIG, Keyboards, 2025)
6. **Never disable a submit button silently** — a disabled button with no visible reason is the #1 mobile-autofill trap (autofill/paste often skips validation listeners, so the button stays dead even on a correctly-filled form); keep it active and validate on submit instead. (Adrian Roselli, "Don't Disable Form Controls," 2024)
7. **Errors need a name, a reason, and a fix** — "Invalid input" tells the user nothing actionable; "Enter a valid email like name@example.com" does. (NN/g, 10 Design Guidelines for Reporting Errors in Forms, 2023)
8. **Summarize at the top when errors are plural, point at the field when they're singular** — a multi-error page needs a linked summary so keyboard/screen-reader users don't hunt; a single error belongs right at the field. (WCAG 3.3.1 Error Identification, via Pope Tech / Baymard, 2025)

## Checkable criteria
- **P0** Every visible input has a persistent, non-placeholder label (a `<label>` or equivalent, not only `placeholder=`) — screenshot check: label text is still visible when the field appears focused/filled.
- **P0** Required-field markers exist and are consistent — either every optional field is marked "(optional)" or every required field carries an asterisk/tag, never a silent mix. (NN/g, Marking Required Fields in Forms, 2023)
- **P0** Error text is not conveyed by color alone — each errored field shows an icon or text message, not just a red border (WCAG 3.3.1).
- **P0** Password fields expose a show/hide toggle; masked-only password entry on a first attempt is a known abandonment driver.
- **P1** Inline errors appear at/after blur, not on first keystroke — verify by checking the app doesn't red-flag a field before it loses focus (DOM probe: no `aria-invalid=true` on an actively-focused, still-being-typed field).
- **P1** Forms with ≥2 simultaneous errors show a summary block above the fields, and each summary item deep-links (anchor/focus) to its field.
- **P1** Numeric/phone/email/URL fields declare the matching `inputmode`/`type` attribute (`email`, `tel`, `numeric`, `url`) — DOM probe on the input element.
- **P1** Autofill is not blocked — no `autocomplete="off"` on name/email/address/payment fields (an explicit anti-pattern per Chromium & WebKit autofill guidance).
- **P1** Submit button is never invisible or off-screen at 390×844 (iPhone 12/13/14 viewport) without scrolling past the last required field.
- **P1** Submit button shows a distinct loading/pending state (spinner, label change, or disabled-with-explanation) between click and response — a click with zero visible feedback for >300ms reads as broken.
- **P2** Field count per visible step ≤ ~7; beyond that, the design must justify a single page (e.g., short well-grouped fields) or paginate. (Reform/Zuko research, 2024)
- **P2** Multi-step forms show a progress indicator (step count, bar, or breadcrumb) — users should always know how many steps remain.
- **P2** Label placement is top-aligned (label directly above the field), not inline-left with fixed-width columns that break on narrow viewports. (Baymard, Mobile Form Usability, 2024)
- **P2** Success state exists for validated fields where confirmation matters (username availability, coupon applied) — a green check or confirming microcopy, not silence.
- **P3** Related fields are grouped with whitespace or section headers rather than one undifferentiated column of 15 inputs. (NN/g, Group Form Elements Effectively Using White Space, 2023)
- **P3** Field width hints at expected input length (a 2-digit CVC field isn't full-width) — a Baymard-documented micro-signal that reduces hesitation.

## Named patterns
- **Top-aligned label + helper text below** → default for nearly all forms → `<label>` above input, optional gray helper text beneath, placeholder reserved only for a format example ("MM/YY"), never the instruction itself.
- **Blur-triggered inline validation with success state** → any form where correctness matters before submit (signup, checkout) → validate `onBlur`, show red/error or green/success icon inline, keep the message live in an `aria-live` region for screen readers.
- **Error summary + anchor links** → any form that can fail with multiple simultaneous errors (registration, checkout, government forms) → sticky or top-of-page block: "3 fields need attention" with each item linking/focusing its field.
- **Chunked multi-step with progress bar** → forms with >7 fields or naturally sequential groups (shipping → payment → review) → 3-5 steps max, persistent progress indicator, back-navigation preserves entered data, a final review step before commit.
- **Single accordion-free long page** → short-to-medium forms (≤7 fields), or any form where users need to see the whole shape before starting (e.g., a job application) → all fields visible, grouped by whitespace, one clear CTA at the bottom.
- **Smart defaults + autofill-friendly attributes** → account/checkout forms → correct `autocomplete` tokens (`name`, `email`, `street-address`, `cc-number`, etc.) so browser/password-manager autofill populates in one tap — the single largest mobile form-time reduction available (Baymard/Chromium autofill guidance).
- **Always-enabled submit + submit-time validation** → forms vulnerable to autofill/paste (most consumer forms) → button stays clickable; on click, validate everything at once and jump focus to/summarize the first error.
- **Right-sized input type per field** → any mobile-first form → `type="email"`/`tel`/`number`/`url` plus `inputmode` so the OS keyboard matches the expected characters (email keyboard surfaces `@`, numeric keyboard suppresses letters).

## Anti-patterns & amateur tells
- Placeholder-only labels that vanish the moment the user types — the single most common "looks like a template" tell.
- Red-bordered fields with no text explanation of what's wrong (fails WCAG 3.3.1, and the user has no idea what to fix).
- Validating on every keystroke, so an email field turns red after the first character typed.
- A submit button that's disabled with zero visible reason, especially after browser autofill populated the form correctly.
- Generic error copy: "Something went wrong," "Invalid input," "Error" — no field name, no cause, no next step.
- All-caps "REQUIRED" tags on every field in a form that's 90% required — inverse marking (flag the exceptions) is cheaper to scan.
- Inline-left labels with fixed pixel-width columns that clip or wrap awkwardly under 400px.
- CAPTCHA or password-confirmation fields with no show/hide toggle, forcing blind re-typing.
- Multi-step forms with no progress indicator — user has no idea if step 2 of 3 or step 2 of 11.
- Date-of-birth or long fields split into three separate free-text inputs (DD / MM / YYYY) instead of one native date picker or a single smart-parsed input.
- Currency/number fields that don't switch the mobile keyboard to numeric.
- Autocomplete explicitly disabled (`autocomplete="off"`) on name/email/address fields "for security" — this is a well-known dark pattern that only adds friction.

## Copy notes
Labels name the data, not the UI ("Email" not "Enter your email here"); error copy names the field, the problem, and the fix in one short sentence; button copy states the outcome, not the mechanism.

- Good: "Enter a valid email, like name@example.com" — Bad: "Invalid input" (names the fix vs. names nothing)
- Good: "Password must be 8+ characters" (shown as a requirement *before* the error, not only after) — Bad: "Password too short" (only appears after a failed attempt, so the user learns the rule by failing)
- Good: submit button reads "Create account" — Bad: submit button reads "Submit" (outcome vs. mechanism; "Submit" tells the user nothing about what happens next)

## Mobile vs desktop deltas
- **Keyboard type**: mobile must set `inputmode`/`type` per field (email, tel, numeric, url); desktop has no equivalent concern since physical keyboards are uniform.
- **Label placement**: Baymard's mobile testing found inline-left labels routinely clip or force horizontal scroll on narrow viewports — top-aligned labels are mandatory on mobile, merely preferred on desktop. (Baymard, Mobile Form Usability: Never Use Inline Labels, 2024)
- **Field count tolerance**: mobile users abandon long forms faster (mobile cart abandonment runs 76-80% vs. ~66% desktop per Baymard's 49-study meta-analysis) — bias toward multi-step and field-reduction harder on mobile.
- **Touch targets**: inputs and submit buttons need ≥44×44pt tap targets on mobile (Apple HIG minimum); desktop has no equivalent minimum since pointer precision is higher.
- **Autofill surface**: mobile OS-level autofill (iOS/Android password managers, Google/Apple Pay) is a bigger win on mobile because typing is slower — missing `autocomplete` attributes cost mobile users more than desktop users.
- **Error summary placement**: on mobile, a top-of-page error summary can scroll out of view during editing — consider a sticky/persistent summary or scroll-to-first-error-on-submit behavior; desktop pages are short enough that a top summary usually stays reachable.

## Sources
- [Placeholders in Form Fields Are Harmful — NN/g](https://www.nngroup.com/articles/form-design-placeholders/), 2024 — labels vs. placeholders, why placeholder-only labels fail.
- [Error-Message Guidelines — NN/g](https://www.nngroup.com/articles/error-message-guidelines/), 2024 — validate on blur not keystroke; message content rules.
- [10 Design Guidelines for Reporting Errors in Forms — NN/g](https://www.nngroup.com/articles/errors-forms-design-guidelines/), 2023 — error placement, explicit/actionable copy.
- [Marking Required Fields in Forms — NN/g](https://www.nngroup.com/articles/required-fields/), 2023 — consistent required/optional marking.
- [Group Form Elements Effectively Using White Space — NN/g](https://www.nngroup.com/articles/form-design-white-space/), 2023 — grouping via whitespace over borders.
- [Checkout Usability Research — Baymard Institute](https://baymard.com/research/checkout-usability), 2024 — average 11.3 fields vs. recommended 8; mobile vs desktop abandonment rates (76-80% vs ~66%).
- [Mobile Form Usability: Never Use Inline Labels — Baymard](https://baymard.com/blog/mobile-forms-avoid-inline-labels), 2024 — top-aligned labels mandatory on narrow viewports.
- [Don't Disable Form Controls — Adrian Roselli](https://adrianroselli.com/2024/02/dont-disable-form-controls.html), 2024 — disabled-submit-button pitfalls, autofill/paste skipping validation listeners.
- [Research: How Layout Affects Form Completion Rates — Reform](https://www.reform.app/blog/research-how-layout-affects-form-completion-rates), 2024 — Zuko data point: 2-step beats 1-page only past ~7 fields.
- [Text fields / Keyboards — Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/keyboards), 2025 — matching keyboard type to input content.
- [WCAG 2.2 Success Criterion 3.3.1 Error Identification](https://www.w3.org/WAI/WCAG22/Understanding/error-identification.html), referenced via Pope Tech "Accessible form validation," 2025 — errors must be conveyed in text, not color alone; summary + anchor-link pattern.
