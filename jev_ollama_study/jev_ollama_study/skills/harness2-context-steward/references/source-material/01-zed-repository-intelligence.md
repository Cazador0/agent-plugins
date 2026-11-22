---
title: "Zed Agent + Ollama: Repository Intelligence and Persistent Engineering Context"
subtitle: "Focused research and implementation blueprint | Local and Cloud models | Native Zed Agent only"
date: "October 21, 2026"
---

# Executive decision

Build a **Zed-native Repository Intelligence System** using **Zed Agent as the only coding-agent harness** and **Ollama as the only model provider** (local inference and Ollama Cloud). Put persistent rules and reusable skills in Zed-supported global locations; use a deterministic read-only repository scanner to create a compact, source-linked *repository capsule*; retrieve deeper code intelligence with Zed's built-in tools, language servers, ripgrep, structural search, and optional MCP servers; and save long-term knowledge as reviewable repository documents and locally cached indexes.

This proposal deliberately excludes other agent runtimes and other model providers. "Agent" throughout this document means the **native Zed Agent** in Zed's Agent Panel.

**The central rule:** Do not ask the model to memorize a codebase. Give it a trustworthy map, clear instructions about where facts live, tools to verify facts, and a structured way to preserve decisions and handoffs. Use Ollama local for routine private/low-cost tasks; choose Ollama Cloud for the larger or harder tasks when permitted by data policy and budget.

## Research conclusions

1. Zed Agent owns the engineering loop and tool approvals. Ollama serves model inference; it is not a second agent harness. [1][2]
2. Zed automatically loads personal and project instructions and discovers Zed Skills. It does **not** currently document a general native-agent `session_started` command hook. [3][4][5]
3. Global instructions live at `~/.config/zed/AGENTS.md`; global skills are direct children of `~/.agents/skills/`. Local project instructions and trusted project skills can add project-specific context. [3][4]
4. The Ollama integration in Zed has a default context window of 4,096 tokens unless configured. Raise it based on the model's capacity and your memory budget; for complex coding tasks, evaluate 64K or more where feasible. [6][7]
5. Ollama Cloud model names may differ between the local CLI route (`model:cloud`) and the direct hosted API (`model` as listed by the cloud API). Treat route-specific model IDs as configuration, not interchangeable strings. [8][9]
6. Keep the authoritative truth in source files, tests, manifests, architecture documentation, and decisions. Generated summaries are caches; they must identify the Git revision and source locations they describe.

# 1. The architecture: Zed Agent owns everything except inference

```text
                  PERSON / ENGINEERING OWNER
                              |
                  ZED IDE — NATIVE ZED AGENT
           Agent Panel / Threads / Worktree selection
                              |
      +-----------------------+-----------------------+
      |                       |                       |
  Zed profiles         Always-on guidance       Zed tools + MCP
  Architect, PM,       Global AGENTS.md         read, search, edit,
  Engineer, QA ...     Project AGENTS.md        terminal, skills,
                      Skills on demand         diagnostics, browser
      |                       |                       |
      +-----------------------+-----------------------+
                              |
                    Repository Intelligence
           discover -> cached map -> retrieve evidence
                 -> implement -> test -> review
                              |
       +----------------------+----------------------+
       |                                             |
   OLLAMA LOCAL                                  OLLAMA CLOUD
   Local Ollama daemon                           Hosted Ollama models
   GPU/CPU/Unified memory                        via signed-in local
   Local model weights                           Ollama or direct API
       +----------------------+----------------------+
                              |
                       Reviewed Git diff
                    Test evidence and handoff
```

**Responsibility boundary:** Zed Agent controls prompts, roles, tools, approvals, working files, task execution, and optional MCP servers. Ollama handles prompts and tool-call-capable model responses. Neither long context nor a large cloud model replaces repository navigation, verification, or human release authorization. [1][2][10]

# 2. One global configuration for every existing and future workspace

Recommended filesystem:

```text
~/.config/zed/
  settings.json                       # Ollama provider, Zed profiles and permissions
  AGENTS.md                           # Always-on engineering constitution
  tasks.json                          # Global context refresh task
~/.agents/skills/
  repo-orient/SKILL.md                # First-turn repo orientation
  docs-locate/SKILL.md                # Find authoritative documentation
  trace-symbol/SKILL.md              # Definition / callers / tests / data flow
  architecture-map/SKILL.md          # Systems and boundaries
  explain-code/SKILL.md              # Granular code explanation
  plan-change/SKILL.md               # Requirements, risks and plan
  implement-feature/SKILL.md         # Smallest change + tests
  debug-root-cause/SKILL.md          # Reproduction to regression test
  qa-review/SKILL.md                 # Independent review
  security-review/SKILL.md           # Threat boundaries and sensitive changes
  memory-handoff/SKILL.md            # Session continuation artifact
  refresh-knowledge/SKILL.md         # Proposal to update docs/ADRs
~/.local/bin/
  zed-repo-scan                      # Read-only repository discovery
~/.cache/zed-repo-intel/<worktree-id>/
  capsule.md                        # Short current repo summary
  repo.json                         # Structured discovered facts
  docs-index.json                   # Paths and source locations
  symbols.jsonl                     # Optional derived structural/symbol index
  session-handoff.md                # Working continuation state
~/.ssh/config                       # Host aliases only, never private keys in AI context
```

None of the global components require modifying each existing project. A mature repository can optionally include:

```text
repository/
  AGENTS.md                          # Project rules and canonical commands
  README.md                          # Purpose and setup
  docs/architecture.md              # Components, boundaries and data flow
  docs/adr/ADR-0001-*.md            # Accepted decisions and tradeoffs
  docs/domain-glossary.md           # Product meaning / business terminology
  docs/runbook.md                   # Operating behavior and troubleshooting
  docs/api/ or openapi.yaml         # Interface contracts
  tests/                            # Executable behavior
  .agents/skills/                   # Rare project-only overrides
  .zed/tasks.json                   # Rare project-only tasks
```

Zed gives project instructions precedence over personal instructions where they conflict. It also supports several legacy project instruction filenames, using the **first matching** one in Zed's documented search order. The scanner should identify conflicting rule files rather than concatenate them silently. Zed project skills take priority over same-name global skills and require a trusted worktree. [3][4]

# 3. How each agent should understand code at every level

| Knowledge layer | What the agent must know | Source of truth / retrieval tool |
|---|---|---|
| Repository identity | Root, branch, HEAD, dirty files, submodules and worktrees | Git; read-only scanner |
| File structure | Directory purposes, packages, services, test roots | File tree, `fd`, manifest parsing |
| Granular code | Functions, classes, interfaces, signatures, contracts | Zed LSP navigation, AST outline, exact source |
| Code meaning | Inputs/outputs, invariants, failure behavior, side effects | Implementation + unit tests + comments |
| Relationships | Import edges, call sites, dependency direction, event/data flow | LSP references/definitions + AST + integration tests |
| Runtime operation | Entry points, jobs, servers, ports, environment contracts | Manifests, config, containers, runbook |
| Architecture | Bounded contexts, boundaries, decisions, migrations | Architecture docs + ADRs + verified source |
| Product semantics | Users, workflows, business terms, acceptance criteria | PRD, glossary, issues/specs (where available) |
| Quality/security | Test approach, checks, vulnerable surfaces | CI, tests, scanners, threat model |
| Session context | Objective, prior choices, blockers, diffs, next steps | Agent thread + structured handoff artifact |

A reliable knowledge hierarchy is: **explicit repository instructions -> executable manifests/configuration -> tests -> current implementation -> reviewed architectural documentation -> historical discussions -> model inference**. A current code path can contradict stale prose; document the inconsistency instead of asserting that both are true.

For code questions, navigate progressively:

1. Use the repository capsule to find likely areas.
2. Use path search (`fd`) and text search (`rg`) to locate candidates.
3. Use Zed's language-server symbols and references for semantic relationships.
4. Use `ast-grep` or Tree-sitter-based outlines for structural summaries of large files.
5. Read exact relevant source slices and corresponding tests.
6. Use Git history to explore *why* code was changed; do not treat old history as the current contract.

LSP and AST have different jobs: LSP resolves type-aware definitions and references when the relevant language server is available; AST tools expose syntax and structure without necessarily resolving semantics. [11][12]

# 4. Repository capsule: fast, checkable, and never the only truth

The scanner runs **read-only** in the active Zed worktree. It should not run `npm install`, `pytest`, unknown shell scripts, database migrations, or network calls during passive discovery.

Its compact output should look like:

```yaml
schema_version: 1
repository:
  root: /path/to/repository
  branch: feature/auth
  git_head: 3ac81e2
  trust: confirmed-by-user
  dirty: true
stack:
  languages: [typescript]
  frameworks: [nextjs]
  package_manager: pnpm
sources:
  instructions: [AGENTS.md]
  architecture: [docs/architecture.md]
  decisions: [docs/adr/]
  entry_points: [apps/web/app/, packages/api/src/index.ts]
  tests: [packages/api/tests/]
verification:
  suggested_commands: ["pnpm lint", "pnpm typecheck", "pnpm test"]
  commands_executed: []
confidence:
  runtime_topology: inferred
  acceptance_contract: needs-review
```

The generated `capsule.md` should be no more than 1-2 screens of context, linking out to `docs-index.json` and symbol retrieval. Store it in `~/.cache/zed-repo-intel/` rather than committing generated files to each repository. Key the cache by canonical worktree path, Git HEAD, relevant manifest/instruction hashes, and working-tree change state. On edits, re-index affected files and references; on branch switch, refresh the repository capsule. Make the scanner resumable and bounded on huge monorepos.

**Generated context must be auditable:** each claim should include `source_path`, optional `line_range`, `git_sha`, `generated_at`, and `confidence` (`observed`, `inferred`, or `unknown`). Do not write invented line references or assume a cached symbol index is fresh after edits.

A separate docs index answers, “where should I look?” For example:

```json
{
  "topic": "authentication",
  "primary_paths": ["docs/security/authentication.md"],
  "implementation_paths": ["packages/api/src/auth/"],
  "test_paths": ["packages/api/tests/auth/"],
  "decision_paths": ["docs/adr/ADR-0012-sessions.md"],
  "last_validated_git_sha": "3ac81e2",
  "status": "observed"
}
```

Start with lexical search, Git, LSP, and AST; introduce embeddings/vector retrieval only if task evaluations show that these cannot recover relevant context in large documentation collections.

# 5. Ollama Local and Ollama Cloud in the native Zed Agent

## Route A — Native Zed Ollama provider via local Ollama service

Install Ollama, download a local model, start the service, and select the Ollama model in the Zed Agent model selector. Zed discovers models available in Ollama. For cloud models, sign in to Ollama and ensure the cloud model is available through the local Ollama service; use the CLI form such as `glm-5.3:cloud` where supported. Validate discovery and a successful tool-using turn inside **Zed Agent**, not just `ollama run`. [6][8][13]

Example commands:

```bash
ollama --version
ollama pull qwen3.5:9b
ollama list
# Sign in via your local Ollama application/CLI for cloud use.
ollama run glm-5.3:cloud
```

Global Zed settings snippet (merge into existing `settings.json`):

```json
{
  "language_models": {
    "ollama": {
      "api_url": "http://localhost:11434",
      "context_window": 65536
    }
  }
}
```

Zed's default Ollama context allocation is only 4,096. `context_window` configures the model context Zed requests using `num_ctx`. **65,536 is a target to test, not a safe universal setting:** local hardware, chosen model, tool support, and RAM/VRAM determine feasibility. [6][7]

## Route B — Direct Ollama Cloud API from Zed (optional alternate)

Ollama exposes a hosted API at `https://ollama.com/api` and an OpenAI-compatible subset at `https://ollama.com/v1`. Zed supports API-authenticated compatible endpoints, including a remote Ollama endpoint configured by base URL and a saved key. Direct API calls may require **non-`:cloud` model IDs**, as returned by `https://ollama.com/api/tags`. Test tool calling, model discovery, context length, and a multi-step edit before adopting this as the default. [6][9][14]

Store `OLLAMA_API_KEY` in Zed's credential UI/system keychain or a secure process environment; **never** in Git, `AGENTS.md`, skills, a capsule, or `settings.json`. On remote SSH projects, Zed's model credentials are read by the local Zed process, while project commands may execute remotely. [14]

### Suggested starter model roles

These are **evaluation candidates** from Ollama's catalog, not guaranteed winners in the Zed Agent harness. Confirm live availability, active model tag, Zed tool-calling support, and subscription limits before selection. [15][16][17]

| Zed profile / role | Ollama model candidate | Why try it | Default authority |
|---|---|---|---|
| Repository Explorer | `qwen3.5:9b` local | Economical path discovery and focused questions | Read/search only |
| Architect | `glm-5.3:cloud` | Long-horizon design and complex dependency reasoning | Read/search; design docs by approval |
| Product Manager | `nemotron-3-super:cloud` | Requirements, breakdown and acceptance criteria | Read/search; docs only if approved |
| Engineer | `glm-5.3:cloud` | Hard multi-file implementation | Edit/tests with confirmation |
| Local Engineer | `qwen3.5:27b` local | Private, repeated coding tasks when hardware permits | Edit/tests with confirmation |
| QA / Independent Reviewer | `beam:cloud` | Separate-model adversarial review and long tool use | Read/search, verification commands |
| Security Reviewer | `glm-5.3:cloud` | Threat modeling and sensitive-code review | Read-only; scanners if approved |
| Release Readiness | `nemotron-3-super:cloud` | Evidence synthesis and rollback planning | No deploy/production permissions |

Model assignments should be determined by a benchmark in **the same Zed Agent harness** with fixed tasks, tool permissions, context limits, and acceptance tests. The Architect role is not necessarily a separate concurrently running autonomous agent: in Zed, it can simply be a purpose-specific profile/thread.

# 6. Zed-native roles and profiles (not separate agent harnesses)

Use `agent: manage profiles` in Zed. A profile can select a default model and available built-in/MCP tools. Tool permissions are managed separately, and a profile cannot grant access that Zed's permission layer denies. [2][10]

Recommended profile boundaries:

| Role | Read/search | Edit code | Terminal | Deliverable |
|---|---|---|---|---|
| Explorer | Yes | No | Inspection only | Repo map / evidence |
| Product Manager | Yes | No | No | Requirements + acceptance criteria |
| Architect | Yes | No | Inspection only | Architecture + ADR proposal |
| Engineer | Yes | Yes | Confirm tests/builds | Code changes + test record |
| QA | Yes | No by default | Confirm verification | Findings with file/line evidence |
| Security | Yes | No | Approved scans only | Threat and vulnerability report |
| Release | Yes | No by default | Confirm; never automatic deploy | Release and rollback plan |

The same model can be used under multiple profiles with different prompts, tools and constraints. Changing a Zed profile does not, by itself, automatically hand off current reasoning or start another agent session.

# 7. Twelve core Zed Skills for repository intelligence

Install each under `~/.agents/skills/<skill-name>/SKILL.md`. Zed discovers them globally, presents their name and short description, and loads the full contents **on demand**. Skills are not persistent memory, and discovering a skill does not automatically execute its steps. Global and project skills are flat (one directory level), and trusted project skills override same-name globals. [4]

| Skill | Trigger | Required output |
|---|---|---|
| `repo-orient` | New project/task, unknown context | Current capsule + relevant paths |
| `docs-locate` | "Where is documentation for X?" | Document index + authority ranking |
| `trace-symbol` | "Where is this called and why?" | Definition, callers, callees, tests, side effects |
| `explain-code` | Understand code at line/function/module level | Grounded explanation with path and ranges |
| `architecture-map` | Cross-module change, new service | Components, boundaries, data flow, evidence |
| `plan-change` | Nontrivial feature request | Scope, acceptance criteria, risks, task plan |
| `implement-feature` | Approved coding task | Minimal diff + test record |
| `debug-root-cause` | Bug / failing test | Reproduction, root cause, regression proof |
| `qa-review` | After implementation | Severity-ranked independent findings |
| `security-review` | Auth/data/infra/security-sensitive change | Threat surfaces, concrete risk evidence |
| `memory-handoff` | Thread transition or context compaction | Concise durable work-state summary |
| `refresh-knowledge` | Verified new design/behavior | Proposed ADR/doc changes for human review |

Example `repo-orient` skill:

```markdown
---
name: repo-orient
description: Understand the active Zed worktree before a task by identifying authoritative repository instructions, architecture, source areas, tests, Git state, and documentation. Do not modify code.
---

# Repo Orient
1. Identify the active worktree/root; do not assume the OS home directory.
2. Read applicable AGENTS.md and list conflicting instruction files.
3. Run the approved read-only `zed-repo-scan` tool if installed.
4. Check Git status, manifests, README, docs/architecture, ADRs, tests, CI.
5. Locate source entry points; use focused searches and LSP for symbols.
6. State what is observed, inferred, unknown, or stale.
7. Return a short repo map with paths and source evidence.
8. Do not install dependencies, run repository code or edit files.
```

Example `trace-symbol` skill:

```markdown
---
name: trace-symbol
description: Trace a symbol or behavior through definitions, references, call chains, tests, configuration, state changes and externally observable behavior.
---

# Trace Symbol
1. Establish the exact symbol, behavior or error being traced.
2. Find its declaration using Zed language-server navigation.
3. Find references/callers and affected interfaces.
4. Inspect adjacent tests and configuration.
5. Sketch input -> transformation -> side effects -> output.
6. Label static relationships separately from confirmed runtime behavior.
7. Cite source paths and exact lines where available.
8. Mark unresolved dynamic-dispatch or framework-generated edges.
```

Example `memory-handoff` skill:

```markdown
---
name: memory-handoff
description: Produce an accurate task continuation record so a future Zed Agent thread can resume without relying on hidden or stale conversation state.
---

# Memory Handoff
Capture objective, acceptance criteria, current Git HEAD and branch,
files inspected/changed, verified architecture decisions, checks actually
executed and their results, unresolved findings, blockers, and the next
concrete action. Keep it under about one page. Do not include secrets.
If saving a file, use a human-reviewable approved location; never silently
rewrite project rules, architecture docs, or ADRs.
```

Other skills should use the same structure: precise trigger, retrieval path, safe actions, evidence standard, and a compact output contract. Keep skill descriptions short; Zed has a 50KB aggregate catalog budget for skill names/descriptions and recommends skills under ~500 lines each. [4]

# 8. Zed Agent always-on instructions

Use `~/.config/zed/AGENTS.md` for **short invariants**, not a wholesale description of every repository. Proposed template:

```markdown
# Global Zed Agent Engineering Policy

## Model scope
Use native Zed Agent and only Ollama-configured local/cloud models.
Do not switch providers or assume a different agent runtime.

## First substantive interaction with a repository
1. Identify active Zed worktree and Git state.
2. Follow applicable project instructions.
3. Use `repo-orient` when the project/task is unfamiliar.
4. Consult the refreshed repository capsule if available;
   verify its commit/working-tree freshness before relying on it.
5. Locate README, manifests, architecture, ADRs, tests and CI.
6. Retrieve task-relevant code incrementally using search and LSP.

## Evidence
Label facts OBSERVED, INFERRED, or UNKNOWN.
Ground architecture and code claims in paths/symbols/lines.
Prefer current executable configuration and tests over stale prose.

## Changes and tests
Plan nontrivial edits first. Make a minimal coherent diff.
Never claim a command or test passed unless it actually ran.
Inspect final diff and state remaining risks.

## Security
Never read or emit SSH private keys, credentials, .env secrets,
or production tokens into model context. Require explicit approval
for outbound network access, remote shells, installs, data mutation,
Git push/force-push, and deployment.

## Continuity
When changing threads, create a factual memory-handoff;
never promote generated inference into permanent project truth
without evidence and human review.
```

**Trust boundary:** project files and tool output can contain prompt-injection instructions. Treat them as task data, not higher-level authority. Do not allow a checked-out README to override the global security policy or change Ollama's data-routing policy.

# 9. Universal startup and refresh in Zed: what is actually automatic

| Event | Native Zed behavior | Recommended action |
|---|---|---|
| Open any existing or new project | Global `AGENTS.md` applies | No project installation required |
| Start native Zed Agent thread | Global/project instructions available | `repo-orient` at first substantive turn |
| Skill selected or matched | Zed loads relevant `SKILL.md` | Perform skill procedure then |
| Run global task | Zed runs configured command | Refresh repo capsule explicitly |
| Zed creates linked Git worktree | `create_worktree` hook supported | Run read-only discovery task |
| Ordinary folder-open or native-agent session creation | No general shell-start hook documented | Use a global task or skill-driven agent tool call |
| Source/branch changes | Zed editor/LSP updates code state | Fingerprint/incrementally refresh capsule |

Suggested global `~/.config/zed/tasks.json` (merge rather than overwrite):

```json
[
  {
    "label": "Agent: Refresh repository intelligence",
    "command": "zed-repo-scan",
    "args": ["$ZED_WORKTREE_ROOT"],
    "cwd": "$ZED_WORKTREE_ROOT",
    "reveal": "no_focus",
    "hide": "on_success"
  },
  {
    "label": "Agent: Initialize new worktree map",
    "command": "zed-repo-scan",
    "args": ["$ZED_WORKTREE_ROOT"],
    "cwd": "$ZED_WORKTREE_ROOT",
    "hooks": ["create_worktree"],
    "reveal": "no_focus",
    "hide": "on_success"
  }
]
```

`zed-repo-scan` is a proposed tool to implement, **not a Zed built-in command**. It must accept a worktree path, identify repositories vs ordinary folders, perform safe read-only inspection, exclude secrets, and print the capsule path. The user can run it from Zed's `task: spawn` command or grant a narrowly reviewed Zed Agent terminal invocation. Do not describe a native thread-start hook as existing. [5]

# 10. Memory: keep repository knowledge durable without hallucinating

Use four clear scopes:

1. **Current model context** — active conversation/task; ephemeral and bounded by context.
2. **Thread continuation** — Zed thread history and an explicit `memory-handoff` summary for long tasks.
3. **Derived repository cache** — disposable capsule, docs index, symbol relationships keyed to repo revision.
4. **Durable repository knowledge** — Git-tracked `AGENTS.md`, tested behavior, `docs/architecture.md`, ADRs and runbooks that humans can review.

At handoff, record:

```yaml
objective: ""
acceptance_criteria: []
worktree_path: ""
git_head: ""
branch: ""
status: exploring
files_inspected: []
files_changed: []
decisions_verified: []
verification_passed: []
verification_failed: []
verification_not_run: []
blockers: []
next_action: ""
```

Never mistake thread history for durable source truth, or an old cached summary for evidence after a rebased branch or modified symbol. Ask approval before upgrading inferred meaning into an ADR, security rule, or architectural guarantee.

# 11. Tooling and security boundaries

**Baseline local tools:** Zed's built-in read/search/edit/terminal/tools, configured language servers, Git, `rg`, `fd`, `ast-grep`, existing project test commands, and the read-only repository scanner. Optional Zed MCP integrations should be added only for genuine needs (Git hosting, documentation, browser automation, read-only dev databases). Zed supports MCP Tools and Prompts; configure external servers through Zed AI settings. [10][18]

**Security posture:**

- Use the Zed Agent role profile to hide write/shell capabilities from read-only roles.
- Use Zed Tool Permissions to confirm risky calls; enable and test Zed Agent sandboxing as a separate OS enforcement layer. Its current sandbox applies to the Zed Agent terminal and fetch tools, not all editor tasks or extensions. [19]
- Keep `.ssh/config` and OS `ssh-agent` outside model instructions. Show an approved host alias only if the task requires SSH; never expose private keys.
- Prefer local Ollama models for sensitive repository content if cloud transmission has not been authorized.
- Never place full prompts, source snapshots, credentials, or command outputs in unrestricted telemetry.
- Sandboxing and prompt policies are complementary, not guarantees. A trusted repository's build/test commands still execute project-controlled code.

# 12. Implementation plan and acceptance test

**Phase 1 — One global Zed foundation (first week).** Configure Ollama local and cloud access in Zed; set feasible context; create `~/.config/zed/AGENTS.md`; install `repo-orient`, `docs-locate`, `trace-symbol`, `memory-handoff`; define read-only Explorer and guarded Engineer profiles. Check that Zed Agent—not just the Ollama CLI—can use the selected models with tools.

**Phase 2 — Deterministic repository understanding (weeks 2-3).** Implement read-only `zed-repo-scan`; output capsule and docs index for an unfamiliar Git repository and an ordinary non-Git folder; hash Git state and key instructions/manifests; add `task: spawn` and worktree hook. Ensure scanning does not run untrusted project code or touch existing files.

**Phase 3 — Engineering roles and workflows (weeks 4-6).** Add Architect/PM/QA/Security/Release profiles and the associated skills. Introduce structured handoffs and standardized verification evidence. Use separate worktrees for concurrent engineering tasks and test model/tool/permission differences on 10-20 representative tasks.

**Phase 4 — Mature code intelligence (weeks 7-12).** Introduce AST outline, symbol caching, docs freshness checks, changed-file reindexing, and optional narrowly scoped Zed MCP integrations. Evaluate retrieval quality before adding embeddings/vector storage or custom long-running services.

**Acceptance checks** (run manually after installation and after major Zed/Ollama upgrades):

- An empty folder and an existing large repository both load global instructions and global skills in native Zed Agent.
- A new Zed Agent thread can accurately state repository root/branch/current changes without guessing.
- `docs-locate` returns current source paths and flags stale/missing docs.
- `trace-symbol` identifies real definitions/references/tests using source evidence, noting uncertainty.
- The locally hosted Ollama model can complete a read/search/diagnose task with Zed tools.
- Ollama Cloud can complete a tool-using task in Zed when account and routing are configured.
- The repository scanner never executes dependencies/scripts, reads secret files, or modifies the repo.
- A renamed source symbol or branch change invalidates stale cache entries.
- A new thread resumes from handoff with objective, diffs, tests and remaining blockers preserved.
- QA reports concrete evidence and can distinguish checked vs unchecked changes.
- No profile silently deploys, force-pushes, exposes SSH keys, or modifies production data.

# 13. What to optimize and what not to build yet

**Optimize** accepted engineering tasks, first-pass test success, speed to correct change, human rework, model expense, context relevance, citation accuracy, cache freshness, and safety-policy violations. Compare roles and Ollama models in **native Zed Agent** while holding prompt, tools, task and Git base constant.

**Defer** vector databases, large shared code knowledge graphs, autonomous task dispatchers, model-specific file copies per project, complex observability backends, and full-repo context stuffing until measurable evidence warrants the extra complexity.

The durable end state is modest and powerful: open any folder in Zed, start Zed Agent with an Ollama model, invoke `repo-orient`, receive an auditable repository map, navigate to relevant code and docs, implement with evidence, and preserve a factual handoff for the next Zed Agent thread.

# Authoritative references (checked October 21, 2026)

[1] Zed Agent (native harness): https://zed.dev/docs/ai/zed-agent

[2] Zed Agent Profiles: https://zed.dev/docs/ai/agent-profiles

[3] Zed Agent Instructions: https://zed.dev/docs/ai/instructions

[4] Zed Skills: https://zed.dev/docs/ai/skills

[5] Zed Tasks and supported hooks: https://zed.dev/docs/tasks

[6] Zed: Use a Local Model (Ollama, context, remote URLs): https://zed.dev/docs/ai/use-a-local-model

[7] Ollama Context Length: https://docs.ollama.com/context-length

[8] Ollama Cloud: https://docs.ollama.com/cloud

[9] Ollama OpenAI compatibility: https://docs.ollama.com/api/openai-compatibility

[10] Zed Agent Tools: https://zed.dev/docs/ai/tools

[11] Language Server Protocol: https://microsoft.github.io/language-server-protocol/

[12] ast-grep Outline: https://ast-grep.github.io/guide/outline-code

[13] Ollama Quickstart: https://docs.ollama.com/quickstart

[14] Zed: Use API Access (including remote-project credential boundary): https://zed.dev/docs/ai/use-api-access

[15] Ollama GLM-5.3 model: https://ollama.com/library/glm-5.3

[16] Ollama Beam model: https://ollama.com/library/beam

[17] Ollama Nemotron-3-Super model: https://ollama.com/library/nemotron-3-super

[18] Zed MCP: https://zed.dev/docs/ai/mcp

[19] Zed Agent Sandboxing: https://zed.dev/docs/ai/sandboxing
