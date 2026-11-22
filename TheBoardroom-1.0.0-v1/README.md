# TheBoardroom 🏛️

**An AI executive board of directors for Claude.** Present it a business idea, product concept, service offering, M&A target, or operational initiative — and five executive sub-agent personas (CEO, CFO, COO, CLO, CISO) independently review it, debate each other, and deliver an integrated board memo ending in a **Go / No-Go** recommendation.

Built for executives who want to pressure-test an idea *before* walking into a real board meeting.

![Persona sub-agents running in parallel](images/running-agents.png)

## How it works

TheBoardroom runs a structured three-phase process on every idea you present:

**Phase 1 — Independent Review.** Each persona spawns as its own sub-agent and analyzes the idea strictly through its role's lens — strategy (CEO), financial viability (CFO), operational delivery (COO), legal/regulatory risk (CLO), and cybersecurity risk (CISO) — before seeing anyone else's position.

![The board convening as a task list](images/progress-tasks.png)

**Phase 2 — Board Debate.** The positions are cross-examined. The CFO pushes back on the COO's budget, the CISO flags gaps in the CEO's timeline, the CLO surfaces compliance issues nobody else priced in. Genuine tensions get named and resolved (or explicitly escalated), and convergence between personas is called out as signal.

**Phase 3 — Integrated Memo.** One unified board memo: individual reviews, the debate, a Go / No-Go / Conditional-Go decision, gating conditions attributed to the persona that demanded them, success metrics, information still needed, and next action items.

See a full sample output: [examples/sample-board-memo.md](examples/sample-board-memo.md) ([docx version](examples/AI_Adoption_Initiative_Board_Memo_SAMPLE.docx))

## Install

### As a skill (Claude Code, Cowork, claude.ai)

Copy the skill folder into your skills directory:

```bash
git clone https://github.com/kevinmhorvath/theboardroom.git
cp -r theboardroom/skills/theboardroom ~/.claude/skills/
```

Or in Cowork / claude.ai, install the packaged `TheBoardroom.skill` file from the [Releases](../../releases) page (Settings → Capabilities → Skills).

### As a plugin (Claude Code)

First add the marketplace (one-time), then install:

```bash
claude plugin marketplace add kevinmhorvath/theboardroom
claude plugin install theboardroom@kevinmhorvath
```

Or from inside a Claude Code session:

```bash
/plugin marketplace add kevinmhorvath/theboardroom
/plugin install theboardroom@kevinmhorvath
```

**Tip — guarantee triggering:** skills activate automatically when your request matches the skill description (tested at 100% on a 20-query trigger benchmark), but if you want it near-guaranteed, add one line to your `CLAUDE.md`: *"For any business-idea vetting, Go/No-Go decision, or initiative review, always use the theboardroom skill."* You can also invoke it explicitly with `/theboardroom`.

### As a Cowork / Claude Project

Prefer project-level behavior? Paste the contents of [skills/theboardroom/SKILL.md](skills/theboardroom/SKILL.md) (everything below the frontmatter) into a Project's custom instructions and every conversation in that project becomes a boardroom.

## Usage

Just present an idea:

> "I want to implement AI tools for general employee use across all departments to maximize efficiency and increase revenue. Take this to the board."

Or drop in a document:

> "Here's our draft acquisition proposal — have the board review it."

The board convenes, debates, and returns a memo. Typical output covers recommended scope, budget planning ranges, gating conditions, day-90 success metrics, and open questions the real board will ask you.

## Why these five personas

Most idea-vetting stops at "is it a good idea?" A real board asks five different questions at once: *Does it advance strategy? Does the math work? Can we actually deliver it? What's the legal exposure? What does it do to our attack surface?* The value isn't in any single review — it's in the tension between them. TheBoardroom is designed so the personas disagree where their incentives genuinely differ, the same way a healthy board does.

## Repo structure

```
theboardroom/
├── .claude-plugin/
│   ├── plugin.json                # Plugin manifest
│   └── marketplace.json           # Marketplace manifest (enables `marketplace add`)
├── skills/theboardroom/SKILL.md   # The skill itself
├── examples/                      # Sanitized sample board memo (md + docx)
└── images/                        # Screenshots
```

## License

MIT — see [LICENSE](LICENSE).

## Author

Kevin Horvath — Cybersecurity & AI enthusiast. Feedback and PRs welcome; new personas (CTO? CHRO? CMO?) are an obvious extension point.
