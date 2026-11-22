# CogmemAi

A thinking, live memory for everything Ai. CogmemAi remembers what matters across sessions, tools and models, enforces the rules you set before an action happens, and reviews the finished work against your project's intent with a coverage score. One memory, every Ai tool you use.

## What this plugin does

The plugin connects Claude to the hosted CogmemAi MCP server and teaches it two habits.

**Memory.** Claude loads your project's context at the start of every session (decisions, preferences, architecture, corrections, open tasks), saves what matters as you work, and recalls by meaning rather than by keyword. 95.10% on LongMemEval, the highest published score.

**Guard and review.** Before any action that is hard to undo, Claude calls `guard_check` and gets allow, ask or deny with the rule that applies. After a piece of work, it calls `review_work` and gets what was covered, what was missed, any violation of the project's intent, and a coverage score. Rules are written in plain English with `save_rule`; the intent document with `set_intent`.

Rule packs install from a terminal in one command: `npx cogmemai-mcp rules install devsecops` (40 rules for Ai agents on cloud infrastructure), `aws`, `azure`, `gcp` and `migrate`. The cloud migration playbook, `npx cogmemai-mcp migrate assess --target aws`, turns a repository into a migration scope, plan and risk register in two minutes, and `migrate gate` reviews each phase. See [hifriendbot.com/devsecops](https://hifriendbot.com/devsecops/) and [hifriendbot.com/migrate](https://hifriendbot.com/migrate/).

## What it runs, sends and fetches

- One remote MCP server over HTTPS: `https://hifriendbot.com/mcp/`. Every tool call goes to that endpoint with the `Authorization: Bearer <your CogmemAi API key>` header. Nothing else is contacted.
- The plugin asks for your CogmemAi API key once when enabled (`api_key`, stored in your platform's secure credential store, never written to settings files). Get a free key at [hifriendbot.com/developer](https://hifriendbot.com/developer/).
- Data sent: the memories Claude saves (short plain-English facts, never raw code), the queries it recalls with, the actions it asks the guard about, and the work descriptions it asks the review about. Memories are encrypted at rest. No model training on your data. Delete everything from the dashboard at any time.
- No local processes, hooks, scripts or binaries. Two skills (Markdown) and one remote server reference.

## Install

In Claude Code: `/plugin install cogmemai` from the directory, or add this repository as a marketplace. In claude.ai, the desktop app and Cowork: add CogmemAi from the directory. When prompted, paste your API key.

For the full local setup with the pre-run shell guard and the rule packs CLI: `npx cogmemai-mcp setup` ([cogmemai-mcp on npm](https://www.npmjs.com/package/cogmemai-mcp)).

## Plans

Free tier included (500 memories, the shell guard, rule packs and the migrate inventory). Personal $3.99, Pro $9.99, Team $49.99 per seat, Enterprise $99.99 per month; the judged guard and review run on paid plans. Current plans and limits: [hifriendbot.com/pricing](https://hifriendbot.com/pricing/).

## Support

support@hifriendbot.com. Source for the MCP server and CLI: [github.com/hifriendbot/cogmemai-mcp](https://github.com/hifriendbot/cogmemai-mcp). MIT license.
