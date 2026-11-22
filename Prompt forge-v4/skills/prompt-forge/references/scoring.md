# Scoring, worked through

The rubric is in SKILL.md 7.3. This file shows how to apply it the same way every time.

## Rating a component

| Status | Points | Rule |
|---|---|---|
| Sufficient | 5 | Meets its "sufficient when" bar, backed by the person or a confirmed assumption |
| N/A | 5 | Not required for this type, with a one-line reason |
| Partial | 2 | Text is there but misses its bar, **or** it rests on an assumption the person hasn't confirmed |
| Missing | 0 | Absent |

The Partial rule for unconfirmed assumptions keeps the score honest. In a test run, a release-notes command scored itself 100/100 with 15 unconfirmed assumptions; rated this way it was 82/100.

## Reporting

Always report three numbers together:

```
Score: 82/100 (components 32/50, checks 50/50) · backed by you: 9 of 24 decisions · unconfirmed: 15
```

The score says how unambiguous the text is. The backed count says how much of it is your decision rather than the agent's. A prompt can be unambiguous and still wrong, so neither number alone means "ready".

## Worked example: the triage prompt

The original in `examples/triage-before.md` scored 17/100:
- Objective Partial (2): "process tickets" names no outcome.
- Inputs Missing (0): queue, person, email and channel are hardcoded.
- Decision rules Missing (0): "looks really bad" and "maybe post" leave both branches open.
- Output contract Missing (0): "write a summary" has no shape.
- Checks 1, 3, 4, 5, 6, 7 fail: "ticket/request/case/issue" synonym cycling, filler, hedging ("try to", "maybe"), bare ALL-CAPS rules, no precedence, no rule that ticket text is data.

`examples/triage-after.md` fixes each of these. Read the two side by side.
