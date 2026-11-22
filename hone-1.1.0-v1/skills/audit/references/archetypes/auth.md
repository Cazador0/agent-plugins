# Authentication screens — playbook

Sign in / sign up, SSO, passkeys, magic links, password UX, error/recovery,
account-exists disambiguation. Compiled 2026-07-07 from cited sources.

## Contents
- Principles
- Checkable criteria
- Named patterns
- Anti-patterns & amateur tells
- Copy notes
- Mobile vs desktop deltas
- Sources

## Principles

1. **Every gate is a toll — justify it or remove it.** Forced registration
   before value is shown is the single biggest cause of auth abandonment;
   defer account creation past the first "aha" wherever possible (NN/g).
2. **Passwordless-first, password-fallback.** Passkeys/OTP/magic-link as the
   default path, password as the escape hatch — not the reverse — because
   typing a password on mobile takes ~2× as long as on desktop (NN/g).
3. **Never punish the user for a mistake you could have prevented.**
   Disclose password rules and validate inline before submit, not after
   (NN/g "Disclosing Password Constraints").
4. **Disambiguate, don't dead-end.** If the identifier already has an
   account, say so and route to sign-in; never return a generic failure that
   leaves the user guessing which of two forms they're supposed to be on.
5. **Enrollment beats explanation.** The highest-converting passkey/2FA
   prompts are auto-triggered right after a successful action, not opt-in
   settings-page toggles buried three taps deep (eBay data via Security
   Boulevard/MojoAuth).
6. **One clear benefit sentence beats any technical one.** Users bounce off
   jargon ("FIDO2", "WebAuthn credential", "OTP") — plain-language framing
   ("sign in with your face/fingerprint") converts better (MojoAuth 2026).
7. **Recovery is a feature, not an afterthought.** A user locked out is a
   user about to churn — every credential type needs a visible, working
   recovery path on the same screen it's used.
8. **Decline gracefully.** A "not now" on any auth upsell (passkey, 2FA,
   social-link) must be one cost-free tap and non-repeating within the
   session — re-nagging measurably increases total abandonment (MojoAuth).

## Checkable criteria

**P0 — blocks or breaks the flow**
- Primary CTA (Sign in / Continue / Create account) is fully visible above
  the fold at 390×844 without scrolling.
- Submit button never silently no-ops on invalid input — either disabled
  with a reason nearby, or clickable and shows the specific field error.
- Password field has a working show/hide toggle (eye icon) — masked-only
  password fields are a P0 on any screen without a password manager
  affordance.
- Tapping "Forgot password?" or "Trouble signing in?" is present and reachable
  in ≤1 tap from the sign-in form itself, not buried in a help center.
- If the identifier (email/phone) already has an account, sign-up submission
  responds with an explicit message + a direct link/button to sign in with
  that identifier — not a bare "already exists" dead-end or a silent generic
  error.
- Magic-link / OTP screen states expiry explicitly (e.g. "expires in 15
  minutes") and distinguishes expired vs already-used vs invalid token with
  different copy — a single generic "invalid link" is a finding.

**P1 — measurable friction**
- Registration form requests ≤3 fields before account creation (email/phone +
  password, or identifier only for passwordless); name, birthday, etc. are
  deferred to profile completion post-signup (Baymard/NN·g convergent
  finding).
- No field requires the same value twice (no repeat-password, no
  repeat-email) unless the input method has no autofill/clipboard support.
- Password requirements are shown before first submit attempt, not revealed
  only on error.
- Tap targets on the form (inputs, buttons, checkboxes) are ≥44×44pt with
  visible gaps — measure on the screenshot.
- SSO/social buttons show each provider's real logo mark (checkable on the
  screenshot) — generic gray boxes with text-only labels are a finding.
- Autofill attributes present (verify via DOM: `autocomplete="email"`,
  `"new-password"`/`"current-password"`, `"one-time-code"`) — missing
  autocomplete hints are checkable in a quick DOM probe and are a real-world
  friction source even though invisible in a screenshot.
- Passkey/biometric enrollment prompt (if offered) appears immediately after
  a successful password sign-in, not as a settings-page-only option.
- Error messages name the specific field and the specific problem ("Password
  must be at least 8 characters" not "Invalid input").

**P2 — polish**
- Password strength meter present and updates in real time as the user types.
- "Continue with Google/Apple/etc." buttons are visually equal-weight and
  ordered by platform convention (Apple first on iOS per HIG, or by
  measured regional usage) — not ranked by arbitrary/brand preference.
- Loading state on submit (spinner + disabled button) appears within 100ms
  of tap — a dead-feeling submit is a finding even if it eventually works.
- Sign-up and sign-in forms are visually consistent (same input styling,
  same button treatment) — divergent styling between the two reads as
  unfinished.

**P3 — nice to have**
- Contextual microcopy explains *why* a field is needed if non-obvious (e.g.
  phone number for 2FA vs. marketing).
- Dark-mode parity: auth screens render correctly in both themes if the rest
  of the app supports dark mode.

## Named patterns

- **Passwordless-first with password fallback** → default path for any new
  consumer product with no legacy password base → single identifier field
  (email/phone) → "Continue" → send OTP/magic link; a small "use a password
  instead" link stays available but de-emphasized. (NN/g "Passwordless
  Accounts")
- **Progressive/deferred registration** → apps where the core value can be
  previewed before commitment (shopping, content, games) → let the user act
  first (browse, add to cart, play one round), gate only the
  save/checkout/persist step behind account creation. (NN/g)
- **Auto-triggered passkey enrollment** → any app that already has password
  auth and wants to migrate users → show a one-tap "Set up Face ID sign-in"
  bottom sheet immediately after a successful password login; single "Not
  now" dismiss, never resurface same session. (Security Boulevard/eBay data)
- **Account-exists redirect** → sign-up flow, any auth provider → on
  submit, if identifier matches an existing account, replace the form with
  "You already have an account with [email] — [Sign in]" plus a
  "not you?" reset-password link, instead of a bare inline error.
- **Unified identifier gate** → apps that support multiple auth methods →
  single screen asks only for email/phone first, then branches server-side
  to "this email has a password" vs "this email is new" vs "this email uses
  SSO with [provider]" on the next screen — avoids maintaining separate
  sign-in/sign-up forms with duplicated logic. (uxmatters, SaaS UX patterns)
- **Magic link with explicit lifecycle state** → any transactional app where
  password fatigue is high (media, tools, B2B SaaS) → email states expiry
  window in the copy itself; landing page after click differentiates
  expired/used/invalid with distinct next-step CTAs (resend vs. contact
  support). (Descope, LogRocket)
- **SSO row above the fold, password below a divider** → any product
  targeting a mainstream/consumer audience → 2-3 SSO buttons stacked, a
  visible "or" divider, then email/password fields — order SSO options by
  actual regional/platform usage, not brand preference. (Authgear 2025 guide)

## Anti-patterns & amateur tells

- Masked password field with **no** show/hide toggle — reads as a copy-paste
  template that skipped basic usability.
- Generic browser-default form styling next to a custom-branded rest of app
  — auth screens visually orphaned from the product's own design system.
- "Email already in use" as a dead-end error with no link to sign in — the
  single most common tell of an unfinished or AI-scaffolded auth flow.
- Password rules revealed only after a failed submit ("must contain a
  special character") — user typed blind, got punished.
- Repeat-password AND repeat-email fields both present — doubles form length
  for no security benefit modern browsers don't already solve via autofill.
- SSO buttons rendered as plain gray rectangles with text only, no provider
  logos — signals the builder never touched brand guidelines.
- CAPTCHA or friction step shown before any credential is even entered.
- "Forgot password" link missing entirely, or buried behind a help-center
  search instead of on the sign-in form.
- Magic-link email with zero context (no product name, no expiry, no device
  info) — reads as phishing and as unfinished product copy simultaneously.
- Sign-up and sign-in as two structurally different-looking forms (different
  fonts, spacing, button shapes) on the same product.
- 2FA/passkey enrollment presented as a mandatory blocking modal with no
  "skip" — measurable abandonment driver, also reads as bad taste.

## Copy notes

The words on an auth screen must do three things: state the exact action,
remove ambiguity about what happens next, and never blame the user for
information the product withheld.

- Good: "Enter the code we sent to you@email.com. It expires in 15
  minutes." — states channel, destination, and lifecycle.
  Bad: "Check your email." — no destination confirmation, no expiry, user
  can't tell if it worked.
- Good: "This email already has an account. [Sign in instead]" — names the
  exact state and gives the one right action.
  Bad: "Error: duplicate entry" — raw system language, no path forward.
- Good: "Password must be 8+ characters and include a number." (shown
  before typing) — sets expectation up front.
  Bad: "Invalid password" (shown only after submit) — punitive, no
  specifics, forces trial and error.

## Mobile vs desktop deltas

- Mobile: prefer OTP/magic-link/biometric over password entry — typing a
  password on a phone keyboard takes ~2× as long as on desktop (NN/g);
  desktop can lean more on password + password-manager autofill.
  - Numeric OTP keypad should trigger the numeric keyboard
    (`inputmode="numeric"`), verifiable via DOM.
- Mobile: SSO/biometric buttons stack full-width, thumb-reachable in the
  lower two-thirds of the screen; desktop can place them in a centered
  fixed-width card without reachability constraints.
- Mobile: email confirmation via SMS code is preferred over email-link
  taps that force an app-switch to Mail (NN/g); desktop email-link flows
  are lower-friction since email is often already open in another tab.
- Mobile: keep the visible field count ≤2 per screen at any given step
  (progressive disclosure across screens); desktop can show a denser
  single-screen form since scanning cost is lower.
- Desktop: hover/focus states must be visible (checkable via DOM
  `:focus-visible` outline) — mobile has no hover, so focus-only styling on
  a touch target is a desktop-only requirement.

## Sources
- [NN/g — A Checklist for Registration and Login Forms on Mobile](https://www.nngroup.com/articles/checklist-registration-login/) (accessed 2026-07-07) — mobile field-count, password-visibility, SMS-over-email-confirm, biometric-login guidance.
- [NN/g — Passwordless Accounts](https://www.nngroup.com/videos/passwordless-accounts/) (accessed 2026-07-07) — passwordless-first pattern rationale.
- [NN/g — Login Walls](https://www.nngroup.com/articles/login-walls/) (accessed 2026-07-07) — deferred/progressive registration principle.
- [NN/g — How to Achieve Painless Registration](https://www.nngroup.com/articles/how-achieve-painless-registration/) (accessed 2026-07-07) — minimize required fields, no repeat entry.
- [Security Boulevard / MojoAuth — 10 UX Patterns That Drive 80%+ Passkey Adoption](https://securityboulevard.com/2026/04/10-ux-patterns-that-drive-80-passkey-adoption-with-real-examples/) (2026-04, accessed 2026-07-07) — eBay auto-trigger-after-login data, convenience-over-security framing, frictionless decline.
- [uxmatters — Signon, Signoff, and Registration](https://www.uxmatters.com/mt/archives/2018/09/signon-signoff-and-registration.php) (accessed 2026-07-07) — account-exists disambiguation, unified identifier gate.
- [Descope — Magic Link Email Templates for Frictionless Logins](https://www.descope.com/blog/post/magic-link-email-templates) (accessed 2026-07-07) — expiry window convention (15-30 min), distinguishing expired/used/invalid states.
- [LogRocket — How to use magic links for better UX](https://blog.logrocket.com/ux-design/how-to-use-magic-links/) (accessed 2026-07-07) — magic-link email content and clarity requirements.
- [Authgear — Login & Signup UX: The 2025 Guide to Best Practices](https://www.authgear.com/post/login-signup-ux-guide/) (accessed 2026-07-07) — SSO-above-divider layout pattern.
- Baymard Institute — ecommerce UX research corpus (baymard.com, accessed 2026-07-07) — general checkout/registration abandonment context (18% abandon on checkout UX issues); used qualitatively, no specific auth article cited by URL.
