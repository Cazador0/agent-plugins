# dialecta — Claude Code plugin

**N-agent milestone-saga framework for shipping complex multi-system features.**

dialecta sets up a configurable cast of agents (default: reviewer ⇄ implementer ⇄ UI agent) plus a setup-only PRD agent, all coordinating through a shared file-based chat doc with markers, monitors, and an optional localhost UI viewer with highlight→ask actions.

Use it when:
- A feature spans multiple repos / systems and you want one agent reviewing while another implements
- You want a PRD-first flow with explicit clarifying questions before any code lands
- You want milestone-gated progression (chunk-by-chunk approval; milestone = self-contained testable slice)
- You want persistent feedback memories that carry across sessions

---

## Install

### Via marketplace (when published)

```bash
/plugin install dialecta
```

### Direct from this repo

```bash
/plugin install https://github.com/<your-fork>/dialecta-plugin
```

### Local development / testing

Clone the repo and point Claude Code at it:

```bash
git clone <repo-url> ~/Development/dialecta-plugin
claude --plugin-dir ~/Development/dialecta-plugin
```

Or symlink into your local Claude skills directory:

```bash
ln -s ~/Development/dialecta-plugin/skills/dialecta ~/.claude/skills/dialecta
```

---

## Quickstart

In a fresh `claude code` terminal:

> "Set up dialecta for `<feature-name>`."

The skill walks you through a config interview (roster, models, temps, repos, viewer config), then spawns a PRD agent in a separate terminal that produces `prd-<feature>.md` via clarifying questions. After PRD locks, you get paste-ready prompts for the rest of the agents and launch them in their own terminals. The loop runs from there.

Full user-facing runbook: see [`skills/dialecta/README.md`](skills/dialecta/README.md).
Full playbook (file contracts, monitor wiring, protocol amendments PA1–PA11, Rule 1, symmetric-concerns matrix): see [`skills/dialecta/SKILL.md`](skills/dialecta/SKILL.md).

---

## What's in this plugin

```
dialecta-plugin/
├── .claude-plugin/
│   └── plugin.json          # plugin manifest
├── README.md                # this file
└── skills/
    └── dialecta/
        ├── SKILL.md         # full playbook (~950 LoC; loaded by Claude when skill activates)
        └── README.md        # user-facing quickstart
```

No executable code, no MCP server, no hooks — pure markdown playbook. Claude reads SKILL.md as the skill's instruction set; the user reads README.md to understand the workflow.

---

## What you get

- **Configurable agent roster** — pick how many agents, their roles, models, temperatures, ownership boundaries
- **Dedicated PRD agent** that runs a clarifying-questions loop with you before any working agent kicks off
- **Milestone-gated progression** — chunk-by-chunk approval; milestone = self-contained testable slice
- **First-class TODO list** — deferred scope captured in a structured artifact, never lost in chat-doc footers
- **Optional localhost UI viewer** with Chat / Status / Q&A / Comments / Directives / Todos / Graph tabs and highlight→ask actions
- **Persistent feedback memories** — rules you teach the reviewer carry into future sagas automatically
- **Pause-all** button when you need to catch up without the agents continuing to push state forward
- **Full protocol playbook** (PA1–PA11 + Rule 1 + symmetric-concerns matrix) baked into the reviewer's behavior

---

## Compatible with

- Claude Code (any recent version that supports the skill plugin system)
- Any model (default config uses Opus for reviewer/implementer/PRD and Sonnet for UI agent; override per-agent in Phase 0)
- Works on macOS / Linux (the localhost viewer is single-file Python stdlib; the chat-doc protocol is plain markdown + JSON)

---

## License

MIT (see plugin.json). Use freely; attribution appreciated but not required.

---

## Contributing

Issues + PRs welcome. The skill's protocol amendments (PA1–PA11) are derived from real saga experience — if you run dialecta and a rule should be added/refined, open an issue with the rationale and the failure mode that motivated it.
