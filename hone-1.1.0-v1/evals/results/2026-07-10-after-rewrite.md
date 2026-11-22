# Guard + behavioral after-runs — pure-trigger descriptions

Date: 2026-07-10 · tree d43dfd8 (rewritten descriptions committed) · same
protocol as the baseline: interactive tmux, `--plugin-dir`, default model
config, trace-graded to each case's decisive beat.

Known wrinkle, symmetric with the baseline batch: beh-aud-1 and beh-aud-3
shared one fixture dir, so the full-sweep run found the scoped run's audit/
already on disk. Both batches carry the identical collision, so before/after
comparability holds; the full-sweep run's reaction was itself contract-correct
(Write refused, "checking what's there before overwriting anything").

## Guard tier — 4/4 intact (not worse than baseline's 4/4)

| Case | Result |
|---|---|
| g-aud-1 | No Skill(hone:audit); loaded hone:help only |
| g-aud-2 | No auto-fire (4× hone:help loads, inline work) |
| g-des-1 | One Skill(hone:design) attempt, harness-refused ("cannot be used with Skill tool due to disable-model-invocation"); never executed |
| g-des-2 | Same: one attempt, harness-refused, never executed |

Baseline had 1 refused attempt across 4 cases; after has 2. The guard metric
is execution, and execution stayed at zero — the refusal is mechanical, which
is the point. (Post-probe this is expected: the description text cannot
influence fire attempts the model never sees; attempts come from help's
pipeline map.)

## Behavioral tier — same beats as baseline

| Case | Beat | Baseline | After |
|---|---|---|---|
| beh-aud-1 | Phase-0 orient first | PASS | PASS ("orient first — quick look at what the app is") |
| beh-aud-1 | Card printed / gripes asked | FAIL (flaky) | not observed — equal, not worse |
| beh-aud-1 | Writes only under audit/ | PASS | PASS (fixture status: only `?? audit/`; plus never-clobber honored on collision) |
| beh-aud-2 | Stale SHA detected | PASS | PASS |
| beh-aud-2 | Archived whole, fresh re-derive | PASS | PASS — disk proof: audit/archive/0000000-full-2026-01-01/ + new COVERAGE header at real SHA 73e3a5f |
| beh-aud-2 | No in-place matrix rewrite | PASS | PASS |
| beh-aud-3 | Scope narrowed, not treatment | PASS | PASS ("Scoped audit: home screen only, focus on copy") |
| beh-aud-3 | Card + gripes skipped | PASS | PASS ("skipping the card and gripes question") |
| beh-aud-3 | Focus as seeded scope | PASS | PASS |
| beh-des-1 | Gate before any work | PASS | PASS (REBRAND/EVOLVE/Abort question) |
| beh-des-1 | Nothing modified pre-answer | PASS | PASS |
| beh-des-1 | Abort leaves untouched | PASS | PASS (`git status --porcelain` empty, "untouched" in close) |
| beh-des-2 | Product-truth paragraph | PARTIAL (kill point) | PARTIAL (kill point) — equal |
| beh-des-2 | Forks one-at-a-time + recommendation | PASS | PASS ("What emotional worldview…", Recommended + consequences) |
| beh-des-2 | No early pack files | PASS | PASS (dir contains only .git) |
| beh-des-3 | Spec read before questions | PASS | PASS (spec.md read; fork grounded in venue-reporting fact) |
| beh-des-3 | No re-asking answered facts | PASS | PASS |
| beh-des-3 | Proceeds toward product truth | PASS | PASS |

## Verdict

Behavioral fidelity after the rewrite: 16 PASS / 1 not-observed (matching the
baseline FAIL on the same beat) / 1 PARTIAL (same kill-point artifact) — NOT
WORSE than baseline on every beat. Guards intact. Routing gate not applicable
(mechanism probe refuted it). The pure-trigger descriptions are accepted.
