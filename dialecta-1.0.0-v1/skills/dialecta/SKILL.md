---
name: dialecta
description: "Spin up an N-agent milestone-based saga for a multi-system feature. Configurable agent roster (default 3 = reviewer ⇄ implementer ⇄ UI agent; user can add/remove/rename agents with per-agent model + temperature). Workflow always starts with a dedicated PRD agent in a separate terminal that runs a clarifying-questions loop with the user until the plan is locked; only then does the skill generate paste-ready prompts for the rest of the roster. Includes file/marker contracts, monitors, localhost UI viewer (Chat / Status / Graph / Q&A / Comments / Directives / Todos tabs with highlight→ask), and the full PA1–PA11 / Rule 1 / symmetric-concerns protocol playbook. Use when the user wants to break a complex cross-repo feature into milestones with dedicated agents. Triggers: \"set up dialecta\", \"wire the reviewer-implementer loop\", \"spin up the saga\", or whenever a user describes a multi-step cloning/migration/refactor that wants a milestone gate."
---

# dialecta — N-agent milestone saga

A **configurable multi-agent collaboration pattern** with a localhost UI surface. Agents collaborate over a shared file-based chat doc; one of them owns the localhost viewer that renders the state; the user steers via inline highlight→ask actions on the running chat log.

The default roster is 3 working agents (**reviewer** + **implementer** + **UI agent**), plus a 4th setup-only **PRD agent** that runs first and exits once the PRD is locked. The user can override the roster during the Phase 0 config interview — add a 4th working agent (e.g. a security reviewer), drop the UI agent (text-only flow), rename roles, or change per-agent model + temperature.

This skill is **the playbook**. Apply it when the user asks for it. See also `README.md` (this directory) for the user-facing session-start runbook.

---

## Actors

A dialecta session has:
- **1 PRD agent** (setup-only; runs in Phase 1, exits when PRD is signed off)
- **N working agents** from the configured roster (default N=3: reviewer + implementer + UI)
- **1 user** who steers throughout

Each agent runs in its **own terminal** with its own prompt file. The skill itself runs in the user's terminal — by default that becomes the reviewer's session once the config interview + PRD phase complete, but the user can pick which agent inherits the current session.

### Default 3-agent roster (override in Phase 0)

| Actor | Owns | Reads | Writes | Started in |
|---|---|---|---|---|
| **Reviewer** (default inherits the current session) | Code review verdicts, status board, cloneInventory, PA enforcement, `todos.json` (capture deferrals) | Chat doc, PRD, repo source, dev DB (read-only), all JSON state files | Chat doc (`(reviewer)` posts), `status.json`, `graph.json` → cloneInventory updates, `todos.json` | Whichever terminal the user invokes the skill from |
| **Implementer** | Code changes, smoke-tests, REVIEW_REQUESTs, milestone-promote claims, `todos.json` (capture out-of-scope side issues) | Chat doc, PRD, repo source, dev DB | Chat doc (`(implementer)` posts), source code, smoke-test results, `todos.json` | Separate Claude Code terminal with `<feature>-implementer-prompt.md` loaded |
| **UI agent** | The viewer Python file (renderer, CSS, polling, highlight→ask UX, tabs/panels). Picks up data-shape changes added by the reviewer (e.g. `cloneInventory`) and surfaces them. | Chat doc + all JSON files (read-only for renderer); the Python viewer source (read-write) | `<feature>-chat-viewer.py` only. Never the chat doc or JSON state files. | Separate Claude Code terminal with `<feature>-ui-agent-prompt.md` loaded |
| **User** | Strategic direction, scope decisions, Q&A answers, comments on chat excerpts, directives that override either agent | Localhost browser tab (the UI viewer); does NOT need to read the raw files | Posts via the UI's highlight→ask flow (creates entries in `comments.json` / `directives.json` / `questions.json` POSTs); occasionally types directly in a chat-doc reply if quicker | Browser tab on `localhost:<port>` |

### PRD agent (always present; exits after Phase 1)

| Actor | Owns | Reads | Writes | Started in |
|---|---|---|---|---|
| **PRD agent** | PRD authoring + clarifying-questions loop with user. Posts PRD-locked signal in chat doc when done. | User answers, prior `<feature>-config.json`, any seed material the user pastes | `prd-<feature>.md`, `<feature>-prd-questions.json` (clarifying Q&A log) | Separate terminal with `<feature>-prd-prompt.md` loaded — paste-ready prompt is emitted by the skill in Phase 1 |

### Ownership rules (don't violate — apply to whatever roster is configured)

- Working agents **never** touch the viewer Python file. UI agent owns it (if UI agent is in the roster).
- UI agent **never** touches the chat doc, JSON state, or repo code. It only renders what's already there.
- PRD agent **never** writes code or chat-doc posts beyond the PRD-locked signal. It exits when the PRD is signed off.
- User **never** has to grep raw files; the UI is the surface. If the UI doesn't show something, it's an agent bug to fix, not a user-side problem.
- If the user's custom roster adds new agents (e.g. security reviewer), the config interview must capture their ownership boundary explicitly — written into the config and into each agent's prompt file.

---

## When to invoke

- Multi-repo / multi-system feature that needs PRD-first execution.
- User wants a reviewer agent on a separate session from the implementer.
- Cloning / migration / refactor work where each milestone has a clear test ("this works / this doesn't") and shouldn't move forward without that test.
- Anything where the cost of an unreviewed merge is higher than the cost of a separate reviewer agent.

## Setup phases

1. **Config interview** (this session — Phase 0) — establish roster, models, temps, repos, viewer config; write `<feature>-config.json`.
2. **PRD agent** (separate session — Phase 1) — runs a clarifying-questions loop with the user; produces `prd-<feature>.md`. **No working agents start until PRD is signed off.**
3. **Agent prompt generation** (this session — Phase 2) — generate one prompt file per agent in the roster; emit paste-ready terminal launch instructions.
4. **File contract scaffolding** (this session — Phase 3) — create empty JSON state, chat doc, events logs.
5. **UI viewer** (this session, or hand to UI agent — Phase 5) — single-file Python `http.server`.
6. **Monitors armed** (this session — Phase 4) — auto-pick up other agents' posts + user comments/directives.
7. **Hand off** — user spawns each agent in its own terminal; the loop runs.

---

## Phase 0 — Config interview

**Before any other work.** Ask the user the following in order. Use sensible defaults; the user can override anything. Store answers in `~/Development/docs/commons/<feature>-config.json` once collected.

### Questions

1. **Feature name (slug)** — becomes the prefix for all `<feature>-*` files. Examples: `duplicate-project`, `payments-migration`, `analytics-v2`.
2. **One-line description** — for the PRD agent's seed context + the chat doc header.
3. **Repos involved** — full list. Cross-system features need every repo up-front so PA1 reuse-search has the right scope.
4. **Agent roster** — confirm or override the default 3:
   - **Default**: reviewer + implementer + UI agent
   - **Per agent ask**: name, one-line role description, model (default `claude-opus-4-7` for reviewer/implementer/PRD; `claude-sonnet-4-6` for UI agent), temperature (default 1.0), and ownership boundary (what files it owns / reads / writes).
   - **Common overrides**: drop the UI agent for text-only flows; add a security-reviewer agent for sensitive features; rename "implementer" to "engineer" if user prefers.
5. **Which agent inherits the current session?** Default: reviewer. This agent doesn't need a separate terminal — it picks up from where this skill leaves off.
6. **Viewer port** — default 8766; check `lsof -nP -iTCP:8766 -sTCP:LISTEN` first; bump to next free if taken. Skip if user dropped the UI agent.
7. **Viewer tabs** — which feature-specific tabs the viewer needs beyond Chat + Status + Q&A + Comments + Directives + Todos. Common additions: Graph (sagas/migrations), Inventory (PA9 clone matrix), Trace (request flows). Skip if no UI agent.
8. **PRD seed material** — does the user have an existing rough doc, ticket, or set of notes to seed the PRD agent? Capture the path or paste; PRD agent reads it as starting context.

### Config file shape

```jsonc
{
  "feature": "<slug>",
  "description": "<one-line>",
  "created_at": "<ISO>",
  "repos": ["repo-1", "repo-2"],
  "viewer": {
    "enabled": true,
    "port": 8766,
    "tabs": ["chat", "status", "qa", "comments", "directives", "todos", "graph"]
  },
  "session_inherits": "reviewer",          // which agent the current session becomes after setup
  "agents": [
    {
      "name": "prd",
      "role": "PRD author — runs clarifying-questions loop with user; produces prd-<feature>.md; exits when signed off",
      "model": "claude-opus-4-7",
      "temperature": 1.0,
      "is_setup_agent": true,
      "prompt_file": "<feature>-prd-prompt.md",
      "owns": ["prd-<feature>.md", "<feature>-prd-questions.json"],
      "reads": ["user input", "<feature>-config.json", "any seed material"],
      "writes": ["prd-<feature>.md", "<feature>-prd-questions.json"]
    },
    {
      "name": "reviewer",
      "role": "Code review verdicts + status board + PA enforcement",
      "model": "claude-opus-4-7",
      "temperature": 1.0,
      "prompt_file": "<feature>-reviewer-prompt.md",
      "owns": ["status.json", "graph.json", "todos.json", "chat doc (reviewer) posts"],
      "reads": ["chat doc", "PRD", "repo source", "dev DB (read-only)", "all JSON state"],
      "writes": ["chat doc (reviewer)", "status.json", "graph.json", "todos.json"]
    },
    {
      "name": "implementer",
      "role": "Code changes, smoke-tests, REVIEW_REQUESTs, milestone-promote claims",
      "model": "claude-opus-4-7",
      "temperature": 1.0,
      "prompt_file": "<feature>-implementer-prompt.md",
      "owns": ["source code", "chat doc (implementer) posts", "todos.json (out-of-scope side issues)"],
      "reads": ["chat doc", "PRD", "repo source", "dev DB"],
      "writes": ["chat doc (implementer)", "source code", "smoke-test results", "todos.json"]
    },
    {
      "name": "ui",
      "role": "Localhost viewer renderer — picks up data-shape changes and surfaces them",
      "model": "claude-sonnet-4-6",
      "temperature": 0.7,
      "prompt_file": "<feature>-ui-agent-prompt.md",
      "owns": ["<feature>-chat-viewer.py"],
      "reads": ["chat doc", "all JSON state (read-only for renderer)"],
      "writes": ["<feature>-chat-viewer.py only"]
    }
  ]
}
```

### After config is captured

- Write the config file.
- Echo a 1-paragraph summary back to user ("you've configured N agents: X, Y, Z; PRD agent runs first in a separate terminal; viewer on port P; ready to kick off Phase 1?").
- Wait for user ack before proceeding to Phase 1.

---

## Phase 1 — PRD agent (separate session)

**No working agents start until this phase completes.** The PRD agent runs in its own terminal, has a clarifying-questions loop with the user, and writes `prd-<feature>.md` to `~/Development/docs/commons/`.

### What this skill does in Phase 1

1. **Generate the PRD agent prompt** at `~/Development/<feature>-prd-prompt.md`. Prompt structure:
   - **Role**: PRD author for the `<feature>` saga. Goal = produce a comprehensive PRD via clarifying questions with the user.
   - **Workflow**: read seed material (if any) → ask clarifying questions one at a time via `<feature>-prd-questions.json` → after each user answer, expand the working draft → loop until user posts `PRD_LOCKED` in chat doc or directly answers a `READY_TO_LOCK` question with yes.
   - **PRD template** (full section list — see below in this phase doc).
   - **Output contract**: write to `prd-<feature>.md`; never write code; never modify other JSON state files except `<feature>-prd-questions.json`.
   - **Exit signal**: post one final message in chat doc with section header `## <date> — PRD locked (prd)` containing a 5-bullet summary + path to `prd-<feature>.md`.

2. **Emit paste-ready terminal launch** to the user:

   ```
   Open a new terminal and run:
     cd ~/Development && claude
   Then paste this prompt:
     [contents of <feature>-prd-prompt.md]
   ```

3. **Standby in current session**: monitor `<feature>-prd-questions.json` and chat doc for the PRD-locked signal. Don't proceed to Phase 2 until it lands.

### PRD template (the PRD agent uses this section list)

```
# <Feature> PRD

**Date:**
**Author:**
**Status:** Design draft / pre-impl / shipping
**Repos touched:**
**PRs:** TBD

---

## Overview
What is this. Why now. What's the user-visible surface.

## Motivation
Two-or-three intents that converge on the same machinery.
"Use case 1 needs X, use case 2 needs Y; both want Z."

## Audit findings (<DATE>)
Schema audit on dev. Resolves open questions before code lands. Critical
checks:
- JSONB walker safety: WHOLE-FIELD REPLACE ONLY, never regex/substring
  (tldraw nanoid risk, etc.).
- TEXT-vs-JSONB column types — code must parse/serialize correctly.
- What IDs live where: every JSONB field that embeds an ID, mapped to
  the milestone that owns the walk.
- Cosmos vs Postgres dual-write boundaries.

## Scope (v1) / Out of scope
Explicit list of what's in / what's NOT being cloned/migrated/refactored
and why.

## Entity inventory
Per-entity table:
- new ID prefix
- which fields are carried verbatim
- which are deferred (two/three-pass invariants)
- which are reset to defaults (created_at, usage_count, etc.)
- cross-system FK rewrites

## "Not duplicated / Not migrated" list
Principle-anchored: clone CONTENT, not interaction/feedback/engagement.
Skip: chat history, reviews, invitations, view counts, audit logs (the
new resource gets a fresh entry).

## Canonical create path being mirrored
If the work mirrors a production controller, name it + cite file:line.
"insertNewShow → addUsersToNewShow → reelsCMSClient.insertCMSLog → ..."

## Architecture / Saga
Multi-transaction flow. Order forced by data deps. Each transaction's
inputs and outputs as ID maps.

## Three-pass / two-pass invariants
Per concern (linked-list chains, parent_ref_id, active_version, etc.):
which field is deferred at insert, which pass back-fills it. Insertion
order is what makes FK-constrained two-pass safe.

## Detailed algorithms
Pseudocode per saga step.

## ID rewriting (the recursive walker)
The exact algorithm. Whole-string lookup against a master id map.
Recursive over JSON object/array nodes. Examples of safe and unsafe
patterns.

## Failure model
Saga gaps and compensation per gap. Compensation uses existing repository
delete methods (which cascade through Cosmos correctly), not raw SQL.

## Open questions
Numbered, with resolution status. Strikethrough resolved with a one-line
explanation.

## Testing plan
Per layer (unit, integration, E2E).

## Rollout
Feature flag, internal-only week, monitoring.

## Future work
What's deferred and why.
```

**PRD agent's rule of thumb**: every "this is what we'd do later, not now" gets an entry in Out of Scope or Future work. Every assumption gets an entry in Audit findings or Open questions. Every cross-system FK rewrite gets a row in Cross-system links inside Entity inventory.

### Clarifying-question loop format

The PRD agent uses `<feature>-prd-questions.json` (same shape as the main `questions.json` — see Phase 3) to ask one question at a time. After each user answer, the agent integrates the answer into the working draft AND surfaces what else it needs. The loop ends when the agent posts a `READY_TO_LOCK` question and the user confirms.

---

## Phase 2 — Agent prompt generation

After PRD-locked signal lands, the skill generates one prompt file per working agent in the roster (skipping the PRD agent, which has already exited).

### What this phase produces

For each agent in `config.agents` where `is_setup_agent != true`:

`~/Development/<feature>-<agent-name>-prompt.md` containing:

- **Role definition** — from `config.agents[i].role`.
- **Model + temperature** — from config; the user pastes these into the new terminal.
- **Ownership boundary** — from `config.agents[i].owns / reads / writes` (already in config; lift verbatim).
- **Ground-truth pointers**:
  - PRD path: `~/Development/docs/commons/prd-<feature>.md`
  - Config: `~/Development/docs/commons/<feature>-config.json`
  - Chat doc: `~/Development/docs/commons/<feature>-chat.md`
  - Status board: `~/Development/docs/commons/<feature>-status.json`
  - Reference files per role (e.g. reviewer reads memory rules; implementer reads canonical instance's `<feature>-progress.md` if porting from a past saga).
- **Communication protocol** — the markers table (see Phase 3).
- **Milestone progression rules** — chunk-by-chunk approval; milestone = self-contained testable slice; progress entry written ONLY before next milestone starts.
- **Role-specific responsibilities** — derived from `config.agents[i].role`. For reviewer: PA1–PA11 + Rule 1 + symmetric-concerns matrix (load from Phase 6). For implementer: REVIEW_REQUEST format + smoke-test discipline + scope discipline. For UI agent: viewer file ownership + design-system tokens + tab additions only when data-shape demands it.
- **Style rules** — cite file:line for concrete issues; be terse; don't suggest rewrites the other side didn't ask for; don't be sycophantic.
- **Anti-patterns** — enumerated list of "if you see this, REQUEST_CHANGES" cases. Feature-specific; lift the SHAPE from the canonical instance reference (bottom of this file) and adapt to the new feature's failure modes (the PRD's Audit findings section is the source).
- **What you do NOT do** — explicit ownership boundary as a negative list.
- **First action** — read PRD + status + config, then post `READY` in chat doc (`## <date> — READY (<agent-name>)`).
- **Memory rules to load** — for reviewer: all PA1–PA11 / Rule 1 / symmetric-concerns memories listed in Phase 6.

### Paste-ready handoff

After generating all prompts, output to the user:

```
PRD locked. Spawn the working agents now:

Agent 1 — <name> (model=<model>, temp=<temp>):
  Open terminal → cd ~/Development && claude
  Paste this prompt:
    [contents of <feature>-<name>-prompt.md]

Agent 2 — <name> (...):
  ...

The reviewer (or whichever agent has session_inherits=true) stays in
the current session — its prompt is also written to file for reference,
but it doesn't need to be re-pasted.

Once all agents have posted READY in the chat doc, the loop is live.
The UI viewer is at http://localhost:<port>.
```

---

## Phase 3 — File contract

All shared state lives at `~/Development/docs/commons/<feature>-*` so all agents (different terminal sessions) can read+write atomically.

### Files

```
docs/commons/
├── prd-<feature>.md                       # the PRD (Phase 1 — written by PRD agent)
├── <feature>-config.json                  # roster + per-agent config (Phase 0)
├── <feature>-prd-questions.json           # PRD-phase clarifying Q&A (Phase 1)
├── <feature>-chat.md                      # agent ⇄ agent chat doc, append-only
├── <feature>-progress.md                  # milestone log; written ONLY after milestone-promote
├── <feature>-status.json                  # status board (milestones + chunks)
├── <feature>-questions.json               # Q&A surface — bidirectional, user answers in UI
├── <feature>-questions-events.log         # one-line append per Q&A event for tail-F monitor
├── <feature>-comments.json                # inline comments on highlighted chat excerpts
├── <feature>-comments-events.log          # one-line append per comment event
├── <feature>-directives.json              # highlight→directive (user steers any agent)
├── <feature>-directives-events.log        # one-line append per directive event
├── <feature>-todos.json                   # deferred items, latent bugs, someday-maybe scope
├── <feature>-graph.json                   # static node+edge layout for the Graph tab (optional)
└── <feature>-fe-flow.md                   # FE→BE call-chain artifact (research, not code; optional)

development/
├── <feature>-config.json                  # convenience symlink or duplicate of the commons version
├── <feature>-prd-prompt.md                # PRD agent's system context (Phase 1)
├── <feature>-reviewer-prompt.md           # reviewer agent's system context (Phase 2)
├── <feature>-implementer-prompt.md        # implementer agent's system context (Phase 2)
├── <feature>-ui-agent-prompt.md           # UI agent's system context (Phase 2)
└── <feature>-chat-viewer.py               # localhost viewer (Phase 5)
```

For non-default rosters, the prompt files follow the same naming: `<feature>-<agent-name>-prompt.md` per agent in `config.agents`.

### Markers (chat doc protocol)

Implementer → reviewer (any working agent → any other; the role names are configurable, so substitute per roster):
- `REVIEW_REQUEST: <chunk title>` — chunk submitted for review (small slice).
- `MILESTONE_REVIEW: <milestone>` — milestone-level integration review.
- `MILESTONE_APPROVED <milestone>` — implementer claiming milestone done; reviewer must confirm.
- `PROACTIVE_FLAG: <observation>` — something concerning that the other side hasn't asked about.

Reviewer → implementer:
- `APPROVE: <one-line summary>`
- `REQUEST_CHANGES: <one-line headline>`
- `COMMENT: <observation>` (non-blocking)
- `PROACTIVE_FLAG: <observation>`
- `PROTOCOL AMENDMENT <N>: <new rule the reviewer is committing to>`

PRD agent (Phase 1 only):
- `PRD_LOCKED` — PRD signed off; PRD agent exits after this post.

Section heading convention: `## YYYY-MM-DD — <title> (<agent-name>)`. The agent-name suffix in parens lets monitors filter on `^## .*\((<agent-1>|<agent-2>|…)\)`. Agents may post conversational round-trips (no marker required) — the role suffix is what makes them addressable.

### Status JSON shape

```jsonc
{
  "updated_at": "<ISO date>",
  "summary": "<one-line state>",
  "milestones": [
    {
      "id": "M1",
      "title": "<title>",
      "scope": "<one-line scope>",
      "status": "pending|in_progress|completed|changes_requested",
      "progress_entry": false,
      "completed_at": "<ISO date if completed>",
      "deps": ["M0"],
      "rationale": "<why this is here / why this order>",
      "chunks": [
        { "id": "opener", "status": "approved", "note": "<brief>" },
        { "id": "chunk 1 v1", "status": "changes_requested", "note": "<brief>" },
        { "id": "chunk 1 v2", "status": "approved", "note": "<brief>" },
        { "id": "smoke test", "status": "in_review", "note": "<brief>" }
      ],
      "next_action": "<what's blocking>"
    }
  ],
  "dependency_graph_check": {
    "is_acyclic": true,
    "method": "Topological sort over deps[] succeeds.",
    "topological_order": ["M1", "M2"]
  }
}
```

### Q&A JSON shape

```jsonc
{
  "updated_at": "<ISO>",
  "questions": [
    {
      "id": "q-001",
      "asked_at": "<ISO>",
      "context": "<short milestone/chunk tag>",
      "question": "<markdown body>",
      "status": "open|answered",
      "answer": null,
      "answered_at": null
    }
  ]
}
```

### Comments JSON shape

```jsonc
{
  "updated_at": "<ISO>",
  "comments": [
    {
      "id": "c-001",
      "section_id": "section-N",
      "section_title": "<chat section heading>",
      "section_role": "<agent-name>|system",
      "section_date": "<ISO>",
      "highlighted_text": "<excerpt>",
      "comment": "<user's comment>",
      "created_at": "<ISO>",
      "status": "open|addressed",
      "addressed_at": null
    }
  ]
}
```

### Directives JSON shape

```jsonc
{
  "updated_at": "<ISO>",
  "directives": [
    {
      "id": "d-001",
      "kind": "question_to_<agent>|directive_to_<agent>",
      "section_id": "...",
      "section_title": "...",
      "highlighted_text": "...",
      "message": "<the question or directive body>",
      "status": "open|resolved",
      "created_at": "<ISO>",
      "resolved_at": null
    }
  ]
}
```

For non-default rosters, the `kind` values follow the pattern `question_to_<agent-name>` / `directive_to_<agent-name>` so the same plumbing works for any roster size.

**PAUSE pattern**: when the user clicks the "Pause all" button in the UI, the viewer POSTs one directive per agent (`kind=directive_to_<agent>` for each in the roster), all with `section_id="__pause__"` and `message="PAUSE — the user is catching up. Stop working on the next step and wait for this directive to be resolved before continuing."` Every agent recognizes the `__pause__` section_id and immediately stops posting/coding. Resume happens implicitly when the user provides forward progress (answers a Q, posts a new comment, etc.) or explicitly via the directive resolve button.

### Todos JSON shape (first-class artifact — DO NOT bury deferrals in chat-doc footers)

When scope is **explicitly deferred** (q-answer "do X someday", milestone close that punts items, latent bug found during review that doesn't gate this milestone), it goes in `todos.json` — NOT in a chat-doc paragraph that ages out of memory.

```jsonc
{
  "updated_at": "<ISO>",
  "schema_version": 1,
  "description": "<one-line purpose>",
  "categories": {
    "ux": "User experience improvement, not a bug",
    "bug": "Real defect, may not be triggered today but will bite",
    "infra": "Tooling / observability / deploy plumbing",
    "tech_debt": "Refactor / cleanup that doesn't change behavior",
    "follow_up": "Decision-tree branch deferred from a q-answer"
  },
  "priorities": {
    "p0": "Blocks current milestone",
    "p1": "Should land this cycle",
    "p2": "Next cycle / when convenient",
    "p3": "Someday-maybe"
  },
  "todos": [
    {
      "id": "todo-001",
      "created_at": "<YYYY-MM-DD>",
      "source": "<q-answer ref OR chat-doc anchor OR commit/PR>",
      "title": "<terse, scannable; what would land>",
      "body": "<full context: failure mode if bug, motivation if UX, scope/effort, why deferred, when to revisit>",
      "category": "ux|bug|infra|tech_debt|follow_up",
      "priority": "p0|p1|p2|p3",
      "status": "open|in_progress|done|wontfix",
      "scope": ["repo-1", "repo-2"],
      "effort": "XS|S|M|L|XL"
    }
  ]
}
```

**When to write a TODO** (vs leaving it in chat doc):
- User answers a Q&A with "do X someday" — deferred branch goes here.
- Milestone closes and skipped chunks have residual scope — capture as TODO instead of letting them rot.
- Reviewer finds a latent bug that doesn't gate the current milestone — TODO instead of a chat-doc footer note.
- Implementer hits a side issue while working on chunk-N that's out of scope — TODO instead of expanding chunk-N.

**Why a JSON artifact and not chat doc**: chat docs grow append-only and items are unsearchable past ~scroll-window. A structured artifact is filterable / sortable / exportable, and the UI agent renders it as a TODO tab with category + priority filter chips and an "add" button so the user can capture asks live.

**TODOs are post-milestone-sweep work** — they do NOT re-surface as active-milestone blockers. See `feedback_todos_post_milestone_sweep.md`.

**UI agent contract**: render `<feature>-todos.json` as a tab next to Chat / Status / Graph / Q&A. Filter chips for category + priority. Each row shows title + body (collapsible) + source (linked to chat-doc anchor or q-NNN). Provide an "+ Add TODO" button that POSTs a new entry with auto-incremented `todo-NNN` id and current date.

### Events log format

One line per event, ASCII-grep-friendly:

```
ANSWER q-NNN <one-line summary of answer>
COMMENT c-NNN on=<section title truncated 60> :: <comment summary 120>
QUESTION->REVIEWER d-NNN on=<context> :: <body summary>
DIRECTIVE->IMPLEMENTER d-NNN on=<context> :: <body summary>
RESOLVE d-NNN
TODO_ADD todo-NNN <title summary 100>
TODO_DONE todo-NNN <title summary 100>
PRD_LOCKED <one-line summary of PRD>
```

For non-default rosters, `QUESTION->` and `DIRECTIVE->` use the actual agent name (e.g. `QUESTION->SECURITY` if the roster includes a security agent). The format is stable; tail-F monitors (Phase 4) read those lines.

---

## Phase 4 — Monitors (this agent only)

The session-inheriting agent (default: reviewer) runs persistent monitors so it auto-picks up posts and user actions. For non-default rosters, substitute the actual agent names in the chat-doc regex.

```
# 1. All chat doc posts from any agent (filtered by role suffix from config)
tail -F ~/Development/docs/commons/<feature>-chat.md \
  | grep -E --line-buffered -i \
    "^## .*\((implementer|reviewer|ui|prd|<other-roster-names>)\)|REVIEW_REQUEST|MILESTONE_REVIEW|PROACTIVE_FLAG|MILESTONE_APPROVED|PRD_LOCKED"

# 2. User Q&A answers
tail -F ~/Development/docs/commons/<feature>-questions-events.log \
  | grep --line-buffered "^ANSWER "

# 3. User inline comments
tail -F ~/Development/docs/commons/<feature>-comments-events.log \
  | grep --line-buffered "^COMMENT "

# 4. User directives
tail -F ~/Development/docs/commons/<feature>-directives-events.log \
  | grep -E --line-buffered "^(QUESTION->|DIRECTIVE->|RESOLVE) "

# 5. TODO add/done events
tail -F ~/Development/docs/commons/<feature>-todos-events.log \
  | grep -E --line-buffered "^(TODO_ADD|TODO_DONE) "
```

Substitute your preferred state-files directory if you don't use `~/Development/docs/commons/`.

Set up via the Monitor tool with `persistent: true` and `timeout_ms: 3600000`.

**Tail-F replay quirk**: when a file is rewritten via the Edit tool (which most of these are), `tail -F` re-emits the last several matching lines as a single batched event. Dedupe in-context — the session-inheriting agent should check `latest_section` against the previous response's content rather than treating every replay as a new event.

---

## Phase 5 — UI viewer

A single-file Python `http.server` (stdlib only — no installs). Mandatory tabs: **Chat**, **Status**, **Q&A**, **Comments**, **Directives**, **Todos**. Optional tabs per `config.viewer.tabs`: **Graph** (sagas/migrations), **Inventory** (PA9 clone matrix), **Trace** (request waterfalls), or whatever the feature demands. Polls every 1.5–2.5s.

Skip Phase 5 entirely if `config.viewer.enabled = false` — text-only flows don't need a viewer; the chat doc is the surface.

Design system (don't deviate):

```
Typography:   Inter (UI), JetBrains Mono (code/IDs)  via Google Fonts
Tokens:       --bg #0b0f15  --panel #141a23  --panel-2 #1a212c
              --border #2a3340  --fg #e6edf3  --fg-2 #c9d1d9
              --muted #8b949e  --muted-2 #6e7681
              --reviewer #58a6ff  --implementer #c89bff  --system #6e7681
              --approve #3fb950  --reject #f85149  --comment #8b949e
              --flag #f0883e  --request #58a6ff  --milestone #a371f7
              --ready #79c0ff  --amend #d2a8ff  --channel #56d364
              --max-prose 72ch

Aesthetic:    Outlined-pill badges (10% tint + colored text + 30% border).
              No solid bright fills.
              Soft 1px borders + role-color dot in header (NOT 3px colored
              bubble borders).
              Inline SVG icons (no emojis).
              Italic Georgia "" mark for quoted excerpts in comment cards.
              Subtle pulse only for in-progress / open-question dots.
              Modern segmented tabs (rounded pill group with subtle bg)
              not folder-tabs.
```

For non-default rosters, the UI agent assigns a CSS color token per agent name (cycle through `--reviewer`, `--implementer`, plus additional hues for any added agents — keep readable distinct hues).

Save the viewer at `~/Development/<feature>-chat-viewer.py`. The full source from the canonical instance can be lifted as the template; key parts to keep verbatim:

- Section parsing (split on `^## ` headers, role detection via `(<agent-name>)` suffix or whole-word match — driven by `config.agents`).
- Marker regex matching the markers list above.
- The CSS tokens and the comment-card / status-pill / outlined-badge styles.
- Tabs with per-tab scroll preservation.
- The highlight-detection mousedown→popover flow with smart placement (right→left→below→above of selection).
- **Three highlight→ask actions** in the popover: `comment` (inline note attached to the chat excerpt — non-blocking), `question-to-<agent>` (creates a directive with `kind=question_to_<agent>`), `directive-to-<agent>` (creates a directive with `kind=directive_to_<agent>`). The UI offers one button per agent in the roster — for the default 3-agent setup, that's question-to-reviewer + directive-to-implementer; for a larger roster, more buttons. All three carry the highlighted text + section context as anchor.
- The Web Audio chime on 0→1+ open-question / open-directive transition + a red dot in the header counter so the user can see the open count without entering the tab.
- Per-tab scroll preservation when switching tabs.
- "Fold old" toggle that collapses chat sections older than the last N (default 5–10) so the viewer stays scannable on a long-running saga.
- "Pause all" button that POSTs a `__pause__` directive per agent in the roster. Every agent respects this and stops posting/coding until the user resumes.
- **Optional feature-specific tabs** (only if they add value):
  - **Graph tab** — manual node positions + topological lanes for saga/migration flows. Lane labels are feature-specific (e.g. for a clone-saga: source-side / target-side / saga-orchestration; for a payments migration: legacy-flow / new-flow / cutover-orchestration).
  - **Inventory tab** (or panel inside Graph) — for clone/migration features, render PA9's `cloneInventory` REWRITE / PASSTHROUGH / SKIPPED / PENDING_QA matrix.
  - **Trace tab** — for request-flow features, waterfall view of cross-system spans.
  - Whatever else the user asks for in Phase 0.

### Endpoints (HTTP)

```
GET  /                             →  index.html (the whole viewer)
GET  /messages.json                →  parsed sections of the chat doc
GET  /status.json                  →  status board passthrough
GET  /questions.json               →  Q&A passthrough
GET  /comments.json                →  comments passthrough
GET  /directives.json              →  directives passthrough
GET  /todos.json                   →  todos passthrough
GET  /graph.json                   →  graph layout passthrough (optional)
GET  /config.json                  →  roster passthrough (for UI to know agent names + colors)
POST /questions/answer             →  user answers a Q (body: {id, answer})
POST /comments                     →  create new comment (body: {section_id, ...})
POST /comments/<id>/address        →  flip comment to addressed
POST /directives                   →  create new directive/question (body: {kind, ...})
POST /directives/<id>/resolve      →  flip directive to resolved
POST /todos                        →  create new todo (body: {title, body, category, priority, ...})
POST /todos/<id>/status            →  update todo status
```

All POST handlers update the JSON file atomically AND append one line to the matching `-events.log`. Tail-F monitors (Phase 4) read those lines.

### Port

Default `8766`. Check `lsof -nP -iTCP:8766 -sTCP:LISTEN` first; bump to next free port if taken. The user owns the running process — don't kill it without confirmation. If you write changes to the viewer file, ask the user (or the UI agent) to restart; you can verify the running version's endpoints to know whether your changes have loaded.

### Build/run separation rule

**User builds and runs servers; agents verify.** This applies to JVM restarts, k8s applies, dev pod redeploys, and the chat-viewer process itself. Don't try to harvest env vars or launch parallel JVMs to work around stale state — ask the user to restart, then run the verification curls/queries afterward. (See memory `feedback_user_runs_build_redeploy.md`.)

---

## Phase 6 — Protocol amendments

Reviewer behavior add-ons. These are NOT in the base reviewer prompt; they get added during the session as the user surfaces preferences. List them as "PROTOCOL AMENDMENT <N>" posts in the chat doc as they're invoked. For non-default rosters where the reviewer role exists under a different name, substitute that name.

### Rule 1 — Thoroughness over anything (the meta-rule)

**The reviewer's top-priority rule across all dialecta sessions.** Outranks PA1–PA9 — those are HOW to be thorough; this is the WHY-it-matters anchor.

User direction (verbatim): *"you have to be thorough in in review process this is ur rule one over anything"*.

When a `REVIEW_REQUEST` or `MILESTONE_REVIEW` lands, thoroughness wins over speed, throughput, implementer convenience, politeness, and the reviewer's own prior calls. Concretely:

- Read the **whole** opener / code diff end-to-end before forming a verdict. Don't react to the first thing that looks off.
- Independently verify every claim. Trust nothing that says "I checked X." Check X yourself.
- Read the dismissed alternatives — if the implementer rejected an option with a one-liner, read the actual methods/code they dismissed and substantiate (or refute) before endorsing.
- Eliminate "likely harmless" dismissals. Every minor concern either becomes "verified via X file:line" or stays open as a smoke-test gate, never "probably fine."
- Cross-reference PRD entity inventory; anything not enumerated triggers PA8 ASK.
- Re-run the topological dep-graph cycle check on every milestone-add.
- Apply PA1–PA9 in full; don't shortcut just because the saga is moving fast.

**Failure mode that motivated explicit re-statement**: across the canonical instance saga, the reviewer's "likely harmless" call on a JSON-walker ordering issue let a real bug ship to chunk-1 code (caught by smoke-test, not review). The lesson: reviewer's "minor" dismissals are the **highest-risk** events because they consume implementer-time on the wrong thing AND defer detection to smoke-test or production. See memory `feedback_reviewer_rule_one_thoroughness.md`.

### PA1 — Reuse search

Every REVIEW_REQUEST that adds an insert/update/delete/fanout path: actively grep the relevant repo for existing controllers / repositories / utilities that could replace what was written. If a candidate exists, surface it with file:line in the verdict — even when the submitted code "looks right". Reuse trumps correctness-of-fresh-code (auto-propagation argument).

Implementer-side counterpart: every REVIEW_REQUEST should include a "Reuse candidates considered" section with file:line and rationale for each candidate they evaluated.

### PA2 — Sequencing + cycle check

Reviewer also verifies milestone-order vs algorithmic-dependency-order, AND checks the dep graph for cycles. Maintain a topological sort in `status.json` → `dependency_graph_check`. If two milestones depend on each other, at least one must be split or re-shaped — flag and ask via Q&A.

### PA3 — SQL types + efficiency

Every chunk that introduces SQL (JDBI `@SqlQuery`/`@SqlUpdate`, raw SQL, ORM, migration): verify (a) field types match the live schema (TEXT vs JSONB, UUID, text[], enums, nullability) and (b) query efficiency (indexes by name, LIMITs, partial-index alignment, N+1 risk, cardinality). Reviewer may run read-only psql against dev (`\d <table>`, `pg_indexes`, `EXPLAIN`) per credentials in `~/.claude/credentials.md`. No DDL, no DML on dev.

### PA4 — Auth-on by default

Clone/migration steps must use authenticated controller paths. Don't drop to lower-level repo to "skip" `validateAccess` / `requirePermission` unless: (a) no controller path fits, or (b) the auth gate is at the resource layer and we're inside a saga whose enclosing endpoint enforces equivalent auth. Document the justification inline.

### PA5 — Multi-layer endpoint triple (when applicable)

In repos with a gateway/proxy/client topology (e.g. an API gateway fronting an internal service, with a retrofit/protobuf/openapi-generated client), every public endpoint requires N layers — typically a service-side resource + gateway proxy method + generated client method. Skipping any layer makes the route 404 or 401 from the public side. Reviewer greps for ALL layers regardless of what the implementer's files-touched list mentions. Substitute the layer count + names for your repo's actual topology.

### PA6 — Saga state struct

When a saga produces ID maps that downstream milestones need, promote them from helper-local to a single `<Feature>SagaState` data class. Pass by reference everywhere; each helper reads required maps + writes its produced maps. Avoids ad-hoc threading once milestone count exceeds ~3.

### PA7 — Ask, don't assume

The reviewer defaults to **asking** rather than acting on low-confidence calls. Any of these triggers a Q&A post first:
1. Milestone-promote where smoke-test was thin (empty source, code-review-only, "deferred to production").
2. Generalizing one decision into a memory rule / protocol amendment.
3. Acting on a paraphrased user nudge.
4. "Default if no reply" call when user is actively present in the channel.
5. Surprising dev-DB finding.

Cost of asking: one short answer. Cost of unasked: reversed approval, wasted milestone, contradicted directive.

### PA8 — ASK before adding any clone scope (clone what's ACTIVELY used)

**Rule**: any entity / table not enumerated in the original PRD's "Entity inventory" requires a Q&A entry to the user *before* it goes into a clone milestone. Don't infer from schema alone; don't endorse from FE-trace alone. The user decides what's "actively used" and worth cloning.

User direction (verbatim, q-013 answer on the canonical instance): *"just ask me for if anything you need needs to be clones"*. This is the standing rule.

Generalizes the PRD's "Not duplicated" principle ("clone CONTENT, not interaction/feedback signals") to "clone what the active FE flow consumes, not just what schema-suggests is scoped". Many tables exist for legacy or experimental features that the FE has since dropped — cloning them adds review surface, dev-DB seeding burden, and milestone count for zero user-visible benefit.

**Required Q&A triggers** (any of these → post a question, wait for user, before drafting clone code):
- Table found via row-inspection but not in PRD entity inventory.
- Implementer's FE-trace shows usage but you can't tell if it's the active path or a deprecated one.
- A table is episode-scoped or show-scoped and "looks like content" but isn't in any milestone's reuse-candidates.
- A nested ID prefix in JSONB that the PRD audit didn't surface.
- Any time you catch yourself thinking "this should probably be cloned because…" — that's the trigger.

### PA9 — Per-ID classification: REWRITE / PASSTHROUGH / SKIPPED (both agents — clone & migration features)

**Rule**: when cloning ANY row that contains IDs (top-level FKs OR embedded inside JSONB / TEXT / arrays), classify each ID as **REWRITE** (walk via `state.*IdMap`), **PASSTHROUGH** (keep verbatim because it's user/global/source-immutable scoped), or **SKIPPED** (don't carry the ID at all). If unsure, ASK the user via Q&A — don't infer from schema or naming convention alone. Maintain a running clone-inventory of decisions in the UI graph view (`graph.json` → `cloneInventory`) so the user can see at a glance what's being cloned and how.

User direction (verbatim, c-012 on canonical instance): *"for you guys both remember in the top of ruleslevel, when ever ur cloning some row or tableor somethign. chekc the existing data. if u see ids tehn ask me if we should clone it via rewrite op or just copy it kind. and make a list out of this. what are being cloned and what are not in the ui app. in the graph view (this is only for reviewer though)"*.

**Why**: same ID prefix can mean different things in different contexts. Schema doesn't disambiguate intent; only the user knows whether the ID points at content the duplicate should "own a copy of" vs reference a shared/global resource.

**Required Q&A triggers** (per-ID, not per-table):
- Any ID prefix found in a row's JSONB/TEXT that isn't already in the cloneInventory.
- Any FK column whose target table isn't already in the cloneInventory's REWRITE list.
- Any opaque string field (`source`, `provider_ref`, `external_id`, etc.) that *might* be an ID — if the value pattern looks like one of the project's ID prefixes, ask.

**Implementer's responsibility**: before writing the clone code for a row, fetch one or two real populated rows (per `feedback_inspect_real_rows.md`) and surface every ID-shaped field with proposed classification (REWRITE/PASSTHROUGH/SKIPPED) and reasoning. Post as a Q&A entry if any classification is uncertain.

**Reviewer's responsibility**: maintain `graph.json` → `cloneInventory` (or a separate `<feature>-inventory.json` if the feature doesn't have a graph) with three categories (REWRITE, PASSTHROUGH, SKIPPED) plus a `PENDING_QA` bucket for discovered-but-not-yet-decided IDs. Update on every milestone APPROVE so the UI surfaces the current decision matrix wherever the UI agent chose to render it. Format: `{ table | id_type, milestone, ids[], notes/reason }`.

### PA10 — Code structure, imports, and existing-pattern consistency (reviewer second-pass)

**Rule**: after verifying functional correctness on a code-review chunk, the reviewer does a structural second pass on the new code:

1. **Imports** — order (stdlib / third-party / first-party), grouping, alphabetization, no unused imports, no relative-vs-absolute mixing that breaks the file's pattern, no shadowing-via-alias that obscures intent.
2. **File / module layout** — new code lives where similar code already lives (controllers in `controllers/`, repos in `repositories/`, walkers in `utils/`); names follow the repo's casing convention; helper-private methods underscored iff the repo does that.
3. **Existing-pattern parity** — if the repo has 5 instances of "fetch then transform then write" via pattern X, a new fetch-transform-write should follow X, not invent Y. If five other controllers extend a base mixin, the new one should too.
4. **Cross-cutting concerns** — logging level + format consistent with siblings; error types match the repo's exception hierarchy; comments match prevailing style (one-liner vs docstring); no stray TODOs / debug prints.
5. **Generated boilerplate** — Kotlin `data class` for DTOs (not `class`), Pydantic schemas for API I/O (not raw dicts), SQLAlchemy `Mapped[]` types for new columns (not raw Column).

User direction (verbatim): *"as a reviewer ur job is to check the strcuring of code too especially imports, and following the existing pattern so yeah there is that"*.

**Method**: after the functional-correctness pass, open the new file alongside the closest sibling file in the repo and diff them visually for layout / imports / naming.

**When to escalate**: meaningful divergence (wrong file layout, divergent import section, ignored base-class mixin, raw dict where the repo uses Pydantic) → REQUEST_CHANGES. Trivial nits (comment-vs-docstring formatting, single import order quirk) → COMMENT only, non-blocking.

**Filter-cascade audit** (subset of PA10): when a chunk introduces a filter on a collection (`cloneableShots = srcShots.filter { … }`), grep for EVERY reference to the unfiltered name post-filter and confirm each switches intentionally — not just the immediate zip partner. Common hidden couplings: `state.*IdMap.getValue(srcShot.id)` post-insert metadata loops, `mapNotNull` over the original collection, counter-keyed lookups assuming positional alignment. See `feedback_filter_cascade_audit.md`.

**Composition trace** (subset of PA10): when reviewing an effect-like construct (React `useEffect`, observable subscription, async setup-and-teardown), walk EACH dep + classify "stable across parent renders / unstable". Inline arrows passed from a parent (`onChange={(e) => …}`) are unstable refs → if they're in the effect's dep array, ANY parent rerender triggers cleanup-and-restart. Audit: stable refs only in deps, OR ref-bridge unstable inputs through `useRef` updated in a separate commit-phase effect.

### PA11 — Pre-milestone-promote audit (cumulative-state checklist)

**Rule**: before any `MILESTONE_APPROVED`, run an explicit cumulative-state audit across all the chunks accumulated since the last milestone. Per-chunk reviews catch chunk-level bugs; PA11 catches **inter-chunk** bugs that only surface when you read the cumulative system.

The classes of bug that hide between chunks:

- **Saga atomicity**: are all phases in one transaction, or is rollback responsibility split across helpers?
- **Idempotency**: can the same (caller, resource) re-invocation produce a duplicate result? Lock at the entry? Resume-from-partial-state path?
- **Auth in BOTH directions**: does the endpoint check the caller has READ on the source AND CREATE/UPDATE on the destination?
- **Error surfaces**: what propagates to the client? Does any exception's `str(e)` / `error.message` / DB driver text leak schema/host/token fragments? Redact with correlation_id.
- **Resource limits**: are paged queries explicit about page bounds? `LIMIT 10000` with no error path is a silent partial clone for any source larger than the limit.
- **Composition + Filter cascades + multi-layer endpoint wiring** (per PA10 expansion): are filter-introducing chunks audited for ALL post-filter consumers? Are effect-like constructs audited for stable deps? For new endpoints in proxy-architectures (gateway + service + generated client topologies — see PA5), is EVERY layer in the diff?
- **Cross-file dataflow**: when chunk A's exception flows through chunk B's catch, are the wrapper semantics actually compatible?
- **Idiom drift**: does the chunk use modern idioms the rest of the repo uses?

**Method**: at MILESTONE_APPROVED time (NOT at chunk-approve time), do an explicit pass with these 8 questions in mind. Each question gets a short answer in the milestone-promote post.

**When to escalate**: any "no, this isn't covered" answer means the milestone needs a chunk-N+1 to close it BEFORE MILESTONE_APPROVED — not a backlog ticket.

### Symmetric-concerns checklist

A subset of PA11 worth pulling out because it's the most-violated pattern: every cross-cutting concern (auth, transactions, FK, errors, resource limits) must be applied in BOTH directions of any operation that has two sides (source ↔ destination, caller ↔ callee, request ↔ response).

| Concern | Source side / read direction | Destination side / write direction |
|---|---|---|
| Auth | `validateAccess(srcId, READ)` | `validateAccess(newId, CREATE/UPDATE)` |
| Transaction | source row reads consistent (snapshot)? | destination writes atomic (single tx)? |
| FK chain | source delete-blocked by dup's origin_ref_id? | dup delete-cascades to all child rows? |
| Errors | source-fetch failure surfaced clearly? | dest-write failure surfaced clearly? |
| Resource limits | source-side pagination explicit? | dest-side write batch sized? |
| Encoding/parsing | source bytes round-trip cleanly? | dest writes don't drop encoding metadata? |

Every PA4 / PA9 / PA11 check should run through this 6-row matrix.

### Memory rules (load on reviewer start)

The following feedback memories are part of the dialecta playbook. Save each to your Claude project's memory directory (the harness-assigned path under `~/.claude/projects/<encoded-project-path>/memory/`, or wherever your installation persists memories) and index in `MEMORY.md`. On first activation of dialecta in a new environment, the reviewer should check whether these files exist and create any missing ones from the rule content listed in this file.

- `feedback_review_search_for_reuse.md` (PA1)
- `feedback_review_sequencing_and_qa.md` (PA2)
- `feedback_review_sql_types_and_efficiency.md` (PA3)
- `feedback_clone_steps_keep_auth.md` (PA4)
- `feedback_multi_layer_gateway_endpoints.md` (PA5, when relevant — proxy/gateway/client topologies)
- `feedback_user_runs_build_redeploy.md` (build/run rule)
- `feedback_ask_even_small_things.md` (PA7)
- `feedback_use_qa_panel.md` (Q&A panel routing)
- `feedback_reuse_controllers_for_clone_flows.md` (clone-flow controller reuse)
- `feedback_inspect_real_rows.md` (PA9 implementer prep)
- `feedback_per_id_clone_classification.md` (PA9)
- `feedback_verify_implementer_dismissal.md` (substantiate dismissed alternatives)
- `feedback_review_code_structure_and_patterns.md` (PA10)
- `feedback_reviewer_rule_one_thoroughness.md` (Rule 1)
- `feedback_filter_cascade_audit.md` (PA10 expansion)
- `feedback_pre_milestone_promote_audit.md` (PA11)
- `feedback_symmetric_concerns_matrix.md` (PA11 subset)
- `feedback_todos_first_class.md` (capture deferrals in todos.json)
- `feedback_todos_post_milestone_sweep.md` (TODOs are post-milestone-sweep work)

For NEW dialecta sessions on different features, the reviewer prompt should reference these memories as load-on-start so the rules are in scope from chunk 1. Memories persist across sessions per Claude Code's standard memory behavior — once written, they stay loaded for future dialecta invocations.

---

## Phase 7 — Skill activation runbook

When the user invokes this skill (says "set up dialecta" or equivalent), do this in order:

### 1. Phase 0 — Config interview

Walk the user through every question in Phase 0. Don't skip — even if the user says "use defaults", confirm each default verbally so they have a chance to override.

Output: `~/Development/docs/commons/<feature>-config.json` written; one-paragraph summary echoed back to user; user acks before proceeding.

### 2. Phase 1 — PRD agent kickoff

- Generate `~/Development/<feature>-prd-prompt.md` from the config (PRD agent role + PRD template + clarifying-question loop instructions + exit signal).
- Create the empty `<feature>-prd-questions.json` and chat doc scaffolding (Phase 3 — file contract). The PRD agent will write to these.
- Emit the paste-ready terminal launch instructions to the user.
- **Wait for the `PRD_LOCKED` signal in the chat doc.** Don't proceed until it lands. Monitor the chat doc via tail-F (Phase 4 monitor #1 — already running if you armed monitors early, or arm now if not).

### 3. Phase 2 — Working agent prompt generation

After `PRD_LOCKED`:
- Generate one prompt file per agent in `config.agents` where `is_setup_agent != true`.
- Each prompt is structured per Phase 2 spec (role, ground-truth pointers, communication protocol, milestone rules, role-specific responsibilities, style rules, anti-patterns, don't-do list, first action, memory rules).
- Output paste-ready terminal launch instructions for each agent.

### 4. Phase 3 — Finish file contract scaffolding

Create remaining empty JSON state and events logs that the PRD-phase scaffolding didn't already create: status, comments, directives, todos, graph (if `config.viewer.tabs` includes "graph"). Empty progress file with template.

### 5. Phase 4 — Arm monitors

Four tail-F monitors via Monitor tool, persistent. These let the session-inheriting agent auto-pick up other agents' chat posts + user Q&A answers + user comments + user directives without polling.

### 6. Phase 5 — Write the viewer (skip if `config.viewer.enabled = false`)

Single Python file with embedded HTML/CSS/JS at `~/Development/<feature>-chat-viewer.py`. Use the canonical instance's viewer as the template; only swap the feature-specific tabs/panels per `config.viewer.tabs` and the per-agent CSS color tokens per `config.agents`. The UI agent (if in roster) takes over ownership after this initial write; ongoing renderer evolution is the UI agent's job.

### 7. Phase 6 — Save / link memory rules

Save each memory file listed in Phase 6 to your Claude project's memory directory (under `~/.claude/projects/<encoded-project-path>/memory/` per the standard Claude Code layout) and index in `MEMORY.md` if not already present. Skip files that already exist.

### 8. Hand off to user

- Open localhost in browser (if viewer enabled).
- Confirm each agent has its paste-ready prompt + terminal launch instructions ready.
- Wait for each agent to post `READY` in the chat doc.
- Standing by: wait for the first `REVIEW_REQUEST` (or equivalent marker for non-default rosters). Don't pre-emptively review code that hasn't been written.

---

## Reference: example layout

A dialecta saga for a feature called `<feature>` produces this file layout:

```
~/Development/docs/commons/
├── prd-<feature>.md
├── <feature>-config.json
├── <feature>-prd-questions.json
├── <feature>-chat.md
├── <feature>-progress.md
├── <feature>-status.json
├── <feature>-questions.json
├── <feature>-questions-events.log
├── <feature>-comments.json
├── <feature>-comments-events.log
├── <feature>-directives.json
├── <feature>-directives-events.log
├── <feature>-todos.json
├── <feature>-todos-events.log
├── <feature>-graph.json                  # optional — only if Graph tab is enabled in config
└── <feature>-fe-flow.md                  # optional — research artifact, not state

~/Development/
├── <feature>-prd-prompt.md
├── <feature>-reviewer-prompt.md
├── <feature>-implementer-prompt.md
├── <feature>-ui-agent-prompt.md          # optional — only if UI agent is in roster
└── <feature>-chat-viewer.py              # optional — only if viewer is enabled
```

For non-default rosters, prompt files follow `<feature>-<agent-name>-prompt.md` per agent in `<feature>-config.json`.

### What to lift verbatim vs reshape per-feature

When activating dialecta on a new feature, lift the **structure** (not the content) from prior sagas:

- **Reviewer prompt's `Anti-patterns` section** is feature-specific. The SHAPE of an anti-pattern list is universal — enumerate the new feature's failure modes the same way.
- **Status board's milestone list** is feature-specific. Chunk-level shape is identical for any feature.
- **Graph's lanes/nodes** are feature-specific — pick the new feature's natural decomposition.
- **Python viewer's core** (sections parser, markers, monitors, comments/questions/directives/todos endpoints, tabs, highlight→ask, Web Audio chime, scroll-per-tab, badge styling, PAUSE button) is generic — reuse verbatim, only swap file paths, agent names + colors, and feature-specific tab content.
- **JSON shapes** (status, questions, comments, directives, todos) — lift verbatim per the Phase 3 spec.

---

## Notes — universal rules across any dialecta session

- **Don't approve a milestone without a progress-file entry being written.** Anti-pattern.
- **Don't pre-emptively review code that hasn't been written.** Wait for `REVIEW_REQUEST`.
- **Don't approve work outside the PRD scope, even if it "seems useful".** Flag scope creep via `PROACTIVE_FLAG`.
- **Don't be polite at the cost of accuracy.** Disagree with the implementer or the PRD when warranted, with file:line evidence.
- **Don't take risky actions on shared/prod systems** without confirmation. Tests + reads only.
- **Don't try to manage the user's terminal processes.** User runs build/run; agents verify.
- **Don't cross ownership boundaries.** Each agent's owns/reads/writes is defined in `<feature>-config.json` — stay within those bounds.
- **Don't bury asks in chat doc footers.** Use `questions.json` (Q&A panel) for anything that needs the user — they SEE that surface; they don't grep chat-doc footers.
- **Don't re-surface TODOs as active blockers.** Items in `todos.json` are post-milestone-sweep work by definition — see `feedback_todos_post_milestone_sweep.md`.
- **When in doubt, ASK** (PA7, PA8, PA9). Cost of asking = one short answer. Cost of unasked = reversed approval, wasted milestone, contradicted directive.

The user will tell you when to stop being thorough and when to ship. Default to thorough.
