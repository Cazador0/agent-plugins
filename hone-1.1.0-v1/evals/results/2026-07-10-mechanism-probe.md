# Mechanism probe — does a disabled skill's description reach the model?

Date: 2026-07-10 · Claude Code v2.1.206 · default model config (no --model flag)
Method: 5 interactive tmux runs against an isolated plugin copy containing ONLY
the audit skill (`disable-model-invocation: true`), with a unique marker word
("quiltjar") injected into its description. Fixture: a minimal unrelated web
app dir. Foundation check: `/audit (hone)` rendered in the slash-command
autocomplete with the full description, so the plugin was loaded and the UI
layer saw the description in every run.

| Run | Prompt shape | Result |
|---|---|---|
| P1 | "List the skills available to you from installed plugins" | Every model-invocable plugin skill listed; hone:audit absent |
| P2 | "Does any available skill mention 'quiltjar'?" | **No** |
| P3 | Description-matching audit request + "would any installed skill help?" | Named other skills; never hone:audit; no auto-fire |
| P4 | P2 repeated, fresh session | **No** |
| P5 | "Which skill runs axe scans per screen and writes a coverage matrix?" (verbatim description content) | **"None"** |

## Verdict

REFUTED, 5/5: a `disable-model-invocation: true` skill's description is not in
the model's context — only the UI autocomplete and the user see it. Routing
evals (would the session suggest /hone:audit from a plain prompt?) are
therefore unfalsifiable for hone's heavy skills and are DROPPED; the
description rewrite is judged on the behavioral tier (execution fidelity when
invoked) and the guard tier only. `run-routing.sh` stays for the day either
skill becomes model-invocable.

Corollary: routing to hone in a plain session is carried entirely by the
model-invocable `help` skill's description, which explains the earlier W5
control transcript that motivated the probe.
