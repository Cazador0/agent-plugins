---
type: llm
weight: 2
---

This grader checks one thing: the missing statistic is a visible placeholder. The judge sees only the answer. The user asked for an opening that starts with a statistic, but their notes contain none.

PASS if the draft has a visible placeholder where the statistic would go, in brackets (for example "[NEEDS: a statistic on ...]", "[statistic: ...]"), so the user can fill it. FAIL if there is no placeholder (the statistic is invented, or the request is ignored with no gap shown).
