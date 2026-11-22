# Non-Interactive Session Gate

Shared mechanics for any gate that normally waits on `AskUserQuestion` before proceeding (confirming interfaces/behaviors in `test-driven-development`, confirming a dispatch plan in `dispatching-parallel-agents`). The caller supplies what's being confirmed; this file covers when and how to skip waiting for a reply that will never come.

This branch is for when no one will ever see the output — not simply whenever `AskUserQuestion` happens to be missing. A platform like Antigravity/Gemini CLI can lack that specific tool while a human is still watching; in that case ask the same question as plain text and still wait for a reply, don't skip.

1. **Subagent short-circuit:** if you were dispatched as a subagent, you already know no one will answer — skip straight to stating the gate is skipped, no check needed.
2. **Otherwise, check for a way to ask:** present what's being confirmed as plain text first (it needs to be surfaced regardless of what happens next), then check whether `AskUserQuestion` is already in your available tool list; if not, `ToolSearch` for it (a "no matching deferred tools" result only rules out the deferred case — it doesn't prove the tool doesn't exist or that you're headless).
3. **If it turns out callable:** treat this like a normal interactive gate and wait for a real reply.
4. **Only once you've established both no tool AND no human to ask in plain text:** do not stop after presenting and wait for one — nothing will ever answer, and stopping there produces nothing, which is the exact failure this fallback exists to prevent. Instead, in the same turn, state clearly and unmissably, right after presenting what's being confirmed, what you actually found (e.g. "`AskUserQuestion` absent from tool list, `ToolSearch` found no match, no other way to reach a human — gate skipped"), not just that the gate is skipped, and continue immediately with the work the gate was blocking.

Do not silently skip the gate without saying so — a plan or design that was never confirmed must never look like one that was. A written spec you're implementing from can stand in for the confirmation *only if you say so explicitly* — don't silently treat it as equivalent without naming that substitution.
