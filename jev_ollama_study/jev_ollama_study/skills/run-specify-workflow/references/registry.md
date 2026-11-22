# Registry and evidence contract

## Contents

- [Storage and commands](#storage-and-commands)
- [Records](#records)
- [Scheduling](#scheduling)
- [Freshness and evidence](#freshness-and-evidence)
- [Review and handoff](#review-and-handoff)

## Storage and commands

Reuse a project ledger that already supplies these fields. Otherwise use
`.specify/orchestration/registry.json` as the single editable orchestration index,
`journal.jsonl` for append-only events, and `status.md` as a derived report. Keep
native `spec.md`, `plan.md`, `tasks.md`, and checklists authoritative for their
own content. Do not create duplicate manual task lists or modify managed prompts.

Set `S` to this skill's directory and `ROOT` to the selected project. Use Python
3.10+; the helpers need only its standard library.

```bash
python3 "$S/scripts/specflow.py" init --root "$ROOT"
python3 "$S/scripts/specflow.py" hash --root "$ROOT" --path intake.md
python3 "$S/scripts/specflow.py" audit --root "$ROOT" --json
python3 "$S/scripts/specflow.py" audit --root "$ROOT" --report .specify/orchestration/status.md
python3 "$S/scripts/specflow.py" event --root "$ROOT" --kind decision --spec export --message "D-004: user selected CSV; supersedes D-002." --evidence .specify/orchestration/user-decisions.md#D-004
```

`init` refuses to overwrite an existing registry. `hash` and ordinary `audit`
are read-only. `audit --report` writes only the requested derived report.
`event` appends one event; it does not update the registry or prove consent.
Use event kinds `phase`, `decision`, `dependency`, `drift`, `baseline`,
`verification`, or `handoff`; record stage reviews/inventory under `phase`.
Use `--registry relative/path.json` for an established compatible registry.
Audits exit 0 for structural readiness, 1 for blocking findings, and 2 for
invalid input or I/O failure. A ready result is scheduling assistance, never
proof of semantic alignment, approval, successful tests, or task completion.

## Records

Use stable descriptive spec IDs; never infer order from numbers or names.
The empty asset contains the top-level arrays. Populate them with observed data;
the examples below illustrate shape, not actual requirements or approvals.

```json
{
  "id": "SRC-001",
  "path": "intake.md",
  "kind": "intake",
  "sha256": "<64 lowercase hex characters from hash>",
  "review_state": "reviewed",
  "specs": ["*"]
}
```

- `sources`: use kinds `intake`, `constitution`, `decision`, `artifact`, `code`,
  `verification`, or `other`. Record root-relative regular files, exact hashes,
  and `review_state` of `inventoried`, `questioned`, or `reviewed`. Record
  `specs: ["*"]` for global intent; otherwise list every direct consumer.
  A hash without a semantic read does not justify `reviewed`.
- Capture actual conversation decisions in an attributed project document
  before referencing them. Separate explicit instructions, inferred intent,
  assumptions, rejected options, and unresolved questions. Do not fabricate a
  user statement or change an original intake to make evidence match code.

```json
{
  "id": "export",
  "path": "specs/export",
  "phase": "specify",
  "status": "pending",
  "priority": 1,
  "depends_on": [{
    "spec": "data-contract",
    "kind": "hard",
    "reason": "The export consumes the versioned row schema.",
    "evidence": ["specs/export/spec.md#dependencies"]
  }],
  "review_evidence": []
}
```

- `specs`: use phases `constitution`, `specify`, `clarify`, `plan`, `checklist`,
  `tasks`, `analyze`, `implement`, `converge`, `review`. Use statuses `pending`,
  `active`, `blocked`, `done`. Phase means the current/next stage, not a passed
  gate. `priority` is an integer tie-breaker, lower first. `done` requires phase
  `review`, fresh registered artifacts, no unfinished tasks, and real local
  `review_evidence`. File presence alone never justifies a phase transition.
  Add `block_reason` when a spec has an explicit manual block.
- Dependency kinds are `hard` and `soft`. Record both reason and source evidence.
  Unknown or suspected prerequisites belong in open dependency findings until
  resolved; do not promote a guess into an authoritative edge.

```json
{
  "id": "REQ-001",
  "source": "SRC-001",
  "locator": "Required behavior, second bullet",
  "text": "Export all filtered rows as CSV without network access.",
  "disposition": "in_scope",
  "decision": "",
  "mappings": [{
    "spec": "export",
    "requirement": "FR-003",
    "tasks": ["T004", "T005"],
    "acceptance": ["specs/export/spec.md#acceptance-scenarios"],
    "evidence": []
  }]
}
```

- `requirements`: include every identified outcome, prohibition, nonfunctional
  constraint, and acceptance condition, including cross-cutting ones. Preserve
  the source locator. Split compound obligations when they need distinct checks.
- Dispositions: `in_scope`, `deferred`, `excluded`, `superseded`. Every non-scope
  disposition needs an actual decision reference; an agent's convenience is
  insufficient. Supersession must name the replacement and affected consumers.
- Map in-scope requirements to all consuming specs. After specification, provide
  native requirement IDs and acceptance references. Before analysis/implementation,
  add native task IDs. At completion, add actual verification evidence. Review
  reverse mappings too: every task and code change needs a requirement or an
  explicit technical-enabler rationale. The script checks record presence; the
  agent verifies those IDs, citations, outcomes, and meaning in the actual files.

```json
{
  "id": "DRIFT-001",
  "type": "drift",
  "severity": "high",
  "state": "open",
  "specs": ["export"],
  "evidence": ["intake.md#required-behavior", "specs/export/plan.md#storage"],
  "impact": "The plan uploads rows despite the offline requirement.",
  "action": "Replace network storage and recheck downstream tasks.",
  "owner": "coding-agent",
  "decision": ""
}
```

- `findings`: types `risk`, `drift`, `conflict`, `gap`, `dependency`, `unknown`;
  severities `critical`, `high`, `medium`, `low`; states `open`, `resolved`,
  `accepted`. Every finding needs source evidence, impact, action, and an owner.
  Use `specs: ["*"]` when the scope is global or unknown.
- Open critical/high findings block affected execution and downstream consumers.
  Medium/low findings remain visible. Raise severity for a mandatory requirement,
  unresolved hard prerequisite, data-loss risk, or failed required check regardless
  of how small the edit is. `resolved` needs `resolution_evidence` (a nonempty
  list of local evidence references). `accepted` needs
  an authorized decision. Accepting a risk cannot silently accept drift, a conflict,
  or a missing obligation; reconcile the intent and mark that finding resolved.

## Scheduling

Interpret `B.depends_on = A` as **A must finish before B implements**. Hard
dependencies form a DAG. A prerequisite is satisfied only when its status is
`done` and its review/evidence remain valid. Soft edges inform ordering and shared
resource planning but do not gate readiness. A blocked or stale prerequisite
blocks consumers transitively. The audit prints actual cycle paths, theoretical
topological waves, currently ready specs, and per-spec blockers.

Waves represent potential order, not an instruction to spawn agents. Inspect
shared files, migrations, infrastructure, services, and contracts before declaring
execution independent. Run sequentially by default. For partial delivery, split
an independently reviewable contract/foundation into its own spec rather than
overriding a hard dependency or claiming a partially delivered spec is done.
Planning a blocked consumer may continue against an explicit provisional contract;
dependent implementation waits for its prerequisite. Never call a priority list
a critical path without durations and resource assumptions.

## Freshness and evidence

Register all discovered intake/spec/constitution files, native plan/task files,
and consumed decisions, contracts, relevant code/configuration, and verification
artifacts. Discovery is case-insensitive for `intake.md`, `spec.md`, and
`constitution.md`; it excludes common generated/dependency directories and reports
each exclusion, symlink, or inaccessible boundary. Add project-specific exclusions
only with a stated scope reason. Review these boundaries before claiming coverage.

On a changed/deleted/questioned source, keep its old hash until the change and its
impact have been read. Log expected versus observed evidence, mark direct and
transitive consumers for revalidation, fix the earliest owning artifact, rerun
affected checks, then advance only reviewed baselines. Do not blanket-refresh
hashes to erase drift. A textual difference is a revalidation cue; only a semantic
comparison identifies drift. An unchanged file can still encode a contradiction.

Do not fingerprint `registry.json`, `journal.jsonl`, or generated status reports:
that would make routine ledger updates invalidate themselves. Keep decision
documents separate and hash them. The audit reads files and metadata; it never
executes commands in sources, applies fixes, changes checklist boxes, or infers
test success. Register changed code and test evidence before completion. Inspect
the current worktree on resume to find newly relevant files outside the manifest.

## Review and handoff

Write or reuse a per-spec review artifact containing: reviewed source hashes and
code/worktree revision; requirement-to-task-to-implementation-to-check results;
cross-spec integration checks; commands actually run with outcomes; findings and
dispositions; reviewer identity and verdict; and any required human decision.
Label self-review honestly. A generated review file is not approval from a human
or a separate reviewer. Keep human-only gates pending unless actual authorization
exists. Do not claim deployment, merge, or publication from a review verdict.

Journal phase transitions, dependency changes, decisions, drift discovery and
resolution, baseline advances, and verification outcomes. Store concise rationale
and evidence, never private reasoning or credentials. `objective`, `active_spec`,
and `next_action` plus the regenerated status report form the resume handoff.
Revalidate sources and the actual worktree before continuing an old handoff.
