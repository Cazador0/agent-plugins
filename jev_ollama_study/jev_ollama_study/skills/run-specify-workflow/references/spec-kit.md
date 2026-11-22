# Spec Kit compatibility

Use installed definitions as operational authority for command behavior. Inspect
the project's applicable instructions, `.specify` configuration, templates,
extensions/presets, agent command/skill definitions, and `specify --help` if the
CLI exists. Read only relevant files; do not reinstall or upgrade a working
integration just to match an example below.

Official references checked 2026-10-28:

- [Agentic SDD](https://github.github.com/spec-kit/reference/agentic-sdd.html):
  command purposes, requirements checklists, read-only analysis, implementation,
  and convergence.
- [Quickstart](https://github.github.com/spec-kit/quickstart.html): the full
  lifecycle and active feature selection.
- [Constitution definition](https://github.com/github/spec-kit/blob/main/templates/commands/constitution.md):
  governance scope and deferred feature intents.
- [Convergence definition](https://github.com/github/spec-kit/blob/main/templates/commands/converge.md):
  append-only remediation tasks and completion evidence.
- [Evolving specifications](https://github.com/github/spec-kit/blob/main/docs/guides/evolving-specs.md):
  explicit intent changes and reconciliation responsibilities.

These links establish a compatibility baseline, not a pinned dependency. When
the project differs, record its actual behavior and use that. Check primary
documentation if a version-specific fact is uncertain.

Agent invocations can appear as `/speckit.specify`, `/speckit-specify`,
`$speckit-specify`, or another host form. They are agent workflows, not shell
executables. Invoke the available skill/command through the host. If unavailable,
read the installed definition and perform its documented procedure directly,
reporting that fallback; do not claim a command ran because its name was printed.
If no definitions exist, perform the equivalent explicitly labeled manual stages
with existing project conventions. Setup is needed only when native Spec Kit
execution is requested; never overwrite existing integration files implicitly.

Current core includes `converge`; final **Review** is an orchestration stage,
not an assumed `/speckit.review` core command. Use a project review extension
only when discovered and read. Without converge, compare intent with actual
implementation directly, record findings, and add traceable work through the
project's task convention. Preserve native IDs and completed history.

Modern active-feature selection may use `.specify/feature.json` and
`SPECIFY_FEATURE_DIRECTORY`; older installations may use different mechanisms.
Read the resolver before running each feature step. Confirm the resolved directory
matches the selected registry spec. Do not assume a branch switch selects a
feature, and preserve unrelated feature state/environment. Treat newly generated
feature directories as discoveries to register immediately.

Honor each command's write boundary. Constitution work does not implement a
feature. Analyze reports inconsistencies; repair in a separate owning-stage action.
Requirements checklist marks describe requirement quality, while task marks
describe performed work. Converge, where supported, assesses code and appends
remaining tasks without modifying intent or implementing the fix. Read its
prerequisites, complete open work first, then iterate implement/converge and review
the resulting behavior. Do not use convergence to redefine what the user asked for.
