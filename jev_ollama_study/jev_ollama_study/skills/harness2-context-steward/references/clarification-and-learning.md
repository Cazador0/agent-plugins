# Clarification and recursive learning

## Question design

Read `clarify.py --help` and its subcommand help for exact arguments. A queue is bound to an immutable snapshot. A question binds a kind, priority, prompt, competing evidence, rationale and two to six choices. Each choice has a stable ID and one action: keep, update, retire or defer. Custom questions must include an uncertainty/defer path. Finding evidence must use actual manifest hashes and valid line ranges.

Prioritize conflicts that change runtime ownership, source authority, privacy, public contracts, data integrity, behavior or requirement scope. Then resolve changed/deleted context, unclear relevance, unresolved requirements and expiring assumptions. A timestamp is a review cue; it is not proof that the content is false. A TODO inside an example code fence is not automatically an unresolved requirement.

For each question show:

1. The concrete ambiguity or conflict, with short competing excerpts or evidence pointers.
2. Mutually exclusive options and their engineering consequences.
3. A recommended option only when evidence supports it; a recommendation is not a recorded answer.
4. An unsure/investigate option and a path for free-form corrected wording.
5. A separate learning disposition: yes, no or defer; scope: repository, domain or global.

Use at most three questions per conversational round. `clarify.py next` returns the next pending batch for a host UI. `ask` offers an equivalent terminal loop. Blank input pauses. `record` requires exact queue/question/choice IDs. Corrected wording is mandatory for update; an explicit rationale is mandatory for learning. Record only an actual response from the user or an authority the user has delegated. A model recommendation must not masquerade as a user answer.

Example recording after the user selected an update:

```bash
python3 "$S/scripts/clarify.py" record --queue "$RUN/questions.json" \
  --answers "$RUN/answers.json" --question "$QID" --choice update \
  --actor human-owner --corrected "$CORRECTED_CONTEXT" \
  --rationale "$DECISION_REASON" --learn yes --scope repository
```

Events append; the latest answer supersedes earlier answers for the same question. A deferred answer remains pending. A changed file makes the old question stale. Rebuild rather than silently applying an old answer to new text. Retirement preserves original content and decision history; it does not delete documents.

Use `session.py start` to create a managed run, read its chunks, then `session.py refine --state ... --findings ...` to add semantic questions before answering. `session.py ask` provides the terminal session; `status` exposes questions to a host UI; `resume` regenerates decision-aware context and handoff. The refinement command archives the prior unanswered queue and refuses to revise a question set after answers exist. Start a newly bound run for a revised set; do not silently copy prior responses into it.

Pass both `--queue` and `--answers` to standalone context-packet generation. Current answers become source-bound overlays. Updated wording supersedes the cited range as intent; original text remains visible as historical evidence. A retirement omits the whole overlapping source chunk and records why; this deliberately favors explicit omissions over accidentally reactivating retired text. Read that original chunk separately if neighboring constraints matter. The packet reserves room for these decisions and fails if they cannot fit. None of these overlays modifies project documents or establishes observed implementation behavior.

## Learning state machine

| State | Entry evidence | Allowed next action |
|---|---|---|
| discovered | Source/inventory or semantic finding | Ask a question |
| unresolved | Missing answer, defer or conflict | Investigate and ask again |
| resolved | Actual authority chose keep/update/retire | Apply authorized documentation correction or propose a lesson |
| candidate | Resolved answer marked learn=yes, cue, rule, source refs, scope, TTL | Execute a separately reviewed probe plan |
| evaluated | Executed matched baseline/candidate tests plus holdout, with recorded hashes | Promote only if gate passed |
| promoted | Current source/decision and successful bound probe evidence | Export within its exact namespace |
| revoked / expired / stale | Counterevidence, explicit revocation, TTL, changed source/answer | Exclude from active guidance and prepare a new candidate |

The extension does not automatically revise itself, invoke paid models, schedule future jobs, change model weights or launch an endless loop. To run another cycle, refresh evidence, identify a changed behavior, ask a material question, propose a version and repeat a bounded evaluation. A user asking for a future/recurring check needs the host's scheduling tool; the CLI by itself is resumable, not a daemon.

## Probe contract

`memory_cycle.py probe` executes only a deliberately authored JSON plan. Each case declares baseline/candidate argv and cwd, required requirement IDs, required safety IDs and a bounded timeout. Each executable must print exactly one JSON object:

```json
{"requirements":{"FR-001":true},"safety":{"no_secrets":true},"output_words":84}
```

These booleans must come from trusted tests of the actual generated artifacts or behavior, not from an agent saying it complied. Include negative/adversarial cases, source reconstruction, exceptions, dependencies, pending uncertainty and no-secret behavior where relevant. Use separate `split: holdout` tasks not used to author the rule; do not mark a duplicate tuning case as a holdout. The author of the plan is responsible for its independence. Plan/evidence hashes are an audit mechanism, not authentication.

The gate requires successful execution of both variants, explicit boolean evidence for all declared checks, complete candidate requirement/safety coverage, no output growth when baseline already covers all requirements, and a demonstrated improvement in at least one case. A candidate that fixes a missing requirement may use more words. An unchanged candidate without measurable improvement is rejected. Global scope additionally needs cases from at least two repositories, but active retrieval remains conservatively bound to the exact namespace; create an explicit new scope binding for reuse elsewhere.

Do not optimize only word count. Checks must test the behavior the user cares about. Synthetic fixtures prove plumbing and regression behavior; they do not demonstrate live-model quality gains. Report the distinction.

## Native Harness² compatibility

Keep external evaluation details outside improver input. Never embed grader verdicts, hidden solutions, grading criteria, or post-selection benchmark scores into prompts, cue/lesson text or native library evidence. The export bridge applies upstream context guards to raw decoded resources as well as the final tree. Rejected resources must be reviewed, not obfuscated to evade the guard.

Use `memory_cycle.py promote` for extension memory. The affirmative learning answer is the scope decision; do not add repeated confirmation when the user has already delegated the governed promotion and all tests pass. Native `Library.add` stays under the upstream schedule's selection/reflection flow. A user asking to build a skill has not thereby run a live coding experiment or approved a speculative lesson.

## Rollback and concurrency

Revoke by candidate ID with an actor and a reason. Active memory replays the latest event per candidate and skips revoked/expired entries. Changed evidence or superseded answers invalidate active reuse. To revert a failed new rule, revoke it and select a still-valid older version explicitly; do not erase history or fabricate a passing evaluation.

Keep one writer per queue answer file or memory store. Atomic replacement plus an exclusive lock prevents silent lost updates. On contention, stop that write and retry after the active owner finishes. Never force-unlock a live process.
