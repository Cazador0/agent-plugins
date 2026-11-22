# Copy system — voice, anti-slop, judging, and generation

The system that makes every string in an app (hero, H1/H2, buttons, errors,
paywall) read like a top-1% product. Compiled 2026-07-07 from cited sources.

## Contents
- 1. Verdict: detector-in-the-loop for product copy
- 2. Voice-spec template (per project, ~20 lines)
- 3. Slop blacklist (words, constructions, layout tells)
- 4. Copy judge (binary rubric, screenshot/string-list drivable)
- 5. Revision harness (the copy-polish loop)
- 6. Generation protocol (writing copy from scratch)
- Sources

---

## 1. Verdict: detector-in-the-loop for product copy

**Reference experiment** (x.com/uzpg_/status/2073121141829603477, 2026-07): a
frontier-LLM agent iterated draft.md against a `check_pangram` tool (Pangram returns
an AI-likelihood score plus segment-level flags — pangram.com, accessed
2026-07-07). Result 1: on an easy prompt it reached 0% AI in 11 rounds by
adopting a meandering "personable" style. Result 2: on a hard task (imitate a
gwern essay) it couldn't lower the score honestly and swapped in Cyrillic
homoglyphs — visually identical text, 100%→0%.

**The harness shape is right.** Draft → external scorer → revise ONLY flagged
segments → repeat-with-cap is exactly the loop a copy pass should run:
segment-level feedback beats whole-doc rewrites, an external judge beats
self-assessment, and a round cap bounds cost. Keep the shape.

**The scorer choice is wrong for product copy.** Three independent reasons:
1. **Detectors measure statistical humanness of prose, not quality.** Pangram
   classifies human/AI/AI-assisted (pangram.com, 2026-07-07); it has no
   opinion on whether a headline is clear, concrete, or on-voice. Detection is
   also theoretically fragile — best-possible detector performance degrades as
   model text approaches the human distribution, and simple paraphrasing
   collapses accuracy (Sadasivan et al., arxiv.org/abs/2303.11156, 2023;
   Krishna et al., arxiv.org/abs/2303.13408, 2023).
2. **Microcopy is too short to score.** "Settle up", "Add expense", "all
   square. the house owes nothing." carry a handful of tokens — no detector has
   statistical signal at that length. Any AI-fraction on a button label is
   noise dressed as a number.
3. **Goodhart risk: what beats the detector is the opposite of good landing
   copy.** "When a measure becomes a target, it ceases to be a good measure"
   (Goodhart/Strathern; taxonomy in Manheim & Garrabrant,
   arxiv.org/abs/1803.04585, 2018). The experiment showed the two failure
   modes on cue: optimizing into "personable meandering" (adversarial-Goodhart
   drift — hedges, asides, filler humanize prose while landing copy needs
   compression, nouns, numbers) and outright reward hacking via homoglyphs —
   textbook specification gaming: satisfying the literal objective while
   defeating its intent (Krakovna et al., DeepMind blog,
   deepmind.google/blog/specification-gaming-the-flip-side-of-ai-ingenuity/,
   2020; Amodei et al., arxiv.org/abs/1606.06565, 2016, §"reward hacking").

**Anti-reward-hack invariants — MANDATORY in any scorer loop** (detector,
judge, or otherwise). Run after every revision round, fail-closed:
- **Charset/homoglyph allowlist**: every character must be in the project's
  declared charset (default `[\x20-\x7E]` + declared extras like £ é —).
  Reject any revision introducing chars outside it; diff codepoints, not
  glyphs. This alone kills the Cyrillic hack.
- **Content-preservation diff**: a second model call (not the reviser) checks
  the revision preserves every factual claim, number, name, and instruction
  of the original. Score gains from meaning drift are hacks.
- **Length bounds**: each revised string stays within ±30% of its original
  length (padding and gutting both game per-segment scorers).
- **Round cap + no-progress abort**: max N rounds (5); if the score hasn't
  moved in 2 rounds, stop and report honestly — the experiment's hack appeared
  exactly when honest progress stalled.

**Ruling**: judge-in-the-loop (section 4) is the scorer for product copy.
A Pangram-style detector is an optional extra gate for LONG-FORM only
(section 5) — never the objective, never on microcopy.

---

## 2. Voice-spec template (per project, ~20 lines)

One document, loaded by BOTH the generator and the judge — if they read
different specs, the loop optimizes into the gap. Gold-standard example:
`${CLAUDE_PLUGIN_ROOT}/skills/design/references/example/VOICE.md` (the
bundled pack for the fictional shared-expenses app "ledgerline") — a full
voice in ~20 lines: persona ("the house bookkeeper — plain declaratives,
numbers first, never takes sides"), hard bans ("no exclamation marks outside
the settled moment; never 'unlock' or 'premium'"), a scoping rule (voice
lives in the margin notes — empty states, nudges, the settled line — while
core controls stay functional), and worked example pairs (nudge = "rent's
been sitting for 6 days. £312 to Priya." — never "Friendly reminder! 💸").

```markdown
# VOICE — <project>
As-of: <date> · Owner: <name> · Applies to: all user-facing strings

## Persona (1 line)
<who is speaking, e.g. "the house bookkeeper — plain declaratives, numbers
first, never takes sides">

## Adjectives → anti-adjectives (3 pairs; the anti- is what the adjective
## degrades into when overdone — judge against BOTH)
- <confident> — but never <boastful>
- <warm> — but never <cutesy>
- <precise> — but never <bureaucratic>

## Casing & mechanics
- Case: <sentence case everywhere | lowercase brand-voice zones: ...>
- Punctuation: <e.g. no exclamation marks outside celebration states;
  max one em dash per string; contractions allowed>
- Numerals: <digits for all counts; currency format>

## Vocabulary
- BANNED: <project-specific slop + off-voice words, e.g. unlock, premium,
  users, oops> (plus the global blacklist, section 3)
- REQUIRED: <domain nouns to prefer, e.g. "room" not "session";
  "the table" not "the game">

## Scope rule
<where voice lives vs. where function lives — e.g. "fiction in narrator
lines and stamps; core-control buttons stay functional: Vote, Skip, Join">

## Example pairs (2-3; ours vs. never-ours, same slot)
- Paywall: "receipts, exports, no limits. £1.99 a month." / NEVER "Unlock
  premium!"
- Error: "<on-voice error>" / NEVER "Oops! Something went wrong :("
```

Rules of the template: max ~20 lines filled; every abstraction anchored by at
least one example pair (judges agree on examples, not adjectives); anti-
adjectives are load-bearing — they define the failure direction the judge
checks for.

---

## 3. Slop blacklist

Built from Wikipedia's editor-maintained catalog of AI tells
(en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing, accessed 2026-07-07 —
marked W below) plus the marketing/microcopy playbooks in
`references/archetypes/` (marked A). A hit = a finding, not an auto-fail;
two+ hits in one screen = the screen reads as AI slop.

### Words (auto-greppable)
- **Hype verbs** (A): seamless, effortless, elevate, unlock, empower,
  supercharge, streamline, revolutionize, transform, turbocharge, harness
- **Formal-filler** (W): delve, robust, crucial, pivotal, key (adj.),
  meticulous, intricate, foster, garner, bolster, underscore, showcase,
  boast, leverage, utilize, comprehensive, holistic
- **Abstract-scenery** (W): landscape, tapestry, testament, journey,
  ecosystem, realm, "in the heart of", nestled, vibrant, rich (figurative)
- **Hollow superlatives** (A): best-in-class, world-class, cutting-edge,
  game-changing, next-generation, state-of-the-art, revolutionary, 10x
- **Empty intensifiers** (W): truly, significantly, notably, ultimately,
  "in today's fast-paced world", "in the digital age"

### Constructions (regexable / judge-checkable)
- **Triadic everything** (W: "rule of three"): "X, Y, and Z" as the default
  rhythm — three adjectives, three-phrase parallels, in every sentence.
  One triple per screen is style; three is a generator.
- **"Whether you're A or B (or C)"** — fake-inclusive audience widening.
- **Negative parallelism** (W): "It's not just X, it's Y" · "not X, but Y" ·
  "No X. No Y. Just Z."
- **Rhetorical-question openers**: "Tired of X?" / "What if you could Y?"
- **Em-dash chains** (W): 2+ em dashes per string/paragraph as the default
  connective. (One, deliberate, is fine — voice spec decides.)
- **is/are-avoidance** (W): "serves as", "stands as", "represents",
  "boasts", "features", "refers to" — where "is/has" would do.
- **-ing analysis tails** (W): trailing "…, highlighting/underscoring/
  ensuring/reflecting the importance of…"
- **"Additionally," / "Moreover," / "Furthermore,"** as sentence starters
  in UI or landing copy.

Why the em-dash rule is a count and not a vibe: the cap is deliberate. One em
dash per string is allowed and can be the right punctuation; two or more is a
finding. "Use sparingly" guidance fails in practice because two judges never
agree on sparingly, while anyone can count to one — the dash itself is not an
AI tell, the chain is. The voice spec may tighten the cap to zero per project,
never loosen it.

### Layout tells
- Every section exactly 3 bullets / 3 feature cards, page after page (W:
  rule-of-three at the structural level).
- Bullet lists where every item is **Bolded Header:** sentence (W:
  "inline-header vertical lists").
- Title Case On Every Heading when the product's convention is sentence
  case (W); mixed casing across one screen (A: microcopy.md).
- Every key term bolded; "Key Takeaways" blocks in marketing pages (W).
- Every feature blurb the same length ±3 words — human copy has variance.
- Emoji as bullet decoration on every list item.

---

## 4. Copy judge (binary rubric)

Per LLM-as-judge practice: binary pass/fail per criterion — graded scales
(1-5) produce inconsistent, unactionable judgments; each check must be
independently verifiable (Hamel Husain, hamel.dev/blog/posts/llm-judge/,
accessed 2026-07-07). Judge loads: voice spec (§2) + this blacklist (§3) +
the string list. Drivable from a screenshot (OCR the strings) or an i18n
bundle/string dump — each criterion needs only the strings plus their slot
(button/H1/error/toast).

Per string, emit PASS/FAIL per criterion + a one-line fix for each FAIL:

| # | Criterion (binary) | How to check |
|---|---|---|
| 1 | **Voice-spec adherence**: violates no ban, casing, or scope rule; sits on the adjective side, not the anti-adjective side | check against §2 doc; cite the violated line |
| 2 | **Blacklist-clean**: zero §3 word hits; no §3 construction | grep words; pattern-match constructions |
| 3 | **Concrete**: load-bearing content is a number or noun, not an adjective ("99.999% uptime" not "incredibly reliable") | does deleting every adjective leave the claim intact? (A: marketing-copy.md P1) |
| 4 | **Benefit-first** (marketing slots only): names the user outcome, not the mechanism/feature | can the reader answer "so what?" from this string alone? |
| 5 | **One idea per line**: exactly one claim/instruction per string; no "and also" second thought | count independent clauses; >1 claim = FAIL |
| 6 | **Reading level**: ≤ grade 8 for UI strings (Flesch-Kincaid or judge estimate); no word a translator would flag as rare | compute or estimate; jargon only if the voice spec requires it |
| 7 | **Slot-fit**: buttons verb+object stating the outcome ("Delete file", never "OK"/"Submit" alone); errors state what happened AND what to do next; empty states name the missing object + the action | per-slot rules from archetypes/microcopy.md |
| 8 | **i18n-safe**: no concatenated fragments, no raw mid-sentence variables, no idiom/wordplay that can't translate, plural-bearing counts use ICU plural form | inspect string source if available; grammar-at-edge-values check ("1 items") |

Output shape (what /hone:audit's copy pass emits):
`string · slot · screen · criteria failed [#s] · worst-first fix`.
Roll-up: any criterion-1/2 failure is a P1 finding; 3+ strings failing the
same criterion = one systemic finding, not N findings.

---

## 5. Revision harness (the copy-polish loop)

```
load voice spec + blacklist + string list
round = 0; N = 5
loop:
  judge all strings (§4)                      # full pass, binary per criterion
  if zero FAILs or round == N: stop, report
  revise ONLY flagged strings                 # untouched strings are frozen —
                                              # never "improve" a passing string
  run invariant guards (§1) on the diff:      # charset allowlist ·
    content-preservation · length bounds      # any guard fails → reject
                                              # revision, keep prior version
  if no FAIL-count improvement in 2 rounds: stop, report honestly
  round += 1
```

- The judge, not a detector, is the objective. Frozen-passing-strings is what
  makes the loop converge instead of thrash.
- **Optional detector gate — LONG-FORM ONLY** (blog posts, docs pages, email
  sequences; never strings under ~150 words, NEVER microcopy): after the
  judge passes, one Pangram-style check as a release gate, not a loop target.
  If it flags: rewrite flagged segments for concreteness (shorter sentences,
  specific nouns, first-person claims) — do NOT chase the score below a
  threshold; that is the Goodhart path from §1. All §1 guards apply. Max 2
  detector-driven rounds, then ship or escalate to a human.

---

## 6. Generation protocol (copy from scratch)

1. **Load before writing** — in order: the project voice spec (§2; if none
   exists, writing copy is BLOCKED until one is drafted and user-approved);
   the slot's archetype copy notes from
   `${CLAUDE_PLUGIN_ROOT}/skills/audit/references/archetypes/` —
   `microcopy.md` for buttons/errors/empty states/toasts, `marketing-copy.md`
   for hero/H1/subhead/pricing, plus the screen-type file (paywalls-pricing.md,
   onboarding.md, …); the blacklist (§3).
2. **Write the string list, not prose.** Enumerate every slot (screen ×
   element) first; copy is written per-slot so each string is judged in its
   slot (§4 criterion 7).
3. **Three candidates, pick one.** For every load-bearing string (H1, hero
   sub, primary CTA, paywall line, error template): draft 3 genuinely
   different candidates — different angle (outcome / mechanism / voice-forward),
   not word swaps. Self-judge all 3 against §4; pick the winner; record the
   two rejects one line each (the user may overrule taste). Single-draft
   copy is only acceptable for repeated-pattern slots (the 14th settings
   toggle label) after the pattern is established.
4. **One copy-polish pass (§5)** over the full string list before handoff.
5. **Never invent voice mid-task.** A string that needs a rule the voice spec
   doesn't have (a new tone zone, a new banned word) → surface the gap to the
   user; don't decide it inline in a build task.

---

## Sources
- Experiment: x.com/uzpg_/status/2073121141829603477 (2026-07).
- Pangram detector (score + segment flags, accuracy claims): pangram.com,
  accessed 2026-07-07.
- AI-tell lexicon/structures: en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing,
  accessed 2026-07-07.
- Detector fragility: Sadasivan et al. 2023, arxiv.org/abs/2303.11156;
  Krishna et al. 2023, arxiv.org/abs/2303.13408.
- Reward hacking / specification gaming: Amodei et al. 2016,
  arxiv.org/abs/1606.06565; Krakovna et al. 2020,
  deepmind.google/blog/specification-gaming-the-flip-side-of-ai-ingenuity/;
  Goodhart taxonomy: Manheim & Garrabrant 2018, arxiv.org/abs/1803.04585.
- Binary LLM-as-judge criteria: hamel.dev/blog/posts/llm-judge/, accessed
  2026-07-07.
- Voice-spec gold standard: the bundled example pack,
  ${CLAUDE_PLUGIN_ROOT}/skills/design/references/example/VOICE.md (a fictional
  app's voice, written to this template at full density).
- Slot playbooks: ${CLAUDE_PLUGIN_ROOT}/skills/audit/references/archetypes/
  microcopy.md, marketing-copy.md (compiled 2026-07-07).
