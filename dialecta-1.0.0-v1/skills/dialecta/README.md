# dialecta — quickstart

An N-agent collaboration pattern for shipping multi-system features with a milestone gate. **You + N agents** work the saga together over a shared file-based chat surface and a localhost UI viewer.

The default roster is 3 working agents (reviewer + implementer + UI agent), plus a 4th setup-only PRD agent that runs first and exits once the PRD is locked. You can override the roster during the Phase 0 config interview — add a 4th working agent (e.g. a security reviewer), drop the UI agent (text-only flow), or change per-agent model + temperature.

This README is the user-facing runbook. The full playbook is in `SKILL.md` (same directory).

---

## The actors

Default roster (override during Phase 0 config interview if you want):

| Actor | What they do | Where they run |
|---|---|---|
| **You** | Strategic direction, scope decisions, answer Q&A, post comments / questions / directives via the UI | Browser tab on `localhost:<port>` |
| **PRD agent** *(setup-only)* | Runs the clarifying-questions loop with you in Phase 1; produces `prd-<feature>.md`; exits when you sign off | Claude Code in a setup terminal — exits after PRD locks |
| **Reviewer agent** | Reads every implementer post; runs the milestone gate; verifies code, sequencing, SQL, scope; maintains status board + decision matrices | Claude Code in terminal #1 (inherits the activation session by default) |
| **Implementer agent** | Writes the actual code; runs smoke-tests; submits `REVIEW_REQUEST`s and `MILESTONE_REVIEW`s | Claude Code in terminal #2 |
| **UI agent** | Owns the localhost viewer Python file; renders chat / status / Q&A / directives / todos / feature-specific tabs; picks up new data shapes the reviewer adds | Claude Code in terminal #3 |

**Boundaries** (don't blur these — the system breaks if you do):
- Working agents never touch the viewer Python file. UI agent owns it.
- UI agent never touches the chat doc, the JSON state files, or the repo source.
- PRD agent never writes code or beyond `prd-<feature>.md` + `<feature>-prd-questions.json`; exits after signing off.
- You never have to grep raw files — the UI is your surface.

---

## What you get out of it

- A dedicated PRD agent that walks you through clarifying questions until the plan is locked, *before* any working agent kicks off.
- A configurable roster — pick how many agents, their models, their temperatures, their ownership.
- A PRD-first plan, broken into chunked milestones, each chunk gated by a separate reviewer.
- A localhost dashboard you can leave open: chat, status, Q&A panel, directive panel, todos tab, optional feature-specific tabs.
- Highlight any chat excerpt → leave a comment, ask any agent a question, or fire a directive at any agent. All first-class actions; one button per agent in your roster.
- A red-dot + audio chime when the saga is blocked on you (open Q&A or open directives).
- Persistent memory across sessions: rules you teach in one saga (e.g. "always inspect a real row before classifying IDs") become global feedback memories that carry into the next one.
- A "Pause all" button when you need to catch up.
- First-class TODO list — items deferred during the saga (someday-maybe scope, latent bugs, future work) live in `<feature>-todos.json` and surface in a dedicated tab. Picked up after all milestones complete, never re-surfaced as active blockers.

---

## Files dialecta creates

For a feature called `<feature>` (e.g. `payments-migration`, `duplicate-project`):

```
~/Development/docs/commons/
├── prd-<feature>.md                    # the PRD (PRD agent writes this in Phase 1)
├── <feature>-config.json               # roster + per-agent model/temp/ownership (Phase 0)
├── <feature>-prd-questions.json        # PRD-phase clarifying Q&A log
├── <feature>-chat.md                   # agent ⇄ agent chat doc, append-only
├── <feature>-progress.md               # milestone log, written only after milestone-promote
├── <feature>-status.json               # status board (milestones + chunks + dep graph)
├── <feature>-questions.json            # Q&A surface (asks routed to you)
├── <feature>-questions-events.log      # tail-F event stream for Q&A
├── <feature>-comments.json             # inline comments on chat excerpts
├── <feature>-comments-events.log       # tail-F event stream for comments
├── <feature>-directives.json           # highlight→directive (you steer any agent)
├── <feature>-directives-events.log     # tail-F event stream for directives
├── <feature>-todos.json                # deferred items / latent bugs / someday-maybe scope
├── <feature>-graph.json                # static node/edge layout for any graph-style tab (optional)
└── <feature>-fe-flow.md                # FE→BE call-chain artifact (research only; optional)

~/Development/
├── <feature>-prd-prompt.md             # system prompt for the PRD agent (setup-only)
├── <feature>-reviewer-prompt.md        # system prompt for the reviewer agent terminal
├── <feature>-implementer-prompt.md     # system prompt for the implementer agent terminal
├── <feature>-ui-agent-prompt.md        # system prompt for the UI agent terminal
└── <feature>-chat-viewer.py            # the localhost viewer (UI agent owns)
```

For non-default rosters, the prompt files follow the same naming: `<feature>-<agent-name>-prompt.md` per agent in your config.

The agent that activates the skill (typically becomes the reviewer once setup completes) creates all of these.

---

## Starting a new session

### Step 1 — Activate the skill in your first terminal

In a fresh `claude code` terminal, say something like:

> "Set up dialecta for `<feature-name>`."

The skill walks you through a config interview first:
1. **Feature name** (slug).
2. **One-line description**.
3. **Repos involved**.
4. **Agent roster** — confirm default 3 (reviewer + implementer + UI), or override (add agents, drop UI, rename roles, change per-agent model + temp).
5. **Which agent inherits this session** — default: reviewer.
6. **Viewer port + tabs**.
7. **PRD seed material** — any existing rough doc or notes to seed the PRD agent.

The skill writes `<feature>-config.json` and echoes a one-paragraph summary; ack to proceed.

### Step 2 — Launch the PRD agent in a separate terminal

The skill generates `<feature>-prd-prompt.md` and emits paste-ready instructions. In a new terminal:

```bash
cd ~/Development
claude
```

Paste the prompt the skill gave you. The PRD agent will:
- Read any seed material you pointed at.
- Ask clarifying questions one at a time via `<feature>-prd-questions.json` (these show up in the Q&A panel of the viewer once it's running, but you can also answer in the chat doc).
- Iterate the working draft of `prd-<feature>.md` after each answer.
- Post `PRD_LOCKED` in the chat doc when you confirm the PRD is signed off.

**No working agents start until `PRD_LOCKED`.**

### Step 3 — Skill generates working-agent prompts

Once `PRD_LOCKED` lands, the activation session generates one prompt file per agent in your roster (excluding the PRD agent, which has exited). It outputs paste-ready terminal-launch instructions for each.

### Step 4 — Launch the working-agent terminals

For each working agent in your roster (e.g. implementer, UI agent for the default setup, plus any custom agents):

```bash
cd ~/Development
claude
```

Then paste the prompt the skill gave you for that agent. The reviewer (or whichever agent you set as `session_inherits`) stays in the activation session — no separate terminal needed.

### Step 5 — Start the viewer (if you have a UI agent)

The UI agent (or the activation session) will tell you the command:

```bash
python3 ~/Development/<feature>-chat-viewer.py
```

Default port is `8766`. Open `http://localhost:8766` in your browser. Leave it open in a side window — that's your control surface for the rest of the saga.

If your config has `viewer.enabled = false` (text-only flow), skip this step — the chat doc is your surface.

### Step 6 — Confirm the loop is wired

In the viewer's Chat tab, you should see a `READY` post from each working agent. Send a message via the implementer's terminal saying "comm test"; you should see it appear in the Chat tab within ~2 seconds, and the reviewer should reply within a few seconds. If both round-trips complete, the loop is live.

---

## Using the UI during a session

### The tabs

- **Chat** — the rolling agent ⇄ agent transcript. Each section is role-tagged (`(reviewer)` / `(implementer)` / etc.) and color-coded per the roster.
- **Status** — milestone board. See which milestones are pending / in-progress / completed / changes-requested. Dependency graph + chunk-level breakdown per milestone.
- **Q&A** — open questions waiting for your answer. Audio chime + red dot when something arrives.
- **Directives** — your in-flight directives + their resolution status.
- **Todos** — deferred items, latent bugs, someday-maybe scope captured by the agents during the saga. Filter chips by category + priority. "+ Add TODO" button to capture asks live.
- **Feature-specific tabs** (whatever you chose during Phase 0) — e.g. a Graph tab for saga visualization, an Inventory tab for clone classification (PA9), a Trace tab for request flows.

### Highlight → ask (your main interaction)

Select any text in a chat section. A small popover appears with one button per agent + a comment button:

| Action | What it does | Who responds |
|---|---|---|
| **Comment** | Inline non-blocking note attached to the highlighted excerpt | Any agent picks it up next post |
| **Question to `<agent>`** | Forces that agent to address it before continuing | That agent |
| **Directive to `<agent>`** | Forces that agent to address it (can override their plan mid-stream) | That agent |

For the default 3-agent setup you get question-to-reviewer + directive-to-implementer (plus comment). For larger rosters you get more buttons. All carry the highlighted excerpt + section context as anchor.

### Pause / resume

The "Pause all" button in the UI fires a system directive (`__pause__`) at every working agent in your roster. They stop posting/coding immediately. Resume happens when you provide forward progress (answer a Q, post a new comment, etc.) or when you click the directive's resolve button.

Useful when you need a moment to read everything that's piled up without the agents continuing to push state forward.

### When the audio chime plays

A short Web Audio chime plays once when the open Q&A or open directive count goes from 0 → 1+. A red dot appears in the header counter alongside it. The chime won't keep firing if more pile up — it's a "first one needs you" signal, not a continuous nag.

---

## Driving the saga forward

### Normal flow (per milestone)

1. **Implementer posts an opener** — what they plan to build, what they considered for reuse, who they think it integrates with. No code yet.
2. **Reviewer reviews the opener** — asks clarifying questions via Q&A, flags scope/sequencing/auth issues, posts an `APPROVE` or `REQUEST_CHANGES`.
3. **Implementer writes code, posts `REVIEW_REQUEST`** with diff/file refs. May post `PROACTIVE_FLAG` for things they noticed mid-implementation.
4. **Reviewer reviews code** — file:line evidence, reuse candidates, SQL types & efficiency, auth posture, scope discipline.
5. **Implementer runs smoke-test** — real data ideally, real-data shape verification.
6. **Implementer claims `MILESTONE_APPROVED M_n`** with smoke-test results.
7. **Reviewer confirms** — flips milestone to completed in `status.json`, updates any decision matrices, clears the next milestone.

### When you should jump in

- Anything in the open Q&A panel (you're the only one who can answer).
- Open directives showing as un-resolved that should be (click resolve).
- You spot a scope/architecture issue the agents missed — highlight + directive-to-implementer.
- You disagree with a reviewer call — highlight + question-to-reviewer.
- It's been a while and you want to check progress — Status tab.

### When you can step away

- Every terminal shows "standing by" or the implementer is mid-code.
- Q&A panel is empty.
- Status board's "next action" line is on the agents, not you.

The agents will keep going. When something needs you, you'll get the chime + red dot.

---

## Memories that carry across sessions

dialecta sessions write feedback memories to your Claude project's memory directory (typically under `~/.claude/projects/<encoded-project-path>/memory/` — your installation's specific path) indexed in `MEMORY.md`. These persist across sagas — a rule you teach the reviewer once will be in scope on the next dialecta saga automatically.

Examples of rules currently saved:
- `feedback_review_search_for_reuse.md` — actively grep for existing controllers / repos before approving fresh code.
- `feedback_inspect_real_rows.md` — fetch a real populated row before designing a clone for that table.
- `feedback_per_id_clone_classification.md` — classify each ID as REWRITE / PASSTHROUGH / SKIPPED; ASK if uncertain.
- `feedback_use_qa_panel.md` — asks routed to the user go in the Q&A panel, not chat-doc footers.
- `feedback_ask_even_small_things.md` — both agents post Q&As for small stuck moments; cost of asking is low.
- `feedback_verify_implementer_dismissal.md` — when implementer dismisses a user-suggested path with a one-liner, read the dismissed methods + substantiate before endorsing.
- `feedback_user_runs_build_redeploy.md` — user runs build/run/redeploy; agents do verification (curl, queries, logs).
- `feedback_reviewer_rule_one_thoroughness.md` — Rule 1: thoroughness over speed/throughput/politeness on every review.
- `feedback_pre_milestone_promote_audit.md` — PA11: cumulative-state audit before any `MILESTONE_APPROVED`.
- `feedback_symmetric_concerns_matrix.md` — apply auth/tx/FK/errors/limits in BOTH directions of any two-sided operation.
- `feedback_todos_first_class.md` — capture deferrals in `<feature>-todos.json`, not chat-doc footers.
- `feedback_todos_post_milestone_sweep.md` — TODOs are post-milestone-sweep work; never re-surface as active blockers.

When you correct an agent in a way that should generalize, say "save this as a feedback memory" or just "remember this" — they'll write it.

---

## Wrapping up a saga

When all milestones are completed:

1. Reviewer writes the final progress entries.
2. Implementer commits + opens the PR (or hands you the diff).
3. UI viewer can be left running for the PR-review window in case you want to scroll back through chat.
4. The chat doc + status JSON + todos JSON serve as the audit trail — keep them in `docs/commons/` indefinitely.
5. Items remaining in `<feature>-todos.json` are your post-saga backlog — pick them up after the PR lands, in priority order.

Memories written during the saga stay live for the next one. You don't need to re-onboard the agents on rules they already learned.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| UI shows blank tabs | Viewer process died | Restart the viewer terminal |
| Implementer's posts not picked up by reviewer | Tail-F monitor dropped | Reviewer re-arms the monitor (it'll do this autonomously on next post) |
| New data field added to JSON but UI doesn't show it | UI agent hasn't extended the renderer yet | Tell the UI agent in their terminal: "extend the viewer to render `<field>`" |
| Port 8766 conflict on viewer start | Something else is on 8766 | Skill bumps to next free port during Phase 0; reload browser at the new port |
| Agents seem to be talking past each other | Marker filter mismatch | Check section headings have the agent-name suffix `(<agent>)` matching `<feature>-config.json` — monitor regex requires it |
| You posted a directive and nothing happened | Agent hasn't woken up yet | Tail-F monitors fire within seconds normally; if minutes pass, check the agent terminal for an error |
| PRD agent keeps asking questions and never locks | Hasn't surfaced a `READY_TO_LOCK` question yet | Tell it directly in its terminal: "lock the PRD as-is, we'll iterate in-flight if needed" |

---

## See also

- `SKILL.md` — full playbook (Phase 0 config interview, Phase 1 PRD agent, Phase 2 prompt generation, file contracts, monitor wiring, protocol amendments PA1–PA11, Rule 1, symmetric-concerns matrix, memory rules).
- Once you've run dialecta on a feature, the files at `~/Development/docs/commons/<feature>-*` become your local reference for what a saga's state looks like — useful as templates when starting subsequent sagas.
