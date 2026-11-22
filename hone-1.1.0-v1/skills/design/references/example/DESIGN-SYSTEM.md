# ledgerline — Design System v1 ("House Book: the ledger's discipline, the fridge door's warmth")

*Source: creative-director synthesis, 2026-07-07, from five explored directions + user taste ("fair and calm, never bank-app cold — the house is a shared home, not an account"). ledgerline is the FICTIONAL shared-expenses app bundled with the hone plugin as its example pack: treat this document as the density bar for /hone:design Phase D output, never as reusable tokens.*

**The rule:** Ⅱ Ledger Clerk owns the numbers (the grid, hairlines, tabular figures, the strikethrough). Ⅳ Fridge Door owns the warmth (paper tones, sticker chips, lowercase margin notes). Ⅰ contributes copy restraint. Money is never decorated: every amount renders in mono, on the grid, at 0°.

## Tokens

Day: `--paper #F7F3E9` (bg + 2% grain) · `--card #FFFDF6` (sheets and dialogs, never rows) · `--ink #1C1B17` (text, primary buttons) · `--pencil #8A8577` (secondary text; hairlines at 24% alpha) · `--owe #C4442A` (amounts owed, overdue chips — never headings) · `--settle #2E7D4F` (paid states, the settle CTA) · `--marker #FFE08A` (new-activity highlight only, always fading) · shadows always warm `rgba(70,60,40,…)`, never gray/black.

Night: `--bg-night #171511` · `--card-night #201D17` · `--text-night #EDE6D6` · owe/settle keep hue at +10% lightness; marker vanishes. **Token swap, not component swap** — every component is built in both states from day one.

## Type

Fraunces 600/700 = display + balance headlines (the fridge-door warmth; never below 20px, never in rows). Schibsted Grotesk 400–700 = ALL UI. Spline Sans Mono 500 = every amount and date stub, always tabular, right-aligned — mono never appears in running text.

## The ledger row (one component everywhere)

Every transaction is a ruled line, not a card: 52px row, 16px side padding, hairline below `1px solid rgba(28,27,23,.12)`. Anatomy: date stub (mono 12px, pencil) · payer chip · description (Schibsted 15px, one line, truncates) · amount (mono 15px, right-aligned, fixed 96px column). Your share renders ink; what you owe renders `--owe`. Rows never carry shadows — elevation belongs to sheets and toasts only (`0 8px 24px rgba(70,60,40,.16)`, one soft shadow, nothing else).
States: **unsettled** = plain · **nudged** = marker swipe behind the amount · **settled** = struck through, all values → pencil · **disputed** = owe-red left hairline + "flagged" chip.

## Sticker chips (people)

24px circle, flat fill from a fixed 6-paper palette, initial in Schibsted 700, 1.5px ink outline, resting rotation ±2° alternating — the one playful material in the app. Inside ledger rows chips sit at 0° (the grid beats the toy).

## Buttons

Primary: ink pill, paper text, Schibsted 700, radius 12; press = down 1px + shadow crush, 150ms `cubic-bezier(.3,1.2,.4,1)`. "Settle up" is the ONLY settle-green filled button in the app. Secondary: card fill, 1.5px ink border, same physics. Destructive: owe-red text on transparent, never filled. 48px min target.

## Material rules

1. Paper is flat: structure comes from hairlines, not boxes; boxes are for interruptions (sheets, dialogs) only.
2. One soft warm shadow max, on floating surfaces only. Ledger content never floats.
3. One texture in one place: 2% grain on `--paper` bg only.
4. Rotation budget: sticker chips ±2°; anything carrying a number stays at 0°.
5. Banned: glassmorphism, surface gradients, inner shadows, neon glows.
6. No pure #FFF/#000 anywhere.

## Motion (four named moves)

TALLY (signature): a new expense writes itself in — hairline draws left→right 250ms ease-out, amount counts up 400ms ease-out, payer chip drops in with a 6°→2° settle. STRIKETHROUGH: settling draws a line through the row over 300ms ease-in-out, then values exhale to pencil in 200ms. MARKER: new-activity highlight swipes across 200ms ease-out, fades over 2s. NUDGE: the reminder chip tilts ±2° once, 180ms spring — one wobble, never a loop.

## Copy rules

Functional labels on core controls ("Add expense", "Settle up", "Remind") — voice lives in the margin notes: empty states, nudges, the settled line ("all square. the house owes nothing."). Money asks state the number plainly: "£312 to Priya", never "you've got outstanding balances!". Full voice: `VOICE.md`.

## Screen inventory (16)

Landing (`landing-pages`,`marketing-copy`) · Sign in (`auth`) · Create house (`onboarding`,`forms`) · Invite flatmates (`onboarding`,`user-flows`) · House ledger★ (`dashboards`,`states`) · Add expense★ (`forms`) · Split editor (`forms`) · Expense detail (`microcopy`) · Balances (`dashboards`) · Settle up★ (`user-flows`,`forms`) · Activity (`states`) · Recurring bills (`forms`,`settings-account`) · House settings (`settings-account`) · Receipts & export paywall (`paywalls-pricing`,`marketing-copy`) · Error/reconnect (`states`) · First expense / empty house (`onboarding`,`states`).
(★ = the funnel-critical three: House ledger, Add expense, Settle up.)
