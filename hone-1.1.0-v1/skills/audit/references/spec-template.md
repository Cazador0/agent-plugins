# <App> — UI/UX audit · <date> @ <short SHA> · scope: <scope> · <driver, viewports>
<!-- Valid at <short SHA>. If HEAD differs, treat as stale: re-run /hone:audit
     rather than executing fixes from this spec. -->

<Verdict: 3–5 honest sentences. What the app feels like today, the single
biggest gap between it and a crafted product, and what the top fixes buy.>

## Top 5 highest-impact changes

1. <F-xx — one line each; impact-ranked, not severity-ranked>

## Seeded gripes

<One block per gripe: confirmed as finding F-xx / not reproducible (evidence)
/ working-as-intended but reads wrong because … Mirror each verdict as an
annotation on its audit/GRIPES.md line.>

## Regressions since <old-SHA>

<Only when a prior archive was diffed: each diff = intentional (one line) or
a finding F-xx. "No prior run" otherwise.>

## Findings

### F-01 · P0 · <screen>/<state> — <title>
- **Evidence:** shots/<file>.png <· axe/<file>.json when applicable>
- **Wrong:** <one sentence — what a user sees/feels>
- **Fix:** <exact prescription: values, token names, component API — a
  builder executes this without asking anything>
- **Accept:** <observable done-check: probe expression, measured value, or
  before/after shot condition — the fix run's /goal is built from these>
- **Where:** <path/file.tsx:line · component name>
- **Effort:** S / M / L

<Repeat. Order: P0 → P1 → P2 → P3. Severities:
P0 state-integrity/broken · P1 UX friction · P2 visual craft · P3 delight.>

## Per-screen verdicts

<screen> — SHIP / POLISH / RETHINK <one clause why>

## Fix-run notes

<Ordering and dependencies: findings sharing a file, findings whose fixes
interact ("F-08 frees ~60px of F-05's budget"), suggested sequence, anything
the builder must know before touching the first file.>

## Signature moments (delight backlog)

<3–7 creative, concrete upgrades that would give the app a personality spike
— tied to real screens, with a reference each ("countdown ring on the shutter
like POV camera", "vote-reveal beat pause"). These are P3s worth building.>

## Cross-screen systems

- **Spacing:** <grid verdict + violations>
- **Type:** <scale verdict + stray sizes>
- **Color:** <palette verdict + stray hues>
- **Iconography:** <one set? emoji stand-ins?>
- **Motion:** <language verdict: eased? dead? consistent?>
- **Navigation/flow:** <model verdict, dead ends, scroll economy>

## Out-of-scope notes

<One line each: non-UI issues stumbled on (logic, perf, copy) — for other
sessions, not this spec.>

## Coverage appendix

<The final COVERAGE.md matrix: ✅ per cell, WAIVED cells with reasons,
viewports/themes covered, counts: X screens · Y states · Z shots · axe scans
run · entities created/cleaned. Close by appending one row to
audit/SCORECARD.md: `SHA | date | scope | P0 P1 P2 P3 | layout·type·color·
a11y·motion·flow·copy grades (anchored to counts, not vibes)`.>
