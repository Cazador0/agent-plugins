---
template: research-paper
version: 1.0.0
artifact: research-paper.md, a sourced answer to one research question
use_when: a person or agent must answer a question from evidence and show its sources
variables: [QUESTION, AUDIENCE, DECISION, DATE, SCOPE_LIMIT]
---

## How to use
State the question and the decision it feeds first; everything else follows from them. Each finding needs a source. Delete this section and the checklist before publishing.

# {{QUESTION}}
**For**: {{AUDIENCE}} · **Feeds decision**: {{DECISION}} · **As of**: {{DATE}}

## Bottom line
<2–3 sentences: the answer, how confident, and what it means for the decision.>

## Findings
| # | Finding | Evidence | Source | Confidence |
|---|---|---|---|---|
| F1 | <one claim> | <number, quote or observation> | [<title>](<url>) | High / Medium / Low |

## Method
- Scope: {{SCOPE_LIMIT}}
- Sources searched: <where, and why those>
- Excluded: <what, and why>

## Disagreements and gaps
- <where sources conflict, and which you weighted more, with the reason>
- <what is unknown and what would settle it>

## Recommendation
<one action for {{DECISION}}, with the finding numbers it rests on>

## Sources
1. [<title>](<url>), accessed {{DATE}}

## Before you hand back
- [ ] The bottom line answers the question in 3 sentences or fewer
- [ ] Every finding has a source and a confidence level
- [ ] The recommendation cites finding numbers
- [ ] No claim appears without evidence
