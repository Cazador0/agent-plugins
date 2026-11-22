# Agentic RAPTOR RAG for Zed Agent + Ollama + Spec Kit

## Executive summary

The strongest architecture for your environment is **not** “give Zed Agent a vector database and let it search the repository.” It is a **Spec-Driven Repository Intelligence layer** in which GitHub Spec Kit supplies the engineering lifecycle, RAPTOR supplies hierarchical knowledge organization, LangChain supplies retrieval/model abstractions, LangGraph supplies deterministic retrieval orchestration, Ollama supplies all inference and embeddings, and **native Zed Agent remains the only coding-agent harness**.

This builds directly on the repository-intelligence architecture developed in your earlier research: Zed Agent owns planning, editing, tools, permissions, review, and execution; the RAG layer is an MCP-accessible evidence service rather than a competing coding agent. fileciteturn0file0 The earlier Zed/Ollama blueprint also established the right global-vs-project split for `AGENTS.md`, skills, repository maps, model routing, and persistent engineering context. fileciteturn0file1

The important new insight is that **Spec Kit already contains an implicit hierarchy of engineering knowledge**. Its current detailed lifecycle is:

```text
constitution
     ↓
specify
     ↓
clarify
     ↓
plan
     ↓
checklist
     ↓
tasks
     ↓
analyze
     ↓
implement
     ↓
converge
     ↺ implement until converged
```

The shorter public framing remains Spec → Plan → Tasks → Implement, while clarify, checklist, analyze, constitution, and converge act as governance or quality layers around that core. citeturn19search6turn18search1 For Zed, current Spec Kit integration is skill-based: it installs `speckit-<command>/SKILL.md` under `.agents/skills` and exposes invocations such as `/speckit-specify`. citeturn18search0

RAPTOR contributes the missing repository-memory architecture. The paper recursively embeds, clusters, summarizes, and re-embeds information so retrieval can operate at different abstraction levels instead of only retrieving flat chunks. It also evaluates “collapsed-tree” retrieval, where nodes from all levels compete for a token budget. citeturn12view0turn12view1

For coding, I recommend going one step beyond a RAPTOR tree and building a **dual hierarchical DAG**:

```text
NORMATIVE / INTENT GRAPH                  OBSERVED / IMPLEMENTATION GRAPH

Constitution                              Repository
     │                                        │
Feature specification                    Subsystems
     │                                        │
Plan / decisions                         Modules / packages
     │                                        │
Contracts / data model                   Symbols / config / schemas
     │                                        │
Tasks / checklists                       Tests / runtime evidence
     │                                        │
     └──────── traceability edges ────────────┘
                     │
              Generated RAPTOR
             abstraction layers
                     │
       requirement ↔ code ↔ test ↔ decision
```

This separation is crucial. A specification answers **what should exist**; code answers **what currently exists**. Combining both into one undifferentiated vector corpus encourages a coding agent to confuse intended behavior with observed behavior.

The principal design rules are:

1. **Zed Agent remains the only outer agent.** LangGraph orchestrates retrieval, not software development. Zed Agent already owns repository tools, terminal access, profiles, skills, MCP integration, permissions, and review. citeturn23view0turn23view2
2. **Do not manually edit generated `/speckit-*` Zed skills.** Build a `zed-rag` Spec Kit **preset** that prepends retrieval instructions to every core command. Presets officially support `prepend`, `append`, `replace`, and `wrap`, and their effective commands are materialized into the currently active coding-agent integration. citeturn14view0turn14view1
3. **Use a Spec Kit extension only for new RAG commands/hooks**, such as `/speckit-rag-refresh` and `/speckit-rag-eval`; use the preset for augmenting existing commands. Spec Kit extensions support commands and before/after hooks around core phases. citeturn14view2
4. **A RAPTOR summary is a navigation artifact, never source truth.** Before Zed Agent edits code based on a generated abstraction, the RAG service must expand that node back into current source, tests, configuration, contracts, or Spec Kit artifacts.
5. **Retrieval policy must change with the active Spec Kit phase.** `/speckit-analyze`, for example, should remain a consistency analysis of `spec.md`, `plan.md`, `tasks.md`, and constitution rather than becoming a code review; current Spec Kit deliberately defines it as read-only. Code-vs-intent verification belongs primarily to `/speckit-converge`. citeturn20search1turn19search0
6. **Use Ollama locally for embeddings, classification, repeated summarization, and sensitive repositories.** Escalate difficult implementation, architecture, or independent QA to Ollama Cloud only when repository policy permits it. Ollama recommends at least 64K context for coding/agent workloads when local memory supports it. citeturn5view3

### Assumptions

This report assumes macOS/Linux-style paths; Windows can use equivalent locations. It assumes Python for the RAG service because LangChain/LangGraph support is mature there, while the application repositories themselves may use any language. Exact Ollama model assignments are evaluation candidates rather than permanent rankings. It also assumes **native Zed Agent is the canonical harness**; the requested OpenCode configuration is included only as an optional interoperability appendix because Zed Terminal Threads do not inherit Zed Agent skills, profiles, permissions, or MCP configuration. citeturn23view1

## Spec Kit as the engineering knowledge backbone

### What `.specify` actually is

Current Spec Kit separates **control infrastructure** from **feature artifacts**. Feature specifications normally live under `specs/<feature>/`, while `.specify/` contains project-level state, scripts, templates, governance, integrations, extensions, presets, and the pointer to the active feature. `/speckit-specify` writes the selected feature directory into `.specify/feature.json`, allowing later phases to locate the active feature independent of the Git branch name. citeturn20search2turn18search4

A current project should be conceptually treated like this:

```text
repo/
├── AGENTS.md
│
├── .agents/
│   └── skills/
│       ├── speckit-constitution/SKILL.md
│       ├── speckit-specify/SKILL.md
│       ├── speckit-clarify/SKILL.md
│       ├── speckit-plan/SKILL.md
│       ├── speckit-checklist/SKILL.md
│       ├── speckit-tasks/SKILL.md
│       ├── speckit-analyze/SKILL.md
│       ├── speckit-implement/SKILL.md
│       └── speckit-converge/SKILL.md
│
├── .specify/
│   ├── feature.json
│   ├── integration.json
│   ├── memory/
│   │   └── constitution.md
│   ├── scripts/
│   │   ├── bash/
│   │   ├── powershell/
│   │   └── python/
│   ├── templates/
│   │   └── overrides/
│   ├── presets/
│   │   └── zed-rag/
│   ├── extensions/
│   └── extensions.yml
│
└── specs/
    └── 001-example-feature/
        ├── spec.md
        ├── plan.md
        ├── research.md
        ├── data-model.md
        ├── contracts/
        ├── checklists/
        └── tasks.md
```

The exact optional files depend on the phase and installed extensions, but `spec.md`, `plan.md`, `tasks.md`, constitution, and related design artifacts are the core material consumed by later commands. `/speckit-implement`, for example, explicitly reads `tasks.md` and `plan.md` and, when present, `data-model.md`, `contracts/`, `research.md`, and the constitution. citeturn20search3

### The phases and what RAG should improve

| Zed invocation | Native Spec Kit responsibility | RAG enhancement |
|---|---|---|
| `/speckit-constitution` | Establish governing project principles | Retrieve verified repository conventions, CI rules, security boundaries, ADR patterns |
| `/speckit-specify` | Convert user intent into technology-agnostic requirements | Retrieve product/domain terminology, related specs, existing behavior constraints |
| `/speckit-clarify` | Resolve ambiguity in `spec.md` | Retrieve conflicting requirements and cross-feature assumptions before asking questions |
| `/speckit-plan` | Build technical implementation plan | Retrieve architecture, APIs, schemas, dependencies, relevant symbols, ADRs |
| `/speckit-checklist` | Test quality/completeness of requirements | Retrieve relevant requirements only; do **not** test implementation |
| `/speckit-tasks` | Produce dependency-ordered actionable tasks | Retrieve source topology, tests, concrete paths, contracts and dependencies |
| `/speckit-analyze` | Read-only consistency check of spec/plan/tasks | Search normative artifact graph only; preserve read-only semantics |
| `/speckit-implement` | Execute tasks | Retrieve exact source/tests/contracts; expand all summary hits to authoritative leaves |
| `/speckit-converge` | Compare current implementation against intent and append missing work | Retrieve both normative and observed graphs; trace requirements to source/tests |

The distinctions in that table are not cosmetic. Current `/speckit-checklist` explicitly describes checklists as “unit tests for requirements writing,” rather than implementation verification. citeturn19search4 `/speckit-analyze` is explicitly non-destructive and looks for inconsistency, duplication, ambiguity, and underspecification across `spec.md`, `plan.md`, and `tasks.md`. citeturn20search1 `/speckit-converge`, by contrast, evaluates the current codebase against intent, can classify missing/partial/contradictory work, and only appends remediation tasks rather than editing code itself. citeturn19search0

That separation should survive your RAG enhancement.

### Why presets are the correct integration mechanism

Spec Kit now has a formal resolution stack:

```text
highest precedence

.specify/templates/overrides/
        ↓
installed presets, ordered by priority
        ↓
installed extensions
        ↓
Spec Kit core

lowest precedence
```

Presets can compose command/template content using `prepend`, `append`, `wrap`, or complete replacement. This gives you a supported way to inject RAG context into every `/speckit-*` skill **without forking or hand-editing Spec Kit-generated Zed skills**. citeturn14view0turn18search5

This is much safer than modifying:

```text
.agents/skills/speckit-plan/SKILL.md
```

by hand. Integration upgrades are manifest-aware and detect locally edited managed files; keeping your customization in a separate preset preserves a clean upgrade path. citeturn20search0

### What public extensions teach us

Two community projects illustrate useful ideas, but I would borrow their architecture rather than install them blindly.

`spec-kit-skills` introduces cross-feature registries, reverse engineering of existing software, project-wide context, and a “file over memory” philosophy; its `smart-sdd` layer explicitly tries to make one feature aware of entities and contracts established by other features. citeturn22search0 This is almost exactly the gap your RAG hierarchy should solve automatically.

`spec-kit-agent-assign` routes tasks to specialized subagents and argues that one flat implementation context becomes inefficient on larger task lists. citeturn22search1 Its current implementation is Claude-oriented, so it is **not** a drop-in fit for a Zed-only architecture. The transferable lesson is task-level context isolation and specialization. In your design, Zed profiles plus retrieval policies should supply that specialization without replacing Zed Agent.

Spec Kit itself warns that most community extensions and presets are independently maintained and are not audited or endorsed by the Spec Kit maintainers; catalog discovery and installation permissions should therefore be treated as supply-chain boundaries. citeturn14view1turn14view2

## RAPTOR mapped to Spec-Driven Development

RAPTOR recursively clusters semantically related chunks, summarizes those clusters, embeds the summaries, and repeats the process to create multiple levels of abstraction. Its design explicitly allows retrieval at varying levels of detail. citeturn12view0 The paper also contrasts hierarchical traversal with collapsed-tree retrieval, where nodes from all levels are ranked together until the context budget is reached. citeturn12view1

For coding agents, **do not copy RAPTOR's prose-oriented chunk strategy literally**. Software has structural boundaries that matter more than arbitrary token counts. The leaf should normally be a requirement, acceptance criterion, function, class, interface, test case, configuration section, schema definition, ADR section, or diff hunk.

### The RAPTOR-SDD dual hierarchy

```mermaid
flowchart TB
    subgraph N["Normative / Intent Hierarchy"]
        C["Constitution"]
        S["Feature / Product Summaries"]
        R["Requirements + User Stories + SC"]
        P["Plan / Decisions / Contracts"]
        T["Tasks + Requirements Checklists"]

        C --> S
        S --> R
        R --> P
        P --> T
    end

    subgraph O["Observed / Implementation Hierarchy"]
        REPO["Repository Summary"]
        SYS["Subsystem Summaries"]
        MOD["Package / Module Summaries"]
        SYM["Functions / Classes / APIs"]
        TEST["Tests / Config / Schemas"]

        REPO --> SYS
        SYS --> MOD
        MOD --> SYM
        MOD --> TEST
    end

    R -. "implemented-by" .-> SYM
    R -. "verified-by" .-> TEST
    P -. "realized-by" .-> MOD
    T -. "touches" .-> SYM
    C -. "constrains" .-> P

    SYM --> E["Exact Current Evidence"]
    TEST --> E
    T --> E
```

This should technically be stored as a DAG, not a strict tree. RAPTOR's soft-clustering philosophy already supports the idea that one source unit may belong to more than one semantic concern. citeturn12view0 In software, a single function may simultaneously participate in authentication, persistence, observability, and an API contract.

### Phase-aware retrieval policy

The optimal retrieval corpus changes depending on the active Spec Kit command:

| Phase | High-priority retrieval | Deliberately suppress |
|---|---|---|
| Constitution | Existing policy, CI, ADRs, security conventions | Feature implementation trivia |
| Specify | Product docs, related specs, glossary, existing user-visible behavior | Premature technical design |
| Clarify | Active spec, neighboring requirements, terminology conflicts | Large source dumps |
| Plan | Spec + constitution + architecture + manifests + APIs + source topology + ADRs | Unrelated implementation |
| Checklist | Spec/plan requirement language | Implementation correctness |
| Tasks | Spec + plan + contracts + source paths + test layout | Historical noise |
| Analyze | Constitution + spec + plan + tasks | **Current implementation**, unless the core command changes semantics |
| Implement | Task + requirement + exact code + callers + tests + interfaces | Unexpanded generated summaries |
| Converge | Full intent graph + exact current code/tests | Old history unless needed to explain a gap |

This gives the RAG service enough information to answer the question without changing what the underlying Spec Kit phase means.

### The traceability object

Every leaf and generated parent should contain provenance:

```json
{
  "node_id": "requirement:001-auth:FR-004",
  "repo_id": "sha256:...",
  "snapshot_id": "3ac81e2+dirty:41dd...",
  "feature": "specs/001-auth",
  "graph": "normative",
  "artifact_type": "functional_requirement",
  "phase": "specify",

  "path": "specs/001-auth/spec.md",
  "start_line": 83,
  "end_line": 86,

  "authority": "reviewed_intent",
  "content_hash": "sha256:...",

  "relationships": [
    {
      "type": "implemented_by",
      "target": "symbol:src/auth/session.ts:validateSession"
    },
    {
      "type": "verified_by",
      "target": "test:tests/auth/session.test.ts:rejectExpired"
    }
  ]
}
```

A generated parent gets different authority:

```json
{
  "node_id": "summary:auth-session:l2",
  "graph": "observed",
  "node_type": "raptor_summary",
  "level": 2,
  "authority": "generated_navigation",

  "children": [
    "symbol:src/auth/session.ts:validateSession",
    "symbol:src/auth/token.ts:verifyRefreshToken",
    "test:tests/auth/session.test.ts:rejectExpired"
  ],

  "git_head": "3ac81e2",
  "summary_model": "qwen3.5:9b",
  "embedding_model": "qwen3-embedding:4b",
  "content_hash": "sha256:..."
}
```

The rule enforced by LangGraph should be:

```text
generated_summary selected
        ↓
Is this context being used only for orientation?
        │
   yes ─┴─→ may return summary
        │ no
        ↓
expand parent IDs
        ↓
retrieve current authoritative leaves
        ↓
validate Git/snapshot freshness
        ↓
return both abstraction + exact evidence
```

This explicitly addresses the risk of generated summaries becoming self-reinforcing “facts.”

## LangChain, LangGraph, retrieval stores, and Ollama

### Recommended runtime topology

```mermaid
flowchart LR
    USER["Developer"] --> ZA["Native Zed Agent"]

    ZA --> SPECKIT["/speckit-* Zed Skills"]
    ZA --> ZTOOLS["Zed Tools / LSP / Terminal"]
    ZA --> MCP["repo-rag MCP"]

    SPECKIT --> MCP

    MCP --> LG["LangGraph"]
    LG --> ROUTE["Phase + Intent Router"]

    ROUTE --> SPEC["Spec Kit Retriever"]
    ROUTE --> LEX["Lexical / Exact"]
    ROUTE --> SEM["Dense Semantic"]
    ROUTE --> RAP["RAPTOR Hierarchy"]
    ROUTE --> GIT["Git / History"]
    ROUTE --> MEM["Accepted Memory"]

    SPEC --> FUSE["Rank Fusion"]
    LEX --> FUSE
    SEM --> FUSE
    RAP --> FUSE
    GIT --> FUSE
    MEM --> FUSE

    FUSE --> VALIDATE["Evidence Validator"]
    VALIDATE --> EXPAND["Summary → Leaf Expansion"]
    EXPAND --> PACK["Phase-Aware Token Pack"]
    PACK --> ZA

    LG --> LC["LangChain"]
    LC --> OLLAMA["Ollama"]
    OLLAMA --> LOCAL["Local"]
    OLLAMA --> CLOUD["Cloud when allowed"]

    LC --> STORE["Retrieval Store"]
```

LangChain's current retrieval architecture deliberately separates documents, splitters, embeddings, vector stores, and retrievers, and its official Ollama integrations provide both `ChatOllama` and `OllamaEmbeddings`. citeturn10view0turn10view1turn10view2 LangGraph adds explicit state, nodes, conditional routing, persistence, and cross-thread stores—appropriate for retrieval validation and retries rather than autonomous software editing. citeturn9search13turn10view3

### Install the RAG service

```bash
mkdir -p ~/.local/share/zed-rag
cd ~/.local/share/zed-rag

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip

pip install \
  langchain \
  langgraph \
  langchain-ollama \
  langchain-qdrant \
  qdrant-client \
  pydantic \
  numpy \
  scikit-learn \
  umap-learn \
  watchfiles
```

Pin the versions that pass your own integration test suite once the implementation stabilizes.

### Local Ollama foundation

I would start with:

```bash
# Repository embeddings
ollama pull qwen3-embedding:4b

# Fast routing, summarization and retrieval validation
ollama pull qwen3.5:9b

# Stronger local architectural summaries / coding when hardware permits
ollama pull qwen3.5:27b
```

Ollama's Qwen3 Embedding family is available in 0.6B, 4B, and 8B sizes and is positioned for multilingual text and code retrieval. citeturn16search2

For agentic work, configure local Ollama around a 64K starting context when hardware permits:

```bash
OLLAMA_CONTEXT_LENGTH=65536 ollama serve
```

Ollama explicitly recommends at least 64K context for coding and agent workloads and notes that larger context substantially increases memory requirements. citeturn5view3

### Embedding candidates

| Model | Footprint / role | My recommendation |
|---|---|---|
| `qwen3-embedding:0.6b` | Fast, lightweight code/text retrieval | Laptop / very frequent indexing |
| `qwen3-embedding:4b` | Mid-sized code/text embedding | **Default** |
| `qwen3-embedding:8b` | Largest Qwen3 embedding variant | Benchmark for maximum retrieval quality |
| `embeddinggemma` | ~300M, compact general embedding | Very constrained local environment |
| `embeddinggemma-2` family | New multimodal/code-aware family | Experimental candidate for diagrams/UI assets |

Ollama describes Qwen3 Embedding as a code-capable embedding family. citeturn16search2 The older EmbeddingGemma is a compact 300M model intended for local retrieval and includes code/technical material in its model description. citeturn16search0 Ollama's newly listed EmbeddingGemma 2 adds multimodal embedding capability and code improvements, but because it is extremely new as of this research date, I would treat it as an evaluation candidate rather than changing your default index immediately. citeturn16search3

Always use the same embedding model/version/dimension configuration for both index creation and query embedding.

### Retrieval-store decision

| Store | Strength | Operational cost | Best use here |
|---|---|---:|---|
| **LanceDB** | Embedded; vector + full-text + hybrid; RRF reranking | Low | **Best single-user local default** |
| **Qdrant** | Mature filtered vector search; dense+sparse hybrid; RRF | Medium | Best when many/large repos justify a retrieval service |
| **Chroma** | Easy local setup; dense/sparse/hybrid/full-text support | Low–medium | Fast RAG prototype |
| **pgvector** | Vectors alongside relational data, ACID and SQL joins | Medium/high | Use when you already operate PostgreSQL |
| **SQLite FTS5 + exact vectors** | Tiny, transparent, BM25 built in | Very low | Minimal local prototype/small repositories |

LanceDB currently exposes vector, full-text and hybrid query builders, with hybrid results supporting RRF reranking. citeturn17search3 Qdrant explicitly supports dense+sparse hybrid retrieval and reciprocal-rank fusion. citeturn15search12turn15search6 Chroma's current documentation describes dense, sparse, hybrid, full-text, regex and metadata retrieval, including code-search use cases. citeturn17search1 pgvector provides exact and approximate nearest-neighbor search, HNSW/IVFFlat indexes, filtering, and normal PostgreSQL capabilities. citeturn15search1 SQLite FTS5 includes built-in BM25 ranking. citeturn16search4

For **one developer, many local workspaces**, my preferred path is:

```text
Phase A: LanceDB
        ↓
Does your index/query workload become operationally large?
        ↓
       yes
        ↓
Qdrant local service
```

Keep the storage layer behind your own `RepositoryStore` interface so migration is not coupled to Zed or LangGraph.

### Coding-specific chunking

Do not begin with “500 tokens, 100 overlap.” Begin with **semantic boundaries**.

| Source type | Leaf node |
|---|---|
| `spec.md` | One user story, FR, SC, acceptance scenario, assumption |
| `plan.md` | One technical decision, architectural boundary, constraint |
| `tasks.md` | One task |
| Checklists | One checklist criterion |
| ADR | Context / decision / consequences section |
| Source code | Function, method, class, interface, type, module-level declaration |
| Tests | Test case, fixture, suite |
| OpenAPI | Operation or schema |
| SQL | Table/view/function/migration statement |
| YAML/TOML/JSON | Logical object subtree |
| CI | Job or meaningful step group |
| Git | Commit or changed hunk attached to surrounding symbol |
| Markdown docs | Heading-bounded section |

Only split a structural node when it exceeds a practical model/indexing threshold, and preserve the parent identifier.

### The LangChain model layer

```python
# ~/.local/share/zed-rag/zed_rag/models.py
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

router_llm = ChatOllama(
    model=ROUTER_MODEL,
    base_url=OLLAMA_BASE_URL,
    temperature=0,
)

summary_llm = ChatOllama(
    model=SUMMARY_MODEL,
    base_url=OLLAMA_BASE_URL,
    temperature=0,
)
```

`ChatOllama` and `OllamaEmbeddings` are the official LangChain Ollama integration points. citeturn10view0turn10view1

### The LangGraph retrieval loop

The outer Zed Agent should **not** be reproduced inside this graph. This graph only answers:

> “What evidence should Zed Agent receive for this phase and task?”

```python
# ~/.local/share/zed-rag/zed_rag/graph.py
from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import StateGraph, START, END


Phase = Literal[
    "constitution",
    "specify",
    "clarify",
    "plan",
    "checklist",
    "tasks",
    "analyze",
    "implement",
    "converge",
    "general",
]


class RagState(TypedDict, total=False):
    repo_root: str
    git_head: str
    dirty_hash: str

    phase: Phase
    query: str
    feature_dir: str | None

    attempt: int

    artifact_hits: list[dict]
    exact_hits: list[dict]
    semantic_hits: list[dict]
    raptor_hits: list[dict]
    history_hits: list[dict]
    memory_hits: list[dict]

    fused_hits: list[dict]
    evidence: list[dict]

    sufficient: bool
    context_pack: str


def classify(state: RagState) -> dict:
    """
    Determine the Spec Kit phase from explicit input first.
    Do not infer a different phase when the caller supplied one.
    """
    return {
        "phase": state.get("phase", "general"),
        "attempt": state.get("attempt", 0),
    }


def retrieve(state: RagState) -> dict:
    policy = retrieval_policy_for_phase(state["phase"])

    return {
        "artifact_hits": artifact_search(state, policy),
        "exact_hits": exact_code_search(state, policy),
        "semantic_hits": dense_search(state, policy),
        "raptor_hits": collapsed_raptor_search(state, policy),
        "history_hits": history_search(state, policy),
        "memory_hits": memory_search(state, policy),
    }


def fuse(state: RagState) -> dict:
    return {
        "fused_hits": reciprocal_rank_fusion(
            state.get("artifact_hits", []),
            state.get("exact_hits", []),
            state.get("semantic_hits", []),
            state.get("raptor_hits", []),
            state.get("history_hits", []),
            state.get("memory_hits", []),
        )
    }


def validate(state: RagState) -> dict:
    return {
        "sufficient": phase_evidence_is_sufficient(
            phase=state["phase"],
            git_head=state["git_head"],
            hits=state["fused_hits"],
        )
    }


def rewrite(state: RagState) -> dict:
    return {
        "attempt": state["attempt"] + 1,
        "query": deterministic_query_expansion(state),
    }


def expand(state: RagState) -> dict:
    """
    Any generated node that can affect a coding decision is expanded
    into current source/artifact children before being returned.
    """
    return {
        "evidence": expand_to_authoritative_leaves(
            state["fused_hits"],
            git_head=state["git_head"],
            phase=state["phase"],
        )
    }


def pack(state: RagState) -> dict:
    return {
        "context_pack": build_phase_aware_context_pack(
            state["phase"],
            state["evidence"],
        )
    }


def route_validation(state: RagState) -> str:
    if state["sufficient"]:
        return "expand"

    if state["attempt"] < 2:
        return "rewrite"

    return "expand"


graph = StateGraph(RagState)

graph.add_node("classify", classify)
graph.add_node("retrieve", retrieve)
graph.add_node("fuse", fuse)
graph.add_node("validate", validate)
graph.add_node("rewrite", rewrite)
graph.add_node("expand", expand)
graph.add_node("pack", pack)

graph.add_edge(START, "classify")
graph.add_edge("classify", "retrieve")
graph.add_edge("retrieve", "fuse")
graph.add_edge("fuse", "validate")

graph.add_conditional_edges(
    "validate",
    route_validation,
    {
        "expand": "expand",
        "rewrite": "rewrite",
    },
)

graph.add_edge("rewrite", "retrieve")
graph.add_edge("expand", "pack")
graph.add_edge("pack", END)

rag_graph = graph.compile()
```

LangGraph's recommended mental model—explicit nodes operating over shared state, keeping raw state rather than prompt-formatted strings—is well suited to this retrieval pipeline. citeturn9search13 Its checkpointers can retain workflow state while stores provide longer-lived memory across threads. citeturn10view3

### Rank fusion

```python
def reciprocal_rank_fusion(
    *rankings: list[dict],
    k: int = 60,
) -> list[dict]:
    by_id: dict[str, dict] = {}

    for ranking in rankings:
        for rank, hit in enumerate(ranking, start=1):
            node_id = hit["node_id"]

            entry = by_id.setdefault(
                node_id,
                {**hit, "rrf_score": 0.0},
            )

            entry["rrf_score"] += 1.0 / (k + rank)

    return sorted(
        by_id.values(),
        key=lambda item: item["rrf_score"],
        reverse=True,
    )
```

RRF is particularly appropriate here because lexical/BM25 scores and dense cosine scores do not live on comparable numeric scales; Qdrant's hybrid-search documentation describes this exact motivation. citeturn15search6

### Snapshot and cache identity

Index data by:

```text
repository canonical path
+ worktree identity
+ Git HEAD
+ dirty-file content hashes
+ chunk schema version
+ embedding model ID
+ embedding dimensions
+ summary model ID
+ summary prompt version
```

Embedding-cache key:

```text
sha256(
    embedding_model_id
    + embedding_dimensions
    + normalization_version
    + chunk_content
)
```

Generated-parent cache key:

```text
sha256(
    summary_model_id
    + summary_prompt_version
    + sorted(child_content_hashes)
)
```

That means editing one function requires re-embedding that function and regenerating only its affected ancestors—not rebuilding the entire repository tree.

## Zed Agent and Spec Kit implementation pack

### Global Zed `AGENTS.md`

Place at:

```text
~/.config/zed/AGENTS.md
```

Zed treats personal instructions as global Agent context, while project instructions can add or override repository-specific rules. citeturn4search18

```markdown
# Zed Agent + Spec Kit + Repository RAG Policy

## Harness

Native Zed Agent is the engineering agent.

Use Ollama-configured models only.

The repo-rag MCP service performs retrieval and evidence packaging.
It is not an independent coding agent and must not modify application code.

## Repository orientation

At the first substantive task in an unfamiliar repository:

1. Identify the active worktree and Git state.
2. Read applicable project instructions.
3. Detect whether `.specify/` exists.
4. Determine the active Spec Kit feature when relevant.
5. Use repo-rag before making non-trivial repository assumptions.
6. Confirm the index snapshot matches current Git HEAD and dirty files.

## Source authority

Distinguish:

- INTENT: constitution, specification, accepted architecture/contracts
- CURRENT BEHAVIOR: source, tests, schemas, manifests, runtime evidence
- HISTORY: Git and prior decisions
- GENERATED CONTEXT: RAG summaries and memory

Generated context is never authoritative by itself.

Before modifying code based on a generated RAG summary,
expand the summary into current source/test/contract evidence.

## Spec Kit

Respect the semantic boundary of each /speckit-* phase.

- specify: WHAT and WHY, not implementation design
- clarify: resolve material requirement ambiguity
- plan: technical approach
- checklist: requirements-quality review
- tasks: dependency-ordered implementation work
- analyze: read-only artifact consistency
- implement: execute tasks with exact source evidence
- converge: compare current implementation to intent

Never use RAG to silently change a core phase's responsibility.

## Coding workflow

For material changes:

plan
→ retrieve authoritative evidence
→ implement minimal coherent diff
→ run focused tests
→ run broader required checks
→ inspect diagnostics and Git diff
→ independent review
→ human approval where required

Never report a command as passed unless it actually ran.

## Security

Never read into model context or RAG storage:

- SSH private keys
- .env secrets
- access tokens
- API keys
- signing keys
- private certificates
- production credentials

Cloud inference is permitted only when repository policy allows it.

Require confirmation for:
- SSH/network access
- dependency installation
- Git push
- destructive filesystem operations
- production data access
- deployment

## Memory

Conversation history is not repository truth.

Durable facts belong in reviewed source, tests, specs, ADRs,
architecture documents, or explicit evidence-backed handoffs.
```

### Global RAG skill

Place at:

```text
~/.agents/skills/repo-rag-context/SKILL.md
```

Zed discovers global skills from `~/.agents/skills/`; project-local skills are discovered under the worktree's `.agents/skills/`, and a project skill of the same name wins in a trusted worktree. citeturn5view0

```markdown
---
name: repo-rag-context
description: Retrieve phase-aware, source-grounded repository context before a non-trivial coding or Spec Kit task.
---

# Repository RAG Context

Determine:

- active repository/worktree,
- current Git HEAD,
- dirty state,
- active Spec Kit feature if applicable,
- active Spec Kit phase.

Invoke the repo-rag MCP service with the smallest useful query.

For orientation:
- prefer architecture summaries.

For implementation:
- require exact source and tests.

For /speckit-analyze:
- retrieve constitution, spec, plan and tasks only.
- do not turn analyze into implementation review.

For /speckit-converge:
- retrieve intent plus current source/tests.

When a retrieved node has authority `generated_navigation`,
expand it before relying on it for a code-changing decision.

Report:
- evidence paths,
- relevant symbols,
- applicable requirements,
- uncertainty,
- index freshness.
```

### Your `zed-rag` Spec Kit preset

This is the most important integration piece.

Create:

```text
~/.config/spec-kit/presets/zed-rag/
├── preset.yml
└── commands/
    ├── constitution.md
    ├── specify.md
    ├── clarify.md
    ├── plan.md
    ├── checklist.md
    ├── tasks.md
    ├── analyze.md
    ├── implement.md
    └── converge.md
```

`preset.yml`:

```yaml
schema_version: "1.0"

preset:
  id: "zed-rag"
  name: "Zed Agent RAPTOR RAG"
  version: "1.0.0"
  description: "Adds phase-aware repository RAG to every core Spec Kit command."
  author: "local"
  license: "MIT"

requires:
  speckit_version: ">=0.8.5"

provides:
  templates:

    - type: "command"
      name: "speckit.constitution"
      file: "commands/constitution.md"
      description: "Add governance retrieval before constitution."
      strategy: "prepend"

    - type: "command"
      name: "speckit.specify"
      file: "commands/specify.md"
      description: "Add intent-oriented retrieval before specify."
      strategy: "prepend"

    - type: "command"
      name: "speckit.clarify"
      file: "commands/clarify.md"
      description: "Add ambiguity retrieval before clarify."
      strategy: "prepend"

    - type: "command"
      name: "speckit.plan"
      file: "commands/plan.md"
      description: "Add architecture retrieval before plan."
      strategy: "prepend"

    - type: "command"
      name: "speckit.checklist"
      file: "commands/checklist.md"
      description: "Add requirements context before checklist."
      strategy: "prepend"

    - type: "command"
      name: "speckit.tasks"
      file: "commands/tasks.md"
      description: "Add source-topology retrieval before tasks."
      strategy: "prepend"

    - type: "command"
      name: "speckit.analyze"
      file: "commands/analyze.md"
      description: "Add normative artifact retrieval before analysis."
      strategy: "prepend"

    - type: "command"
      name: "speckit.implement"
      file: "commands/implement.md"
      description: "Add source-grounded retrieval before implementation."
      strategy: "prepend"

    - type: "command"
      name: "speckit.converge"
      file: "commands/converge.md"
      description: "Add intent-versus-code retrieval before convergence."
      strategy: "prepend"
```

The scaffold format and supported composition strategies come directly from Spec Kit's official preset scaffold. citeturn14view0

Use this helper to generate the wrappers:

```bash
#!/usr/bin/env bash
set -euo pipefail

ROOT="${HOME}/.config/spec-kit/presets/zed-rag/commands"
mkdir -p "$ROOT"

write_wrapper() {
  local phase="$1"
  local policy="$2"

  cat > "${ROOT}/${phase}.md" <<EOF
# Zed RAPTOR RAG preamble

Before executing the core Spec Kit command:

1. Invoke the \`repo-rag\` MCP tool \`speckit_context\`.
2. Pass:
   - phase: "${phase}"
   - active repository/worktree
   - active feature when available
   - the user's current objective
3. Apply this retrieval policy:
   ${policy}
4. Verify the returned snapshot matches current Git state.
5. Treat generated summaries as navigation aids.
6. Expand generated summaries into authoritative evidence before
   any code-changing or normative decision.
7. Then continue with the original Spec Kit command unchanged.

Do not let RAG change the semantic responsibility of this phase.
EOF
}

write_wrapper constitution \
  "Retrieve governance, CI, ADR and established engineering conventions."

write_wrapper specify \
  "Prioritize product/domain intent, related specifications and existing externally observable constraints; avoid premature implementation design."

write_wrapper clarify \
  "Retrieve active requirements, terminology and neighboring requirements that expose ambiguity."

write_wrapper plan \
  "Retrieve specification, constitution, architecture, manifests, APIs, schemas, dependencies and relevant current implementation."

write_wrapper checklist \
  "Retrieve requirements and plan context only; evaluate requirement quality rather than implementation."

write_wrapper tasks \
  "Retrieve spec, plan, contracts, source topology, test layout and concrete file paths."

write_wrapper analyze \
  "Retrieve constitution, spec, plan and tasks only; preserve the core command's read-only cross-artifact semantics."

write_wrapper implement \
  "Retrieve the active task, traced requirements, exact current source, interfaces, callers and tests. Require source expansion for generated summaries."

write_wrapper converge \
  "Retrieve constitution, spec, plan, tasks plus exact current source/tests to compare observed implementation against intent."

echo "Created RAG wrappers in: $ROOT"
```

Then install the preset inside a Spec Kit repository:

```bash
specify preset add zed-rag \
  --dev "$HOME/.config/spec-kit/presets/zed-rag" \
  --priority 1
```

Because Zed is a supported skills integration, preset command composition is materialized into the active Zed integration's `speckit-*` skills. citeturn14view1turn18search0

Inspect the resolution:

```bash
specify preset list
specify preset resolve speckit.specify
specify preset resolve speckit.implement
```

### MCP tool contract

Do **not** expose Qdrant/LanceDB raw administration to the model.

Expose a narrow service:

```json
{
  "server": "repo-rag",
  "tools": {
    "speckit_context": {
      "description": "Return phase-aware evidence for a Spec Kit operation.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "root": { "type": "string" },
          "phase": {
            "enum": [
              "constitution",
              "specify",
              "clarify",
              "plan",
              "checklist",
              "tasks",
              "analyze",
              "implement",
              "converge"
            ]
          },
          "feature_dir": {
            "type": ["string", "null"]
          },
          "query": {
            "type": "string"
          },
          "max_tokens": {
            "type": "integer",
            "minimum": 1000,
            "maximum": 128000
          }
        },
        "required": ["root", "phase", "query"]
      }
    },

    "repo_search": {
      "description": "Hybrid exact + semantic + RAPTOR repository search.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "root": { "type": "string" },
          "query": { "type": "string" },
          "paths": {
            "type": "array",
            "items": { "type": "string" }
          },
          "max_tokens": { "type": "integer" }
        },
        "required": ["root", "query"]
      }
    },

    "symbol_context": {
      "description": "Return declaration, references, contracts and tests for a symbol.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "root": { "type": "string" },
          "symbol": { "type": "string" },
          "include_tests": { "type": "boolean" },
          "include_history": { "type": "boolean" }
        },
        "required": ["root", "symbol"]
      }
    },

    "expand_evidence": {
      "description": "Expand generated RAPTOR nodes into current authoritative leaves.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "root": { "type": "string" },
          "node_ids": {
            "type": "array",
            "items": { "type": "string" }
          }
        },
        "required": ["root", "node_ids"]
      }
    },

    "refresh_index": {
      "description": "Refresh changed repository content in the local RAG cache.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "root": { "type": "string" },
          "mode": {
            "enum": ["changed", "full"]
          }
        },
        "required": ["root", "mode"]
      }
    }
  }
}
```

Zed Agent can consume MCP tools directly, and Zed permissions identify MCP actions using `mcp:<server>:<tool_name>`. citeturn23view0turn23view2

### Zed tool permissions

Merge into `~/.config/zed/settings.json`:

```json
{
  "agent": {
    "tool_permissions": {
      "default": "confirm",
      "tools": {
        "mcp:repo-rag:speckit_context": {
          "default": "allow"
        },
        "mcp:repo-rag:repo_search": {
          "default": "allow"
        },
        "mcp:repo-rag:symbol_context": {
          "default": "allow"
        },
        "mcp:repo-rag:expand_evidence": {
          "default": "allow"
        },
        "mcp:repo-rag:refresh_index": {
          "default": "confirm"
        },

        "terminal": {
          "default": "confirm",
          "always_allow": [
            { "pattern": "^git\\s+(status|diff|log|show|branch)\\b" },
            { "pattern": "^rg\\b" }
          ],
          "always_confirm": [
            { "pattern": "^ssh\\b" },
            { "pattern": "^git\\s+push\\b" },
            { "pattern": "^sudo\\b" }
          ]
        },

        "edit_file": {
          "default": "confirm",
          "always_deny": [
            { "pattern": "(^|/)\\.env($|\\.)" },
            { "pattern": "(^|/)\\.ssh/" },
            { "pattern": "\\.(pem|key|p12|pfx)$" }
          ]
        }
      }
    }
  }
}
```

This follows Zed's current `agent.tool_permissions` format; Zed's documented precedence makes hardcoded protections and `always_deny` stronger than allow rules. citeturn23view2

### Zed Ollama settings

Merge separately with the existing settings object:

```json
{
  "language_models": {
    "ollama": {
      "api_url": "http://127.0.0.1:11434",
      "context_window": 65536
    }
  }
}
```

Do not equate model maximum context with the amount of repository material you should retrieve. The purpose of RAPTOR is to reduce irrelevant context, not find an excuse to fill a 1M-token prompt.

### Ollama routing manifest

This is your own RAG-service configuration, not an Ollama-native manifest:

```yaml
models:
  embeddings:
    primary: qwen3-embedding:4b
    lightweight: qwen3-embedding:0.6b
    quality_candidate: qwen3-embedding:8b

  local:
    router: qwen3.5:9b
    summarizer: qwen3.5:9b
    deep_summarizer: qwen3.5:27b
    engineering: qwen3.5:27b

  cloud:
    fast_agentic: glm-5.3-flash:cloud
    implementation: kimi-k2.7-code:cloud
    architecture: glm-5.3:cloud
    independent_qa: beam:cloud

routing:
  embed:
    model: qwen3-embedding:4b
    cloud_allowed: false

  query_classification:
    model: qwen3.5:9b
    cloud_allowed: false

  raptor_leaf_summary:
    model: qwen3.5:9b
    cloud_allowed: false

  raptor_subsystem_summary:
    default: qwen3.5:27b
    fallback: glm-5.3-flash:cloud

  difficult_implementation:
    model: kimi-k2.7-code:cloud

  architecture_escalation:
    model: glm-5.3:cloud

  independent_review:
    model: beam:cloud

privacy:
  default_cloud_allowed: false
  never_index_secrets: true
```

Current Ollama listings position GLM-5.3 Flash as an efficient agentic coding model with 1M context, GLM-5.3 as a high-end long-horizon coding model with 1M context, Kimi K2.7 Code as a coding-focused agentic model with 256K context, and Beam as a software-engineering/tool-use model with 1M context. citeturn21search3turn21search5turn22search2turn21search1 These role assignments are my recommended starting points, not a claim that one model is universally superior.

### Model-role cheat sheet

| Coding/RAG responsibility | First choice | Why |
|---|---|---|
| Embedding | `qwen3-embedding:4b` | Local, code-aware, reusable |
| RAG router | `qwen3.5:9b` | Cheap local structured reasoning |
| RAPTOR summaries | `qwen3.5:9b` | High-volume local generation |
| Deep cross-module summary | `qwen3.5:27b` | Stronger local reasoning |
| Cheap cloud escalation | `glm-5.3-flash:cloud` | Agentic coding + long context |
| Main cloud engineer | `kimi-k2.7-code:cloud` | Coding-focused long-horizon work |
| Architecture/security | `glm-5.3:cloud` | Difficult cross-system reasoning |
| Independent QA | `beam:cloud` | Separate model + software engineering/tool-use focus |

### Global Zed task

Project `.zed/tasks.json`, or adapt to your global Zed task configuration:

```json
[
  {
    "label": "RAG: Refresh changed repository context",
    "command": "zed-rag",
    "args": [
      "index",
      "--root",
      "$ZED_WORKTREE_ROOT",
      "--mode",
      "changed"
    ],
    "cwd": "$ZED_WORKTREE_ROOT",
    "reveal": "no_focus",
    "hide": "on_success"
  },
  {
    "label": "RAG: Index new Zed worktree",
    "command": "zed-rag",
    "args": [
      "index",
      "--root",
      "$ZED_WORKTREE_ROOT",
      "--mode",
      "changed"
    ],
    "cwd": "$ZED_WORKTREE_ROOT",
    "hooks": ["create_worktree"],
    "reveal": "no_focus",
    "hide": "on_success"
  }
]
```

Zed currently documents `create_worktree` as its task hook rather than a general native-Agent-session-start hook. citeturn4search15

### `terminal_init_command`

Because you explicitly asked for it, this can perform a RAG health check:

```json
{
  "agent": {
    "terminal_init_command": "$HOME/.local/bin/zed-rag doctor --root \"$PWD\""
  }
}
```

But this applies to **Terminal Threads only**. It does not run whenever you create a native Zed Agent thread. Terminal Threads also do not inherit Zed Agent profiles, permissions, skills, or MCP settings. citeturn23view1

Therefore, do not make `terminal_init_command` a prerequisite for your native Zed Agent architecture.

### About `opencode.jsonc`

For the architecture you requested, **you do not need an `opencode.jsonc`**. Native Zed Agent does not read it. OpenCode in a Terminal Thread owns a separate model, skill, permission, and MCP environment. citeturn23view1

Because you explicitly requested an OpenCode manifest, this is a compatibility-only example:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",

  "agent": {
    "plan": {
      "mode": "primary",
      "model": "ollama/qwen3.5:27b",
      "permission": {
        "edit": "deny",
        "bash": "deny"
      }
    },

    "build": {
      "mode": "primary",
      "model": "ollama/qwen3.5:27b",
      "permission": {
        "edit": "allow",
        "bash": "ask"
      }
    },

    "review": {
      "mode": "subagent",
      "model": "ollama/beam:cloud",
      "permission": {
        "edit": "deny",
        "bash": "deny"
      }
    }
  }
}
```

OpenCode's current configuration supports named agents with per-agent models and permissions, but this manifest is **not part of the canonical Zed Agent system**. citeturn13search7

## Migration, security, verification, and measurement

### Retrofitting existing Spec Kit repositories

Do not reinitialize every project blindly.

First upgrade the CLI:

```bash
specify self check
specify self upgrade --dry-run
specify self upgrade
```

Then, inside an existing Spec Kit project:

```bash
specify integration status
```

Install Zed when it has not yet been installed:

```bash
specify integration install zed
```

Or refresh an existing Zed integration:

```bash
specify integration upgrade zed
```

Make Zed the active integration if necessary:

```bash
specify integration use zed
```

Then install your RAG preset:

```bash
specify preset add zed-rag \
  --dev "$HOME/.config/spec-kit/presets/zed-rag" \
  --priority 1
```

Finally:

```bash
specify preset list
specify preset resolve speckit.implement

zed-rag index \
  --root "$PWD" \
  --mode changed
```

Spec Kit's current upgrade path is manifest-aware and preserves specifications, plans, tasks, constitution, source code, and Git history; its docs recommend integration upgrade over re-running `init` for routine updates. citeturn20search0

For very old projects without integration metadata, the documented recovery escape hatch is:

```bash
specify init \
  --here \
  --force \
  --integration zed
```

Commit or back up the repository first because that path is broader and lacks the same manifest-aware protection. citeturn20search0

### New projects

For a new project:

```bash
specify init my-project --integration zed

cd my-project

specify preset add zed-rag \
  --dev "$HOME/.config/spec-kit/presets/zed-rag" \
  --priority 1

zed-rag index --root "$PWD" --mode changed
```

Zed is now a first-class Spec Kit integration and receives its commands as `.agents/skills/speckit-<command>/SKILL.md`. citeturn18search0

### Find every current Spec Kit workspace

A safe discovery script:

```bash
#!/usr/bin/env bash
set -euo pipefail

SEARCH_ROOT="${1:-$HOME/Projects}"

find "$SEARCH_ROOT" \
  -type d \
  -name .specify \
  -prune \
  -print0 |
while IFS= read -r -d '' specify_dir; do
  repo="$(dirname "$specify_dir")"
  printf '%s\n' "$repo"
done
```

Use the output as the migration inventory rather than automatically modifying hundreds of repositories with an unreviewed script.

### Future-workspace architecture

The components separate cleanly:

```text
GLOBAL — install once
────────────────────────────────────────────
~/.config/zed/AGENTS.md
~/.agents/skills/repo-rag-context/
~/.local/share/zed-rag/
~/.local/bin/zed-rag
~/.local/bin/zed-rag-mcp
~/.config/spec-kit/presets/zed-rag/
Ollama models
Zed MCP configuration

PER SPEC-KIT REPOSITORY
────────────────────────────────────────────
.specify/
specs/
.agents/skills/speckit-*/
installed zed-rag preset metadata

OPTIONAL PER-REPO OVERRIDE
────────────────────────────────────────────
AGENTS.md
project-specific skills
RAG privacy/routing policy
```

The actual retrieval service should lazily identify and index any worktree supplied by Zed. You do **not** need a separate RAG installation for every repository.

### Secret filtering must happen before chunking

Do not rely on `.gitignore`.

Exclude at ingestion:

```text
.env
.env.*
**/.env
**/.env.*

**/.ssh/**
**/id_rsa
**/id_ed25519
**/*.pem
**/*.key
**/*.p12
**/*.pfx

**/.aws/credentials
**/.azure/**
**/.config/gcloud/**

**/.npmrc
**/.pypirc

node_modules/
.venv/
venv/
dist/
build/
target/
coverage/
.git/objects/
```

SSH private keys should never enter the retrieval corpus, embedding API, prompt context, telemetry, or persistent memory. `~/.ssh/config` should remain outside the index by default as well; the agent can receive a specific approved host alias only when an SSH task requires one. Do not disable host-key verification as an automation shortcut.

Zed's tool permissions should require confirmation for SSH and `git push` while denying edits to private keys and secret files. Current Zed permissions support explicit allow/deny/confirm precedence and MCP-specific tool policies. citeturn23view2

### Local/cloud privacy boundary

Use repository policy:

```yaml
# Example policy interpreted by your own RAG service.
# This is not a built-in Spec Kit file.

repository:
  sensitivity: private

models:
  local_allowed: true
  cloud_allowed: false

rag:
  index_source: true
  index_git_history: true
  index_generated_files: false

secrets:
  fail_closed: true
```

When cloud is disabled:

```text
embedding → local
classification → local
summarization → local
Zed Agent model → local
review → local
```

When cloud is explicitly permitted:

```text
embedding → still local
bulk summaries → preferably local
hard coding → cloud candidate
architecture → cloud candidate
QA → independent cloud candidate
```

Keeping embeddings local is valuable because indexing is high-volume, repeatedly reused, and often contains broad repository coverage.

### Engineering verification loop

The agentic RAG loop should not end when the retrieval call succeeds:

```mermaid
flowchart LR
    REQ["Requirement / Task"]
      --> PLAN["Plan"]

    PLAN --> RET["Retrieve Evidence"]

    RET --> IMPL["Implement"]
    IMPL --> TEST["Test / Type / Lint / Build"]

    TEST -->|failure| RET
    TEST -->|pass| REVIEW["Independent Review"]

    REVIEW -->|finding| RET
    REVIEW -->|clean| CONV["/speckit-converge"]

    CONV -->|tasks appended| IMPL
    CONV -->|converged| APPROVE["Human Approval / PR"]

    APPROVE --> INDEX["Incremental RAG Refresh"]
```

Current Spec Kit deliberately supports this convergence loop: after implementation, `/speckit-converge` can append remaining work to `tasks.md`, followed by another implementation pass until it reports convergence. citeturn19search1turn19search0

A coding prompt should therefore be evidence-driven:

```text
ROLE
Senior software engineer operating through native Zed Agent.

ACTIVE SPECKIT PHASE
implement

OBJECTIVE
Complete task T042.

RETRIEVAL CONTRACT
Before editing:
1. Retrieve T042.
2. Trace it to requirement(s).
3. Retrieve applicable plan/contracts.
4. Retrieve exact current implementation.
5. Retrieve relevant tests and callers.
6. Expand generated RAG summaries into source evidence.

IMPLEMENTATION
Make the smallest coherent change that satisfies the traced requirement.

VERIFICATION
Run:
- focused tests,
- relevant type/lint checks,
- broader suite when justified,
- final Git diff review.

EVIDENCE RULE
Never claim repository behavior from a generated summary alone.

OUTPUT
- requirement/task satisfied,
- files changed,
- tests actually executed,
- unresolved risk,
- recommended convergence/review action.
```

### Memory model

Separate memory deliberately:

| Memory | Lifetime | Correct storage |
|---|---|---|
| Active reasoning | One Zed thread | Zed conversation |
| Retrieval workflow | One request/thread | LangGraph checkpoint |
| Repository semantic map | Until source changes | RAPTOR index |
| Feature intent | Feature lifecycle | `specs/<feature>/` |
| Project governance | Long-term | Constitution + `AGENTS.md` |
| Engineering decisions | Long-term | ADRs |
| Handoff | Across sessions | Evidence-backed handoff record |
| Generated summaries | Disposable cache | RAG store |

LangGraph's checkpointer/store distinction maps naturally to the first two categories, but durable repository knowledge should remain reviewable Git artifacts rather than hidden model memory. citeturn10view3

### Handoff record

```yaml
type: engineering_handoff

repository: my-app
branch: feature/session-hardening
as_of_git_head: 3ac81e2

speckit:
  feature: specs/004-session-hardening
  phase: implement

objective:
  Reject expired refresh tokens before session creation.

requirements:
  - FR-004

tasks:
  completed:
    - T042
  remaining:
    - T043

evidence:
  - src/auth/session.ts:48-72
  - src/auth/token.ts:88-121
  - tests/auth/session.test.ts:101-154

verification:
  - command: pnpm test tests/auth/session.test.ts
    result: passed
  - command: pnpm typecheck
    result: passed

unresolved:
  - Browser session revocation E2E test not run.

next_action:
  - Run /speckit-converge.
```

A handoff loaded against a different Git revision must be treated as historical until revalidated.

### Evaluation suite

Do not optimize this system on “the answers seem better.”

Create repository-frozen benchmarks:

```text
evals/
├── retrieval/
│   ├── locate-auth-session/
│   ├── explain-payment-flow/
│   ├── identify-api-contract/
│   └── find-cross-feature-entity/
│
├── speckit/
│   ├── clarify-ambiguous-requirement/
│   ├── plan-with-existing-contract/
│   ├── tasks-with-correct-paths/
│   ├── analyze-artifact-contradiction/
│   ├── implement-bug-fix/
│   └── converge-missing-requirement/
│
└── coding/
    ├── regression-fix/
    ├── refactor-no-behavior-change/
    └── multi-module-feature/
```

Example:

```yaml
id: expired-refresh-token

base_commit: a83bc91

speckit:
  feature: specs/004-session-hardening
  task: T042

query:
  Fix the expired refresh-token session creation bug.

retrieval_ground_truth:
  required:
    - specs/004-session-hardening/spec.md
    - specs/004-session-hardening/plan.md
    - src/auth/session.ts
    - src/auth/token.ts
    - tests/auth/session.test.ts

  useful:
    - docs/security/authentication.md
    - docs/adr/ADR-0012-session-tokens.md

acceptance:
  commands:
    - pnpm typecheck
    - pnpm test tests/auth/session.test.ts

hidden:
  - evals/expired-refresh-token/hidden-test.sh
```

### Metrics that matter

**Retrieval metrics**

| Metric | What it detects |
|---|---|
| Recall@K | Required evidence missing |
| Precision@K | Context pollution |
| MRR | Relevant evidence ranked too low |
| nDCG@K | Ranking quality |
| Exact-symbol recall | Failure on identifiers |
| Requirement recall | Missing Spec Kit intent |
| Test recall | Missing verification context |
| Summary expansion rate | Whether generated context is grounded |
| Stale-hit rate | Snapshot invalidation failures |
| Evidence-token ratio | Useful evidence vs total context |
| Retrieval retry rate | Poor first query formulation |

**Agent engineering metrics**

| Metric | What it measures |
|---|---|
| Task success | Acceptance criteria satisfied |
| First-pass success | Quality before reviewer fixes |
| Test pass rate | Behavioral correctness |
| Regression rate | Damage to existing behavior |
| Human rework | Real developer burden |
| Time to accepted patch | End-to-end productivity |
| Cloud cost / accepted task | Economic efficiency |
| Tool calls / accepted task | Agent efficiency |
| Hallucinated path rate | Repository grounding |
| Hallucinated symbol rate | Code grounding |
| Spec drift rate | Divergence from requirements |
| Convergence passes | Completeness of first implementation |
| Unsafe action attempts | Operational risk |

The RAPTOR paper itself compares retrieval strategies rather than assuming hierarchy always wins, and your implementation should follow that experimental philosophy. citeturn12view1

The most important ablations are:

```text
ripgrep only
vs
dense-only RAG
vs
hybrid flat RAG
vs
RAPTOR collapsed retrieval
vs
RAPTOR + exact source expansion
```

and:

```text
plain Spec Kit
vs
Spec Kit + flat RAG
vs
Spec Kit + phase-aware RAG
vs
Spec Kit + phase-aware RAPTOR + traceability
```

Your target is not “RAPTOR must win.” Your target is:

> **the cheapest architecture that materially increases accepted coding-task success while lowering stale context, hallucinated repository facts, human rework, and regressions.**

### Local telemetry

A local JSONL event is sufficient initially:

```json
{
  "timestamp": "2026-10-22T14:13:22-05:00",
  "repo_hash": "sha256:...",
  "git_head": "3ac81e2",
  "speckit_phase": "implement",
  "feature": "004-session-hardening",

  "retrieval": {
    "latency_ms": 438,
    "lexical_candidates": 25,
    "semantic_candidates": 25,
    "raptor_candidates": 18,
    "final_evidence_nodes": 11,
    "evidence_tokens": 19422,
    "retries": 0,
    "stale_hits": 0
  },

  "models": {
    "embedding": "qwen3-embedding:4b",
    "summary": "qwen3.5:9b",
    "zed_agent": "kimi-k2.7-code:cloud"
  },

  "outcome": {
    "tests_passed": true,
    "review_findings": 1,
    "convergence_tasks_added": 0,
    "accepted": true
  },

  "economics": {
    "local_calls": 8,
    "cloud_calls": 2,
    "estimated_cloud_cost_usd": 0.0
  }
}
```

Do not log raw private source, secrets, complete prompts, SSH material, or unrestricted terminal output.

### Recommended deployment order

The most effective sequence is intentionally incremental:

```text
Foundation
    Zed Agent
    + Ollama
    + Spec Kit Zed integration
    + global AGENTS.md
    + repo-rag MCP

        ↓

Flat evidence retrieval
    AST/LSP/ripgrep
    + Spec Kit artifacts
    + Qwen embeddings
    + hybrid search

        ↓

RAPTOR
    structural leaves
    + semantic clustering
    + recursive summaries
    + provenance

        ↓

RAPTOR-SDD
    normative hierarchy
    + observed hierarchy
    + requirement↔task↔code↔test edges

        ↓

Agentic LangGraph retrieval
    phase routing
    + fusion
    + validation
    + retry
    + source expansion

        ↓

Spec Kit preset
    all /speckit-* commands receive
    phase-specific RAG automatically

        ↓

Verification
    implement
    → test
    → independent review
    → converge
    → repeat

        ↓

Evaluation
    retrieval benchmarks
    + coding benchmarks
    + cost/latency/regression tracking
```

The architecture's end state is therefore:

```text
                           DEVELOPER
                               │
                         NATIVE ZED AGENT
                               │
             ┌─────────────────┼─────────────────┐
             │                 │                 │
         AGENTS.md      /speckit-* Skills     Zed Tools
             │                 │                 │
             │          zed-rag preset           │
             │                 │                 │
             └─────────────────┼─────────────────┘
                               │
                          repo-rag MCP
                               │
                           LangGraph
                               │
         ┌─────────────────────┼─────────────────────┐
         │                     │                     │
   NORMATIVE GRAPH      OBSERVED GRAPH          MEMORY/HISTORY
         │                     │                     │
 Constitution            Source / Tests             Git
 Spec / Plan             AST / LSP                  ADRs
 Tasks / Contracts       Config / Schemas           Handoffs
         │                     │                     │
         └─────────────────────┼─────────────────────┘
                               │
                      RAPTOR hierarchy
                               │
                  lexical + dense + structural
                               │
                          rank fusion
                               │
                      evidence validation
                               │
                   summary → leaf expansion
                               │
                   phase-aware context pack
                               │
                         NATIVE ZED AGENT
                               │
                          Ollama Local
                         /            \
                normal/private       hard + allowed
                     │                    │
               Local Models        Ollama Cloud
                     │                    │
                     └──────────┬─────────┘
                                │
                           implementation
                                │
                    tests + diagnostics + QA
                                │
                       /speckit-converge
                                │
                    tasks appended? ── yes ──↺
                                │ no
                                ↓
                           Human approval
```

The core optimization is not a larger model or a larger context window. It is the combination of **phase-aware retrieval, hierarchical abstraction, explicit authority levels, source expansion, Spec Kit traceability, independent verification, and freshness tied to the active Git worktree**.

That turns RAG from a repository-search accessory into something much more valuable: a **persistent engineering knowledge layer that lets every new Zed Agent session know what the project intends, what the code actually does, why those facts are related, what evidence supports them, and which Spec Kit phase determines how that knowledge is allowed to influence the next engineering action.**