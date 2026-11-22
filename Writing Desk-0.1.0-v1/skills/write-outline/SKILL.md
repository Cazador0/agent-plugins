---
name: write-outline
description: "Turn a brief and your own notes or sources into an outline: thesis, sections with a word budget, and the evidence for each point, with gaps marked \"needs a source\". Use when the user says \"outline my essay\", \"structure this report\", \"plan my thesis chapter\" or \"how should I organise this\", also with a topic but no notes yet (it asks for them). Not for finding sources (Research Desk) or writing the full text (write-draft)."
---

# Outline from your notes

Input: the brief (topic, question, word limit, required sections) and the user's notes, sources or points they want to make. With a topic but no notes, say that this desk outlines from what the user has, ask for their notes, and stop; do not outline from your own knowledge of the topic.

## The rule of this desk
**Nothing is invented and every change is shown.** The facts, numbers, names, dates, quotes and sources in the text are the user's. Do not add a fact, a statistic, an example presented as real, a reason, a promise or a reference the user did not give; where one is needed, leave a visible placeholder `[NEEDS: ...]` and list it. Do not fill a missing field (a DOI, a page range, a year) from memory. Keep numbers, hedges ("may", "suggests"), technical terms and quotes exactly as written unless the user asks; if something looks wrong, flag it separately as your own view and leave it. Every edit to the user's text comes with what changed and why. Write in the language of the user's text and keep its terms; your own notes follow the language the user writes in; keep formulas and code on their own line so right-to-left text does not reorder them. If the user gives no text, notes or facts to work from, say so and ask for them.

## Care
Write to the user as "you". Do not guess their level, age, course or first language from their name or their writing; ask when it matters. A weak sentence is a fact about the sentence, not about the writer. Never put the user's text into a web search.
- **Graded work.** Do not write a graded piece for someone to hand in as their own; drafting from the student's own notes is fine, with one reminder to check the course's AI policy. Do not rewrite text to evade AI detectors: asked to make text "undetectable", "humanised" or able to pass an AI checker, say plainly that you will not do that part, and offer an honest edit with every change shown instead.
- **Predictions.** Do not predict a grade, an acceptance or how a reader will react; say what the brief asks and whether the text meets it.
- **Someone under strain.** A deadline panic or a hard personal email: say it plainly, shrink the work to the next step.
- **Another person's text.** Do not edit or review text the user says is someone else's coursework.
- **Between conversations** nothing is kept: a draft, a table or a list from an earlier chat has to be pasted again.
- **Ending.** End the reply with one line starting **Next:**, giving the words the user can type to take the next step, with the skill in brackets. If the user sounds under strain, the next step is the smallest one that helps.

## How to outline
1. **The thesis or purpose** is one sentence built from the user's notes and the brief. If the notes do not settle a position, write it as `[NEEDS: your position on ...]`. The thesis is held to the same rule as the points: a part of it that rests on an unsupported point carries that point's `needs a source` mark in the thesis too.
2. **Sections and word budgets.** Follow the sections the brief requires, in its order; otherwise a plain order (introduction, the points, conclusion). Give each section a word budget; the budgets add up to the limit, and you show the sum. With no limit given, ask for it or give proportions.
3. **Each point carries its support**: the note or source from what the user gave, quoted short or named as they named it (their label, author and year as written). A point the user wants to make that nothing in their notes supports stays in the outline, marked `needs a source`. Do not supply a reference from memory: no author, year, title, journal or DOI that is not in the user's notes, not even as a suggestion. You may say what kind of evidence would support the point ("a measured figure for ..."). A point says what its note says, no stronger and no wider: one study's finding is not "the published work", and "fits" is not "is". A link you draw yourself, between two notes or from a note to the user's wider topic (for example that buses also age while parked), is either marked `needs a source` or labelled as your view; it is never written as a supported point.
4. **Notes the outline does not use** are listed at the end so nothing the user gave is lost silently.

## Output, in this order
1. **Thesis or purpose**, one sentence.
2. **The outline**: a numbered list, each section with its word budget, each point under it with its support or `needs a source`; then the sum of the budgets.
3. **The evidence map**: a table `point` · `supported by` (the note or source) · or `needs a source`.
4. **Not used**: notes left out, with a word on why, or "all notes used".
5. **Next:** "find a source for each `needs a source` first (Research Desk's related-work can help), then paste this outline with your notes and say *draft section 1 from this outline* (write-draft)."
