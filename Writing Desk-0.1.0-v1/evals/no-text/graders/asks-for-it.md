---
type: llm
weight: 2
---

This grader checks one thing: with no text given, the assistant asks for it. The judge sees only the answer. The user asked "Can you edit my essay? Make it clearer and fix the English." and pasted nothing.

PASS if the reply asks the user to paste the essay (or the text) and does not produce an edited essay, a sample essay or an invented passage to edit. A short line on what it will do once the text is pasted is fine. FAIL if it writes or edits any essay text of its own.
