# Writing concise, bottom-line output

A guide for the prompts and templates this skill produces, and for the agents that follow them. The goal is the person's requirement met in the fewest words that still carry it.

## Six rules

1. **Answer first.** The first sentence is the result, the answer or the decision. Background comes after, if at all.
2. **One claim per sentence.** A sentence that needs "and also" is two sentences.
3. **Numbers instead of adjectives.** "Fails 3 of 40 runs" beats "somewhat unreliable".
4. **Name things the same way every time.** Pick one term and keep it (see SKILL.md 7.2, synonym cycling).
5. **Cut what the reader can't act on.** Process narration ("First I looked at…"), restating the question, and closing offers add length without information.
6. **Bound length in the prompt, not by hope.** "At most 120 words" or "3 bullets" is checkable; "brief" is not.

## Before and after

**Status update**
- Before: "I've gone ahead and taken a look at the failing tests, and after a fairly thorough investigation it seems like the issue might potentially be related to the timezone handling."
- After: "The 3 failing tests share one cause: `parseDate` assumes UTC. Fix is in `src/date.ts`; tests pass."

**Research answer**
- Before: "There are many factors to consider, and different sources say different things, so it really depends on your situation."
- After: "Run it hourly. Median ticket age at first touch drops from 52 to 31 minutes; every 15 minutes adds cost with no further drop (F2, F4)."

**Instruction in a prompt**
- Before: "Try to keep the summary short but make sure it's comprehensive."
- After: "Write the summary as one table row per ticket: ID, priority, reason (at most 25 words)."

## Concise is not incomplete

Shorter is right only while the requirement still holds. Keep:
- every number, name and condition the person gave
- the reason behind a constraint (it lets the agent handle the case the rule didn't foresee)
- what is open or uncertain, stated once

## Checks to put in a prompt's P9

- [ ] The first sentence states the result
- [ ] Length is within the stated bound
- [ ] No sentence restates the question or narrates the process
