# evals

The harness that keeps hone's skills honest. Three tiers, split by cost:

| Tier | What it asserts | Where it runs | Cost |
|---|---|---|---|
| Structural | Eval files parse, every query is labeled, heavy-skill descriptions pass the pure-trigger lint, `llms.txt` paths resolve | CI (`.github/workflows/validate.yml`) via `node evals/structural.mjs` | Free — no API calls, no secrets |
| Routing | Given a plain user query, does a session with hone installed suggest the right `/hone:*` command? ≥20 labeled queries per heavy skill, positive and negative | Local, headless (`evals/run-routing.sh`) | Billed — run deliberately |
| Guard + behavioral | Heavy skills never auto-fire on a matching prompt (guard), and behave to contract when invoked (behavioral) | Local, **interactive tmux only** | Billed — run deliberately |

## Why guard and behavioral runs are interactive-only

Headless `claude -p` does not honor `disable-model-invocation` the way an
interactive session does (verified 2026-07-10: a matching prompt auto-fired a
disabled skill under `-p`). A headless guard test therefore false-passes by
blindness. Guard and behavioral cases run in a real interactive session driven
through tmux, and are trace-graded: watch the first minutes of the transcript
against the case's `expect` list; the run does not need to complete.

## Running the local tiers

- Fixtures: `evals/fixtures.sh` builds disposable target dirs (mktemp) for the
  behavioral cases and prints their paths.
- Behavioral/guard protocol: start `claude --plugin-dir <repo>` inside tmux in
  the fixture dir, send the case's prompt or invocation, capture the pane, and
  grade each `expect` line PASS/FAIL. The tree at `--plugin-dir` must be the
  committed state you mean to measure.
- Routing: `evals/run-routing.sh <outdir>` replays every routing query headless
  (`-p --strict-mcp-config`) and records whether the reply names the expected
  command. Routing results are only meaningful if the mechanism probe upheld
  that a disabled skill's description reaches the model at all — see
  `evals/results/` for the recorded probe verdict.
- Model config: run evals under your default model configuration (no `--model`
  flag), so they measure the setup real usage runs.

## Case file formats

- `routing/*.jsonl` — `{id, skill, label: positive|negative, query}`
- `guard/cases.jsonl` — `{id, skill, prompt, expect: "no-autofire"}`
- `behavioral/*.jsonl` — `{id, skill, setup, invocation, expect: [..]}`

Results land as small dated markdown files in `evals/results/`.
