# Archetype corpus — INDEX
As-of 2026-07-07. One file per archetype; every playbook carries the same
section skeleton: Principles · Checkable criteria · Named patterns ·
Anti-patterns · Copy notes · Mobile vs desktop deltas · Sources.

## Screen type → playbook
| Screen looks like… | Slug (file) |
|---|---|
| Sign in / sign up / SSO / passkey / magic link / recovery | `auth` |
| Metrics, admin panels, analytics, data tables + filters | `dashboards` |
| Any multi-field input: checkout, profile edit, wizards | `forms` |
| Marketing/landing page structure: hero, proof, CTA order | `landing-pages` |
| The WORDS on marketing surfaces: H1, subhead, positioning | `marketing-copy` |
| The WORDS in product UI: buttons, errors, toasts, tooltips | `microcopy` |
| Touch-native concerns: thumb zones, sheets, safe areas, haptics | `mobile-patterns` |
| Animation/transition timing, easing, stagger, signature moments | `motion` |
| App shell: tab bar, sidebar, breadcrumbs, global search | `navigation-shell` |
| First-run, setup checklists, personalization quiz, aha-moment | `onboarding` |
| Paywalls, pricing tables, trials, cancellation flows | `paywalls-pricing` |
| Settings, profile, billing, notifications, danger zone | `settings-account` |
| Empty / loading / error / success / offline moments | `states` |
| Multi-screen journeys: funnels, checkout, invite loops | `user-flows` |
| Type scale, spacing, tokens, elevation, icons, density | `visual-foundations` |

## Cross-cutting loads (tag these together)
- `visual-foundations` + `states` + `microcopy` apply to EVERY product screen —
  they are the substrate; tag them implicitly, load when judging any screen.
- `motion` + `mobile-patterns`: any screen with transitions on a touch device.
- `user-flows`: tag JOURNEY rows (flows), not individual screens.
- Pairs: paywall screen → `paywalls-pricing` + `marketing-copy`;
  landing hero → `landing-pages` + `marketing-copy`; first-run screen →
  `onboarding` + `states`; signup form → `auth` + `forms`;
  cancel/billing → `settings-account` + `paywalls-pricing`.

## Home files for shared criteria (judge from the home's severity)
- Validation timing, labels, placeholder-as-label, submit states → `forms`
  (microcopy/states cross-reference it).
- Empty/loading/error/success shape → `states` (dashboards/onboarding carry
  only archetype-specific applications).
- Cancellation dark patterns → `settings-account` (P0 there;
  paywalls-pricing cross-references).
- Tap targets ≥44×44pt / ≥48×48dp, thumb reach, safe areas → `mobile-patterns`.
- Contrast, type/spacing scales, icon uniformity → `visual-foundations`.
- Repeated-CTA rhythm vs CTA-string variety → `landing-pages` owns the
  pattern; `marketing-copy` P1 carries the generic-string exception.
- Canonical viewports everywhere: 390×844 mobile, 1440×900 desktop (matches
  /hone:audit's capture matrix; `paywalls-pricing` adds 360×800 Android).

## Loading protocol
**Judge (/hone:audit):** Phase 1 tags every COVERAGE screen/journey row with
slug(s) from the table above. Phase 3 loads that screen's playbook(s) as
authority #2 in the order: app's own design system → archetype playbook →
generic rubric (`references/rubric.md`) → judge's taste. Copy passes always
add `references/copy/copy-system.md` (voice spec §2, blacklist §3, judge §4).
**Generator (/hone:design):** Phase B lists this dir, derives the tagged
screen inventory, and reads the 2-4 dominant playbooks as constraints on
Phase C directions; Phase D's DESIGN-SYSTEM.md screen inventory uses these
exact slugs so build briefs and later audits load the same files.

## Maintenance rules
- One file per archetype. New criterion → extend the existing file; never
  fork a `-v2` or a second file covering the same surface.
- Update, don't duplicate: a criterion that fits two files gets ONE home
  (severity lives there) and a one-line cross-reference in the other.
- Date-stamp compilations: every file's header says "Compiled YYYY-MM-DD";
  bump it on any substantive edit. Claims carry URL + access date; numbers
  that lose their source get cut, not kept on vibes.
- Criteria must be checkable from a screenshot, DOM/CSS probe, axe JSON, or
  driven flow — a rule the audit pipeline cannot verify doesn't ship.
- Keep each file under ~250 physical lines with the standard section
  skeleton and a Contents block; overflow means the archetype needs
  splitting into a genuinely distinct surface, not a longer file.
- Run copy-system §3's blacklist over your own prose before committing
  (this corpus judges slop; it cannot carry any).
