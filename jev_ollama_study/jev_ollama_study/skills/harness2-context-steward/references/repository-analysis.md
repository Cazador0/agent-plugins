# Harness² implementation map

Analyzed repository: https://github.com/Cazador0/harness2

Analyzed commit: `17e32c88eefd3b7a3ad822b0bd0288ee560c0728` (retrieved October 27, 2026, America/Chicago).

The complete recursive tree was enumerated. All 140 non-media files were retrieved through GitHub and verified byte-for-byte against their Git blob SHA-1 IDs. Their exact paths and hashes are recorded in `repository-provenance.json`. Compared with parent `1cfe254e8d25b15f37048c3730134686abe60335`, the fork adds 33 files: an assessment and the OCaml experiment; the Python implementation is unchanged. The seven image/video assets were outside the code-analysis scope. Integration analysis concentrates on the actual core, substrates, CLI, setup, demo and tests; retrieval of a file is not proof that every code path has been executed.

## Architecture and extension seams

| Concern | Observed implementation | Extension decision |
|---|---|---|
| Method contract | `core/spec.py`: `BenchSpec`, `BenchPrompts`, `BenchmarkAdapter`, `RunView` | Preserve method / substrate / task separation |
| Editable harness | `core/tree.py`: `SurfaceSpec`, `is_allowed`, `read_tree`, `validate`, `autotrigger` | Validate exported candidates through these real functions |
| Evidence | `core/context.py`: file-backed task, sources, trajectories, deliverables, harness, pool and library | Keep full evidence in files; provide short retrieval pointers |
| Task recursion | `core/recursion.py`: propose invariant/domain edits, probe, compose; invalid proposals get a bounded retry | A clarification is input to a candidate, not evidence that it improved behavior |
| Execution ordering | `core/schedule.py`: run namespaces, resume, domain streams, mode-scoped libraries | Preserve repository/domain/mode isolation and deterministic resumes |
| Selection/reflection | `core/selection.py`: selection then `reflect_adoption`, extracting cue/lesson/evidence/confidence | Distinguish proposed lessons from adopted experience |
| Durable native experience | `core/library.py`: complete adopted trees plus EXPERIENCE.md and rebuilt INDEX.md | Let the runner own `Library.add`; never invent adoption records |
| Accounting | `core/ledger.py`: `4k` rollouts and `3k` improvement stages | Bound probes; do not turn clarification into unbounded recursive execution |
| Evaluation | `core/judge.py`, `core/report.py`; scoring follows committed selection | Keep grading output away from the improver and lesson payload |
| Substrates | `substrate/opencode.py` (`oc`) and `substrate/codex.py` (`cx`) | Export both; do not claim native Zed execution support |
| Task families | `benchmarks/jobbench.py`, `lab.py`, `workbuddy.py` | Professional benchmark adapters are not a universal repository scheduler |
| CLI | `cli/run_sweep.py`, judge/report/setup/check/demo/bridge | No advertised generic skill-plugin entry point exists; export a valid candidate tree |
| Inference bridge | `cli/bridge.py`: LiteLLM/Vertex bridge for Codex | This is unrelated to the context-export bridge supplied by this skill |
| Deterministic checks | `tests/test_workflow.py`, `demo.py` | Run local upstream tests; do not infer live-model compatibility from the demo |

## OCaml experiment boundary

The current fork adds `experiment/`, a temporary OCaml port of the method core, and `HARNESS2_ASSESSMENT.md`. The prototype maps budgeting, sealed context, tree rules, recursion, selection, reflection, scheduling and native experience storage to OCaml. Its documentation reports deterministic parity against the Python demo for budgets 1–3 and 31 OCaml regression checks. Those are source-reported results, not checks reproduced in this session: dune is unavailable here. The prototype does not port the benchmark adapters, production substrates, full resume/cache behavior, judging/report CLIs or Codex hook validation. Its Jev command seam is explicitly not a verified TypeSafe API integration. Keep the Python implementation as the extension compatibility target; treat the assessment and prototype as research rather than a replacement runtime.

## The resource-folder trap

The inspected `is_allowed` recognizes always-on files, `skills/<name>/SKILL.md` (OpenCode) or `.agents/skills/<name>/SKILL.md` (Codex), a single flat `scripts/` directory inside each skill, global Python scripts, subagents and substrate-specific plugins/hooks. It does **not** recognize ordinary skill `references/` or `templates/` folders. `read_tree` can reject those paths; exporting the normal package unchanged would silently lose resources when callers ignore rejection details.

The extension therefore keeps a normal complete skill folder for native hosts and packs references/templates into `scripts/resources.json` for Harness². Text resource keys and SHA-256 values remain intact; the original DOCX is represented as base64 bytes. `contextctl.py resource <key>` reads either the native file or packed text. The bridge validates decoded text against upstream leak markers before packing, checks every output path, calls `validate`, and checks exact read/write round-trip equality. It rejects a base with unsupported files instead of quietly dropping them.

OpenCode's always-on files are `systemprompt.md`, `guardrails.md`, `LongTermMEMORY.md` and `tool_descriptions/tool_guidance.md`, with a combined 24,000-character cap. Codex uses `AGENTS.md`, with an 8,000-character cap and additional downstream truncation concerns documented in the source. Trigger lines must name installed skills; the bridge adds a concise trigger and lets upstream validation enforce the cap. It fails if accepted lesson text exceeds the cap; it does not silently truncate rules.

## Recursive memory boundary

`Library.add` retains an entry only if its experience has nonempty `cue`, `lesson` and `evidence`, and checks for grader verdicts before writing the complete tree. The schedule calls reflection after successful selection and only then calls the library. This is harness improvement with fixed model weights. It is neither fine-tuning nor a guarantee of generalization.

Extension memory is a separate candidate/probe/promotion/revocation ledger. Valid accepted rules may be copied into a new exported harness's memory surface. The native runner still determines adoption and reflects on execution contrasts. Human clarification alone is never fabricated as an executed task, a test pass or a native library entry.

## Material compatibility limits

- The README and package metadata identify Google authorship; the README explicitly says this is **not an officially supported Google product**. Do not imply Google support or endorsement of this extension.
- The source requires Python `>=3.12,<3.14`, Linux, and external executors for real runs; standalone extension commands need only Python 3.10+.
- No Zed substrate exists in this commit. Native Zed can use the portable skill and state, while actual Harness² execution uses its supported substrates. A Zed-native executor would require an adapter implementation and host testing.
- The baseline benchmark execution policies include unrestricted network access and disabled Codex sandboxing, as stated by the README. Do not copy those policies into the user's native engineering environment. This export preserves the host's permission boundary and launches no model-backed run itself.
- The README references `.env.example`, which is absent from this tree. Do not invent its contents or copy credentials from research examples.
- Live Zed, Ollama, Spec Kit versions, model tags, tool calling, remote paths and account limits were not tested by these local tools. Discover and verify them in the target host before configuring them.

Primary source links: [tree rules](https://github.com/Cazador0/harness2/blob/17e32c88eefd3b7a3ad822b0bd0288ee560c0728/harness2/core/tree.py), [native memory](https://github.com/Cazador0/harness2/blob/17e32c88eefd3b7a3ad822b0bd0288ee560c0728/harness2/core/library.py), [adoption flow](https://github.com/Cazador0/harness2/blob/17e32c88eefd3b7a3ad822b0bd0288ee560c0728/harness2/core/schedule.py), [README](https://github.com/Cazador0/harness2/blob/17e32c88eefd3b7a3ad822b0bd0288ee560c0728/README.md).

## Checks reproduced during this build

The five upstream Python workflow tests passed at the pinned revision. They exercise both recursion modes, budget/resume behavior, evidence/library retention, invalid proposals and failed selection. The extension suite separately exercises real upstream Codex and OpenCode export/validation/round-trip behavior. These local checks invoke no paid models and do not reproduce model-backed benchmark gains. Native Zed, Ollama, Spec Kit and OCaml execution were not run.
