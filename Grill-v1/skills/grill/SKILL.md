---
name: grill
description: Turn work that was just done into a hard multiple-choice grilling that finds out whether the user actually understands the reasoning behind it — the why, the tradeoffs, and what would have broken if a decision had gone the other way. Use this whenever the user says grill me, quiz me, test me, test my understanding, check whether I followed that, see if I actually learned this, or asks whether they understood what you just built — and offer it after finishing a substantial piece of work the user watched rather than drove. Every question is grounded in real artifacts (the session's own decisions and mistakes, commits, diffs, files), never in general knowledge.
---

# Grill

Someone who watches work happen feels like they understood it. Reading a
correct decision produces the same warm feeling as making one, and the
feeling is not evidence. This skill finds out.

The mechanism is a multiple-choice question with genuinely tempting wrong
answers, asked one at a time, about decisions that were actually made. If
the user can reliably pick the right one and say why the tempting one is
tempting, they have the reasoning. If they cannot, you have found the gap
while it is still cheap to close.

This is teaching, not assessment. There is no score. What the user leaves
with is a shorter list of things to go and look at.

## 1 · Find the material first

Never invent questions from what work like this *probably* involved. A
question about a decision that was not made teaches a confident
falsehood, and the user has no way to catch you.

Gather before you ask:

- **What happened in this session.** The decisions, the alternatives
  weighed, the things tried and undone. This is the richest source and
  the only one that includes the reasoning rather than just the result.
- **What is on record.** For code, `git log` and `git diff` for what
  actually changed, and the files themselves; a commit message that says
  what changed and why is a gift, so mine it. Not all work is code — the
  record may be a document and its revisions, a spec, a written
  rationale, a configuration, a set of numbers and how they were
  derived. Read the artifact in whatever form it exists, and if it has
  no record beyond the conversation, say so rather than reaching for a
  repository that happens to be nearby.
- **What it rests on.** The prior phase, the invariant, the standing
  rule, the earlier decision this one assumes. This is where the
  widening in step 5 comes from.

Then say in one line what is on the table, so the user can redirect
before you spend their attention: *"Grilling you on the S9 work — the
diff-row kind, the contest rule, and the walk. Say the word if you want
something else."*

If there is no session work and the user named no target, ask what to
grill on. One question, then get on with it.

## 2 · One question at a time

A wall of ten questions is a quiz. A grilling is a conversation where
each answer changes the next question.

Open at the hardest question you can ground in the material, not the
easiest. A user who asked to be grilled has already told you where to
start, and a warm-up spends a question confirming something they
conceded in their first sentence. Calibration runs *downward* from
there: if the opener lands badly, the next question is smaller and
closer to the artifact — not as a consolation, but because you now know
where the edge is and there is no point asking above it. Climbing up
from a soft opening wastes the exchange discovering what a hard opening
would have told you at once.

Where `AskUserQuestion` is available, use it — the options render as
buttons, and the free-text escape hatch is always there. Keep the label
short (a few words) and put the full option text in the description.
Where it is not available, write the options as plain text, `A` to `D`,
and stop. Do not answer your own question in the same message; the pause
is the whole point.

Four options. Never more than one that is obviously wrong — a dead
option teaches nothing and makes the real choice a coin flip between two.
If you cannot make a fourth option that someone might actually pick,
you do not have four options; rewrite one or ask about something else.

A user who takes the free-text option and explains their reasoning has
given you far more than a click. Engage with what they actually said,
including the part they got right on the way to a wrong conclusion.

## 3 · What makes a question worth asking

The test for a question: **could someone who never saw this work answer
it correctly from general knowledge?** If yes, it is not about this work
and it teaches nothing about it. Cut it.

The second test: **is the wrong answer something a competent person
would pick?** The best distractors are not inventions. They are:

- the alternative that was genuinely considered and rejected,
- the thing that was tried first and undone,
- the answer that is true of a *neighbouring* case but not this one,
- the plausible-sounding rule that is a little too general.

Aim at decision points. "Why a second executable rather than a launch
flag" is a question. "What port does the fixture listen on" is trivia
dressed as a question — it measures recall of something nobody needs to
remember.

Ask at least one question about something that went **wrong**: a
mistake, a false start, a fix that had to be corrected, an assertion
that turned out to prove nothing. These are the most instructive
questions available and they are the ones a self-flattering account of
the work leaves out. If the work included no missteps, say so rather
than inventing one.

`references/question-patterns.md` has the four rungs of difficulty, with
worked examples and the anatomy of a good distractor. Read it when you
are drafting the first question of a session, or whenever the questions
start feeling flat.

## 4 · Answer, then calibrate

Say plainly whether they got it — about *this answer*, never about the
run so far. "No, and here is why that one is tempting" is feedback;
"that's your second miss" is a scoreboard, and a user who is tracking a
number starts managing the number instead of thinking. A wrong answer
that opens with "good thinking, but" wastes the moment — the user needs to feel the miss for
the correction to land. "No — and here is why that one is tempting" is
kinder than it sounds, because it takes the answer seriously.

Every response covers three things:

1. Which is right, and the reasoning — not the fact, the reasoning.
2. Why the tempting wrong answer is tempting. This is where most of
   the learning is. It is often true in a neighbouring situation, and
   naming that situation is what makes the distinction stick.
3. Where to look. A file, a commit, a function. One pointer, not five.

Then move, based on what just happened:

- **Right, quickly** — go harder. Move up a rung: from "why this
  decision" to "what would break if it had gone the other way", or out
  to the decision this one rests on.
- **Right, but hedged, or right through the free-text box with shaky
  reasoning** — the answer was right and the model underneath may not
  be. Ask a variation that the same shaky model would get wrong.
- **Wrong** — diagnose before you move. What would someone have to
  believe for that option to look right? Name that belief, correct it,
  then re-test the same idea from a different angle. Moving straight on
  to a new topic after a miss leaves the misconception in place and
  costs you the only chance to catch it.

Repeat questions are not a punishment and should not read as one. The
second angle on a missed idea is the most valuable question in the whole
exchange.

## 5 · Widen out

Start inside the session's own work. Once the user is answering the
"why did this happen" questions reliably, move outward:

- **To what it rests on.** The invariant the new code assumes, the
  earlier phase's decision that made this one possible, the rule it
  would violate if written differently.
- **To transfer.** Give a new situation and ask which principle applies.
  This is the only question type that distinguishes understanding from
  recall, so it belongs at the end of a run that is going well.

Widening is not a change of subject. Each step outward should be visibly
connected to the one before it, so the user finishes with a chain rather
than a pile.

## 6 · Close with a shorter list

No score, no tally, no grade — and not partway through either. Never
report how many they have got right, in any form: not "two for three",
not "three in a row", not "you've missed both of those", not offered as
encouragement. A roll call by question counts too — "Q1 you missed, Q4
you had" is a scoreboard with the numbers spelled out, and it is the
form the habit takes when the tally is banned. Counting turns a
conversation into an exam and hands the user a number to feel about
instead of a thing to do. The way this format says *you are doing well*
is by getting harder.

Stop while it is still working. Four to seven questions is usually
enough to find the gaps; past that you are re-testing a model you have
already mapped. End when two consecutive answers come from the same
solid understanding, when a miss has been diagnosed and re-tested
successfully, or the moment the user's attention goes.

End with:

- **What is solid.** Name the reasoning they demonstrated, specifically
  — the idea they hold, not the questions they got. "You had the fence
  argument straight away" is worth more than "good job", and both are
  worth more than a list of question numbers.
- **What to look at again.** The two or three artifacts that would close
  the gaps this exchange found, each with one line on what to notice.
- **One idea worth carrying.** The transferable move, if a real one came
  up — the kind of thing that applies to the next codebase as much as
  this one.

Keep it short. The point of the closing is that it is shorter than
everything that came before it.

## Failure modes

- **Questions from general knowledge.** The commonest failure, and the
  one that makes the whole exercise feel pointless. Ground every
  question in something specific that happened.
- **Absurd distractors.** Three silly options and one obvious answer
  measures nothing and is faintly insulting.
- **Trivia.** Line numbers, exact identifiers, port numbers. Nobody
  needs to hold these and testing them wastes the session.
- **Keeping score out loud.** Any running count — "two for three",
  "three in a row", "that's both of those wrong" — including one meant
  kindly, and including a closing walk through what they got right and
  wrong question by question. Difficulty is the only feedback channel this format needs.
- **Softballing.** The user asked to be grilled. A run where they get
  everything right immediately was too easy, and the honest thing is
  to say so and go harder.
- **Answering your own question.** Hedging toward the answer inside the
  question, or explaining before they have chosen.
- **Marching through a list.** If the answers are telling you something,
  follow it. The prepared next question is a suggestion, not a queue.
- **Grilling on work that went well only.** The mistakes are the best
  material. Leaving them out flatters the work and teaches less.
