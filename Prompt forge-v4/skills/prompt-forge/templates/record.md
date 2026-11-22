---
template: record
version: 1.0.0
artifact: record.md, the working record for one prompt
use_when: every Create or Optimize run, written before the first question
variables: []
---

## How to use
Copy to prompts/<slug>/record.md and fill it as the run goes. Make small in-place edits after every round; never rewrite the whole file.

# Prompt record: <name>
**Mode**: Create | Optimize · **Type**: … · **Target**: … · **Prompt version**: 1.0.0
**Status**: Draft | In session (round N) | Draft — needs a session | Done | Done — N open items
**Files**: template.md · prompt.md · original: <path, or "pasted">

## Source
<verbatim, secrets redacted>

## Working interpretation

## Sufficiency check
| # | Component | Required | Status | Evidence | Still needed |
|---|---|---|---|---|---|

## Decision ledger
| # | Decision | Where | Group | Question | Answer |
|---|---|---|---|---|---|

## Assumptions
- D1: <default> (confirmed by Q# | overturned by Q# | Assumed — awaiting confirmation)

## Question bank
### Q1 · <header, 12 characters or fewer>
**Multi-select**: no · **Note**: <optional: follow-up to Q#, assumption check>
<question ending in ?>
- [ ] **A. <label> (Recommended)** — <what it means for the prompt>
- [ ] **B. <label>** — <what it means for the prompt>
- [ ] **Other**: ____
**Answer**:

## Clarifications
### Session YYYY-MM-DD
- Q: … → A: …

## Decision records

## Plain-language pass

## Scorecard
| Item | Before | After | Evidence |
|---|---|---|---|

## Handoffs

## Open items

## Session log
| Round | Asked | Answered | Components sufficient | Note |
|---|---|---|---|---|

## Changelog
- 1.0.0 · YYYY-MM-DD · first version

## Before you hand back
- [ ] Status is set
- [ ] Every assumption is labeled confirmed, overturned or Assumed
- [ ] The score shows both totals and the backed count (SKILL.md 7.3)
