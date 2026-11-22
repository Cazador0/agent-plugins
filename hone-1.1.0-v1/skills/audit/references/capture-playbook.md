# Capture playbook — reaching and shooting every cell

## Contents
Naming & bookkeeping · Playwright MCP · Stabilize before shooting ·
Axe scan per screen · Reaching hard states (async/loading recipe) ·
Stress-content trio · Interactive-state cells · Regression diffing ·
Claude-in-Chrome · Native fallback · Cleanup · Two-strike rule

## Naming & bookkeeping

- `audit/shots/<screen>--<state>--<viewport>.png`; full-page variant of tall
  screens: same name + `--full`. Motion bursts: `--t0/--t1/--t2` suffixes.
  One cell = its file(s); tick the moment they exist.
- `mkdir -p audit/shots audit/axe` before the first shot (screenshot tools do
  NOT create parent dirs — this has failed a live run).
- Log oddities inline in the cell ("console error on mount", "created room
  ABC123") — created entities feed the Phase 2 cleanup pass.

## Playwright MCP (default driver)

- Batch by viewport: shoot ALL in-scope cells at 1440×900, `browser_resize`
  once to 390×844, repeat. Never resize per cell.
- `browser_snapshot` (a11y tree) to find what's clickable; screenshots are the
  evidence — a snapshot is not evidence.
- Multi-user: one tab per role via `browser_tabs`, named by role — or the
  app's own bot harness (usually better for timed states).
- State probing: `browser_evaluate` reads actual app state (store, socket
  readyState, `isDisabled()`, `inputValue`) and compares against what the UI
  claims — the P0 detector. DOM probes are also where exact values for
  findings come from (getComputedStyle), never pixel-eyeballing.
- Console per screen via `browser_console_messages`; render errors ride along
  as findings.
- Free unlock: Playwright sets `navigator.webdriver=true` — dev/e2e panels
  gated on it appear automatically.

## Stabilize before shooting (skip ONLY for motion cells)

Inject once per page load via `browser_run_code_unsafe`:
```js
async (page) => {
  await page.addStyleTag({ content:
    '*,*::before,*::after{animation-play-state:paused!important;' +
    'transition:none!important;caret-color:transparent!important}' });
}
```
Plus: pin one deviceScaleFactor for the whole run; use the app's fixed seed /
demo mode when it has one; mask or normalize clocks, timers, and randomized
content (names, avatars). Unstabilized shots make regression diffing noise.
Trap: screenshots that hang or time out with the page loaded fine are usually
a backgrounded-tab compositor stall — call `page.bringToFront()` before each
shot (dogfood receipt: 2026-07-08, both drivers).
Motion cells invert this: no freeze CSS, take a burst — before / mid / after
the trigger — and judge easing from the sequence.

## Axe scan per screen (deterministic a11y findings)

After a screen's first shot:
```js
async (page) => {
  await page.addScriptTag({ url: 'https://cdn.jsdelivr.net/npm/axe-core@4/axe.min.js' });
  // offline fallback: addScriptTag({ path: '<repo>/node_modules/axe-core/axe.min.js' })
  return JSON.stringify(await page.evaluate(async () =>
    (await axe.run(document, { runOnly: { type: 'tag',
      values: ['wcag2a','wcag2aa','wcag21aa'] } }))
      .violations.map(v => ({ id: v.id, impact: v.impact, help: v.help,
        targets: v.nodes.slice(0,5).map(n => n.target.join(' ')) }))));
}
```
Write the returned JSON to `audit/axe/<screen>--<state>.json`. In Phase 3
these auto-become findings with the rule ID cited (contrast → P2; name/role/
keyboard-trap → P1). Axe catches ~57% of WCAG issues — it replaces contrast
eyeballing, not judgment.

## Reaching hard states

- Prefer the app's own affordances from Phase 1: storybook
  (`/iframe.html?id=<story>`), seed/demo scripts, bot harnesses, fixtures,
  feature flags, deep links. Timed states: shrink timers via config/env.
- Empty states: fresh account/room/seed with zero data. Permission variants:
  one context per role; check what appears AND what correctly doesn't.
- Error states: make the real backend reject (bogus code, invalid input) —
  realest pixels. For network-level errors, intercept (below) with
  `route.abort()` or `route.fulfill({status: 500})`.
- **Loading/busy states — the proven recipe** (route interception works ONLY
  inside `browser_run_code_unsafe`; note `setTimeout` is undefined in that
  sandbox — use `page.waitForTimeout`):
```js
async (page) => {
  await page.route('**/api/<path>', async route => {
    await page.waitForTimeout(4000); await route.continue(); });
  const click = page.locator('<trigger>').click();     // don't await yet
  await page.waitForTimeout(600);                      // mid-flight
  await page.screenshot({ path: 'audit/shots/<cell>.png' });
  await click; await page.unroute('**/api/<path>');
}
```
  ORDER MATTERS: install the route and confirm the call returns BEFORE
  clicking — a click that races the route goes through for real (this created
  live rooms in a real run). Expect side effects anyway; log them.
- Reduced motion: emulate `prefers-reduced-motion` where implemented.

## Stress-content trio (screens rendering user content)

One cell per such screen, injected via evaluate or real input:
1. 30-char no-space string (`Wolfeschlegelsteinhausenberger`),
2. the empty/zero variant,
3. the documented maximum (12 players, 100 rows).
Overflow, truncation, and layout collapse are the most common class this
catches; screenshot each.

## Interactive-state cells (one representative per component family)

- `:hover`: `browser_hover` on the representative, shoot.
- `:focus-visible`: Tab-walk via `browser_press_key`, shoot the focused state —
  invisible focus rings are a P1 axe can't see.
- Don't explode the matrix: one button, one input, one card per family.

## Regression diffing (when an archive exists)

```bash
npx odiff-bin audit/archive/<prev>/shots/<name>.png audit/shots/<name>.png \
  audit/diff/<name>.png --threshold 0.05   # or: npx pixelmatch a b out 0.1
```
Run for every same-named pair; nonzero exit = changed. The diff image is an
attention pointer for Phase 3's REGRESSIONS section — the judge adjudicates
intentional vs regression; a pixel gate is never the verdict.

## Claude-in-Chrome (the user's live browser)

- Use when real auth/extension/session state matters or the user co-drives.
  `tabs_context_mcp` first; new tab unless told otherwise.
- `gif_creator` for motion moments (extra frames before/after actions).
- Never trigger native dialogs (alert/confirm) — they freeze the extension.

## Native (iOS/desktop) fallback

- iOS Simulator: `xcrun simctl io booted screenshot <file>.png`; drive by
  accessibility. Note in the spec that motion/haptics were judged at reduced
  fidelity — recommend a device pass.

## Cleanup (end of Phase 2)

Delete/expire every entity the audit created (rooms, accounts, uploads) via
the app's own affordances or seed scripts; what can't be removed gets an
explicit "left behind: …" line in COVERAGE.md. Never leave this implicit —
audits against staging/cloud stacks bill and pollute.

## Two-strike rule

A cell that resists two DIFFERENT reach attempts → stop driving, re-read the
code path that renders it, re-derive the reach. Genuinely unreachable (dead
code, production-only data) → WAIVE with the reason; the waiver is itself a
finding candidate (unreachable state = dead weight).
