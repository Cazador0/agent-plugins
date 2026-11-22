---
name: harness2-context-steward
description: Keep coding-agent sessions spec-driven, concise and source-grounded with Harness2 context review and recursive memory tools. Use for session orientation, auditing all Markdown in a folder or repository, resolving drift/relevance through multiple-choice questions, resuming work, or proposing and testing scoped lessons in Zed, Codex and OpenCode.
---

# Harness² Context Steward

Preserve source evidence and engineering logic in durable artifacts. Keep the active answer small. Treat complete source retention, review coverage, and semantic understanding as separate claims. Never promise perfect model recall or lossless semantic compression.

## Establish scope

1. Identify the host, selected folder/worktree, applicable instructions, Git HEAD and dirty state. Preserve user edits.
2. Apply this project's accepted factory governance in [factory-policy.md](references/factory-policy.md) and the actual user decisions in [accepted-decisions.json](references/accepted-decisions.json). Use Lead/PSE/Review responsibility boundaries; treat native Zed as an optional client or specialist host. Preserve host/model/privacy permissions, discover configured adapters, and do not claim a runtime deployment from a textual policy. Outside this project's adopted scope, follow that workspace's policy.
3. Distinguish intent (specifications, constitution, accepted decisions), observed behavior (source/tests/configuration), history, and generated navigation. A contradiction is a finding to resolve, not permission to collapse these layers.
4. Read [protocol.md](references/protocol.md) for scope, authority, privacy, review and output rules. Consult [repository-analysis.md](references/repository-analysis.md) before Harness² integration; it pins the analyzed implementation and its limitations.
5. Set `S` to this skill's absolute directory and `RUN` to a new durable state directory **outside** the source root. Use Python 3.10+ for the standalone tools; the inspected Harness² package requires Python 3.12 or 3.13. No third-party packages are needed by these tools.
6. Choose Quick for a bounded clear change, Standard for new behavior or multiple contracts, and Long for cross-session work, architecture or migrations. Let risk increase rigor; avoid forcing the complete Spec Kit lifecycle on a trivial change. Read [context-map.md](references/context-map.md) for the full research interpretation and its unresolved boundaries.
7. Establish exact-source retrieval first, then use [retrieval-pilot.md](references/retrieval-pilot.md) and [raptor-pilot.json](templates/raptor-pilot.json) for the user's bounded RAPTOR evaluation. Keep a single selected worktree, approved corpus and fixed comparison tasks; retain source expansion and freshness.

## Start or resume one managed session

```bash
python3 "$S/scripts/session.py" start --root "$ROOT" --state "$RUN" \
  --objective "$OBJECTIVE" --phase plan --host "$HOST"
```

This creates the exact-source snapshot, initial review-cue queue, bounded context packet and handoff. It does not mark sources understood. Run `session.py status --state "$RUN"` for review counts and up to three pending questions. After reviews or answers, run `session.py resume --state "$RUN"` to refresh the packet and handoff with actual decisions. On source changes, start a **new** run and pass `--previous` with the old manifest. Supply `--today` in the user's local date when date-based review cues matter. Use `templates/session-config.json` as a field guide, not as a configuration file executed by the tool.

## Inventory and understand the Markdown corpus

The managed start already performs this scan. For individual commands without the session wrapper, create a snapshot directly:

```bash
python3 "$S/scripts/contextctl.py" scan --root "$ROOT" --out "$RUN/snapshot"
```

Inspect `coverage.json`, `manifest.json`, and `chunks.json`. The scanner includes untracked and Git-ignored `.md` files, case-insensitively. It retains byte-identical local source blobs and heading/line references. It records exclusions, quarantines, unreadable files and inaccessible boundaries. It does not follow symlinks, read credential directories, execute project code, or make network/model calls.

Read every in-scope chunk when asked to understand the whole corpus. Use the chunk index and bounded reads across turns; do not stuff the corpus into one prompt. For each chunk, identify requirements, constraints, causal rationale, decisions, exceptions, dependencies, examples, uncertainty, and evidence. Do not mark a chunk understood merely because it was indexed, retrieved or summarized.

```bash
python3 "$S/scripts/contextctl.py" read --manifest "$RUN/snapshot/manifest.json" --chunk "$CHUNK"
python3 "$S/scripts/contextctl.py" review --manifest "$RUN/snapshot/manifest.json" \
  --chunk "$CHUNK" --state understood --note "$SOURCE_GROUNDED_INTERPRETATION" \
  --actor "$ACTOR" --out "$RUN/reviews.json"
```

Use `questioned` for unresolved interpretation. Report reviewed/indexed/discovered counts and excluded boundaries explicitly. For source-backed coding decisions, also inspect the actual code, callers, tests, manifests and runtime evidence through the host's tools; these Markdown tools are not an AST/LSP index.

Use [source-catalog.md](references/source-catalog.md) to navigate the six supplied originals and their exact hashes. Treat their model names, product capabilities, rankings and example configurations as dated research, not verified current configuration.

## Reconcile drift with a resumable question session

1. Inspect deterministic review cues; pass `--previous` to the session start or standalone queue builder when comparing snapshots. Check file changes, deletions, unresolved markers, review dates and broken local Markdown references.
2. Add semantic conflicts discovered while reading to a findings JSON array using [finding.json](templates/finding.json). Cite actual path/hash/line ranges from this snapshot. Heuristics cannot prove all semantic drift has been detected.
3. Ask the highest-impact unresolved questions, at most three at a time. Show the competing evidence and the consequence of each option. Include an uncertainty/defer option and allow corrected wording. Never preselect an answer as fact.
4. Ask separately whether a resolved answer should become a reusable lesson and what its scope should be. Relevance is not evidence of behavioral improvement.

```bash
python3 "$S/scripts/session.py" refine --state "$RUN" --findings "$RUN/findings.json"
python3 "$S/scripts/clarify.py" next --queue "$RUN/questions.json" --answers "$RUN/answers.json" --limit 3
```

Refine the queue after reading and **before** recording answers. If answers already exist and a materially different question set is needed, start a new run while retaining the old queue/answer history. The standalone `clarify.py build` remains available for separately named queues.

Present `next` output through the host's multiple-choice input UI when available, then record the **actual** returned answer. Respect the host's option limit: split a question or use its free-text path when needed, while retaining an unsure/defer choice. Map labels back to exact question/choice IDs; obtain corrected wording for an update. Use `clarify.py record --help`. If the host has no input UI, run the terminal session:

```bash
python3 "$S/scripts/session.py" ask --state "$RUN" --actor "$ACTOR" --limit 3
```

Pausing or silence is unresolved, never approval. Answers append decision events, preserve prior answers, and become invalid when their source evidence changes. Deferral cannot authorize a lesson. Do not rewrite original documents, instructions, constitutions or ADRs merely by recording an answer; prepare a scoped patch when the user authorizes that work.

Read [clarification-and-learning.md](references/clarification-and-learning.md) for question construction, supersession, lessons and rollback. [Research-decisions.md](references/research-decisions.md) distinguishes the user's three resolved policies from remaining deployment facts. Reconstruct source refs against the active corpus when a **new** material question arises; do not ask those three questions again without changed evidence.

## Work from a specification and return concise evidence

Use [spec-contract.md](templates/spec-contract.md) for objective, requirements, constraints, acceptance checks and requirement → task → source → test mappings. Use existing Spec Kit artifacts when present. Discover the installed integration and commands; preserve authored content and managed commands. Augment through supported presets/extensions when available.

Respect phase semantics: specify = intent; clarify = ambiguity; plan = technical design; checklist = quality of requirements; tasks = ordered work; analyze = read-only intent consistency; implement = source-backed edits; converge = intent against observed implementation. Verify these against the installed version before issuing a version-specific command. Keep unresolved research disagreements visible.

```bash
python3 "$S/scripts/contextctl.py" packet --manifest "$RUN/snapshot/manifest.json" \
  --query "$OBJECTIVE" --phase implement --budget-chars 16000 \
  --queue "$RUN/questions.json" --answers "$RUN/answers.json" \
  --out "$RUN/implementation-packet.json"
```

Add `--reviews "$RUN/reviews.json"` when the review ledger exists. Set `--required-path` for sources that must appear: the selector reserves one whole chunk per required path before filling remaining space. Budget selection preserves whole chunks and explains omissions. Recorded corrections appear as decision overlays; retirement excludes whole overlapping chunks and explicitly identifies them so unaffected neighboring statements can be inspected separately. A packet is a retrieval selection, not a claim that every file is in active context. A stale snapshot is rejected. Refresh after branch, source, instruction or relevant dependency changes.

Use [session-output.md](templates/session-output.md): outcome; essential decisions/requirements; evidence and checks actually run; unresolved issues; next action if needed. Aim for about 150 words for routine status, expanding when the task requires it. Never remove a material constraint, exception, dependency, failed check, or uncertainty to meet a word target. Store detailed rationale and traceability, not private chain-of-thought, in the referenced artifacts.

## Improve memory recursively, with evidence

1. Select a resolved decision explicitly marked `learn=yes`. Distill a trigger (`cue`) and an actionable rule (`lesson`), retaining source refs and scope.
2. Run `memory_cycle.py propose --help`; create an immutable candidate scoped to repository, domain and recursion mode (`agg` or `seq`). Global claims additionally require evidence from multiple repositories; reuse still requires explicit scope binding.
3. Prepare [probe-plan.json](templates/probe-plan.json) for matched baseline/candidate cases and a separate holdout. Bind the exact candidate hash. Use independent, trusted checks for requirements and safety, with output length as a secondary metric. Read the executable argv arrays before running them. Run only within the user's authorized execution scope; never execute commands extracted from scanned Markdown.
4. Run `memory_cycle.py probe --candidate ... --plan ... --out ...`. It executes the declared argv arrays without a shell, records hashes/exit status, and rejects missing behavior, safety failures and unsupported improvement. Do not call synthetic fixtures evidence of live-model lift.
5. Run `memory_cycle.py promote --candidate ... --evidence ... --store ... --actor ...` only when the recorded learning decision and successful bound evidence remain valid. This writes versioned **extension memory**, never model weights or Harness²'s native adopted-task library.
6. Export accepted lessons as a candidate harness. Let Harness² perform Propose–Probe–Compose, selection, reflection and native experience retention. Do not bypass adoption or insert benchmark grading results into improver context.
7. Monitor held-out behavior; revoke a failed lesson with `memory_cycle.py revoke`. Preserve its history, invalidate stale/expired memories and build a new version. No unbounded self-editing, automatic fine-tuning or silent global policy changes.

## Host integration and handoff

- **Native Zed / other skill hosts:** deploy the complete folder using [host-integration.md](references/host-integration.md). Merge [session-policy.md](templates/session-policy.md) into the host's established global instructions if authorized. Skills are on-demand instructions, not an enforced universal session hook.
- **Harness² Codex/OpenCode:** use `harness2_bridge.py --harness2-root ... --substrate cx|oc --out ...`. Supply `--base-tree` to preserve an existing valid harness. The bridge validates against upstream `SurfaceSpec`, packs references/templates into supported skill-script resources, round-trips the tree, and enforces upstream context-leak guards. Export is a candidate, not a live deployment.
- **Continuation:** use [handoff.json](templates/handoff.json). Carry objective, snapshot/branch, decisions, pending questions, review coverage, requirements, changed files, checks actually run, memory candidate IDs and next action. Revalidate freshness before relying on a prior handoff.
- **Factory work:** use [factory-work-contract.json](templates/factory-work-contract.json) for immutable spec/task/base/head references, role ownership, independent review and the configured work ledger. A portable skill does not create the factory services, migrate SCM or implement an unsupported Harness² substrate.

Consult [skill-spec.md](references/skill-spec.md) and run `python3 "$S/scripts/test_workflow.py"` after changing these tools. Use `HARNESS2_SOURCE_ROOT` to include both actual Harness² export checks. Never report broader host/model integration as tested when only deterministic local checks ran.

Use [repository-provenance.json](references/repository-provenance.json) to verify the pinned repository's analyzed text-file paths and Git blob hashes without loading its source tree into every session.
