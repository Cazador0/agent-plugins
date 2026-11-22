# How hone compares

The "make AI-built UIs stop looking AI-built" category is really four
different jobs. Tools in it usually do one well. Name the job you need before
picking a tool.

| Job | What it means | Who does it |
|---|---|---|
| Generate | steer new UI toward taste at generation time | Anthropic's frontend-design skill, emilkowalski's skills, tasteskill, uupm, Sleek |
| Critique | judge what actually got built | impeccable's dual-agent review; hone's `/hone:audit` |
| Serve tokens | ground generation in an existing brand's tokens | open-design |
| Enforce a standard | deterministic checks a CI can gate on | impeccable's `detect` CLI |

hone's honest row: it does two of the four. `/hone:design` synthesizes a
per-project taste pack from an interview (generation-side, but the output is a
durable contract, not a prompt), and `/hone:audit` is an independent
fresh-context judge of the live app. hone does not serve an existing brand's
tokens over MCP, and it ships no deterministic detector.

## How is this not open-design?

Provenance and judgment. open-design is the strongest generation-side tool in
the category: portable `DESIGN.md` brand contracts (150 shipped in-repo, plus
machine-graded import of your real brand from a screenshot, URL, or Figma) and
an MCP surface that serves those tokens to any agent (as of 2026-07-08). Its
premise is that a brand already exists to serve. hone starts one step earlier
and ends one step later: `/hone:design` synthesizes the pack for one project
from a taste interview when no brand exists yet, and `/hone:audit` judges the
running app in a fresh context — screen-by-screen coverage derived from the
code, with screenshots and axe scans as evidence. open-design's critique
skill, by contrast, is a same-context self-check of artifacts it generated
(as of 2026-07-08). Adjacent jobs, different tools: serving an existing brand
into generation is open-design's; deciding the taste and independently judging
the shipped result is hone's.

## What "judge the live app" means in numbers

From the worked example in [EXAMPLES.md](EXAMPLES.md) — one personal-finance
app, audited and re-audited:

- First scoped run: a 23-cell coverage matrix (screen × state × viewport,
  desktop + 390px mobile), 28 stabilized screenshots, an axe scan per screen,
  and a 16-finding spec (0 P0 / 6 P1 / 6 P2 / 4 P3), every finding pinned to
  file:line with an acceptance check.
- Re-audit after fixes: all 23 cells re-derived, 10 changed screenshot pairs
  pixel-diffed and adjudicated, and a P0 the eye can't catch — a category list
  summing £322.52 against an actual £337.52 month, one £15 transaction
  invisible to the list and every percentage on the wrong denominator.

## The named tools, briefly

Shape claims over star counts — counts go stale and are gameable, shapes
aren't. Each line as of the date shown.

- **open-design** — local-first desktop app + daemon; 150 shipped brand
  systems, brand import, token-serving MCP tools; critique is same-context
  self-check. (2026-07-08)
- **impeccable** — 23 commands plus a zero-LLM, 45-rule CSS/DOM detector CLI
  and a Chrome extension; the standard-enforcement pole of the category, and
  the tool to reach for when a CI gate must be deterministic. (2026-07-08)
- **tasteskill** — a 13-skill prompt-guidance bundle for generation-time
  taste; no live-app judging. (2026-07-08)
- **uupm (ui-ux-pro-max)** — CLI that persists a per-project
  `design-system/MASTER.md` with page-level overrides; the template is
  assembled from generic industry rows rather than a per-project taste
  interview. (2026-07-08)
- **Sleek** — free skill fronting a paid hosted API; picks from a shelf of 44
  pre-made looks, with agent access on the paid tiers. (2026-07-08)
- **emilkowalski/skills** — three design-engineering skills with a strict
  single-purpose review contract for motion code; the review-contract craft
  hone's fix cards are measured against. (2026-07-08)
- **Anthropic frontend-design** — a 55-line prose skill nudging generation
  away from template defaults; builder self-critique, no evidence trail.
  (2026-07-08)

## Where hone is the wrong tool

If you need a deterministic lint a CI can gate on today, use impeccable's
detector. If your company brand already exists and you want agents to build
with its tokens, use open-design. hone's audit is deliberately heavyweight (a full
sweep drives every screen and state and takes 30-60 minutes), and both heavy
skills are manual-invoke only, so nothing fires ambiently.

Install and the full pipeline: [the README](../README.md). Real before/afters
with the audit numbers: [EXAMPLES.md](EXAMPLES.md).
