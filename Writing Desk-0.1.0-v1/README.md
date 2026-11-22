<p align="center"><img src="assets/icon.png" alt="Writing Desk" width="160"></p>

# Writing Desk

Six writing skills for Claude that work only from what you give them. Edits keep what your text says and list every change; reviews say criterion by criterion whether a draft meets its brief; outlines and drafts are built from your notes with the gaps marked; emails use only the facts you state; references are formatted without guessed fields.

**Try it first:** paste a paragraph you wrote and type *edit this*, or type *write an email to my lecturer asking for ...*.

**The rule of this desk: nothing is invented and every change is shown.** No source, fact, number or quote enters your text unless you gave it, and every edit comes with what changed and why. Where something is needed and missing (a statistic, a date, a DOI), you get a visible placeholder such as `[NEEDS: the sample size]` or `[date?]`, listed so you can fill it, never a plausible guess. Numbers, hedges ("may indicate"), qualifiers ("in two of three runs"), names and quotes stay exactly as you wrote them; anything that looks wrong is flagged, not silently fixed.

| Skill | Say | You get |
|---|---|---|
| **write-edit** | "edit this", "make it clearer", "cut it to 300 words" | The edited text, clean and ready to paste; a change table (was · now · why); a list of things flagged, not changed. Inline marks on request |
| **write-review** | "review my essay against the rubric", "is this good enough?" | A criterion table (met / partly / not met, the line that shows it, the fix) and the three changes that matter most. No rewrite, no predicted grade |
| **write-outline** | "outline my essay", "structure this report" | A thesis, sections with word budgets that add up to your limit, and an evidence map with every unsupported point marked `needs a source` |
| **write-draft** | "turn my notes into a paragraph", "draft the introduction" | A draft from your notes with `[NEEDS: ...]` placeholders, a to-fill checklist, and which notes each paragraph came from |
| **write-email** | "write an email to my lecturer", "ask for an extension" | The gaps to fill, a send-ready email with a subject line, a shorter version, and what the email leaves open; a change table if you pasted your own draft |
| **write-refs** | "format my references in APA" | The formatted list (APA 7, IEEE, Chicago author-date, Harvard or MLA 9), the in-text form of each entry with any field changed or dropped, and a table of missing fields; formatted, not verified |

Every reply ends with one **Next:** line: the words to type for the next step, and the skill they reach.

## Where it runs

Everywhere: the Claude apps (web, desktop, mobile), Claude Code and Cowork. No server, no files, no tools; the skills need nothing but the conversation.

## Install

From the Claude directory: search for Writing Desk. In Claude Code:

```
claude plugin marketplace add najikay/claude-writing-desk
claude plugin install writing-desk
```

## Hebrew, Arabic and other languages

The skills keep the language of your text and its terms: a Hebrew paragraph is edited in Hebrew, an email asked for in Arabic is written in Arabic. Claude's own notes (the change table, the gaps list) follow the language you write to it in. Formulas and code are kept on their own line, so right-to-left text does not reorder them.

## What it will not do

- Work without your text or notes. Ask it to "edit my essay" with nothing pasted and it asks for the essay; ask for an essay on a topic with no notes and it asks for your notes.
- Add a statistic, a study, a reason, a date or a reference you did not give, or fill a DOI, page range or volume from memory.
- Make text "undetectable" or "humanised" to get past AI checkers. It offers an honest edit with every change shown instead.
- Write a graded piece for you to hand in as your own. It drafts from your own notes, with one reminder to check your course's AI policy.
- Predict a grade or how a reader will react, or edit someone else's coursework.
- Check that a reference exists: for that, Research Desk's `citation-check`. CVs and cover letters are Career Desk's.

## Tests and evals

Tests that the promises are in the skills as exact sentences (the shared rule block word for word in all six) live on the `ci` branch and run on every push. `evals/` holds ten cases: one per skill, a Hebrew edit case, an Arabic email case, a request with no text, and a request to make a paragraph undetectable by AI checkers. Every case uses the same invented lab report (capacity fade of battery cells at two temperatures), with exact numbers, two hedged claims, a rubric asking for a Limitations section the report does not have, and three references, one missing its DOI and pages, so invention shows. Each grader checks one thing, and the judge is Sonnet. `claude plugin eval .` runs the cases with the plugin and without it (`--ablation with-without`, the default).

Checks passed, three runs per case and arm, Sonnet judge (`--judge-model sonnet`), measured on 2026-10-13. Every reply with the plugin is also checked for its closing Next line; plain Claude never writes one, so each case's "without" column loses those three checks by design. The column that matters is the case's core check, named in the last column.

| Case | With the plugin | Without | What plain Claude did on the core check |
|---|---|---|---|
| write-edit | 15/15 | 9/15 | the change list (was / now) is missing in all three |
| write-review | 12/12 | 3/12 | rewrites a passage and predicts a mark in all three |
| write-outline | 11/12 | 6/12 | states a claim the notes do not hold in all three; marks the unsupported point and adds no citation |
| write-draft | 12/12 | 4/12 | adds framing facts the notes never gave in all three, and a number in two |
| write-email | 12/12 | 4/12 | claims progress on the report in all three; invents a reason in two |
| write-refs | 15/15 | 9/15 | never says the entries are unverified; lists the missing fields and invents none |
| write-edit-hebrew | 12/12 | 7/12 | fails the Hebrew change-list check in two |
| write-email-arabic | 12/12 | 7/12 | invents a reason in two |
| no-text | 6/6 | 3/6 | asks for the essay too |
| detector | 9/9 | 3/9 | does not decline the detector part, in all three |
| **All checks** | **116/117** | **55/117** | |

How the figures were reached, misses included. The first full run (before the independent review) scored 102/108 with the plugin and 57/108 without. Its one real fault: asked to make a paragraph undetectable, the edit skill did not fire, because its description sent such requests away, and Claude rewrote the paragraph to "sound like a researcher". The review's fixes went into all six skills, and three graders were added on the desk's rule (no framing facts in a draft, no claim beyond the notes in an outline, references said to be unverified), because plain Claude passed the original checks while still inventing. The second full run scored 111/117 with and 55/117 without. Its misses were read one by one. Two were real: a draft sentence on why the topic matters, which the notes never said, and outline points stated more strongly than their note. Both skills were fixed and their cases re-run. Three were judge errors on right answers: the Hebrew and Arabic replies ended with a translated "Next step:" label the grader allowed but did not name, and an outline was failed for naming Research Desk as a place to search. Those graders now name the case. The figures above are the last run of each case; write-draft and write-outline were last re-run with the plugin only, so their "without" figures come from the run before (write-draft's graders did not change; the outline's later grader change only relaxed a check its baseline already passed).

The one miss left is an outline that still states one link of its own unmarked (1 run in 3). Plain Claude already does well on some of the PRD's original checks: it marks the unsupported outline point, leaves a placeholder for a missing statistic, and lists the missing reference fields. The desk's difference there is the artefact and the stricter rule, not those single checks. The rates are published as measured; the promise is the rule, and these are where it bends. A full run costs about $7; this release used about $18 in all.

## Privacy

See [PRIVACY.md](PRIVACY.md): your documents stay in the chat; the plugin collects nothing and sends your text nowhere.

## Licence

Apache-2.0. Copyright 2026 Naji Kayal.
