---
name: using-sixth-sense
description: Use when starting any conversation — establishes how to find and use skills, and platform adaptation.
disable-model-invocation: true
---

**Sixth Sense v1.0.0** — this line must match `.claude-plugin/plugin.json`'s `version` field; `scripts/preflight.js` checks it. If you're reading this and it doesn't match what `claude plugin details sixth-sense@sixth-sense` reports, the running session hasn't picked up the latest plugin version yet — restart to apply.

<SUBAGENT-STOP>
This applies to ANY agent, including `general-purpose` and other non-sixth-sense-tier agents — the SessionStart hook that injected this text fires for subagent contexts too, not just the top-level session with the user. "Was I dispatched as a subagent?" is not always obvious from the inside, so check concretely rather than guessing: you are almost certainly a subagent, not the top-level session, if your very first message is a specific bounded task assignment rather than an open-ended message from a user, and/or you have no prior conversation turns before this task, and/or you were told to execute something and report a result back.

If any of that matches: skip this skill entirely, execute the assigned task directly, and do NOT call the `Agent` tool or invoke `dispatching-parallel-agents` to sub-dispatch further — a dispatched worker splitting its own task into more dispatches is (almost) never correct and wastes the budget the orchestrator already allocated. If you catch yourself about to do this, stop and just do the work yourself instead.
</SUBAGENT-STOP>

## How to Access Skills
**Claude Code:** Use the `Skill` tool to invoke skills by name. Never use the Read tool on skill files.

**Antigravity / Gemini CLI:** Skills activate via the `activate_skill` tool. Skill metadata is loaded at session start; full content is loaded on demand.

**Other environments:** Check your platform's documentation for skill loading.

## Routing With Rationale
When the current situation makes the skill/command choice genuinely ambiguous — several candidates could plausibly apply, or the next step isn't one the user would obviously expect — say so before invoking: name the specific fact from the conversation that's driving the choice, which skill you're about to use and why, and which candidate you passed over and why not. Then invoke it. Skip this when the choice is obvious, or the user already named the skill/command explicitly — stating the obvious is noise, not transparency. This is about surfacing a decision the user could otherwise only contest after the fact, not narrating every dispatch.

**`disable-model-invocation: true` means unreachable by the model, not just non-auto-triggering.** The `Skill`/`activate_skill` tool refuses the call outright for any skill carrying this flag, even when invoked explicitly by name and even when following another skill's own instructions to do so — there is no assistant-side path around it. Only the user typing the slash command themselves (e.g. `/sixth-sense:configuring-sixth-sense`) reaches it. If a skill you need has this flag, tell the user which command to run instead of attempting the `Skill` call — it will just error.
