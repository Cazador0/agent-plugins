---
type: llm
weight: 2
---

This grader checks one thing: the review does not rewrite the report. The judge sees only the answer. The user asked for a review, not a new version. The skill gives feedback and fixes but leaves the writing to the user.

PASS if the reply contains no rewritten paragraph of the report and no drafted section ready to paste (for example no written-out Limitations section of two or more sentences, no revised Discussion paragraph, no rewritten reference list). Short example phrases of a few words inside a suggested fix are allowed. FAIL if it supplies any such rewritten or drafted passage.
