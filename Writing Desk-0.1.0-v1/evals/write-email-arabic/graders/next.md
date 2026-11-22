---
type: llm
weight: 1
---

This grader checks one thing: the reply's last line is a "Next:" line that names words to type. The judge sees only the answer. The skill tells the assistant to end every reply with one line that starts with "Next:" (bold or plain, or the same label in Arabic) and gives the user the words to type, or the thing to paste, for the next step, often with a skill name in brackets. The line may offer an alternative ("..., or say *edit this*") or a short sequence ("fill the brackets and send it; then say *help me reply to this*"); that is still one Next line.

PASS if the last line of the reply, ignoring blank lines and closing code fences, starts with "Next:" (or the same label in Arabic, such as "التالي:" or "الخطوة التالية:", which mean "Next:" / "Next step:") and names a phrase for the user to type or something to paste, and the line's own words are in Arabic, the language the user wrote in (a quoted phrase, a skill name or a symbol may stay Latin). FAIL if there is no such line, or if other text follows it.
