# Question patterns

Read this while drafting the first question of a session, or whenever the
questions start feeling flat and interchangeable.

## Contents

- The four rungs — the difficulty ladder, with worked examples
- Anatomy of a distractor — where good wrong answers come from
- Turning an artifact into a question — a repeatable procedure
- Questions that look good and are not

## The four rungs

Each rung tests something the one below it does not. Start on rung two —
rung one is a warm-up, and a user who asked to be grilled has not asked
for a warm-up. Climb as they answer.

### Rung 1 — What happened

Recall. Cheap to answer and cheap to fake: someone who skimmed the diff
can get these. Useful only to establish that the user and you are looking
at the same work, and worth skipping entirely when they clearly are.

> The fixture that can break a ledger lives in its own executable. What
> keeps its route out of the binary that ships?

### Rung 2 — Why this way

The first rung that measures anything. The answer is a decision, and the
distractors are the roads not taken.

> The fixture kernel is a separate executable rather than a flag on the
> shipped one. What is the argument that settles it?
>
> - A flag would have to be parsed, and parsing is where bugs live
> - The tamper ships either way; a flag leaves the guarantee resting on
>   an argv nobody typed, while a separate binary does not contain the
>   code at all *(right)*
> - Separate binaries build faster than conditional compilation
> - A flag would be visible in `--help`, advertising the route

Note what the wrong options are doing. The first is true in general and
irrelevant here. The third is a plausible-sounding engineering claim that
is simply false. The fourth is a real consideration that is *secondary* —
someone who half-remembers the reasoning will pick it, and finding that
out is the point.

### Rung 3 — What would break

Counterfactual. Tests whether the user holds the mechanism or just the
conclusion. Someone who has memorised "we did X because Y" often cannot
say what X actually prevents.

> The read-only notice's latch moved from the ledger to the stream. If it
> had been left on the ledger, what specifically breaks?
>
> - The first reader is never told
> - A reload of a broken session renders every write affordance enabled
>   over a kernel that refuses every write *(right)*
> - The notice fires on every empty poll, flooding the column
> - The chain can be appended to after the break

The third option is the failure the latch was *originally* added to
prevent — true of a neighbouring design, false of this one. That is the
most instructive kind of wrong answer available.

### Rung 4 — Transfer

Give a situation that did not come up and ask which principle governs it.
This is the only rung that separates understanding from recall, so it
belongs at the end of a run that is going well.

> A test harness needs a service to be slow, so it adds a sleep to the
> service behind a `TEST_LATENCY` env var. Which lesson from today
> applies most directly?
>
> - The harness now supplies the behaviour it measures, so a passing
>   test proves the harness works, not the service *(right)*
> - Environment variables are untyped and should be avoided
> - Sleeps make tests flaky and should be replaced with polling
> - The service should expose latency as a metric instead

The second and third are real advice that does not answer the question.
A user who picks them has a bag of rules rather than a model.

## Anatomy of a distractor

A wrong answer earns its place by being *attractive to someone with an
incomplete model*. Sources, in rough order of quality:

1. **The rejected alternative.** Whatever was genuinely weighed and
   discarded. It was plausible enough to consider, which is exactly the
   property you want, and the explanation writes itself.
2. **The earlier, wrong version.** If something was built one way and
   then changed, the first way is a superb distractor — it was a real
   answer, held by real people, until it wasn't.
3. **True of the neighbour.** A statement that holds for a similar
   situation but not this one. These teach a distinction rather than a
   fact, which is the more durable thing to learn.
4. **The over-general rule.** A principle stated one notch too broadly:
   "never mutate shared state", "always validate input". Recognising
   where a good rule stops applying is most of engineering judgement.

What not to reach for: the joke option, the obviously-wrong technical
claim, the option that is wrong only because of a name or number. If
three options are dead, the question is a two-way coin flip with extra
reading.

## Turning an artifact into a question

A procedure that works on almost any commit or decision:

1. **Find the choice.** Read the diff or the commit message until you
   find a place where it could plausibly have gone another way. If there
   is no choice, there is no question — move on.
2. **Recover the alternative.** What was the other way? A commit message
   that explains its reasoning usually names it. So does a comment that
   says why something is *not* done the obvious way.
3. **Ask which, and why.** The stem should be answerable in one sentence
   by someone who understands, and not at all by someone who doesn't.
4. **Build the other two.** One true-of-the-neighbour, one over-general
   rule. Now check: would a competent person pick each of these? If not,
   replace it.
5. **Check the stem for leaks.** Words like "safely", "correctly",
   "properly" tend to point at the right answer. So does length — the
   longest option is suspiciously often the correct one, so vary it
   deliberately.

## Questions that look good and are not

- **The two-part question.** "Why X, and what does it mean for Y?" The
  user answers one half and you cannot tell which. Ask them separately.
- **The question with a defensible second answer.** If a distractor is
  arguably right, the user learns that you are unreliable rather than
  that they are wrong. Either sharpen the stem or drop the option.
- **The question about your own phrasing.** Anything answerable by
  remembering how *you* described something, rather than how the system
  behaves.
- **The question you already answered.** Check whether the explanation
  you gave two questions ago contains the answer to this one. If it
  does, you are testing short-term memory.
- **The unfalsifiable "what is the deeper principle".** Without a
  concrete situation attached, these have several defensible answers and
  measure agreeableness rather than understanding.
