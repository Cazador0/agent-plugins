# UX Patterns: flows, states, and judgment

UI is what it looks like; UX is what happens. This file covers the decisions that determine
whether people succeed, which are mostly decisions about flow, state, and copy.

## Contents
- [Heuristics that actually catch bugs](#heuristics-that-actually-catch-bugs)
- [The state matrix](#the-state-matrix)
- [Forms](#forms)
- [Onboarding and first run](#onboarding-and-first-run)
- [Errors and recovery](#errors-and-recovery)
- [Progressive disclosure](#progressive-disclosure)
- [Cognitive load](#cognitive-load)
- [Perceived performance](#perceived-performance)
- [UX copy](#ux-copy)
- [Mobile and touch](#mobile-and-touch)
- [Trust and dark patterns](#trust-and-dark-patterns)

## Heuristics that actually catch bugs

Nielsen's ten, restated as questions worth asking of a real screen:

1. **Visibility of status** — after every action, does the user know it worked? Anything over
   1s without feedback reads as broken.
2. **Match to the real world** — do labels use the user's vocabulary or the database's? "Deleted
   at" is a column name, not a label.
3. **User control** — is there an obvious way out of every state? Cancel, back, undo, Escape.
4. **Consistency** — does the same thing look and behave the same everywhere in the product?
5. **Error prevention** — can the bad state be made impossible? Disabled-by-default, sensible
   defaults, and constrained inputs beat error messages.
6. **Recognition over recall** — is the user asked to remember something from a previous screen?
7. **Flexibility** — is there an accelerator for the person who does this fifty times a day?
8. **Minimalism** — does every element earn its space? What can be deleted?
9. **Error recovery** — plain language, the cause, and the next step.
10. **Help** — is documentation reachable at the moment of confusion, not just in a menu?

Two more worth adding:

11. **Reversibility** — can they undo it? Reversible actions need less confirmation and produce
    fewer support tickets than irreversible ones with a dialog.
12. **Statefulness** — does the interface remember? Sort order, column widths, collapsed panels,
    last-used filters, draft text. Forgetting is the most common quiet frustration in tools.

## The state matrix

Every data-bearing surface has these. Design them explicitly.

| State | What it needs |
|---|---|
| **Empty — first run** | Explain what will be here, and one clear action to create the first item. Often the highest-value screen in the product and almost always the least designed. |
| **Empty — filtered** | Echo the query/filters, offer to clear them. Never the same screen as first run. |
| **Loading — first** | Skeleton in the final layout |
| **Loading — refresh** | Keep old data visible, add a subtle indicator. Never blank out data you already have. |
| **Partial** | Nulls rendered as an em-dash or "Not set", never blank or "undefined" |
| **Error — recoverable** | Cause, next step, retry. Keep whatever the user typed. |
| **Error — permission** | Say it is a permission issue and who can grant it |
| **Offline / stale** | Say the data may be out of date, and when it was fetched |
| **Overflow** | Long strings, 4-digit counts, 500 rows, deep nesting |
| **Success** | Confirm, and offer the likely next action |

Test overflow with hostile content: a 90-character name, an email with no spaces, a number in
the millions, an empty description, a Cyrillic or CJK string, and an emoji.

## Forms

Forms are where the most user pain per pixel is concentrated.

**Structure**
- One column. Multi-column forms cause skipped fields and ambiguous tab order. Exceptions: short
  logically-paired fields (city/state/zip, expiry/CVC).
- Group into labeled sections when over ~7 fields; consider steps over ~15.
- Order to match the user's mental model, not the database schema.
- Ask for the minimum. Every optional field measurably lowers completion — if a field is
  optional, question whether it belongs.

**Fields**
- Visible labels above the input. Placeholder-as-label fails: it disappears on focus, fails
  contrast, and breaks autofill and screen readers.
- Placeholders show *format examples* only.
- Field width should hint at expected length — a zip code field should not be 600px wide.
- Correct `type` and `inputmode` and `autocomplete` on every field. `autocomplete="one-time-code"`,
  `inputmode="numeric"`, `type="email"` — these are the difference between a 10-second and a
  60-second mobile form.
- Mark *optional* fields rather than required ones when most are required.
- Never disable paste. Never split a code or card number into separate boxes unless you handle
  paste, backspace, and arrow keys across all of them.

**Validation**
- Validate on blur, not on keystroke, for the first pass. Once a field is in error, re-validate
  on keystroke so it clears the moment it is fixed.
- Error message directly under the field, `aria-describedby`-linked, with an icon and text — not
  color alone. Set `aria-invalid`.
- On failed submit, move focus to the first error and summarize count at the top for long forms.
- Never clear the form on error. Losing typed data is the fastest way to lose the user.

**Submission**
- Disable the button and show a spinner *with* text; keep width stable.
- Prevent double-submit server-side too.
- Warn before navigating away with unsaved changes — or better, autosave drafts.
- On success: confirm, and route to the obvious next thing.

## Onboarding and first run

- **Progressive onboarding beats a tour.** Tours get dismissed; contextual hints at the moment
  of need get read.
- Get to value before asking for commitment. Let people see the product before an account when
  the product allows it.
- Seed a first-run account with a sample project or demo data so no screen is a blank void.
- Show progress if setup has steps, and let people skip and come back.
- Empty states *are* onboarding — each one is a chance to explain the object and offer the action.

## Errors and recovery

Error copy has three parts: **what happened**, **why** (if useful and non-technical), **what to
do now**. Reserve technical detail for a collapsed "Details" section — it helps support without
scaring the user.

| Bad | Good |
|---|---|
| "An error occurred" | "Couldn't save — you're offline. We'll retry when you reconnect." |
| "Invalid input" | "Enter a date after today." |
| "403 Forbidden" | "You don't have access to this project. Ask an admin for the Editor role." |
| "Something went wrong" | "Upload failed — the file is 68MB and the limit is 25MB." |

Prevention beats messaging: constrain inputs, disable impossible actions with a tooltip
explaining why, default to the safe option, and make destructive actions reversible instead of
confirmable where you can.

## Progressive disclosure

Show the common path; keep the rest one deliberate click away.

- Advanced settings collapsed by default, but *discoverable* — a labeled "Advanced" disclosure,
  not a hidden gesture.
- Defaults that work for 80% of users mean most people never open the panel.
- Never hide something required to complete the primary task.
- Remember expansion state per user.

## Cognitive load

- **Recognition over recall** — show the options rather than requiring the user to remember them.
- **Chunking** — group into units of 3–7. Long undifferentiated lists are unscannable.
- **Hick's law** — decision time grows with the number of options. A default choice, a
  recommended badge, or a sensible ordering is worth more than another column of features.
- **Fitts's law** — important targets are big and close to where the pointer already is. This is
  why context menus and inline actions beat a distant toolbar.
- **Serial position** — first and last items get remembered. Put the primary action in one of
  those positions.
- **Jakob's law** — people spend most of their time on *other* sites, so they expect your product
  to work like those. Novelty in interaction is expensive; spend it on the thing that
  differentiates you, not on the login form.

## Perceived performance

Perceived speed matters more than measured speed:
- Respond to input within 100ms even if the result takes longer — press states, immediate
  transitions.
- Optimistic UI for high-success-rate actions.
- Skeletons in the real layout, so the eye can start parsing structure.
- Prefetch on hover or on viewport entry for likely navigations.
- Stream content so the first meaningful paint is early, rather than blocking on the slowest
  query.
- Show partial results as they arrive rather than waiting for all of them.

## UX copy

- **Sentence case** for everything — buttons, headings, labels. Title Case reads dated and slows
  scanning.
- **Verbs on buttons**, describing the outcome: "Create project", not "Submit".
- **Second person, active voice**: "You'll get an email", not "An email will be sent."
- **Numbers as numerals**, and be specific: "3 items left" beats "a few items left."
- **No jargon or internal names** in user-facing strings.
- Shorter is better *until* it becomes ambiguous. Clarity outranks brevity.
- Write the copy before the layout when the copy is the interface — dialogs, empty states,
  errors. Designing a box and then finding words to fill it produces worse words.

## Mobile and touch

- Thumb zones: primary actions in the bottom third; destructive actions away from the thumb arc.
- 44×44px minimum targets, with 8px between adjacent targets.
- No hover-only affordances — there is no hover.
- Respect safe areas (`env(safe-area-inset-*)`) so nothing sits under the home indicator.
- 16px minimum on inputs or iOS zooms the page on focus.
- Sheets over modals; swipe-to-dismiss with a visible handle.
- Sticky bottom action bars for primary actions in long forms.
- Test with a real thumb. Reachability problems are invisible with a mouse.

## Trust and dark patterns

Do not build these, and flag them when reviewing:

- Confirmshaming ("No thanks, I like overpaying")
- Pre-checked opt-ins, or hiding the decline option in low-contrast small text
- Making cancellation harder than signup
- Fake urgency and fabricated scarcity counters
- Disguised ads, or a "Download" button that is an ad
- Roach motel — easy in, hard out
- Sneaking fees in at the last step of checkout

Beyond the ethics, these correlate with churn and, in the EU/UK/California, with regulatory
exposure. If asked to build one, say what it is, name the risk, and offer the honest version
that achieves the underlying business goal.
