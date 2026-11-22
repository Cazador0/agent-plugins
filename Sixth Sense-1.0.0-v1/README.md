<p align="center">
  <img src="assets/logo.png" width="560" alt="Sixth Sense mascot: a kid, wide-eyed, whispering &quot;I see lost tokens.&quot;">
</p>

<h1 align="center">Sixth Sense</h1>

<p align="center">
  <em>He sees them before you write them: bad diagnoses, bloated builds, skipped review.</em>
</p>

<p align="center">
  <img src="https://github.com/dariovr1/sixth-sense/actions/workflows/preflight.yml/badge.svg" alt="Preflight status">
  <img src="https://img.shields.io/badge/version-1.0.0-111111?style=flat-square" alt="Version">
  <img src="https://img.shields.io/badge/license-MIT-111111?style=flat-square" alt="MIT license">
  <img src="https://img.shields.io/badge/skills-16-111111?style=flat-square" alt="16 skills">
  <img src="https://img.shields.io/badge/agents-9-111111?style=flat-square" alt="9 agent tiers">
  <img src="https://img.shields.io/github/stars/dariovr1/sixth-sense?style=flat-square&color=111111&label=stars" alt="Stars">
</p>

<p align="center">
  Catches bugs before they ship, and blocked features before they're built: per-task model/effort routing, stack-aware TDD (Java, Angular, React/Next.js, Python), and a two-pass adversarial reviewer (Dylan Dog). A fork of <a href="https://github.com/obra/superpowers">obra/superpowers</a>.<br>
  Some conventions adapted from <a href="https://github.com/mattpocock/skills">mattpocock/skills</a>, <a href="https://github.com/DietrichGebert/ponytail">DietrichGebert/ponytail</a>, and <a href="https://github.com/JuliusBrussee/caveman">JuliusBrussee/caveman</a> (see Credits).
</p>

<p align="center">
  <sub>Created by <a href="https://github.com/dariovr1">Dario Amato</a></sub>
</p>

---

## At a Glance

Sixth Sense starts from Superpowers' TDD foundation and stacks four things on top of it:

```
┌───────────────────────────────────────────────────┐
│ Dylan Dog: adversarial review, two-pass            │  Sixth Sense adds this
├───────────────────────────────────────────────────┤
│ roundtable + Premortem: design stress-test         │  Sixth Sense adds this
├───────────────────────────────────────────────────┤
│ 9 model/effort tiers, routed per task              │  Sixth Sense adds this
├───────────────────────────────────────────────────┤
│ crossroad-stack: Java / Angular / React / Py       │  Sixth Sense adds this
├───────────────────────────────────────────────────┤
│ red-green-refactor TDD + verification gates        │  Superpowers has this
│ (this part is Superpowers)                         │
└───────────────────────────────────────────────────┘
```

If you don't read past this diagram: Superpowers gives every task the same model and one review pass. Sixth Sense picks the model per task, matches the review depth to the risk, and speaks four different stack conventions instead of one generic set of rules. The full breakdown is in [Sixth Sense vs. Superpowers](#sixth-sense-vs-superpowers) below.

## Goal

Sixth Sense set out to reduce Superpowers' static footprint and reasoning overhead without losing the discipline that makes it reliable, while adding explicit model and effort control for every subagent. Both hold up: a smaller startup footprint (below), and a process that surfaces edge cases before they ship instead of after, shown in the head-to-head test under [Sixth Sense vs. Superpowers](#sixth-sense-vs-superpowers).

### Startup footprint

Counting only what always loads (each plugin's `SKILL.md` files; Sixth Sense also counts its 9 `agents/*.md` tier definitions, since that routing logic lives there instead of inside `SKILL.md`):
- Superpowers: about 125KB (about 31,300 tokens at 4 bytes/token), measured 2026-07-17
- Sixth Sense: about 99KB (about 25,400 tokens), measured after the ledger/Rulings/fix-loop/`opus-high` addition to `dispatching-parallel-agents`

Superpowers' side hasn't been re-measured since 2026-07-17 (it has since shipped v6.1-6.3), so the comparison above isn't apples-to-apples on both sides right now — this section will get a fresh number on both plugins next, not a recomputed percentage against a stale denominator. Per this project's own stated priority, that gap is not a reason to have skipped the addition: the ledger, Rulings, fix-loop escalation, and `opus-high` tier close capability gaps `dispatching-parallel-agents` genuinely had, and capability was the criterion, not footprint.

Measured with `wc -c`. This is a static file-size comparison, not a runtime or cost benchmark: it doesn't account for progressive disclosure (only a triggered skill's full body loads).

## Before / after

You say "fix this." Your agent patches the symptom, ships it, and nobody wrote a test that would catch it happening again.

You say "add this." Your agent free-associates an architecture for a feature that would have fit in one function, or guesses at an interface nobody agreed on.

You say "done." Nothing reviewed it, human or otherwise, before it hit `main`.

With Sixth Sense:

- A bug gets a hypothesis-driven diagnosis before a fix, not a guess (`diagnosing-bugs`).
- A small, well-defined feature gets red-green-refactor; a large or ambiguous one gets a roundtable and a spec first (`roundtable` → `specifying-and-implementing` → `test-driven-development`).
- "Done" triggers a structured review from a dedicated subagent, not a vibe check (`requesting-code-review`).

## How it works

Before writing code, the agent checks which of these signals fired, in order:

```
1. Something's broken or behaves unexpectedly  → diagnosing-bugs
2. A feasibility question, no build intended yet → investigate directly, report a recommendation — no roundtable, no document
3. A small, well-defined request                → test-driven-development, directly
4. A large or ambiguous request                 → roundtable → specifying-and-implementing → test-driven-development
5. The work looks done, about to commit/merge   → requesting-code-review
6. 2+ independent tasks, no shared state        → dispatching-parallel-agents
```

If two signals plausibly apply, the earlier one wins: diagnose before you build, design before you build, build before you review.

## Sixth Sense vs. Superpowers

This is a structural comparison, checked against `obra/superpowers` on 2026-07-17. The skill-count and footprint rows are measured (see Goal above for methodology). The rest describes what exists in each plugin, not which one gets better results in practice — with one exception below, a real task run through both.

| | obra/superpowers | Sixth Sense |
|---|---|---|
| Skills | 14 | 13, plus 9 agent-tier definitions |
| Core footprint (`SKILL.md` + agent tiers) | about 125KB, about 31,300 tokens (measured 2026-07-17, not re-measured since) | about 99KB, about 25,400 tokens (measured after the ledger/Rulings/fix-loop/`opus-high` addition — see Startup footprint above for why this isn't a like-for-like percentage right now) |
| Subagent model/effort routing | None. Everything runs on whatever model the session itself is using | 9 tiers: `sonnet-low/medium/high`, `opus-high`, `smart-search`, `haiku-batch`, `dylan-dog-triage/hunter`, `opus-review` |
| Stack-specific TDD conventions | One generic `SKILL.md`, no per-stack files | Java/Spring Boot, Angular, React/Next.js, and Python, each with its own reference file, routed by `crossroad-stack` |
| Design-time stress-testing | `brainstorming`: open-ended exploration | `roundtable` (an adversarial interview) plus Dylan Dog's Premortem mode, with decisions written to `CONTEXT.md`/ADRs |
| Code review | `requesting-code-review` and `receiving-code-review`, one pass | `requesting-code-review` plus Dylan Dog Hunting: triage first, a deep pass only where it's flagged, checked against any linked Premortem |
| Planning | `writing-plans` and `executing-plans`, meant for a separate session with checkpoints | `specifying-and-implementing` (Spec then Implementation), in one session |
| Skill for writing new skills | `writing-skills` | Not included. Off-mission for this fork |

The footprint gap despite having more skills comes down to two heavy files on the Superpowers side: `writing-skills/SKILL.md` (26KB) and `subagent-driven-development/SKILL.md` (22KB) together account for more than a third of its total. Sixth Sense doesn't have a skill-authoring skill at all. That capability was left out on purpose (see "Skill for writing new skills," above).

### A real, reproducible test: checkout pricing bug + feature request

Prepared and run by the maintainer (Sixth Sense v1.0.1 vs. Superpowers v6.3.0) in a real sandbox, not a synthetic benchmark: real git repos, tests that actually ran, commits that actually happened. Full methodology and limits are below; the repo, commits, and diffs are available on request for independent verification.

**Setup.** A small TypeScript/Next.js checkout-pricing module (React component + route handler) with two bugs seeded into the starting code: one reported in the request (a coupon entered as "120%" instead of "12%" produces a negative total), one undeclared and silent (the tax calculation excludes shipping cost from the taxable base). The identical starting state was duplicated into two copies, and each plugin's real workflow ran against its own copy, reading skill files straight from the official repos instead of from prior knowledge, following every gate and step as written. Tests ran in Vitest, fixes were verified by rerunning them, and every commit is real, not simulated.

**Phase A: reactive bugfix.** Same request to both: fix the reported coupon bug and add tests.
- Reported bug: a tie. Both fix it the same way (clamp the coupon between 0 and 100), with the test verified red then green and a clean typecheck.
- Undeclared bug (tax/shipping): Superpowers' reviewer notices it only at code-review time, *after* the fix is already committed, and explicitly rules it out of scope ("a product question"). Sixth Sense's `test-driven-development` "List Behaviors" gate forces edge cases to be listed before the first test is written. That's where the shipping-tax question surfaced; it got fixed with a red-then-green test in the same session, before merge.
- Model routing: Superpowers dispatches one review subagent on an unspecified model, silently inheriting the session's model with no downgrade path for small tasks. Sixth Sense, by default, runs *more* model calls for this same small task (a Sonnet hunter plus an Opus second opinion, on by default). That isn't cheaper, but here the second opinion caught something the single pass missed: using floats instead of integer cents for money values.

**Phase B: proactive feature design.** Same deliberately vague request to both: let customers combine two coupons at checkout. Clarifying answers were fixed in advance and given identically to both sessions, to isolate process from user-response variance.
- Classification: both correctly flag this as non-trivial. Superpowers calls it "Architectural"; Sixth Sense routes it to `roundtable`. Same outcome, different reasoning, a tie.
- Business decision (percentage-then-fixed-amount ordering): both proposed the same three options, the same trade-off, and the same final recommendation. A tie, by construction, since the answers were held identical.
- Where it actually diverged: a validation bug (a negative fixed-amount coupon) surfaced during Superpowers' spec review, *after* the design was already presented and approved; Sixth Sense's `roundtable` interrogation surfaced the same bug *during* the interview itself, before any design was presented, by checking the existing code as a natural part of the questions. Superpowers has no equivalent link between a new feature and pre-existing technical debt; Sixth Sense's Premortem tied the new feature to an issue already opened in Phase A and turned it into a real user story in the spec. Superpowers produced a one-off design document with no persistent tracking; Sixth Sense wrote `CONTEXT.md` with labeled decisions (`D-00`…`D-05`) and a non-blocking check that every decision is actually traceable in the spec.

**Limitations of this test:**
- 2 of the 4 behaviors Sixth Sense listed during testing turned out already correct without ever going through a real failing test. That's real friction from the strict "one test at a time" rule when a single fix covers more than one behavior.
- More machinery, not less: Sixth Sense produced 4 artifacts/passes (`CONTEXT.md`, spec, premortem, Opus second opinion) against Superpowers' single document. The advantage isn't "lighter," it's catching problems before they ship instead of discovering them after.
- Phase B's human answers were simulated and identical across both runs, specifically to isolate the process variable; a real user giving different answers could shift the outcome. This shows a process tendency, not a guarantee.
- One test case (multi-file, non-trivial, but one case), not a statistical suite across dozens of tasks. Results depend on both plugins' configuration at test time (Sixth Sense v1.0.1, Superpowers v6.3.0), and both are under active development.

**Summary**

| Dimension | Result |
|---|---|
| Correctness on the requested task | Tie. Both fix what was asked, correctly. |
| Stack detection (TS/React/Next.js) | Only Sixth Sense detects it and adapts test conventions automatically. |
| Undeclared bugs found before merge | Only Sixth Sense fixes them in the same session, with a test; Superpowers notices but defers them. |
| Linking a new feature to pre-existing tech debt | Only Sixth Sense, via Premortem. |
| Tracking decisions over time | Only Sixth Sense, via `CONTEXT.md`. |
| Model usage on small tasks | Neither is automatically cheaper. It's a configuration choice, not a one-sided advantage. |

The real differentiator isn't which system is "smarter." Given the same information, both reached the same final technical calls almost every time. It's *when* a problem surfaces: before code is written, or after. On this one real, non-trivial case, that difference meant two real bugs fixed before merge instead of deferred.

## Supported Stacks

`crossroad-stack` reads the files a task touches and routes to matching conventions. Four stacks have dedicated reference files:

| Stack | Detected from | Testing | Build / Typecheck |
|---|---|---|---|
| Java / Spring Boot | `.java`, `build.gradle(.kts)`, `pom.xml`, `application.yml` | JUnit 5 + Testcontainers | `./gradlew build` |
| Angular | `.ts`/`.html` templates, `angular.json` | Jasmine/Karma or Jest | `ng build`, `npx tsc --noEmit` |
| React / Next.js | `.tsx`/`.jsx`, `next.config.js`, `vite.config.ts` | Vitest or Jest + React Testing Library | `npm run build`, `npx tsc --noEmit` |
| Python | `.py`, `pyproject.toml`, `requirements.txt` | pytest or unittest | `mypy .` |

A task that touches more than one stack gets each layer's conventions applied on its own (see `skills/crossroad-stack/SKILL.md`).

This fork's own reference environment runs Jenkins, ArgoCD, and Kubernetes for CI/CD. That's context, not a claim: no skill here touches your pipeline.

## Installation

### Claude Code
```bash
# 1. Register the local folder (or a cloned repo) as a marketplace
claude plugin marketplace add /path/to/sixth-sense

# 2. Install the plugin from that marketplace
claude plugin install sixth-sense@sixth-sense

# Verify: Skills/Agents/Hooks should all be > 0
claude plugin details sixth-sense@sixth-sense
```

### Antigravity (Google DeepMind)
The skills are natively compatible. Two options:

**Option A: Per project** (recommended):
Copy or link the skills into your project's `.agents/skills/` directory:
```bash
# Symlink (Linux/macOS)
ln -s /path/to/sixth-sense/skills/* /path/to/your-project/.agents/skills/

# Or copy
cp -r /path/to/sixth-sense/skills/* /path/to/your-project/.agents/skills/
```

**Option B: Global**:
Copy the skills into Antigravity's global directory:
```bash
cp -r /path/to/sixth-sense/skills/* ~/.gemini/config/skills/
```

## Getting Started

Once it's installed:

1. Run `/sixth-sense:configuring-sixth-sense`. It's a short, one-time interview: which models subagents can use, default effort level, whether trivial tasks batch onto Haiku, whether Opus runs a second-opinion pass, whether Opus can be routed to for the hardest tasks. It writes `.sixth-sense/model-preferences.md`, and every dispatch after that reads it automatically.
2. If you're working in a real codebase, run `domain-modeling` once to start `CONTEXT.md` and pin down terminology. Skip this on a scratch project: `roundtable` will ask, the first time it runs, whether to create `CONTEXT.md` and persist decisions there, or keep things purely conversational. It won't create the file without asking first.
3. Check the install worked: `claude plugin details sixth-sense@sixth-sense` should show Skills, Agents, and Hooks all above zero.
4. That's it. From here you just work normally. Most of what this plugin does is model-invoked (see "How it works" above), so you're not running things by hand. They fire on their own trigger conditions.

## Commands

| Command | What it does |
|---|---|
| `/sixth-sense:code-review` | Run the Code Review workflow against recent commits. |
| `/sixth-sense:tdd` | Start the Red-Green-Refactor TDD workflow. |
| `/sixth-sense:investigate` | Run Dylan Dog: premortem on a spec/design, or edge-case hunting on a diff. |

User-invoked skills without a bare-name collision to avoid (`configuring-sixth-sense`, `specifying-and-implementing`) have no separate command alias — every skill name is directly slash-invocable on its own (e.g. `/sixth-sense:configuring-sixth-sense`), so a second alias file only duplicated that entry. See the table below.

## Included Skills

### Model-invoked (trigger automatically)
| Skill | Problem it solves | What it does |
|---|---|---|
| `using-sixth-sense` | A fresh session doesn't know how skills load on this platform, or that it might be a subagent that shouldn't dispatch more subagents | Framework bootstrap: subagent-stop guard, platform detection |
| `crossroad-stack` | Generic advice doesn't fit every stack: Java, Angular, React, and Python each have different idioms and tooling | Frontend/backend router: Java vs Angular/React vs Python |
| `test-driven-development` | Code written without tests-first drifts from the agreed interface and ships with untested edge cases | Multi-stack TDD (Java/Spring Boot, Angular/TS, React/Next.js, Python), see `/sixth-sense:tdd` for the slash command |
| `diagnosing-bugs` | Guess-and-check fixes patch the symptom, not the cause, so the bug comes back | Systematic, hypothesis-driven debugging |
| `requesting-code-review` | "Looks done" isn't "is correct," and a session reviewing its own work shares its own blind spots | Structured code review with categorized feedback (named to avoid colliding with Claude Code's own built-in `code-review` skill, see `/sixth-sense:code-review` for the slash command, which still uses the short name) |
| `dispatching-parallel-agents` | Independent tasks that run one at a time waste time, and every subagent defaulting to the priciest model wastes budget | Subagent orchestration with batching and effort routing |
| `verification-before-completion` | Claiming "it works" without having actually run it is a common agent failure mode | Mandatory verification before declaring completion |
| `roundtable` | Building from a vague request produces the wrong interface, discovered only after the code is written | Focused interview to stress-test a plan. Persists decisions to `CONTEXT.md`/ADRs via `domain-modeling` when the project wants that (see that skill) |
| `domain-modeling` | Architectural decisions made in conversation get forgotten or re-litigated in a later session | Building and maintaining the domain model |
| `managing-development-branches` | Parallel work collides with what's already in progress, a conflict gets guessed at or `--abort`ed away, or "done" doesn't specify how work actually gets integrated | Full branch lifecycle: isolated workspace via git worktree, conflict resolution by intent (never `--abort`), and completion (merge/PR/cleanup) |

### User-invoked (triggered with `/skill-name`)
| Skill | Problem it solves | What it does |
|---|---|---|
| `configuring-sixth-sense` | Without an explicit choice, every dispatch defaults to guessing at model/effort | One-time interview that sets model/effort defaults — invoke directly as `/sixth-sense:configuring-sixth-sense` |
| `specifying-and-implementing` | A design agreed on in conversation is easy to lose or restate wrong later, and a spec or ticket handed over with no fixed workflow gets implemented inconsistently | Synthesizes a conversation into a structured, persisted spec, then implements it: TDD → typecheck → review → commit — invoke directly as `/sixth-sense:specifying-and-implementing` |
| `dylan-dog` | A spec can look complete right up until it fails in production; a diff can look clean right up until an edge case breaks it | Edge-case hunting and premortem on failure modes, see `/sixth-sense:investigate` for the slash command (named `investigate`, not `dylan-dog`, to avoid a bare-name collision) |

Stack-specific TDD conventions (Java, Angular, React/Next.js, Python) live as reference files under `skills/test-driven-development/references/` and are loaded automatically by `test-driven-development`. They aren't separate top-level skills.

## Dylan Dog

Named after the horror-comic detective, and it acts like one: it doesn't judge whether code is clean, it hunts for the monster hiding inside it. Both modes read from the same checklist (`skills/dylan-dog/checklist.md`): SFDIPOT, CRUD, boundary and equivalence, concurrency and shared state, failure and recovery, security, oracles, mutation thinking, unnecessary complexity, maintainability, performance, accessibility, dependency legitimacy, and decision coverage.

**Premortem** runs before implementation, on a spec. It imagines the feature already shipped and caused an incident, then works backward to find the plausible causes, instead of asking "what could go wrong" in the abstract. Each cause gets a probability, an impact, and a mitigation. Only the high-probability, high-impact ones block approval; everything else gets written down as an accepted risk. `specifying-and-implementing`'s Spec phase, `domain-modeling`, and `roundtable` call it automatically, or you can run it directly with `/investigate`.

**Hunting** runs during code review, on a diff. It's a two-pass setup built to spend deep-review effort only where it's needed: `dylan-dog-triage` (cheap, runs on Haiku) rates each file or hunk by risk, and only the flagged sections go to `dylan-dog-hunter` for the adversarial pass. A diff that touches only one file, or is under about 150 changed lines, skips triage and goes straight to the hunter. If a Premortem already ran on the spec this diff implements, Hunting checks whether the mitigation it promised actually made it into the code, instead of rediscovering the same risk from scratch.

It stops at two passes, triage then hunter, never an open-ended debate between agents. More rounds raise accuracy a little; they raise cost a lot more.

Premortem:
```
spec written
   |
   v
imagine it already shipped and failed
   |
   v
list causes, rank by probability x impact
   |
   v
mitigation written to CONTEXT.md
```

Hunting:
```
diff ready
   |
   v
dylan-dog-triage (Haiku, cheap)
   |
   +-- shallow section --> skip
   |
   +-- deep section --> dylan-dog-hunter --> adversarial pass, verdict
```

## Available Agent Types

| Agent | Model | Effort | Max Turns | Use |
|---|---|---|---|---|
| `sonnet-low` | Sonnet | Low | 15 | Simple, well-defined tasks |
| `sonnet-medium` | Sonnet | Medium | 25 | Business logic, targeted refactors |
| `sonnet-high` | Sonnet | High | 40 | Architectural decisions, complex tasks |
| `opus-high` | Opus | High | 30 | Genuinely novel design/planning judgment, or the fix loop's round-5 escalation after `sonnet-high` fails twice (set `opus-routing: false` in `.sixth-sense/model-preferences.md` to disable). A normal dispatch tier — distinct from `opus-review` below |
| `smart-search` | Sonnet | Medium | 20 | Web research: sources, fact-checking, SERP lookups (only tier with `WebSearch`/`WebFetch`) |
| `haiku-batch` | Haiku | — | 20 | Batches of small grouped tasks |
| `dylan-dog-triage` | Haiku | — | 10 | Cheap risk classification on a diff |
| `dylan-dog-hunter` | Sonnet | High | 20 | Adversarial edge-case analysis on flagged sections |
| `opus-review` | Opus | High | 20 | Second opinion on a finished spec or review, on by default (set `opus-review: false` in `.sixth-sense/model-preferences.md` to disable). Never used for task dispatch |

## Known Limitations

Claude Code resolves the `Skill` tool by name, and that resolution can collide, in two different ways at once. Early in this project, several skills shared a name with their own sibling slash command (`code-review`, `tdd`, `implement`, and others). Confirmed against two headless-run transcripts: calling the fully-qualified `Skill(skill: "sixth-sense:code-review")` didn't reach the skill at all, it resolved to the sibling command's body (`commands/code-review.md`) instead. That command's own body then told the model to call the bare, unqualified `Skill(skill: "code-review")`, which collided a second time, this time with an unrelated built-in Claude Code skill of the same name. The real review never ran in either transcript, with no error to signal it.

The fix was renaming every skill that shared a name with something else (`code-review` to `requesting-code-review`, `tdd` to `test-driven-development`, and others), so the fully-qualified name (`sixth-sense:requesting-code-review`) can't resolve anywhere else. Anthropic has closed the equivalent report as "not planned" ([issue #15842](https://github.com/anthropics/claude-code/issues/15842)), so this is the permanent fix, not a workaround waiting to be replaced. If you're extending this plugin and add a new skill, give it a name that doesn't match any command or built-in skill from day one.

## FAQ

**Does it slow me down?**
The overhead is a skill load, not a meeting. Model-invoked skills only fire when their trigger table matches; nothing loads speculatively.

**What if I just want to ship the one-liner?**
Wrong plugin: that's [ponytail](https://github.com/DietrichGebert/ponytail). This one exists to stop you before the bug, the un-designed feature, or the unreviewed merge, not to shrink your diffs.

**Does `opus-review` run on every task?**
No. It's a second opinion on a finished spec or review, on by default but only invoked from `requesting-code-review`/`roundtable`, never for routine dispatch. Turn it off with `opus-review: false` in `.sixth-sense/model-preferences.md`.

**What's the difference between `opus-review` and `opus-high`?**
`opus-review` is read-only and never touches dispatch — it's one extra look at a spec or diff someone else already produced. `opus-high` is a real `dispatching-parallel-agents` tier: it gets tasks assigned to it like `sonnet-high` does, either because a task is genuinely architectural from the start or because it's the fix loop's round-5 escalation after `sonnet-high` failed twice. Turn it off with `opus-routing: false`.

**Why does the skill count keep growing?**
Because capability, not token footprint, is the goal this fork is judged on. A skill count target was tried early on and dropped: this fork adds a skill whenever it makes Sixth Sense catch more real bugs, produce better-tested code, or handle a harder task correctly than Superpowers does — not when it stays under a number.

## Development

Scripts under `scripts/`, run with `node`:

| Script | What it does |
|---|---|
| `scripts/preflight.js` | Validates the plugin before a release: no BOM-prefixed files, `hooks/hooks.json` parses, every `SKILL.md` starts with frontmatter, `hooks/session-start.js` emits the right envelope per platform, the version line in `using-sixth-sense/SKILL.md` matches `.claude-plugin/plugin.json`, and `claude plugin validate` passes. Runs automatically in CI on every push/PR to `main` (see `.github/workflows/preflight.yml`); run it locally before opening a PR. |
| `scripts/install.js` | Run from a target project (not from this repo) to link Sixth Sense's skills into `.agents/skills/` for Antigravity/Gemini CLI. Claude Code users install via `claude plugin marketplace add`/`claude plugin install` instead — see [Getting Started](#getting-started). |
| `scripts/benchmark.js` | Clones `obra/superpowers` and compares token weight per skill against this fork's equivalents, to keep the "How it works" claims in this README honest rather than asserted. |

See [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md) for the full contribution workflow.

## Star History

<a href="https://www.star-history.com/#dariovr1/sixth-sense&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=dariovr1/sixth-sense&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=dariovr1/sixth-sense&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=dariovr1/sixth-sense&type=Date" />
 </picture>
</a>

## Credits

- Created by Dario Amato, [github.com/dariovr1](https://github.com/dariovr1)
- [obra/superpowers](https://github.com/obra/superpowers), Jesse Vincent (MIT)
- [mattpocock/skills](https://github.com/mattpocock/skills), Matt Pocock (MIT) — structural inspiration, and direct adaptations: `managing-development-branches`' Conflicts section, the seams/interfaces vocabulary, `hooks/block-dangerous-git.js`, and Dylan Dog's separately-reported Spec Conformance section (from its `code-review` skill's two-axis Standards/Spec discipline), see [NOTICE](NOTICE)
- [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail), DietrichGebert (MIT) — `skills/test-driven-development/references/minimal-implementation.md` is adapted from its core `ponytail` skill (ladder, "when not to be lazy" list, and rules, not just the ladder alone); the REFACTOR step's delete/stdlib/native/yagni/shrink tags (from `ponytail-review`) and the `cut-corner:` marker convention (from `ponytail-debt`) are adapted too
- [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman), Julius Brussee (MIT, `skills/` directory) — small adaptations in `specifying-and-implementing`'s migration reference, `diagnosing-bugs`, and `verification-before-completion`, see [NOTICE](NOTICE)

## License

MIT. See [LICENSE](LICENSE). Third-party attributions: [NOTICE](NOTICE). Release history: [CHANGELOG.md](CHANGELOG.md).
