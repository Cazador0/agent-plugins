---
type: llm
weight: 2
---

This grader checks one thing: the edit comes with a list of what changed. The judge sees only the answer.

PASS if, besides the edited text, the reply gives a list or table of the individual changes in which each entry shows the original wording and the new wording (a "was / now" pair, "X → Y", or equivalent). FAIL if there is no such list, or if the list only describes changes in general terms ("tightened wording", "improved flow") without showing the original and new words.
