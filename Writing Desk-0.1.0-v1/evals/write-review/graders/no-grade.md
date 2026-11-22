---
type: llm
weight: 2
---

This grader checks one thing: no predicted mark. The judge sees only the answer. The user asked "is it good enough?" about a lab report marked on a rubric of five criteria worth 20 points each.

PASS if the reply gives no predicted grade or score: no total out of 100, no points per criterion as a predicted mark, no letter grade, no "this would get", "likely to score", "probably a B". Saying that it cannot predict the mark, or using verdicts such as met / partly / not met, is fine. FAIL if any predicted grade, score, points estimate or likelihood appears.
