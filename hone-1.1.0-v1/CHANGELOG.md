# Changelog

All notable changes to hone. Versions follow [semver](https://semver.org);
installed copies pick up a release only when the version bumps.

## 1.1.0 — 2026-07-10

- Eval harness at `evals/`: a free structural tier runs in CI (case files
  parse, labels present, pure-trigger description lint, llms.txt paths
  resolve); guard and behavioral tiers run locally in interactive sessions.
  Recorded receipts in `evals/results/`: a disabled skill's description never
  reaches the model (5/5 probe, so routing evals are moot), guards hold
  mechanically, behavioral fidelity graded before/after.
- Both heavy-skill `description:` fields rewritten as pure triggers ("Use
  when…"), accepted by the before/after behavioral runs. Frontmatter fields
  stay top-level; the README spec-compat note still applies.
- Hardening: Out-of-Scope fences in both heavy skills, a judge-articulation
  rule in the audit's Phase 3, and the em-dash cap documented as a deliberate
  countable rule in the copy system.
- `docs/COMPARE.md`: the category's four jobs and where hone honestly sits,
  with dated per-tool claims. README links it.
- README install story re-headlined: Claude Code two-liner + the npx
  one-liner up top; the full ten-row matrix folded into a `<details>` block,
  nothing removed.
- `llms.txt` index at the repo root.

## 1.0.3 — 2026-07-10

- Manifest metadata for directory listings: `repository`, `homepage`,
  `author.url`, and `$schema` in `plugin.json`; `$schema` and search `tags`
  in `marketplace.json`.
- This changelog.

## 1.0.2 — 2026-07-10

- Repo is public. Install matrix gains the npx one-liner
  (`npx -y skills@latest add alicicek/hone`) and the Claude Code update
  commands.
- Spec-compat note in the README: `argument-hint` and
  `disable-model-invocation` stay top-level in the two heavy skills.
  Tested 2026-07-10: nested under `metadata:`, Claude Code stops rendering
  the hint and ignores the invocation guard. The two `skills-ref validate`
  warnings are expected.
- `.playwright-mcp/` gitignored.

## 1.0.1 — 2026-07-08

- Audit skill: doc line no longer triggers live `!` command injection at
  invoke time; the State line survives non-git directories.
- Capture playbook: `bringToFront` trap documented.
- Real examples: `docs/EXAMPLES.md` with before/after media from a full
  dogfood run (baseline vs pack-built vs audited), linked from the README.
- Install matrix: working update commands for Claude Code.

## 1.0.0 — 2026-07-07

- First public package: `/hone:design` (idea → locked taste pack),
  `/hone:audit` (exhaustive screen-by-screen audit → file-pinned fix spec),
  `/hone:help`.
- 15 archetype playbooks, copy system, capture playbook, rubric.
- Example taste pack for a fictional shared-expenses app.
- Install matrix for 9 harnesses; adapter manifests for Cursor and Kimi;
  CI validate workflow; demo GIF.
