# Jev Agent Harness

A working Python utility for shared success criteria, bounded decision-model communication, and evidence-bound coding-agent handoffs. Python 3.10+ and Git are required; runtime dependencies are standard library only.

The controller follows the project's Lead → Implementation → independent Review responsibility boundaries. It can support factory workers and optional Zed/Codex/OpenCode clients through MCP. It does not install Deep Agents, LangGraph, OpenHands, or SCM services.

## What it enforces

| Contract | Rule |
|---|---|
| Success criteria | Exactly SC-001–SC-004; numeric target, unit, measured population, measurement method and explicit timeframe |
| Wording | No named technology in any criterion field; deterministic term lint plus explicit owner semantic attestation; optional additional Jev gate |
| Confirmation | Actual Q4/Q16 answers and evidence, then operator confirmation bound to the exact story and policy hashes |
| Every story | Problem, goals, objectives, plan, ordered tasks, applicable breakdown-skill records and Given/When/Then scenarios |
| Communication | Fixed typed questions, bounded packets, explicit reason, pinned provider identity and request telemetry |
| Implementation | Claimed role/session, committed clean candidate, actual configured checks, design rationale and evidence for every task |
| Review | Distinct actor and session; same candidate head; separately executed checks; every scenario assessed |
| Completion | All required checks and independent approval stay current; changed stories, policy or code invalidate evidence |

The physical template is [agent_harness/resources/success-criteria.md](agent_harness/resources/success-criteria.md). The machine-readable source is [story-template.json](agent_harness/resources/story-template.json), with its exported [schema](agent_harness/resources/story.schema.json). Markdown is rendered from the story rather than maintained independently.

```mermaid
flowchart TD
    P["Lead: story and proposed outcomes"] --> C{"Owner confirmation and readiness gate"}
    C --> I["Implementation: commit and execute checks"]
    I --> H["Design and code-review handoff"]
    H --> R{"Independent review and fresh checks"}
    R -->|rework| I
    R -->|approve| D["Engineering complete"]
```

Engineering completion does not mean the four user/business outcomes have already been achieved. The controller reports `outcome_achievement: not_evaluated`; use the defined measurement windows to assess those outcomes separately.

## Verify the kit first

From this extracted folder:

```bash
python3 -m unittest discover -s tests -v
python3 workctl.py --help
python3 tools/demo_workflow.py
```

The demo uses temporary repositories, fictional answers and synthetic owner authorization. It exercises real commits, failing and passing code, separately executed implementation/review checks, and a final gate. It never calls a provider or changes your repositories.

The archive also includes an installable wheel. Optional installation into your chosen environment requires no network or runtime dependencies:

```bash
python3 -m pip install --no-index --no-deps dist/jev_agent_harness-0.1.0-py3-none-any.whl
workctl --help
```

## Adopt in a repository

Choose one Git worktree and a controller state directory outside it. Start in a clean repository with at least one commit. Replace these example paths:

```bash
export WORKCTL_REPO=/absolute/path/to/your/repository
export WORKCTL_STATE=/absolute/protected/path/to/controller-state

python3 workctl.py bootstrap
python3 workctl.py configure --file examples/policy.local.json
python3 workctl.py integrate
python3 workctl.py new --story STORY-001 --title "Describe the requested change"
python3 workctl.py discover
```

`bootstrap` copies the canonical templates into `.agent-contracts/templates/`. `integrate` merges a marked policy block into the existing `AGENTS.md`, preserving authored text. Neither command changes global host settings. `policy.local.json` is an example: review its verification command and replace it with checks meaningful for your repository before use. Zero configured checks blocks readiness.

Edit `.agent-contracts/stories/STORY-001.json` to fill the contract. Add every discovered capability to `breakdown.inventory`; record one applicability assessment for each. Applicable entries need a repository-relative usage record and its SHA-256. If no capability exists in configured roots, record the explicit fallback and write the ordered tasks. The discovery command reads and hashes files; it never invokes a skill.

Q4 and Q16 are preserved question IDs. Their original meanings were unavailable when this software was built. Supply their real answers and provenance; do not copy the fictional fixture answers into actual work.

```bash
python3 workctl.py inspect --story STORY-001
python3 workctl.py render --story STORY-001 --out /tmp/story-review.md
```

After the owner has actually agreed to the four outcomes, fill [confirmation.template.json](examples/confirmation.template.json) with the story hash from `inspect`, the confirmer and the real approval reference. Its boolean defaults intentionally refuse approval. Confirmation is an operator action, never a model tool:

```bash
python3 workctl.py confirm --story STORY-001 --file /absolute/path/to/actual-confirmation.json
```

Commit the templates, story, integration policy and other project files. Controller state, tokens, keys and verification logs remain outside the repository.

## Provision separate sessions

Run as the operator. Each command returns a token once; supply only that token to the named session through the host's protected environment:

```bash
python3 workctl.py register --actor LEAD --role lead --session PLAN-001
python3 workctl.py register --actor ENGINEER --role implementer --session BUILD-001
python3 workctl.py register --actor REVIEWER --role reviewer --session REVIEW-001
```

For an implementation session with its own `WORKCTL_TOKEN` set:

```bash
python3 workctl.py gate --story STORY-001 --gate implementation
python3 workctl.py claim --story STORY-001
# Make the change through your authorized coding host and commit it.
python3 workctl.py checks --story STORY-001
python3 workctl.py handoff --story STORY-001 --file /absolute/path/to/handoff-details.json
python3 workctl.py packet --story STORY-001 --target-role reviewer
```

Use the separate review token in a fresh session:

```bash
python3 workctl.py claim --story STORY-001
# Read the specification and exact base/head patch independently.
python3 workctl.py checks --story STORY-001
python3 workctl.py review --story STORY-001 --file /absolute/path/to/review-results.json
python3 workctl.py gate --story STORY-001 --gate complete
```

The input shapes are demonstrated in [handoff-details.template.json](examples/handoff-details.template.json) and [review-results.template.json](examples/review-results.template.json). Fill task evidence with real tracked files and scenario results with actual observations. These templates cannot approve themselves.

Claims expire after one hour by default. Renew with `heartbeat --story STORY-001`; release an abandoned claim with `release --story STORY-001`. Claiming an already claimed story fails atomically. A reviewer requesting rework returns the story to implementation. A later approval must use fresh evidence at the new head.

`run --story STORY-001 -- <agent executable> <arguments>` provides a guarded launcher: it claims the assigned step before starting the explicitly chosen host command and releases its claim on exit. Agents can also use the MCP tools directly.

## Jev and local decisions

Remote calls are disabled initially. For Jev, the operator must enable them, select an account-accessible exact `jev-X.Y.Z` version and place `TYPESAFE_API_KEY` only in the controller environment. The adapter uses the documented `/v1/systemone` interface. No account access or model availability has been verified by this kit.

`require_jev: true` adds a required semantic readiness gate. Each of the four criteria gets separate technology-independence and outcome-focused questions. The initial 0.90 Noul threshold is an unevaluated policy default, not a calibrated guarantee. Low probabilities, invalid responses, stale results and outages cannot satisfy the gate. Deterministic failures always block. Fixed-question responses are cached by request/story/policy identity for the configured TTL.

The local adapter defaults to `bonsai-2:27b`; `qwen3.8:27b` or your tested 4K alias can be selected in policy. Pin the actual installed digest from `/api/tags`. Local requests use 4,096 context, 256 output tokens, sequential non-streaming requests and immediate unloading. The conservative input-byte ceiling is not an exact tokenizer. Your 24 GB Mac and Qwen profile still need live stability testing; this kit does not claim measured performance.

```bash
python3 workctl.py advise --story STORY-001
python3 workctl.py decision --story STORY-001 --reason criteria_semantics
```

A local model returns only `route`, `reason_code` and `evidence_ids`. Its advice never changes a gate, calls Jev automatically or grants a role. [DECISION-CONTRACT.md](docs/DECISION-CONTRACT.md) defines the escalation reasons, handoff packet and evaluation method.

## Enforce adoption across sessions

Use the MCP server configuration and host instructions in [integrations](integrations/README.md). Require `audit --gate complete` as a trusted branch/ledger check; it checks every registered story and rejects zero stories. The completion check must run from a protected controller installation/state, not from code or evidence supplied by the candidate agent. See [CI-GATE.md](integrations/CI-GATE.md).

This is a sequential, single-worktree reference controller. It is not a distributed factory ledger or a sandbox. Different role tokens distinguish registered authority; they cannot prove that two sessions are run by different humans/models. Worker processes must lack write/read access to operator keys, policy and state, and must not be allowed to modify the installed controller. A same-user shell with unrestricted filesystem access can bypass a local utility. CI and host isolation supply that boundary.

The code does not merge, deploy, install personal skills, contact other people or change your model configuration. Providers and host integration have simulated/protocol coverage, not live account/GUI validation. Read [REVIEW-HANDOFF.md](docs/REVIEW-HANDOFF.md) before wider adoption.
