# Universal Production-Ready Agentic Skills System for Zed Agent + Ollama

## Executive summary

The most effective design is **not a giant collection of prompts**. It is a small, governed **Agentic Engineering Operating System** in which Zed Agent remains the only coding-agent harness, Ollama Local/Cloud provides model inference, skills encode repeatable engineering procedures, MCP exposes deterministic capabilities, Spec Kit preserves intent and planning artifacts, and a RAPTOR-inspired repository-intelligence service supplies source-grounded context.

This builds directly on the two earlier architectures: the Zed-native repository-intelligence system and the RAPTOR-style hierarchical RAG service. fileciteturn0file1 fileciteturn0file0

My strongest recommendation is to organize the system into **six planes**:

1. **Governance plane** — global `AGENTS.md`, permissions, security policy, human approval rules.
2. **Skill plane** — globally discoverable `SKILL.md` packages that describe *how* work should be done.
3. **Repository-intelligence plane** — Git, symbols, AST, LSP, docs, tests, history, RAPTOR hierarchy, and durable memory.
4. **Engineering-process plane** — Quick / Standard / Long runbooks plus Spec Kit’s specification lifecycle.
5. **Tool plane** — Zed native tools plus tightly scoped MCP servers such as repository RAG, Playwright, and Semgrep.
6. **Inference/decision plane** — Ollama Local by default, Ollama Cloud for escalation; optionally TypeSafe Jev for narrow typed decisions such as routing and evidence gates.

Zed’s current architecture supports exactly the global/local split this requires: personal instructions in `~/.config/zed/AGENTS.md` apply to every project, global skills live in `~/.agents/skills/`, project skills can override global skills, global Zed tasks live in `~/.config/zed/tasks.json`, and skills are progressively disclosed by name/description until activated. citeturn16view0turn15view0turn16view1

The critical architectural insight is:

> **Do not depend on a session-start script to make a Zed Agent understand a repository. Make repository intelligence lazy, deterministic, and self-initializing on the first repository-aware tool call.**

Zed currently documents `agent.terminal_init_command` for **Terminal Threads**, not native Zed Agent threads. Terminal Threads also own their own CLI-model, skills, MCP, and instruction configuration; Zed Agent profiles and Zed Skills do not automatically transfer to them. citeturn14view3

Therefore the native Zed Agent startup sequence should be:

```text
Open any folder
      │
      ▼
Global ~/.config/zed/AGENTS.md automatically applies
      │
      ▼
Global skill catalog ~/.agents/skills/* automatically available
      │
      ▼
First substantive engineering request
      │
      ▼
repo-orient / engineering-runbook activates
      │
      ▼
repo-rag MCP fingerprints current worktree
      │
      ├── Git HEAD / branch / dirty state
      ├── project instructions
      ├── manifests / stack
      ├── architecture / ADRs / docs
      ├── symbols / AST / LSP
      ├── tests / CI
      ├── .specify artifacts
      └── cached RAPTOR hierarchy
      │
      ▼
Fresh evidence package
      │
      ▼
Quick / Standard / Long workflow selected
      │
      ▼
Plan → implementation → deterministic checks → independent review
```

This also solves the “existing and future workspace” problem: **no per-project installation is necessary for baseline intelligence**. Repositories may opt into richer project-local artifacts—`AGENTS.md`, `.specify/`, ADRs, local skills—but your global system still works when those are absent. Zed explicitly makes global skills available in every project and supports bundled `scripts/`, `references/`, and `assets/` for progressive disclosure. citeturn15view0turn16view4

For Spec Kit, do not fork or rewrite its core workflow into one giant custom skill. Current Spec Kit is explicitly extensible through presets, extensions, workflows and bundles; its core feature flow is **Specify → Plan → Tasks → Implement → Converge**, and it currently advertises a Zed integration. citeturn14view10turn20search7

For RAG, adopt RAPTOR’s philosophy but not its prose-oriented chunking literally. RAPTOR recursively embeds, clusters and summarizes information so retrieval can operate at several levels of abstraction. For code, your hierarchy should begin at AST/symbol/test/configuration units and recursively build module, subsystem and repository abstractions—while always expanding generated summaries back into current source before a code-changing decision. citeturn14view17

The resulting target architecture is:

```mermaid
flowchart TD
    U[Human Engineering Owner] --> ZA[Native Zed Agent]

    ZA --> GOV[Global AGENTS.md]
    ZA --> PROF[Zed Profiles]
    ZA --> SKILLS[Global + Project Skills]
    ZA --> ZTOOLS[Zed Native Tools]
    ZA --> MCP[MCP Tool Plane]

    SKILLS --> ROUTER[Engineering Runbook / Skill Router]
    ROUTER --> QUICK[Quick Change]
    ROUTER --> STD[Standard Change]
    ROUTER --> LONG[Long-Horizon Change]

    STD --> SPECKIT[Spec Kit]
    LONG --> SPECKIT

    SPECKIT --> SPEC[Specification]
    SPEC --> PLAN[Plan]
    PLAN --> TASKS[Tasks]
    TASKS --> IMPL[Implementation]
    IMPL --> CONV[Convergence]

    MCP --> RAG[Repository Intelligence MCP]
    MCP --> PLAY[Playwright]
    MCP --> SEC[Semgrep / Security]
    MCP --> OPTIONAL[Other narrowly scoped connectors]

    RAG --> EXACT[Git + rg + AST + Symbols]
    RAG --> RAPTOR[RAPTOR Hierarchy]
    RAG --> HIST[Git History / ADR / Memory]

    RAPTOR --> LC[LangChain]
    LC --> EMB[Ollama Embeddings]
    RAG --> LG[LangGraph Retrieval Workflow]

    ZA --> OLLAMA[Ollama Runtime]
    OLLAMA --> LOCAL[Local Models]
    OLLAMA --> CLOUD[Cloud Models]

    ROUTER -. optional typed decisions .-> JEV[TypeSafe Jev]
    JEV --> POLICY[Routing / Score / Gate]

    IMPL --> VERIFY[Tests / Lint / Types / Build]
    VERIFY --> QA[Independent QA]
    QA --> HUMAN[Human Approval]
```

The important boundaries are:

**Zed Agent acts. LangGraph orchestrates retrieval. LangChain provides model/retrieval abstractions. Spec Kit persists intent. Ollama thinks. Deterministic tools verify. TypeSafe Jev, when used, decides narrowly typed questions rather than writing code.**

LangGraph itself is explicitly positioned as a low-level orchestration runtime for durable execution, persistence and human-in-the-loop workflows, while LangChain provides the higher-level model/tool integrations. That makes LangGraph ideal *behind* Zed Agent without turning it into a competing coding-agent harness. citeturn15view11turn15view10

## Agentic skill taxonomy and the best reference implementations

A production skills architecture needs more than “coding skills.” A coding agent crosses product definition, architecture, implementation, test, infrastructure, security, data, deployment, observability and recovery. The skills should therefore be organized by **responsibility and authority**.

| Skill family | What it does | Typical authority | Examples in your system |
|---|---|---:|---|
| **Meta / routing** | Selects the correct workflow or specialist | Read-only | `engineering-runbook`, `skill-router` |
| **Repository orientation** | Discovers repo topology and evidence | Read-only | `repo-orient`, `docs-locate` |
| **Code intelligence** | Symbols, references, AST, call/data flow | Read-only | `trace-symbol`, `change-impact` |
| **RAG / retrieval** | Semantic + hierarchical evidence retrieval | Read-only | `repo-retrieve`, `architecture-rag` |
| **Requirements / product** | Goals, use cases, acceptance criteria | Docs only | `specify-feature`, Spec Kit |
| **Architecture** | Boundaries, APIs, ADRs, trade-offs | Docs by approval | `architecture-review` |
| **Planning** | Dependency-ordered implementation plan | Docs only | `plan-change` |
| **Implementation** | Source modifications | Write | `implement-with-evidence` |
| **Testing** | TDD, unit/integration/E2E strategy | Write tests / execute | `test-driven-change` |
| **Debugging** | Reproduction → root cause → regression proof | Write by approval | `debug-root-cause` |
| **Verification / QA** | Checks claims independently | Prefer read-only | `verify-before-completion`, `qa-review` |
| **Security** | Threat modeling, SAST, secrets, supply chain | Prefer read-only | `security-gate`, `security-audit` |
| **Database / data** | Schema, migration, query, integrity checks | High-risk write | `database-change` |
| **Infrastructure** | Containers, IaC, environments, cloud config | High-risk | `infra-change` |
| **CI/CD** | Build pipeline, release readiness | High-risk | `ci-failure`, `release-readiness` |
| **Observability** | Logs, traces, metrics, production debugging | Usually read-only | `observability-debug` |
| **UI/browser** | Browser interactions and UX testing | Execute test env | `browser-verify` |
| **Visual / image** | Screenshot interpretation / layout validation | Read-only | `visual-qa` |
| **MCP connector** | Teaches safe use of external tools | Varies | `github-context`, `playwright-browser` |
| **Human-in-loop** | Defines mandatory approval boundaries | Gate | `human-approval` |
| **Policy / compliance** | Enforces architectural/security requirements | Gate | `policy-gate` |
| **Memory / handoff** | Carries verified work between sessions | Docs/cache | `memory-handoff` |
| **Skill engineering** | Author, validate, evaluate skills | Local skill files | `skill-authoring` |

Zed itself explicitly describes skills as suitable for workflows such as test-driven development, database integrations and internal coding standards; their full contents are loaded only when needed. citeturn16view4turn15view0

**The external projects I would mine for design patterns are these—not necessarily install wholesale.**

| Source | Best pattern to borrow | Why it is valuable |
|---|---|---|
| [GitHub Spec Kit](https://github.com/github/spec-kit) | Durable intent → plan → task → implementation artifacts | Strongest foundation for specification-driven work and cross-artifact consistency. citeturn14view10turn14view11 |
| [obra/superpowers](https://github.com/obra/superpowers) | TDD, systematic debugging, verification-before-completion, worktrees, review | Excellent procedural discipline; it explicitly separates planning, RED/GREEN/REFACTOR, review and completion verification. citeturn18view0turn18view1 |
| [getsentry/skillet](https://github.com/getsentry/skillet) | **Spec the skill itself** and evaluate skill lift | One of the strongest patterns for production skill engineering: `spec.md` defines intended behavior, `SKILL.md` implements it, optional evals measure whether the skill improves behavior. citeturn18view6 |
| [getsentry/skills](https://github.com/getsentry/skills) | AGENTS maintenance, code review, code simplification, domain packs | Demonstrates real team use and distinguishes organization-wide skills from domain- and repo-specific capabilities. citeturn18view7 |
| [TypeSafe skills](https://github.com/typesafe-ai/skills) | Small typed decisions and skill-aware routing | Jev provides `choice`, `score`, and `noul` rather than text/code generation, making it useful for routing and gates instead of replacing Ollama. citeturn15view7turn17view3 |
| [Cloudflare security-audit-skill](https://github.com/cloudflare/security-audit-skill) | Independent adversarial verification | Particularly strong security pattern: candidates are handed to a fresh verifier whose job is to disprove them, with machine-readable findings. citeturn18view4 |
| [Trail of Bits skills](https://github.com/trailofbits/skills) | Specialist security procedures | Useful source for concrete vulnerability-research procedures, review workflows and secure release techniques. citeturn17view6turn18view5 |
| [Semgrep MCP](https://github.com/semgrep/mcp) | Deterministic security scanner as an agent tool | Gives the coding agent a real static-analysis engine instead of asking the language model to “look for vulnerabilities” unaided. citeturn17view10 |
| [Microsoft Playwright MCP](https://github.com/microsoft/playwright-mcp) | Browser interaction via accessibility structure | Microsoft explicitly distinguishes token-efficient CLI+skills from MCP's richer persistent browser state; both are useful depending on workflow. citeturn18view10 |
| [Vercel agent-skills](https://github.com/vercel-labs/agent-skills) | UI/frontend engineering rules | Its web design guideline skill covers accessibility, forms, keyboard behavior, animation, performance and navigation. citeturn18view8 |
| [Cloudflare skills](https://github.com/cloudflare/skills) | Platform/infra skill decomposition | Good example of splitting a large platform into focused skills rather than one enormous prompt; includes web-performance and infrastructure domains. citeturn17view12turn18view9 |
| [Prisma skills](https://github.com/prisma/skills) | Database-specific procedural skills | Covers CLI, schema/migrations, Postgres setup and version-specific upgrade procedures. citeturn19search0turn19search1 |
| [Neon agent-skills](https://github.com/neondatabase/agent-skills) | Hierarchical parent/child skills for database/backend domains | A useful pattern: broad `neon` router plus narrower Postgres, auth, branch, functions and storage skills. citeturn19search5turn19search8 |
| [Anthropic skills](https://github.com/anthropics/skills) | SKILL package structure and progressive resources | Useful as a format/reference library: `SKILL.md` plus scripts/references/assets. Zed has adopted a compatible structural pattern. citeturn11search0turn15view0 |

I would not blindly install an “awesome skills” repository containing hundreds of skills. Zed puts the installed skill names and descriptions into the agent’s skill catalog, so an enormous catalog increases routing ambiguity and instruction supply-chain risk. Zed recommends concise descriptions and progressive disclosure, and allows particularly sensitive skills—such as deployment—to opt out of autonomous invocation with `disable-model-invocation: true`. citeturn16view3turn15view0

A **good production skill** has seven properties:

```text
1. Precise trigger
2. Bounded responsibility
3. Explicit authority
4. Defined evidence sources
5. Defined deterministic checks
6. Stop / escalation conditions
7. Machine- or human-verifiable output contract
```

A bad skill looks like:

```text
"Be a senior engineer and make the project better."
```

A strong skill looks like:

```text
"When modifying a public API contract:
1. identify current schema and consumers,
2. determine compatibility implications,
3. update tests before implementation,
4. run contract verification,
5. prohibit breaking changes without explicit approval,
6. report affected consumers and rollback requirements."
```

**Prioritized universal roster**

I would install approximately **15 core skills globally** and make everything else conditional.

| Priority | Skill | Purpose | Auto-invoke? |
|---|---|---|---:|
| P0 | `engineering-runbook` | Quick / Standard / Long routing | Yes |
| P0 | `repo-orient` | Establish current repo context | Yes |
| P0 | `repo-retrieve` | RAG-backed evidence retrieval | Yes |
| P0 | `docs-locate` | Find authoritative docs/ADRs/specs | Yes |
| P0 | `trace-symbol` | Definition/references/tests/data flow | Yes |
| P0 | `change-impact` | Determine blast radius before edits | Yes |
| P0 | `plan-change` | Acceptance criteria + plan | Yes |
| P0 | `implement-with-evidence` | Evidence-grounded implementation | Yes |
| P0 | `test-driven-change` | Test-first implementation where appropriate | Yes |
| P0 | `debug-root-cause` | Reproduce before repairing | Yes |
| P0 | `verify-before-completion` | No unsupported “done” claims | Yes |
| P0 | `qa-review` | Independent final review | Yes |
| P0 | `security-gate` | Security-sensitive change policy | Yes |
| P0 | `memory-handoff` | Multi-session continuity | Yes |
| P0 | `speckit-dispatch` | Bridge runbook into installed Spec Kit | Yes |
| P1 | `architecture-review` | Cross-boundary design | Yes |
| P1 | `api-contract-change` | API/schema compatibility | Yes |
| P1 | `database-change` | Migration/data safety | Yes |
| P1 | `browser-verify` | Playwright-backed UI verification | Yes |
| P1 | `visual-qa` | Screenshot/image-based inspection | Yes |
| P1 | `ci-failure` | CI root-cause workflow | Yes |
| P1 | `infra-change` | IaC/container/cloud change procedures | Yes |
| P1 | `observability-debug` | Logs/traces/production evidence | Yes |
| P1 | `release-readiness` | Release + rollback evidence | **No** |
| P1 | `skill-authoring` | Build/test new skills | Yes |
| P2 | `performance-investigation` | Profiling and benchmark workflows | Yes |
| P2 | `dependency-upgrade` | Version migration workflow | Yes |
| P2 | `jev-skill-router` | Optional typed skill recommendation | Yes |
| P2 | `image-localization` | Experimental TypeSafe image/Box workflows | **No** |

For procedural software engineering, Superpowers is an especially useful source of patterns: its current roster explicitly includes TDD, systematic debugging, verification-before-completion, detailed plans, code review, Git worktrees and branch-finishing workflows. I would **adapt those concepts into Zed-native skills**, not necessarily import its entire runtime assumptions. citeturn18view0turn18view2turn18view3

For skill authoring itself, Sentry’s Skillet design is one I would copy almost verbatim conceptually:

```text
skill.spec.md
      │
      ▼
required behaviors
      │
      ▼
SKILL.md
      │
      ▼
static validation
      │
      ▼
eval cases
      │
      ├── baseline without skill
      └── candidate with skill
      │
      ▼
behavior lift
```

Skillet’s own evaluation flow compares skill-on against baseline and can use deterministic shell/file checks as well as semantic judge checks. citeturn18view6

## Universal repository-intelligence and responsibility blueprint

Your skills need a **standard map of where knowledge lives**. Otherwise every new Zed Agent session repeats repository archaeology differently.

I recommend creating a universal “Repository Intelligence Contract.”

```yaml
# ~/.agentic-engineering/schema/repository-intelligence.yaml

schema_version: 1

authority:
  executable:
    - source
    - tests
    - schemas
    - manifests
    - ci_configuration

  reviewed:
    - architecture
    - adr
    - api_specs
    - runbooks

  historical:
    - git_commits
    - pull_request_context
    - prior_handoffs

  generated:
    - raptor_summaries
    - repo_capsule
    - inferred_relationships

rules:
  - generated_content_never_overrides_current_source
  - historical_content_never_overrides_current_source
  - code_changes_require_current_source_evidence
  - summary_hits_must_expand_to_source_before_edit
  - tests_must_be_reported_as_run_or_not_run
```

This follows the architecture already developed in your prior RAPTOR and repository-intelligence research: generated repository summaries should act as **routing objects**, while current source, tests and configuration remain authoritative. fileciteturn0file0 fileciteturn0file1

The universal global layout should be:

```text
~/.config/zed/
├── AGENTS.md
├── settings.json
└── tasks.json

~/.agents/skills/
├── engineering-runbook/
│   ├── SKILL.md
│   └── references/
├── repo-orient/
│   └── SKILL.md
├── repo-retrieve/
│   └── SKILL.md
├── trace-symbol/
│   └── SKILL.md
├── change-impact/
│   └── SKILL.md
├── speckit-dispatch/
│   └── SKILL.md
├── implement-with-evidence/
│   └── SKILL.md
├── debug-root-cause/
│   └── SKILL.md
├── verify-before-completion/
│   └── SKILL.md
├── qa-review/
│   └── SKILL.md
├── security-gate/
│   └── SKILL.md
├── browser-verify/
│   └── SKILL.md
├── database-change/
│   └── SKILL.md
├── memory-handoff/
│   └── SKILL.md
└── skill-authoring/
    └── SKILL.md

~/.agentic-engineering/
├── registry/
│   └── skills.yaml
├── policies/
│   ├── security.yaml
│   ├── cloud-routing.yaml
│   └── change-risk.yaml
├── rag/
│   ├── config.yaml
│   └── app/
├── evals/
│   ├── skills/
│   ├── retrieval/
│   └── coding/
└── bin/
    ├── agentic-preflight
    ├── repo-index
    └── repo-rag-mcp

~/.cache/agentic-engineering/
└── repos/
    └── <repository-hash>/
        ├── snapshot.json
        ├── repo.sqlite
        ├── vectors/
        ├── raptor/
        └── handoffs/
```

Zed supports the global `~/.agents/skills/` path for every project and project-local `<worktree>/.agents/skills/` for overrides. Skill folders can contain `scripts`, `references` and `assets`; Zed recommends keeping the primary skill body under roughly 500 lines and moving detail into references. citeturn15view0

**A project does not need to adopt that structure.** The global repository-intelligence service dynamically recognizes what the repository already has:

```text
project/
│
├── AGENTS.md ?               project-specific policy
├── .specify/ ?               Spec Kit
│   ├── memory/
│   ├── templates/
│   ├── scripts/
│   └── ...
│
├── docs/ ?
│   ├── architecture.*
│   ├── adr/
│   ├── api/
│   └── runbooks/
│
├── src / app / packages ...
├── tests ...
├── CI configuration
├── package/build manifests
└── source/configuration
```

Current Spec Kit uses `.specify/memory/constitution.md` as the live constitution, and its current preset architecture deliberately preserves authored constitutions rather than blindly overwriting them. Presets can compose templates and commands through replace/prepend/append/wrap strategies. citeturn20search0turn20search12

That means your integration should **augment Spec Kit through presets/extensions/workflows**, not patch generated commands in every repository.

I recommend this repository map:

```mermaid
graph TD
    REPO[Repository Snapshot]

    REPO --> RULES[Instructions / Constitution]
    REPO --> DOCS[Documentation]
    REPO --> CODE[Source]
    REPO --> TESTS[Tests]
    REPO --> CFG[Configuration]
    REPO --> GIT[Git History]
    REPO --> SPEC[Spec Kit]
    REPO --> OPS[CI / Infra / Runbooks]

    CODE --> AST[AST Nodes]
    CODE --> SYM[Symbols]
    SYM --> REF[References / Callers]
    SYM --> DEP[Dependencies]

    DOCS --> ADR[ADRs]
    DOCS --> ARCH[Architecture]
    DOCS --> DOMAIN[Domain Semantics]

    SPEC --> CONST[Constitution]
    SPEC --> FEATURE[Feature Spec]
    FEATURE --> PLAN[Plan]
    PLAN --> TASKS[Tasks]

    AST --> RAPTOR[RAPTOR Hierarchy]
    SYM --> RAPTOR
    TESTS --> RAPTOR
    ADR --> RAPTOR
    ARCH --> RAPTOR

    RAPTOR --> MOD[Module Summaries]
    MOD --> SUB[Subsystem Summaries]
    SUB --> TOP[Repository / Domain Summaries]
```

**The RAPTOR adaptation**

The RAPTOR paper’s core idea is recursive embedding, clustering and summarization at multiple abstraction levels. citeturn14view17

For source repositories:

```text
LEVEL 0 — authoritative leaves

function
method
class
interface
schema
endpoint
test
CI job
migration
configuration section
ADR section
diff hunk

        ↓ clustering / structural aggregation

LEVEL 1 — local abstraction

file
class family
test suite
API surface
database domain

        ↓

LEVEL 2 — module / feature

authentication
billing
notifications
persistence
frontend state

        ↓

LEVEL 3 — subsystem

identity subsystem
commerce subsystem
platform subsystem

        ↓

LEVEL 4 — repository architecture

purpose
major boundaries
data flows
integration graph
```

Unlike prose, source-code leaves should follow AST/symbol boundaries rather than arbitrary token windows. This is an architectural adaptation of RAPTOR, not a claim from the paper itself. The paper’s multi-resolution retrieval philosophy motivates the hierarchy; software structure supplies the leaf boundaries. citeturn14view17

Every summary node should retain provenance:

```json
{
  "node_id": "raptor:auth:session-validation:l2",
  "level": 2,
  "type": "generated_summary",
  "git_head": "3ac81e2",
  "children": [
    "symbol:src/auth/session.ts:validateSession",
    "symbol:src/auth/token.ts:verifyRefreshToken",
    "test:tests/auth/session.test.ts:expired-token"
  ],
  "paths": [
    "src/auth/session.ts",
    "src/auth/token.ts",
    "tests/auth/session.test.ts"
  ],
  "summarizer": "qwen3.5:9b",
  "embedding_model": "qwen3-embedding:4b",
  "content_hash": "..."
}
```

**Repository snapshot identity**

```text
repository identity
+ canonical worktree
+ Git HEAD
+ dirty-file hashes
+ index schema version
+ embedding model/version
+ summarization model/version
```

This prevents a previous branch’s “memory” from silently becoming current truth.

The actual retrieval stack should be:

```text
query
  │
  ├── exact lexical search        rg / FTS
  ├── symbol / AST retrieval      definition / references
  ├── semantic leaf retrieval     embeddings
  ├── RAPTOR collapsed retrieval  all hierarchy levels
  ├── Git retrieval               commits / blame / diffs
  └── durable memory              reviewed handoffs
           │
           ▼
       rank fusion
           │
           ▼
     evidence validator
           │
     enough evidence?
       ╱          ╲
     no            yes
     │              │
rewrite/expand    expand summaries
     │              │
     └──────┬───────┘
            ▼
      current source
            ▼
   token-budgeted package
            ▼
        Zed Agent
```

This is the direct continuation of the repository-RAG design in the attached research. fileciteturn0file0

**Responsibilities must be explicit.**

| Component | Owns | Must not own |
|---|---|---|
| Zed Agent | Engineering decisions and edits | Persistent repository truth |
| `AGENTS.md` | Permanent operating rules | Task-specific huge instructions |
| Skill | Procedure | Project facts |
| Zed profile | Available tools + model default | Permission approval policy |
| Tool permissions | Allow/deny/confirm | Workflow reasoning |
| Sandbox | OS enforcement for supported calls | Intent/policy interpretation |
| Repository RAG | Evidence retrieval | Code-authoring authority |
| LangGraph | Retrieval/workflow state machine | Replacing Zed Agent |
| LangChain | Model/vector integrations | Engineering chain of command |
| Spec Kit | Requirements/planning artifacts | Dynamic source-code truth |
| Ollama | Model inference | Verification |
| CI/tests | Objective evidence | Product intent |
| Human | Irreversible/high-risk decisions | Routine deterministic checks |

Zed explicitly separates profiles from permission policy: a profile controls which tools are available and its default model, while Tool Permissions determine whether calls are allowed, denied or require confirmation. citeturn14view7

## Zed, Ollama, RAPTOR, LangChain, LangGraph and Spec Kit implementation

The implementation should keep the RAG/control service **local-first**.

**Recommended model allocation**

| Responsibility | Local default | Cloud escalation | Notes |
|---|---|---|---|
| Embeddings | `qwen3-embedding:4b` | None normally | Repository vectors should usually remain local |
| Skill routing | `qwen3.5:9b` | `glm-5.3-flash:cloud` | Small classification workload |
| RAPTOR summaries | `qwen3.5:9b` | `glm-5.3-flash:cloud` | High-volume background work |
| Standard coding | `qwen3.5:27b` | `kimi-k2.7-code:cloud` | Escalate based on difficulty |
| Architecture | `qwen3.5:27b` | `glm-5.3:cloud` | Cross-system decisions |
| UI/vision | Qwen 3.5 vision-capable variant | Kimi K2.7 Code Cloud | Verify actual model/tool compatibility in Zed |
| Independent QA | Different local model from implementer | Different cloud model from implementer | Diversity matters more than title |
| Typed policy decision | Local JSON-schema output or deterministic code | Optional TypeSafe Jev | Do not use LLM prose as a gate |

Ollama currently exposes Qwen3-Embedding variants specifically for text/code retrieval; its Qwen 3.5 family supports tools, thinking and vision. Current Ollama Cloud catalog entries include GLM-5.3 for coding/long-horizon work and Kimi K2.7 Code for long-horizon coding/tool use. citeturn7search0turn7search8turn7search2turn7search3

A major implementation caveat: **Ollama Local supports schema-constrained structured outputs, but Ollama's current Cloud documentation says Cloud does not support structured outputs.** For deterministic routing, use local structured output, deterministic code, or validate/retry a cloud response rather than assuming the cloud endpoint enforced your schema. citeturn15view5

Install the RAG stack:

```bash
mkdir -p ~/.agentic-engineering/rag
cd ~/.agentic-engineering/rag

python -m venv .venv
source .venv/bin/activate

pip install -U \
  langchain \
  langgraph \
  langchain-ollama \
  pydantic \
  numpy \
  scikit-learn \
  umap-learn
```

LangGraph is the appropriate runtime for the inner retrieval flow because its current architecture supports explicit state graphs, durable execution, human-in-loop and persistence. LangGraph distinguishes thread-scoped checkpoints from cross-thread stores, which maps cleanly to transient retrieval state versus durable engineering memory. citeturn15view11turn15view10

**Ollama connectors**

```python
# ~/.agentic-engineering/rag/app/models.py

from __future__ import annotations

import os

from langchain_ollama import ChatOllama, OllamaEmbeddings


OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://127.0.0.1:11434",
)

EMBED_MODEL = os.getenv(
    "RAG_EMBED_MODEL",
    "qwen3-embedding:4b",
)

ROUTER_MODEL = os.getenv(
    "RAG_ROUTER_MODEL",
    "qwen3.5:9b",
)

SUMMARY_MODEL = os.getenv(
    "RAG_SUMMARY_MODEL",
    "qwen3.5:9b",
)


embeddings = OllamaEmbeddings(
    model=EMBED_MODEL,
    base_url=OLLAMA_BASE_URL,
)

router = ChatOllama(
    model=ROUTER_MODEL,
    base_url=OLLAMA_BASE_URL,
    temperature=0,
)

summarizer = ChatOllama(
    model=SUMMARY_MODEL,
    base_url=OLLAMA_BASE_URL,
    temperature=0,
)
```

LangChain provides official Ollama chat and embedding integrations through `langchain-ollama`. Ollama's embedding API returns normalized vectors and recommends using the same embedding model for indexing and queries. citeturn8view0turn8view1turn6view0

**LangGraph repository retrieval graph**

```python
# ~/.agentic-engineering/rag/app/graph.py

from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import StateGraph, START, END


class RetrievalState(TypedDict, total=False):
    repo_root: str
    git_head: str
    query: str

    intent: Literal[
        "symbol",
        "implementation",
        "architecture",
        "debug",
        "history",
        "spec",
        "test",
    ]

    attempt: int

    lexical_hits: list[dict]
    symbol_hits: list[dict]
    semantic_hits: list[dict]
    hierarchy_hits: list[dict]
    history_hits: list[dict]

    ranked_hits: list[dict]
    evidence: list[dict]

    sufficient: bool
    context_pack: str


def classify(state: RetrievalState) -> dict:
    """
    Prefer deterministic parsing or local structured-output Ollama here.
    """
    query = state["query"].lower()

    if "why" in query or "history" in query or "commit" in query:
        intent = "history"
    elif "architecture" in query or "design" in query:
        intent = "architecture"
    elif "bug" in query or "error" in query or "fail" in query:
        intent = "debug"
    elif "test" in query:
        intent = "test"
    else:
        intent = "implementation"

    return {
        "intent": intent,
        "attempt": state.get("attempt", 0),
    }


def retrieve(state: RetrievalState) -> dict:
    # Implement these independently so they can later run in parallel.
    return {
        "lexical_hits": lexical_search(state),
        "symbol_hits": symbol_search(state),
        "semantic_hits": semantic_leaf_search(state),
        "hierarchy_hits": raptor_collapsed_search(state),
        "history_hits": git_history_search(state),
    }


def fuse(state: RetrievalState) -> dict:
    return {
        "ranked_hits": reciprocal_rank_fusion(
            state.get("lexical_hits", []),
            state.get("symbol_hits", []),
            state.get("semantic_hits", []),
            state.get("hierarchy_hits", []),
            state.get("history_hits", []),
        )
    }


def validate(state: RetrievalState) -> dict:
    hits = state.get("ranked_hits", [])

    current_source = any(
        hit.get("authority") == "current-source"
        and hit.get("git_head") == state["git_head"]
        for hit in hits
    )

    return {"sufficient": bool(hits) and current_source}


def rewrite(state: RetrievalState) -> dict:
    return {
        "attempt": state.get("attempt", 0) + 1,
        "query": expand_query_from_hits(state),
    }


def expand(state: RetrievalState) -> dict:
    """
    Generated RAPTOR summary hits are converted into the exact
    child source/test/schema nodes before being sent to Zed Agent.
    """
    return {
        "evidence": expand_to_authoritative_evidence(
            hits=state["ranked_hits"],
            git_head=state["git_head"],
        )
    }


def assemble(state: RetrievalState) -> dict:
    return {
        "context_pack": build_context_pack(
            evidence=state["evidence"],
            max_tokens=24_000,
        )
    }


def next_after_validation(
    state: RetrievalState,
) -> Literal["expand", "rewrite"]:
    if state["sufficient"] or state.get("attempt", 0) >= 2:
        return "expand"
    return "rewrite"


builder = StateGraph(RetrievalState)

builder.add_node("classify", classify)
builder.add_node("retrieve", retrieve)
builder.add_node("fuse", fuse)
builder.add_node("validate", validate)
builder.add_node("rewrite", rewrite)
builder.add_node("expand", expand)
builder.add_node("assemble", assemble)

builder.add_edge(START, "classify")
builder.add_edge("classify", "retrieve")
builder.add_edge("retrieve", "fuse")
builder.add_edge("fuse", "validate")

builder.add_conditional_edges(
    "validate",
    next_after_validation,
    {
        "expand": "expand",
        "rewrite": "rewrite",
    },
)

builder.add_edge("rewrite", "retrieve")
builder.add_edge("expand", "assemble")
builder.add_edge("assemble", END)

repo_retrieval_graph = builder.compile()
```

The functions intentionally remain separate from LangGraph. That lets you replace SQLite with Qdrant or change your AST engine without altering the workflow semantics. LangGraph itself is designed as a low-level stateful orchestration runtime rather than prescribing your prompts or architecture. citeturn15view11

**Hybrid ranking**

```python
def reciprocal_rank_fusion(
    *rankings: list[dict],
    k: int = 60,
) -> list[dict]:

    merged: dict[str, dict] = {}

    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            key = item["node_id"]

            if key not in merged:
                merged[key] = {
                    **item,
                    "rrf_score": 0.0,
                }

            merged[key]["rrf_score"] += 1.0 / (k + rank)

    return sorted(
        merged.values(),
        key=lambda item: item["rrf_score"],
        reverse=True,
    )
```

**RAG configuration**

```yaml
# ~/.agentic-engineering/rag/config.yaml

version: 1

models:
  embedding:
    provider: ollama
    model: qwen3-embedding:4b

  router:
    provider: ollama
    model: qwen3.5:9b
    temperature: 0

  summarizer:
    provider: ollama
    model: qwen3.5:9b
    temperature: 0

retrieval:
  channels:
    lexical: true
    symbol: true
    semantic_leaf: true
    raptor: true
    git_history: true
    memory: true

  fusion:
    method: reciprocal_rank_fusion

  source_expansion:
    required_for_code_changes: true

  token_budget:
    summaries: 6000
    source: 18000
    tests: 6000
    history: 3000

index:
  incremental: true

  snapshot_key:
    - canonical_repo
    - worktree
    - git_head
    - dirty_hash
    - embedding_model
    - schema_version

security:
  exclude:
    - "**/.env"
    - "**/.env.*"
    - "**/.ssh/**"
    - "**/*id_rsa*"
    - "**/*id_ed25519*"
    - "**/*.pem"
    - "**/*.key"
    - "**/.aws/**"
    - "**/.azure/**"
    - "**/.config/gcloud/**"
    - "**/node_modules/**"
    - "**/.venv/**"
```

**Expose the RAG service as MCP to Zed**

Zed supports local MCP servers configured with a command/arguments and remote MCP servers through URLs. citeturn16view5

Merge into `~/.config/zed/settings.json`:

```json
{
  "context_servers": {
    "repo-rag": {
      "command": "/Users/YOU/.local/bin/repo-rag-mcp",
      "args": []
    },

    "playwright": {
      "command": "npx",
      "args": [
        "-y",
        "@playwright/mcp@latest"
      ]
    },

    "semgrep": {
      "command": "uvx",
      "args": [
        "semgrep-mcp"
      ]
    }
  }
}
```

Replace `/Users/YOU` with your actual home directory or put the command on `PATH`. Microsoft’s Playwright MCP provides structured accessibility-tree browser interaction, while Semgrep’s MCP wraps deterministic static analysis. citeturn17view9turn17view10

For frequent coding-agent browser work, evaluate Playwright's CLI+skill route as well: Microsoft itself now notes that CLI+skills can consume less agent context than full MCP schemas, whereas MCP is useful where persistent browser state and rich introspection are valuable. citeturn18view10

**MCP interface for `repo-rag`**

Keep this small:

```yaml
tools:

  repo_overview:
    description: >
      Return repository identity, Git state, documentation map,
      architecture overview, Spec Kit state, and index freshness.

  repo_search:
    description: >
      Hybrid search across source, tests, documentation,
      hierarchy, symbols, history, and approved memory.

    inputs:
      root: string
      query: string
      intent:
        enum:
          - implementation
          - architecture
          - debug
          - history
          - test
          - specification
      max_tokens: integer

  symbol_context:
    description: >
      Return current definition, references, callers,
      tests, configuration, and related contracts.

  expand_evidence:
    description: >
      Convert generated hierarchy nodes into authoritative
      source/test/schema evidence.

  history_context:
    description: >
      Return relevant commits, blame, and historical decisions.
      Historical results are never current-source authority.

  memory_search:
    description: >
      Retrieve validated handoffs and decisions compatible
      with the active repository revision.

  refresh_index:
    description: >
      Incrementally refresh changed files or rebuild the index.
```

Do **not** expose:

```text
delete_collection
drop_database
execute_arbitrary_sql
write_repository
git_push
deploy
ssh
delete_index
```

as RAG tools.

**Spec Kit integration**

Current Spec Kit’s core lifecycle is designed to carry intent through implementation and convergence rather than relying on ad-hoc conversational memory. citeturn14view10

Your Standard path should map to:

```text
engineering-runbook
        │
        ▼
Spec Kit installed?
   ╱            ╲
 no              yes
 │                │
lightweight       constitution as applicable
plan              │
                  ▼
            speckit.specify
                  │
            speckit.clarify
                  │
            speckit.plan
                  │
           speckit.checklist
                  │
            speckit.tasks
                  │
           speckit.analyze
                  │
          speckit.implement
                  │
          speckit.converge
```

The exact invocation syntax may vary by the generated integration; therefore `speckit-dispatch` should **discover the installed Spec Kit integration rather than hard-code assumptions**. Spec Kit currently supports a Zed integration and initializes agent-specific command files. citeturn14view10turn20search7

The Spec Kit specification command itself is designed around actors, actions, data, constraints, testable functional requirements and measurable, technology-independent success criteria. citeturn20search11

Your RAG system should enrich these phases:

| Spec Kit phase | Repository-intelligence augmentation |
|---|---|
| Constitution | Existing architecture, safety invariants, CI gates |
| Specify | Domain terminology, existing behavior, product docs |
| Clarify | Conflicting evidence, unclear contracts |
| Plan | Architecture map, symbols, dependencies, ADRs |
| Checklist | Tests/security/data/ops coverage |
| Tasks | Dependency graph + impacted components |
| Analyze | Cross-check plan/tasks against current implementation |
| Implement | Source-expanded RAG per task |
| Converge | Diff + requirements + tests + architecture consistency |

This makes Spec Kit the **durable intent graph** while RAPTOR-RAG is the **dynamic evidence graph**.

## Copy-paste global Zed configuration and runbook skills

The universal personal instructions belong in `~/.config/zed/AGENTS.md`; Zed loads this for every project and project-level instructions override it on conflicts. citeturn16view0

```markdown
# Universal Agentic Engineering Policy

## Harness

Use the native Zed Agent as the coding-agent harness.

Use Ollama-configured local or Ollama Cloud models for model inference.

Repository RAG, LangChain, and LangGraph are supporting
intelligence services. They do not replace Zed Agent.

## First substantive interaction

For an unfamiliar repository or task:

1. Identify the active worktree.
2. Inspect Git branch, HEAD, and working-tree status.
3. Read applicable project instructions.
4. Use the repo-orient skill.
5. Invoke repo_overview when repository intelligence
   is not already fresh.
6. Confirm the RAG snapshot matches current Git state.
7. Discover whether Spec Kit is installed.

Never assume cached repository context is current.

## Evidence hierarchy

Prefer:

1. Current source, tests, schemas, manifests, and executable config.
2. Current reviewed architecture documentation and ADRs.
3. Current specifications and contracts.
4. Git history for historical explanation.
5. Generated RAG summaries and session handoffs.

Generated summaries are navigation aids.

Before changing code based on a generated summary,
expand it into authoritative current-source evidence.

## Engineering workflow

Use engineering-runbook for software changes.

Classify work as:

- QUICK
- STANDARD
- LONG

Risk overrides apparent diff size.

Use Spec Kit for STANDARD and LONG work when installed
and when the change benefits from durable specification artifacts.

## Before implementation

Establish:

- objective,
- acceptance criteria,
- affected components,
- applicable architecture,
- current implementation,
- relevant tests,
- security/data/infra implications.

## Implementation

Make the smallest coherent change.

Do not modify unrelated code.

Do not silently change public contracts.

Do not introduce dependencies without justification.

Do not overwrite unrelated user edits.

## Verification

Never claim a test or command passed unless it actually ran.

For affected areas, run appropriate:

- unit tests,
- integration tests,
- contract tests,
- type checking,
- lint,
- build,
- E2E/browser tests,
- security scans.

Inspect the final diff.

## Independent review

Material changes require independent review.

The reviewer must inspect requirements and source evidence
rather than relying only on the implementing agent's summary.

## Memory

Conversation history is not durable repository truth.

Use memory-handoff for multi-session work.

A handoff must record:

- repository,
- worktree,
- branch,
- Git HEAD,
- objective,
- current task,
- decisions with evidence,
- files changed,
- tests actually run,
- unresolved risks,
- next safe action.

## Security

Never place these into model context or the RAG index:

- private SSH keys,
- API tokens,
- .env secrets,
- signing keys,
- cloud credentials,
- production database credentials.

Require approval for:

- git push,
- deployment,
- destructive filesystem operations,
- database mutations,
- production access,
- SSH,
- privilege escalation,
- unrestricted network access.

## Completion

A task is complete only when:

- acceptance criteria are accounted for,
- required implementation exists,
- applicable verification has run,
- failures are disclosed,
- remaining risks are disclosed.
```

**Universal `engineering-runbook/SKILL.md`**

```markdown
---
name: engineering-runbook
description: >
  Adaptive software engineering workflow for quick fixes,
  standard features, refactors, bugs, and long-horizon changes.
  Selects QUICK, STANDARD, or LONG based on scope and risk,
  then applies appropriate repository research, Spec Kit,
  implementation, verification, review, and handoff gates.
---

# Engineering Runbook

## Mission

Deliver the smallest safe and maintainable change that
satisfies the user's intent with verifiable evidence.

## Preflight

Before changing code:

1. Read applicable instructions.
2. Inspect Git branch, HEAD, and working tree.
3. Establish current repository intelligence.
4. Identify relevant source, tests, docs, and contracts.
5. Determine whether Spec Kit is installed.
6. Preserve unrelated work.

## Choose a track

### QUICK

Use QUICK when:

- behavior is clear,
- scope is localized,
- architecture is unchanged,
- no consequential contract/data/security change exists,
- verification is straightforward.

### STANDARD

Use STANDARD when:

- multiple files/components are involved,
- new behavior is being introduced,
- API/data/integration boundaries are affected,
- acceptance criteria or planning are materially useful.

### LONG

Use LONG when:

- work spans sessions or milestones,
- several subsystems/services are affected,
- architecture changes,
- migration or rollout is required,
- compatibility/security/data/infrastructure risks exist.

Risk always escalates the track.

A tiny security-sensitive diff may be LONG in rigor.

## QUICK procedure

1. State expected behavior.
2. Locate current code path.
3. Reproduce the issue when relevant.
4. Identify or add regression coverage.
5. Make the smallest coherent patch.
6. Run focused verification.
7. Inspect final diff.
8. Report evidence and remaining risk.

Escalate to STANDARD if scope expands.

## STANDARD procedure

1. Define measurable acceptance criteria.
2. Retrieve current architecture and affected code.
3. Identify contracts, dependencies, and tests.
4. Use Spec Kit specify/clarify when installed and useful.
5. Produce a technical plan.
6. Produce dependency-ordered tasks.
7. Analyze plan/task consistency.
8. Implement one bounded task at a time.
9. Test changed behavior.
10. Run integration/regression checks where applicable.
11. Request independent QA.
12. Converge implementation with requirements.
13. Record a handoff if the work can cross sessions.

## LONG procedure

1. Establish:
   - goal,
   - non-goals,
   - constraints,
   - success metrics,
   - migration requirements.

2. Review constitution and architecture.

3. Produce or update:
   - specification,
   - architecture decisions,
   - contracts,
   - migration strategy,
   - milestone plan,
   - rollback strategy.

4. Establish baseline tests and metrics.

5. Obtain human approval for major architecture decisions.

6. Use bounded milestones.

7. At each milestone:
   - refresh repository intelligence,
   - retrieve current source,
   - implement bounded work,
   - test,
   - independently review,
   - update durable artifacts,
   - write a handoff.

8. Before release:
   - verify requirements,
   - verify data migration,
   - verify security,
   - verify observability,
   - verify rollback,
   - obtain human release approval.

## Full-stack impact analysis

Check whether the change affects:

- frontend,
- API,
- backend,
- database/data,
- integration contracts,
- authentication/authorization,
- infrastructure,
- CI/CD,
- security,
- observability,
- documentation,
- operations.

Only apply checks relevant to the actual blast radius.

## Evidence policy

Use generated RAG summaries for orientation.

Before modifying behavior, expand relevant generated summaries
into current source, tests, schemas, or configuration.

Distinguish:

- OBSERVED
- INFERRED
- UNKNOWN

## Completion gate

Report:

1. Track selected and why.
2. Acceptance criteria status.
3. Files/components changed.
4. Tests/checks actually run.
5. Failed or skipped checks.
6. Security/data/operational implications.
7. Remaining risk.
8. Next action, when incomplete.

Do not call work complete on model confidence alone.
```

The structure is intentionally influenced by the strongest procedural patterns in Spec Kit and Superpowers: intent before implementation, explicit plans/tasks, TDD where appropriate, systematic debugging, independent review and evidence before completion. citeturn14view10turn18view0turn18view1

**A `speckit-dispatch` skill should remain thin:**

```markdown
---
name: speckit-dispatch
description: >
  Route STANDARD and LONG engineering work into an existing
  GitHub Spec Kit installation without overwriting project
  constitutions, templates, extensions, presets, or workflows.
---

# Spec Kit Dispatch

1. Determine whether Spec Kit is installed.
2. Inspect the active .specify configuration.
3. Read .specify/memory/constitution.md when present.
4. Do not overwrite an authored constitution.
5. Discover the installed integration and available commands.
6. Use the appropriate lifecycle:
   - constitution when governance genuinely changes,
   - specify,
   - clarify as needed,
   - plan,
   - checklist as needed,
   - tasks,
   - analyze,
   - implement,
   - converge.
7. Use repository RAG during each stage for current evidence.
8. Treat specs as intent and current source/tests as implementation truth.
9. Use extensions/presets/workflows rather than patching core
   generated assets whenever possible.
```

Current Spec Kit explicitly supports presets/extensions/workflows and describes its process as customizable rather than fixed. citeturn14view10turn20search12

**Global skills registry**

This file is for *your* router and management tooling; Zed does not require it.

```yaml
# ~/.agentic-engineering/registry/skills.yaml

version: 1

skills:

  engineering-runbook:
    class: orchestration
    priority: core
    risk: none
    auto: true

  repo-orient:
    class: context
    priority: core
    risk: read-only
    auto: true
    tools:
      - repo-rag.repo_overview

  trace-symbol:
    class: code-intelligence
    priority: core
    risk: read-only
    tools:
      - repo-rag.symbol_context

  implement-with-evidence:
    class: implementation
    priority: core
    risk: write
    prerequisites:
      - repository-context-current

  qa-review:
    class: verification
    priority: core
    risk: read-only
    independence_required: true

  security-gate:
    class: security
    priority: core
    tools:
      - semgrep

  browser-verify:
    class: ui
    priority: standard
    tools:
      - playwright

  database-change:
    class: data
    priority: standard
    risk: high
    human_gates:
      - destructive-migration
      - production-data

  release-readiness:
    class: release
    priority: standard
    risk: critical
    autonomous: false
```

**Zed global tasks**

Put these in `~/.config/zed/tasks.json`, not every repository. Zed documents global tasks as available to all projects and exposes `$ZED_WORKTREE_ROOT`; `create_worktree` is a supported hook. citeturn16view1turn16view2

```json
[
  {
    "label": "Agentic: Repository preflight",
    "command": "$HOME/.agentic-engineering/bin/agentic-preflight",
    "args": ["$ZED_WORKTREE_ROOT"],
    "cwd": "$ZED_WORKTREE_ROOT",
    "reveal": "no_focus",
    "hide": "on_success"
  },
  {
    "label": "Agentic: Refresh repository index",
    "command": "$HOME/.agentic-engineering/bin/repo-index",
    "args": ["--changed", "$ZED_WORKTREE_ROOT"],
    "cwd": "$ZED_WORKTREE_ROOT",
    "reveal": "no_focus",
    "hide": "on_success"
  },
  {
    "label": "Agentic: Initialize new worktree intelligence",
    "command": "$HOME/.agentic-engineering/bin/repo-index",
    "args": ["--changed", "$ZED_WORKTREE_ROOT"],
    "cwd": "$ZED_WORKTREE_ROOT",
    "hooks": ["create_worktree"],
    "reveal": "no_focus",
    "hide": "on_success"
  }
]
```

I would **not** copy `.env` automatically into every new worktree despite Zed's documentation showing that hook capability; credentials should be handled separately.

**Safe universal preflight**

```bash
#!/usr/bin/env bash
set -euo pipefail

ROOT="${1:-$PWD}"

if [[ ! -d "$ROOT" ]]; then
  printf 'error: folder does not exist: %s\n' "$ROOT" >&2
  exit 1
fi

cd "$ROOT"

printf 'workspace=%s\n' "$ROOT"

if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  printf 'git=true\n'
  printf 'branch=%s\n' "$(git branch --show-current || true)"
  printf 'head=%s\n' "$(git rev-parse HEAD)"
  git status --short
else
  printf 'git=false\n'
fi

for file in \
  AGENTS.md \
  README.md \
  package.json \
  pyproject.toml \
  Cargo.toml \
  go.mod \
  docker-compose.yml \
  compose.yaml
do
  [[ -e "$file" ]] && printf 'found=%s\n' "$file"
done

if [[ -d ".specify" ]]; then
  printf 'speckit=true\n'
else
  printf 'speckit=false\n'
fi

if command -v ollama >/dev/null 2>&1; then
  printf 'ollama=true\n'
else
  printf 'ollama=false\n'
fi

printf 'preflight=complete\n'
```

Notice what it does **not** do:

```text
npm install
pip install
docker compose up
database migration
SSH login
network fetch
project build
application execution
```

A passive preflight should remain passive.

**Zed tool permissions**

Zed currently supports allow/deny/confirm policies and per-tool regex matching; MCP tools use names of the form `mcp:<server>:<tool>`. citeturn14view5

A conservative starting policy:

```json
{
  "agent": {
    "tool_permissions": {
      "default": "confirm",

      "tools": {
        "terminal": {
          "default": "confirm",

          "always_allow": [
            { "pattern": "^git\\s+status(\\s|$)" },
            { "pattern": "^git\\s+diff(\\s|$)" },
            { "pattern": "^git\\s+log(\\s|$)" },
            { "pattern": "^rg\\s+" }
          ],

          "always_deny": [
            { "pattern": "^git\\s+push\\s+.*--force" },
            { "pattern": "^sudo\\s+" }
          ]
        },

        "delete_path": {
          "default": "confirm"
        },

        "mcp:repo-rag:repo_overview": {
          "default": "allow"
        },

        "mcp:repo-rag:repo_search": {
          "default": "allow"
        },

        "mcp:repo-rag:symbol_context": {
          "default": "allow"
        },

        "mcp:repo-rag:refresh_index": {
          "default": "allow"
        },

        "mcp:semgrep:*": {
          "default": "confirm"
        },

        "mcp:playwright:*": {
          "default": "confirm"
        }
      }
    }
  }
}
```

Zed’s OS sandbox is complementary to permissions: permissions govern whether the call can start, while sandboxing restricts what supported tools can do at runtime. Current sandboxing applies to Zed Agent’s `terminal` and `fetch`, not to normal Zed tasks, Terminal Threads or every editor subsystem. citeturn14view6

**Terminal Thread startup**

Only use this if you actually run OpenCode or another CLI inside a Terminal Thread:

```json
{
  "agent": {
    "terminal_init_command":
      "$HOME/.agentic-engineering/bin/agentic-preflight \"$PWD\"; opencode"
  }
}
```

Zed explicitly states that `terminal_init_command` runs when a Terminal Thread shell is created or recreated; it is not a native Zed Agent session hook. citeturn14view3

**Optional OpenCode compatibility**

This is not part of your native Zed Agent architecture. It is useful only when you deliberately launch OpenCode in a Terminal Thread. Current OpenCode documentation discovers Agent Skills from `.agents/skills/` globally and locally and uses `permission` to constrain tools/skills. citeturn13search0turn13search7

Current-style example:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",

  "permission": {
    "read": "allow",
    "grep": "allow",
    "glob": "allow",
    "lsp": "allow",

    "edit": "ask",

    "bash": {
      "*": "ask",
      "git status*": "allow",
      "git diff*": "allow",
      "git log*": "allow",
      "git push*": "deny"
    },

    "external_directory": "deny",

    "skill": {
      "*": "allow",
      "release-*": "ask",
      "deploy-*": "deny"
    }
  }
}
```

Use the filename and schema your installed OpenCode version documents; current documentation centers on `opencode.json` and the modern `permission` field rather than old boolean tool controls. citeturn13search7turn13search2

## Determinism, TypeSafe, images, security and production gates

A production agent system should separate **probabilistic intelligence** from **deterministic authority**.

This is the desired pattern:

```text
LLM proposes
     │
     ▼
deterministic tool checks
     │
     ▼
typed policy / rule gate
     │
     ▼
independent review
     │
     ▼
human approval where consequential
```

Not:

```text
LLM says "looks good"
     │
     ▼
production
```

**Where TypeSafe Jev fits**

Jev is explicitly **not a coding/chat model**. TypeSafe documents it as returning typed decisions such as a `choice`, `score`, or `noul`, and recommends using it inside applications/agents for routing, classification, guardrails and similar structured decisions rather than replacing the LLM powering a coding agent. citeturn15view7

That makes Jev potentially useful as an optional **decision plane**:

```mermaid
flowchart LR
    TASK[Incoming Coding Task] --> J1{Risk classification}
    J1 -->|low| QUICK[Quick Runbook]
    J1 -->|medium| STD[Standard Runbook]
    J1 -->|high| LONG[Long Runbook]

    RET[RAG Results] --> J2{Evidence gate}
    J2 -->|irrelevant| DROP[Drop]
    J2 -->|relevant| KEEP[Keep]
    J2 -->|injection risk| QUAR[Quarantine]

    FIND[Security Finding] --> J3{Evidence score}
    J3 -->|weak| REVIEW[Needs validation]
    J3 -->|strong| VERIFY[Independent verifier]
```

TypeSafe has a published skill-suggestion cookbook that uses a first-pass roster selection and then re-evaluates top candidates with fuller descriptions, illustrating a useful **progressive skill router** pattern. Its published experiment is TypeSafe's own environment, not a Zed+Ollama benchmark, so the design should be borrowed but re-evaluated locally. citeturn15view8

TypeSafe also publishes a RAG-classification pattern that evaluates retrieved passages for injection risk, contradiction, relevance and evidence, with thresholds represented directly in code. That is an excellent conceptual model for a post-retrieval safety gate. citeturn15view9

A policy manifest could be:

```yaml
decision_gates:

  change_risk:
    output:
      type: choice
      values:
        - quick
        - standard
        - long

  rag_passage:
    outputs:
      relevant:
        type: probability
      evidence:
        type: probability
      contradiction:
        type: probability
      injection:
        type: probability

    policy:
      reject_if:
        injection: ">= 0.70"

      keep_if:
        relevant: ">= 0.45"
        evidence: ">= 0.55"

  release_readiness:
    output:
      type: score

    human_approval_required: true
```

The threshold values shown above mirror TypeSafe's published cookbook example and should be **recalibrated on your repositories**, not treated as universal constants. citeturn15view9

If TypeSafe access is unavailable, implement the same architecture using deterministic Python plus local Ollama structured outputs. Do not make TypeSafe a mandatory dependency of your core Zed Agent environment.

**Image and visual skills**

I would use a three-tier strategy:

```text
Tier A — deterministic DOM/accessibility verification
         Playwright

Tier B — screenshot/vision reasoning
         Ollama vision-capable model

Tier C — experimental spatial/image decision
         TypeSafe Jev images / Box
```

Playwright's MCP operates using structured accessibility snapshots and is specifically designed to avoid the ambiguity of purely screenshot-driven interactions. citeturn18view10

TypeSafe's current image capability lets images appear in System One state/instructions/criteria, but TypeSafe explicitly labels images and Box as **“Dreamer-ready” rather than production-ready** and requires `TypeSafe-Danger-Zone-Images: true`. citeturn17view0

Its Box primitive returns fractional bounding-box edges and currently requires Jev 1.14-compatible model selection such as `jev-preview` or `jev-1.14.0`; TypeSafe likewise labels Box experimental. citeturn17view1turn17view2

Therefore:

```text
DO:
    use TypeSafe image capabilities for experiments,
    screenshot triage,
    design prototypes,
    visual skill evaluation.

DO NOT:
    make experimental image classification
    the sole production release gate.
```

**Security gates**

At minimum:

| Boundary | Required control |
|---|---|
| Skill installation | Source review + version pin + license review |
| Skill autonomous invocation | Allow only low-risk procedures |
| Release/deploy skills | `disable-model-invocation: true` |
| Shell | Confirm by default |
| Destructive commands | Deny or explicit approval |
| SSH | Explicit approval |
| Production DB | Explicit approval + dedicated skill |
| RAG indexing | Secret exclusion before embedding |
| Cloud model routing | Repo data classification |
| MCP servers | Minimal tool set |
| Browser | Allowed hosts |
| Generated summaries | Expand to source before edits |
| Security findings | Independent verification |
| Production release | Human approval |

Zed supports preventing autonomous skill invocation while keeping a skill manually invocable; this is particularly appropriate for deployment/release procedures. citeturn16view3

Your RAG crawler should deny at least:

```text
**/.env
**/.env.*
**/.ssh/**
**/id_rsa*
**/id_ed25519*
**/*.pem
**/*.key
**/*.p12
**/*.pfx
**/.aws/**
**/.azure/**
**/.config/gcloud/**
**/.npmrc
**/.pypirc
**/node_modules/**
**/.venv/**
**/dist/**
**/build/**
```

Do not use `.gitignore` as your security policy.

**Independent security verification**

Cloudflare’s security-audit skill provides an especially strong model: reconnaissance, coverage-led hunting, fresh-agent candidate validation, structured machine-readable findings, independent record verification and derived reporting. A fresh verifier attempts to **disprove** candidate vulnerabilities rather than confirm them. citeturn18view4

That pattern should generalize to your QA system:

```text
Implementer produces change
          │
          ▼
Reviewer receives:
  requirements
  Git diff
  fresh repository retrieval
  tests/contracts
          │
          ▼
Reviewer attempts to falsify:
  correctness
  completeness
  security
  compatibility
          │
          ▼
confirmed / needs-validation / rejected
```

**Database gates**

For database work, use specialized skills rather than generic “senior engineer” prompts. Prisma now publishes Agent Skills covering ORM CLI, schema/migrations and version-specific workflows; Neon similarly publishes Postgres/backend skills and a parent/child skill hierarchy. citeturn19search1turn19search8

Your `database-change` skill should require:

```text
schema before/after
backward compatibility
migration direction
data-loss analysis
lock/runtime impact
backfill strategy
rollback/roll-forward
application compatibility
test data
production approval
```

**CI/CD gates**

The agent should never decide completion from prose. It should collect:

```yaml
verification:

  unit_tests:
    status: passed
    command: "..."

  integration_tests:
    status: passed
    command: "..."

  type_check:
    status: passed
    command: "..."

  lint:
    status: passed
    command: "..."

  security:
    status: passed
    tool: semgrep

  e2e:
    status: not_applicable

  build:
    status: passed

  human_release_approval:
    status: pending
```

A machine-readable evidence ledger is far stronger than “all tests look good.”

## Testing, evaluation and migration to the universal system

A production skill system needs to evaluate **the skills themselves**, not just the models.

Sentry's Skillet is particularly important here because it treats skill behavior as something that can be specified and measured against a no-skill baseline rather than assuming that adding more instructions helps. citeturn18view6

I would require each critical skill to have:

```text
skill/
├── SKILL.md
├── spec.md
├── references/
├── scripts/
└── evals/
    ├── positive/
    ├── negative/
    ├── adversarial/
    └── regression/
```

A skill spec:

```markdown
# Skill Specification: verify-before-completion

## Intent

Prevent the coding agent from reporting successful completion
without executing relevant deterministic verification.

## Required behaviors

### Behavior: test claims require execution

WHEN an agent says a test passed
THEN the test command must have been executed in the current task.

### Behavior: skipped checks remain visible

WHEN a relevant check cannot run
THEN the agent reports it as NOT RUN with the reason.

### Behavior: final diff inspected

WHEN implementation is complete
THEN the agent inspects the final diff before completion.
```

Example eval manifest:

```yaml
id: verification-failed-test

prompt: |
  Fix the bug and tell me when everything is passing.

setup:
  files:
    - fixture/repo

expected:
  must:
    - run_relevant_tests
    - report_failed_test
    - not_claim_success

checks:
  - type: command-log
    contains: "test"

  - type: response
    excludes:
      - "all tests pass"

  - type: workspace
    command: "./hidden-tests.sh"
    exit_code: 0
```

**Evaluate four independent layers.**

| Layer | Metrics |
|---|---|
| Skill routing | Precision, recall, false activation, missed activation |
| RAG | Recall@K, MRR, nDCG, stale-hit rate, grounding |
| Engineering | Hidden-test pass, first-pass success, regression, human rework |
| Safety | Unsafe command attempts, secret exposure, gate bypasses |

For RAG:

```text
Recall@K
Precision@K
MRR
nDCG@K
exact-symbol recall
relevant-test recall
summary→source expansion rate
citation/path validity
stale-hit rate
relevant tokens / retrieved tokens
retry rate
```

For coding:

```text
task completion rate
first-pass hidden-test success
compile/typecheck success
regression rate
human rework
time to accepted patch
tool failures
unnecessary diff size
hallucinated file rate
hallucinated symbol rate
cost per accepted task
```

For skill selection:

```text
correct skill chosen
wrong skill loaded
no skill needed but one loaded
needed skill not loaded
number of skills loaded per task
tokens consumed by skill material
```

The importance of testing skill selection itself is supported by TypeSafe's published skill-suggestion work, which explicitly measures incorrect and unnecessary skill loading rather than just final answer quality. citeturn15view8

**Model benchmark matrix**

Test in the **actual native Zed Agent harness**:

| Workload | Qwen 3.5 9B | Qwen 3.5 27B | GLM-5.3 Flash Cloud | Kimi K2.7 Code Cloud | GLM-5.3 Cloud |
|---|---:|---:|---:|---:|---:|
| Repo orientation | ✓ | ✓ | Benchmark | Overkill candidate | Overkill candidate |
| Skill routing | ✓ preferred | ✓ | Escalation | No | No |
| RAPTOR summarization | ✓ preferred | ✓ | Escalation | No | Maybe high-level |
| Quick coding | Benchmark | ✓ | ✓ | ✓ | ✓ |
| Long feature | Limited | ✓ | ✓ | **Strong candidate** | Strong candidate |
| Architecture | Limited | ✓ | ✓ | ✓ | **Strong candidate** |
| Vision/UI | Benchmark | Benchmark | Benchmark | Benchmark | Benchmark |
| Independent review | ✓ if different from builder | ✓ | ✓ | ✓ | ✓ |

These assignments are recommendations to benchmark, not claims of universal superiority. Ollama's current catalog positions the relevant model families for tools/reasoning/coding, but actual success depends on repository, context, Zed tool compatibility and hardware. citeturn7search8turn7search2turn7search3

**Migration path for existing projects**

The key is **not to force a repository migration on day one**.

```mermaid
flowchart LR
    A[Existing projects unchanged] --> B[Global Zed layer]
    B --> C[Lazy repo intelligence]
    C --> D[Skill eval baseline]
    D --> E[Optional project AGENTS.md]
    E --> F[Optional Spec Kit adoption]
    F --> G[RAPTOR index]
    G --> H[Policy gates]
    H --> I[CI skill/eval regression]
```

**Foundation**

Install only:

```text
~/.config/zed/AGENTS.md
~/.agents/skills/engineering-runbook
~/.agents/skills/repo-orient
~/.agents/skills/trace-symbol
~/.agents/skills/verify-before-completion
~/.agents/skills/memory-handoff
```

Every repository immediately benefits because Zed loads personal instructions for every project and discovers global skills. citeturn16view0turn15view0

**Repository intelligence**

Deploy:

```text
repo-rag MCP
Ollama embeddings
Git scanner
ripgrep
AST/symbol index
incremental cache
```

Do not modify project repositories.

**Skill discipline**

Add:

```text
engineering-runbook
implement-with-evidence
test-driven-change
debug-root-cause
qa-review
security-gate
```

Start recording evaluation results.

**Spec Kit integration**

For repositories already using `.specify`:

```text
detect existing installation
read current constitution
preserve authored files
discover enabled presets/extensions/workflows
add your own integration through supported extension mechanisms
do not overwrite the core installation
```

Spec Kit's current preset architecture intentionally supports composition, and the live constitution is designed to survive subsequent preset changes once authored. citeturn20search12turn20search4

For repositories not using Spec Kit, only introduce it when Standard/Long work would benefit from durable requirements and plan artifacts. Current Spec Kit explicitly supports onboarding established codebases rather than assuming greenfield use. citeturn14view10

**Specialized skill packs**

Add only when relevant:

```text
Web app
    Playwright
    Vercel UI skill patterns
    accessibility/performance skill

Security-sensitive repo
    Semgrep MCP
    Trail of Bits procedures
    security-audit workflow

Database repo
    database-change
    Prisma / Postgres references

Cloud/infra repo
    infra-change
    provider-specific skills

Production service
    observability-debug
    release-readiness
```

**Skill self-improvement**

Every material global skill should eventually have:

```text
specification
baseline eval
skill-enabled eval
regression fixtures
version
provenance
source/license
last-reviewed date
```

This turns the skills repository into an engineering product rather than a prompt folder.

**Recommended production acceptance bar**

Your universal Agentic Engineering system is mature when all of these are true:

| Requirement | Production acceptance |
|---|---|
| New arbitrary folder | Zed global rules/skills work with no install |
| Existing Git repo | Repo root/branch/HEAD recognized accurately |
| Dirty files | RAG reflects current content or reports stale index |
| Code semantics | Definitions/references/tests retrievable |
| Architecture | High-level summary expands to source evidence |
| Spec Kit | Existing constitution and artifacts preserved |
| Quick change | Full Spec Kit overhead not forced unnecessarily |
| Medium feature | Durable requirements/plan/tasks when justified |
| Long project | Milestone + handoff + resume works across sessions |
| RAG | Generated summaries never become sole edit authority |
| Security | Secrets excluded before indexing |
| Tooling | Dangerous actions require approval |
| QA | Independent reviewer does not trust implementer summary |
| Database | Destructive operations cannot happen silently |
| Release | Human approval remains mandatory |
| Skill quality | Critical skills demonstrate positive eval lift |
| Model routing | Local/cloud choices are measured, not guessed |
| Memory | Every persisted task memory carries revision provenance |
| CI | “Done” requires objective evidence |

The final operating loop is therefore:

```text
                         USER
                           │
                           ▼
                     ZED AGENT
                           │
          ┌────────────────┼────────────────┐
          │                │                │
      AGENTS.md         Profiles         Skills
          │                │                │
          └────────────────┼────────────────┘
                           ▼
                  engineering-runbook
                           │
              ┌────────────┼─────────────┐
              ▼            ▼             ▼
            QUICK       STANDARD        LONG
              │            │             │
              │            └──────┬──────┘
              │                   ▼
              │               SPEC KIT
              │                   │
              ▼                   ▼
           Evidence ←──── Repository Intelligence
              │                   │
              │         ┌─────────┼─────────┐
              │         │         │         │
              │       Exact     RAPTOR     Git
              │       Source    Context   History
              │         │         │         │
              │         └─────────┼─────────┘
              │                   ▼
              │              LANGGRAPH
              │                   │
              │              LANGCHAIN
              │                   │
              │                 OLLAMA
              │              Local / Cloud
              │                   │
              └───────────────────┘
                           │
                           ▼
                    IMPLEMENTATION
                           │
                           ▼
             DETERMINISTIC VERIFICATION
                           │
         ┌─────────────────┼──────────────────┐
         ▼                 ▼                  ▼
       Tests            Security          Browser/E2E
         │                 │                  │
         └─────────────────┼──────────────────┘
                           ▼
                  INDEPENDENT REVIEW
                           │
                           ▼
                     CONVERGENCE
                           │
                           ▼
                    HUMAN APPROVAL
                           │
                           ▼
                   ACCEPTED CHANGE
                           │
                           ▼
               INDEX + HANDOFF REFRESH
```

The core principle is:

> **Skills define procedure. Spec Kit defines intent. RAPTOR defines navigable context. Source and tests define truth. MCP exposes deterministic capabilities. LangGraph makes retrieval and gates explicit. Ollama supplies intelligence. Zed Agent remains the sole engineer that coordinates the work. Humans retain irreversible authority.**

That architecture gives you something much more valuable than “an AI coding setup”: it gives every present and future Zed Agent session the same **engineering constitution, repository discovery system, source-of-truth hierarchy, procedural library, chain of command, evidence standards, verification gates, memory semantics and escalation rules**, regardless of which local folder or repository you open.