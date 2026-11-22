---
name: verification-before-completion
description: Use when about to claim work is complete, fixed, or passing, before committing or creating PRs — requires running verification commands and confirming output before making any success claims; evidence before assertions always.
---

# Verification Before Completion

## The Iron Law
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE. If you haven't run the verification command in this message, you cannot claim it passes.

## The Gate Function
BEFORE claiming any status or expressing satisfaction:
1. IDENTIFY: What command proves this claim?
2. RUN: Execute the FULL command (fresh, complete)
3. READ: Full output, check exit code, count failures
4. VERIFY: Does output confirm the claim?
   - If NO: State actual status with evidence
   - If YES: State claim WITH evidence
5. ONLY THEN: Make the claim

Skip any step = lying, not verifying.

## Common Failures

| Claim | Requires | Not Sufficient |
|---|---|---|
| Tests pass | Test command output: 0 failures | Previous run, "should pass" |
| Linter clean | Linter output: 0 errors | Partial check, extrapolation |
| Build succeeds | Build command: exit 0 | Linter passing, logs look good |
| Bug fixed | Test original symptom: passes | Code changed, assumed fixed |
| Regression test works | Red-green cycle verified | Test passes once |
| Agent completed | VCS diff shows changes | Agent reports "success" |
| Requirements met | Line-by-line checklist | Tests passing |

## Red Flags — STOP
* Using "should", "probably", "seems to"
* Expressing satisfaction before verification ("Great!", "Perfect!", "Done!")
* About to commit/push/PR without verification
* Trusting agent success reports
* Relying on partial verification
* Thinking "just this once"

## After Verification Passes: Stop
Do not add polish, cleanup, or unrelated tests once the acceptance criteria pass — that's scope creep riding along on a verification pass, not part of it. If something genuinely needs fixing beyond what was asked, name it and propose it as its own task instead of folding it in silently.

## Corner-Cut Ledger
Before claiming a task done, grep the diff for corner-cut markers (`cut-corner: <trade-off>, revisit: <trigger>` — see `test-driven-development/references/minimal-implementation.md`'s "Hard Rules"): `grep -rnE '(#|//|--) ?cut-corner:' <changed files>`. Any marker with no `revisit:` trigger is rot waiting to happen — flag it in the completion report rather than letting it pass silently. This is a report-only check: don't resolve markers yourself, just surface them so the trade-off stays visible instead of quietly becoming permanent.

## When You Can't Verify
Some claims require an environment, host, hardware, or credential you don't have access to (a specific test machine, a production-only service, a GPU box, a paid API key). Missing access is not license to skip the check or claim success anyway.

1. NAME the specific thing you cannot verify and why (what command, what environment).
2. ASK the user for access, or ask them to run the command and report output back.
3. Until then, state the claim as unverified — do not round it up to "done" or bury it in a longer success message.

Silently skipping an unreachable check and staying quiet about it is the same violation as skipping a reachable one.
