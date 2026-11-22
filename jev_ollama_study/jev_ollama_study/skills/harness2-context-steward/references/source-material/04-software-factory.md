# Engineering Software Factory Research: Top GitHub Repositories for Autonomous Coding-Agent Teams

## Executive summary

For the **Lead / PSE / Review** engineering organization described in the request, the strongest architecture is not a single “super-agent” repository. The most robust design is a layered software factory in which one project governs **specification**, another governs **long-horizon orchestration**, and another supplies **isolated coding-agent execution**.

My ranked top three for that architecture are:

| Rank | Repository | Recommended responsibility | Fit score |
|---|---|---|---:|
| **1** | [OpenHands/OpenHands](https://github.com/OpenHands/OpenHands) | Coding-agent execution plane, workspaces, shells, code changes, automation | **92/100** |
| **2** | [github/spec-kit](https://github.com/github/spec-kit) | `.specify` specification system, requirements → plan → tasks → implementation/convergence | **90/100** |
| **3** | [langchain-ai/deepagents](https://github.com/langchain-ai/deepagents) | Lead/control-plane orchestration, delegation, skills, context management, persistent long-horizon work | **89/100** |

That combination is stronger for the requested use case than attempting to make OpenHands, Codex, LangGraph, AutoGen, or CrewAI individually own the entire lifecycle.

**OpenHands** is now particularly well suited to the execution layer. Its current architecture separates the Canvas/control UI from a Python Software Agent SDK, Agent Server, TypeScript client, and automation service; the project explicitly describes the Agent Server as capable of running multiple agents and pairs it with an Automation Server for scheduled or event-driven execution. The main repository had approximately **91.5k stars and 12.1k forks**, was updated October 21, 2026, and release **1.29.0** shipped October 20, 2026. citeturn18search7turn18search10

**Spec Kit** is the clear choice for your `.specify` layer. It explicitly targets coding agents, stores reusable workflows/templates, has a Python CLI, extensions, integrations, workflows, bundles and presets, and implements the current lifecycle around `speckit-constitution`, `speckit-specify`, `speckit-plan`, `speckit-tasks`, `speckit-implement`, and `speckit-converge`. Its repository has approximately **142.4k stars, 12.7k forks and 2,251 commits**, under MIT. citeturn22view1turn10view1

**Deep Agents** is the best higher-level Lead/orchestration layer among the reviewed projects because it is explicitly optimized for long-horizon multi-step work, supports subagents with isolated context, pluggable filesystems, context summarization, shell execution, persistent state, skills, and LangGraph persistence/checkpointing underneath. It had roughly **30.5k stars and 4.3k forks** at research time. citeturn22view2

A particularly important development for your Gitea requirement is that the old limitation around programmatic project-board management has been resolved. In March 2026, Gitea still lacked repository-project REST APIs; the replacement implementation was merged on **August 8, 2026**, adding repository, organization and user project APIs, project columns, issue assignment/movement, and project-column issue listing. It was assigned to the Gitea **28.0.0** milestone, and current release notes list project APIs as a feature. citeturn14view0turn15view0turn22view0turn16view0 This substantially changes the feasibility of a Gitea-native autonomous engineering factory: the Kanban board can now be machine-controlled rather than treated merely as a human UI.

The recommended division of authority is therefore:

**Lead = Deep Agents + Spec Kit + Gitea control tools.**  
Lead owns intent clarification, constitution/specification completeness, architecture, decomposition, sequencing, issue creation, board transitions, dependency management, and delegation.

**PSE = OpenHands execution session + repo/Gitea tools + constrained contextual retrieval.**  
PSE receives an accepted spec/task, creates or updates a branch/worktree, implements, runs tests, publishes evidence and produces the pull request.

**Review = separately instantiated OpenHands/Deep Agents reviewer with stronger read/test/security privileges but no unrestricted production-write authority.**  
Review derives tests from the specification, independently examines the diff, executes verification and security checks, rejects incomplete work, and authorizes the merge gate.

The critical design decision is that **Gitea—not conversational memory—should be the shared source of truth** for autonomous agent communication. Issues represent work contracts; project columns represent lifecycle state; pull requests represent candidate code changes; comments and CI artifacts represent evidence; `.specify` files represent product/engineering intent. Agent internal context can disappear and a new session should still reconstruct the project from those durable artifacts. This recommendation follows naturally from the durable-state and context-isolation capabilities in Deep Agents/LangGraph and the artifact-first workflow in Spec Kit. citeturn22view2turn19search0turn22view1

## Ranking methodology and selection

The ranking is a **software-factory fit ranking**, not a popularity ranking. A repository with 180,000 stars is not automatically more useful as an engineering control plane than a 30,000-star framework with durable state, delegation and sandbox support.

I weighted the projects approximately as follows: autonomous coding/execution quality 20%; reusable skills/tool-call architecture 15%; long-horizon orchestration 15%; repository/project automation 10%; spec-driven development compatibility 10%; context engineering/RAG 10%; testing/security/isolation 10%; maturity, maintenance and extensibility 10%. The scores below are analytical judgments based on the primary-source capabilities cited throughout the report.

A further selection rule was applied: **frameworks that have effectively been superseded were not given a top-ten slot merely because of historical popularity**. In particular, Microsoft now positions **Microsoft Agent Framework** as the successor that combines concepts from AutoGen and Semantic Kernel; therefore I rank Agent Framework rather than recommending a new factory be based directly on AutoGen. citeturn7search1turn7search4

### Ranked repositories

**Rank 1 — [OpenHands/OpenHands](https://github.com/OpenHands/OpenHands), 92/100.**  
OpenHands is the strongest coding-execution substrate in this set. The modern architecture consists of an Agent Canvas/control center, Python Software Agent SDK, Agent Server, browser-compatible TypeScript client and Automation Server. The SDK is intended for agents that interact with files, code, shell commands and external systems, while agent workspaces can be isolated. The main repository is TypeScript, while core server/agent functionality resides in the Python SDK ecosystem. citeturn18search5turn18search7turn3search0turn3search4

Its **key strengths** are its coding-specific execution environment and its increasingly modular server/automation architecture. Recent OpenHands work also includes extensions, MCP-related capabilities, parent/child conversation relationships and context-management improvements. citeturn3search12turn3search8turn3search16 Its **limitations** are architectural weight and overlap with a separate orchestrator: if you also deploy Deep Agents/LangGraph, you must explicitly decide which layer owns scheduling and state transitions. It is also not inherently a `.specify` or Gitea project-management system.

**Implementation note:** expose each OpenHands workspace/session to the factory as an execution resource. Lead allocates a task and immutable spec revision; PSE gets a writable workspace; Review gets a separate clean workspace containing the target branch and candidate patch. Never let conversational state become the only record of what the session was meant to do.

**Rank 2 — [github/spec-kit](https://github.com/github/spec-kit), 90/100.**  
Spec Kit is the best direct match for your requirement that Lead achieve complete `.specify` documentation before autonomous implementation. The repository describes itself as a toolkit giving coding agents structured processes, reusable templates and documented outcomes. Its current repository contains `.specify/memory`, integrations, extensions, presets, workflows, bundles, templates, tests and a Python `specify_cli`. citeturn22view1 The contemporary workflow includes constitution, specification, planning, task decomposition, implementation and convergence; bug-oriented workflows and extension mechanisms have also been added. citeturn10view1turn0search12

Its **strengths** are deterministic engineering artifacts and model/agent independence. It becomes the contract separating “what must be true” from “what the coding model feels like doing.” Its **limitations** are equally important: Spec Kit is not a sandbox, durable scheduler, merge engine, repository API client, or RAG runtime. It supplies the engineering process, not the execution substrate.

**Implementation note:** make Spec Kit artifacts mandatory inputs to Gitea work. Lead may create an implementation issue only after the feature has passed a “spec ready” gate; PSE may only modify code mapped to assigned `tasks.md` entries; Review verifies acceptance criteria against the resulting implementation before moving the issue to Done.

**Rank 3 — [langchain-ai/deepagents](https://github.com/langchain-ai/deepagents), 89/100.**  
Deep Agents describes itself as an extensible, model-agnostic, production-ready agent harness for long-horizon work. Its features include isolated subagents, local/sandboxed/remote filesystem backends, context summarization, offloading large tool outputs to disk, shell access and LangGraph persistence/checkpointing. citeturn22view2 Deep Agents also supports skills following the Agent Skills convention: `SKILL.md` plus optional scripts, references and templates, with progressive disclosure so full instructions need not occupy the context window continuously. citeturn3search6

The **key strengths** are exactly those needed for Lead: delegation and context control. The framework can keep a top-level architect from consuming its entire window with low-level implementation details by delegating scoped subtasks to isolated agents. The main **limitation** is security philosophy: the LLM-level harness is not itself a sufficient security boundary; filesystem, shell and network safety must be enforced in the sandbox/tool layer. citeturn4search2 It also does not provide Gitea semantics or `.specify` semantics unless you add them as tools/skills.

**Implementation note:** use Deep Agents as the **control plane**, not as a second unrestricted coding environment. Lead's Deep Agent should have tools such as `read_spec`, `create_issue`, `move_project_card`, `spawn_pse_session`, `request_review`, and `read_ci_result`; the actual high-risk shell/code mutation happens in a constrained OpenHands workspace.

**Rank 4 — [openai/codex](https://github.com/openai/codex), 87/100.**  
Codex is a mature local coding agent with approximately **130.4k stars and 20.6k forks**, under Apache-2.0. It has strong terminal/repository loops, non-interactive execution, local review, external MCP connectivity, reusable Agent Skills and well-developed sandbox/approval controls. citeturn10view0turn18search2turn21search2 Current Codex skills use the open Agent Skills format and progressive disclosure; plugins can package both reusable skills and connectors. citeturn21search9

Its **strengths** are high-quality coding-agent ergonomics and unusually mature local security controls. By default, command network access is off, execution is OS-sandboxed to constrained filesystem boundaries, and permission profiles can distinguish read-only, workspace and broad-access execution. citeturn21search0turn21search4 The separate Auto-review design is also relevant to your Review role because approval requests can be routed to an independent reviewer agent without expanding the original sandbox. citeturn21search7

The **limitations** for this particular factory are that Codex is not primarily a multi-agent project-management control plane and Gitea is not its first-class SCM integration. Its current app-server integration surface is also explicitly described as experimental rather than production-supported. citeturn21search5

**Implementation note:** Codex is an excellent optional specialist behind PSE or Review—particularly as a constrained code-review/security-fix worker—but I would not make it the authoritative scheduler.

**Rank 5 — [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph), 85/100.**  
LangGraph had approximately **43.7k stars and 7.5k forks**, MIT licensing, and describes itself as low-level infrastructure for long-running stateful agent workflows. Its core strengths include durable execution, resume-after-failure, human-in-the-loop state modification, short- and long-term memory and production deployment patterns. citeturn19search0

Its **strengths** are explicit state machines and durability. That makes LangGraph exceptionally good if you want to model `SPECIFY → PLAN → IMPLEMENT → REVIEW → FIX → MERGE` as code rather than rely on unconstrained agent self-direction. It also fits the broader LangChain retrieval/tool ecosystem. Its **limitations** are that it is deliberately low level and is neither a coding agent nor a sandbox. You must bring repository tools, Gitea tools, code execution, specification conventions and security boundaries yourself.

**Implementation note:** Deep Agents already uses LangGraph underneath, so a factory using the recommended top three gets much of this value indirectly. Drop down to explicit LangGraph nodes only for factory-level processes where deterministic workflow semantics are more important than open-ended Lead autonomy.

**Rank 6 — [microsoft/agent-framework](https://github.com/microsoft/agent-framework), 82/100.**  
Microsoft Agent Framework has approximately **14.3k stars and 2.5k forks**, MIT licensing, more than 3,600 commits, and first-class Python and .NET trees; Microsoft describes it as a production-grade multi-agent framework spanning Python, .NET and an expanding Go implementation. citeturn22view3 It is especially important for organizations considering AutoGen because Microsoft explicitly presents Agent Framework as the forward path combining the relevant multi-agent ideas with enterprise capabilities from Semantic Kernel. citeturn7search1turn7search4

Its **strengths** are enterprise-oriented multi-agent workflows, broad model/provider integration and typed application integration. Agentic retrieval can be implemented as tools as well. citeturn7search35 Its **limitations** relative to your preferred stack are that it has no native `.specify` contract and is not a dedicated coding-agent runtime. Gitea, branch/worktree management and coding sandboxes still need custom adapters.

**Implementation note:** choose MAF instead of Deep Agents when .NET/Azure/Microsoft estate integration is a higher priority than Agent Skills/Deep Agents compatibility.

**Rank 7 — [SWE-agent/SWE-agent](https://github.com/SWE-agent/SWE-agent), 79/100.**  
SWE-agent is a Python, MIT-licensed software-engineering-agent framework with roughly **20.6k stars and 2.3k forks**. It is deliberately built around taking software issues and producing repository fixes and grew out of the SWE-bench research ecosystem. citeturn10view2turn9view0 Its ecosystem also includes SWE-ReX for local/remote execution environments and parallel agent execution. citeturn0search7

Its **strengths** are issue-to-patch specialization and a benchmark/research culture that makes agent behavior relatively inspectable. Its **limitations** are that it is much closer to an issue solver than an engineering operating system: Gitea Kanban synchronization, `.specify`, multi-role team communication and product-management semantics must be layered around it.

**Implementation note:** use it as an interchangeable implementation worker in the PSE pool, particularly when you want a SWE-bench-like issue → patch → test loop.

**Rank 8 — [openai/openai-agents-python](https://github.com/openai/openai-agents-python), 78/100.**  
The OpenAI Agents SDK is a lightweight Python multi-agent framework with roughly **30.2k stars and 4.9k forks**, MIT licensing, and recent releases in October 2026. Its design centers on agents, tools, handoffs, sessions, tracing and model/provider integration rather than a coding-specific environment. citeturn9view7turn1search1turn1search5

Its **strengths** are a small conceptual surface and clean tool/handoff model; that makes it attractive for writing your own purpose-built control plane. Its **limitations** are exactly the work such minimalism leaves to you: no native software-factory lifecycle, Gitea board semantics, `.specify` enforcement, repository sandbox or full code-context index.

**Implementation note:** use it when you want to build a custom Lead/PSE/Review protocol directly in Python and are prepared to implement the repository execution and persistence layers yourself.

**Rank 9 — [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI), 75/100.**  
CrewAI is a Python multi-agent system organized around **Crews** for autonomous role collaboration and **Flows** for more deterministic event-driven workflows. The official repository also now advertises reusable CrewAI skills for coding agents. citeturn20search0 The project had roughly **60k stars and 8.8k forks** in the research snapshot and remained actively updated in October 2026. citeturn9view8turn1search39 CrewAI also publishes examples/templates for multi-agent pull-request review. citeturn1search31

Its **strengths** are intuitive role modeling—which maps naturally to Lead/PSE/Review—and an accessible Crews + Flows abstraction. Its **limitations** are that the framework is generic rather than coding-runtime-specific and does not give you OpenHands-class repository workspaces or Spec Kit semantics automatically.

**Implementation note:** CrewAI is a credible alternative orchestrator when role-based delegation simplicity matters more than LangGraph-class durable state and Deep Agents' context engineering.

**Rank 10 — [anthropics/skills](https://github.com/anthropics/skills), 73/100.**  
Anthropic's repository is not an orchestration runtime; it is a major reusable-capability reference implementation. It had approximately **182.8k stars and 21.7k forks**, and contains `SKILL.md`-based technical, enterprise, document, web-testing and MCP-generation skills. Many skills are Apache-2.0, while some document-related skills are source-available rather than open source, so it should not be represented as having one simple repo-wide OSS license. citeturn20search1 Its commit history remained active through October 9, 2026. citeturn20search3

Its **strengths** are the quality and scale of examples and the increasingly interoperable Agent Skills convention. That convention is now especially useful because Deep Agents supports Agent Skills-style `SKILL.md` packages and Codex states that its skills build on the open Agent Skills standard. citeturn3search6turn21search9 Its **limitations** are fundamental: this repository does not itself provide orchestration, isolation, repo management, merge policy, persistence or RAG.

**Implementation note:** treat it as a design library. Fork only the patterns you need into an internally governed skills registry, pin versions, test every skill, and never assume a textual skill is a security boundary.

## Comparison matrix

“Maturity” values are research-time snapshots and will continue to change. “Native” means the capability is materially supported by the project itself; “Adapter” means it is straightforward but must be implemented around the project.

| Rank | Repository / URL | Primary language, license, maturity | Skills / tool calls / adapters | Framework integration | Repo / issue / PR management | `.specify` / SDD | Context engineering / RAG | Testing / QA | Security / sandboxing | Extensibility | Best Lead / PSE / Review use |
|---:|---|---|---|---|---|---|---|---|---|---|---|
| **1** | [OpenHands/OpenHands](https://github.com/OpenHands/OpenHands) | TypeScript main UI; Python SDK. MIT. ~91.5k stars / 12.1k forks; updated Oct. 21; v1.29.0 Oct. 20. citeturn18search7turn18search10 | Strong coding tools, shell/files, Agent Server API, extensions, MCP-related integration. citeturn3search0turn3search4 | Standalone; callable from LangGraph/Deep Agents via service/tool adapter | **Strong Git/code execution; Gitea via REST/MCP adapter** | Adapter to Spec Kit | Strong working-context mechanisms; memory/context condensation; external RAG adapter | Strong code/test execution and E2E infrastructure | Strong when deployed in isolated workspace/container; execution topology must still be hardened | Extensions + REST/WS + automation | **PSE primary**, Review execution; Lead execution backend |
| **2** | [github/spec-kit](https://github.com/github/spec-kit) | Python CLI/templates. MIT. ~142.4k stars / 12.7k forks; 2,251 commits. citeturn22view1 | Reusable processes, templates, workflows, extensions, presets, bundles | Integrations with many coding-agent environments; tool/framework independent. citeturn0search12 | Git-oriented artifacts; SCM automation requires adapter | **Native / best-in-class for this requirement** | Artifact context rather than vector RAG | Checklists, tasks, bug/convergence workflows | No execution sandbox; relies on host agent | Very strong extension/workflow model | **Lead primary**, PSE contract, Review acceptance oracle |
| **3** | [langchain-ai/deepagents](https://github.com/langchain-ai/deepagents) | Python; TS sibling. MIT. ~30.5k / 4.3k. citeturn22view2 | Subagents, skills, tools, shell, filesystem backends | **Native LangGraph/LangChain** | Adapter via tools; Open SWE demonstrates end-to-end SCM-style agent patterns. citeturn3search7 | Easy skill/tool integration | **Strong:** summarization, output offload, persistent state; retrieval via LangChain | LangSmith tracing/evals + custom QA agents | Sandbox chosen externally; don't treat model behavior as boundary. citeturn4search2 | **Very strong**; override/replace components and SKILL.md | **Lead primary**, specialized Review/PSE subagents |
| **4** | [openai/codex](https://github.com/openai/codex) | Rust-centric CLI. Apache-2.0. ~130.4k / 20.6k. citeturn10view0turn18search2 | Agent Skills, MCP client, CLI automation, app-server interface | Standalone; MCP; can be wrapped by external orchestration | Strong local Git/GitHub patterns; Gitea needs adapter | Spec Kit lists Codex integration; skills can encode SDD. citeturn0search12turn21search9 | Strong local code context; not a general vector-RAG engine | Local code review; Codex Security supports scanning/fix validation. citeturn21search10turn21search12 | **Excellent:** OS sandbox, approvals, network controls, permission profiles. citeturn21search0turn21search4 | Skills, plugins, MCP | PSE specialist, **Review/security specialist** |
| **5** | [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | Python. MIT. ~43.7k / 7.5k. citeturn19search0 | Graph nodes, tools, subgraphs, state/checkpoints | Native LangChain ecosystem | Fully custom tools | Custom workflow nodes | **Excellent state/memory; RAG ecosystem** | Excellent for explicit verification/evaluation graphs | Requires external sandbox | Very high | **Lead deterministic state machine** |
| **6** | [microsoft/agent-framework](https://github.com/microsoft/agent-framework) | Python + .NET/C#, expanding Go. MIT. ~14.3k / 2.5k; 3,632 commits. citeturn22view3 | Agents, workflows, tool/function integration, enterprise hosting | **Successor path for AutoGen/Semantic Kernel** citeturn7search1turn7search4 | Custom Gitea/GitHub tools | Custom | Agentic RAG/tool patterns supported. citeturn7search35 | Workflow/evaluation patterns | Enterprise middleware/approval controls; execution sandbox remains external | High | Lead alternative in Microsoft-heavy estate |
| **7** | [SWE-agent/SWE-agent](https://github.com/SWE-agent/SWE-agent) | Python. MIT. ~20.6k / 2.3k. citeturn10view2 | Configurable issue-solving agent/tools | Standalone | Strong issue→patch orientation; project-board layer custom | None natively | Repo-context focused; not comprehensive RAG | **Very strong SWE-bench/test orientation** | SWE-ReX supplies isolated execution options. citeturn0search7 | YAML/config-oriented | PSE issue-solving worker |
| **8** | [openai/openai-agents-python](https://github.com/openai/openai-agents-python) | Python. MIT. ~30.2k / 4.9k; active Oct. 2026. citeturn9view7turn1search5 | Tools, agents, handoffs, sessions, tracing | Standalone/provider-friendly | Adapter | Adapter | Retrieval via tools/services rather than coding-specific index | Custom evaluator/reviewer agents | Guardrails/approvals/tool controls; execution isolation external | High | Lightweight custom Lead control plane |
| **9** | [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) | Python. MIT. ~60k / 8.8k; active Oct. 2026. citeturn9view8turn1search39 | Crews, Flows, tools, official coding-agent skills | Own ecosystem; adapters to external tools | Custom SCM/Gitea tools | Custom skill/flow | Knowledge/tools can be composed around agents | PR review templates available. citeturn1search31 | Tool boundaries/application controls; sandbox external | High | Simple Lead/Review role orchestration |
| **10** | [anthropics/skills](https://github.com/anthropics/skills) | Primarily Markdown/instruction packages plus scripts. Mixed licensing: many Apache-2.0, some source-available. ~182.8k / 21.7k. citeturn20search1 | **Excellent reusable SKILL.md patterns** | Claude native; concept compatible with emerging Agent Skills consumers | No runtime; build a Gitea skill | No native Spec Kit | No storage/index runtime | Includes testing-oriented example skills | A skill itself is not a security boundary | **Excellent capability catalog** | Skill source for all three roles |

The matrix exposes an important distinction: **Anthropic Skills, OpenAI skills, and Spec Kit are capability/process assets; Deep Agents, LangGraph, CrewAI, MAF and Agents SDK are orchestration layers; OpenHands, Codex and SWE-agent are coding/execution agents.** A software factory benefits from composing categories rather than choosing three projects that all solve the same layer.

## Recommended architecture for Lead, PSE and Review

The recommended factory has six logical planes:

1. **Control plane:** Deep Agents/LangGraph.
2. **Specification plane:** Spec Kit.
3. **Execution plane:** OpenHands Agent Server/workspaces.
4. **SCM/project-state plane:** Gitea REST API + Git.
5. **Context plane:** source-code search plus optional semantic index/vector store.
6. **Verification plane:** Gitea Actions + Review agent + security/static/dynamic test tooling.

OpenHands' modern architecture already separates the Agent Server from the automation service, while Deep Agents explicitly supplies isolated subagents and LangGraph-backed persistence. That allows these systems to be composed without requiring every layer to become a monolith. citeturn18search5turn22view2

### Agent interaction architecture

```mermaid
flowchart TD
    U[User / Product Intent] --> L[Lead<br/>Principal Architect]

    L --> SK[Spec Kit / .specify]
    SK --> C[Constitution]
    SK --> S[Specification]
    SK --> P[Technical Plan]
    SK --> T[Task Graph]

    L <--> G[Gitea<br/>Issues + Projects + PRs]
    L --> CP[Deep Agents Control Plane]

    CP --> PSE[PSE Session]
    CP --> REV[Review Session]

    PSE --> OH1[OpenHands<br/>Writable Isolated Workspace]
    REV --> OH2[OpenHands<br/>Clean Review Workspace]

    OH1 --> BR[Feature Branch / Worktree]
    BR --> PR[Pull Request]
    PR --> G

    G --> REV
    REV --> QA[Tests / Static Analysis / Security / Spec Verification]
    QA --> CI[Gitea Actions]

    CI -->|fail| G
    G -->|fix requested| PSE

    CI -->|pass| MG[Policy-Gated Merge Service]
    REV -->|approve| MG
    MG --> MAIN[Protected Main Branch]

    MAIN --> G
    G -->|Done + evidence| L

    RAG[(Context / Retrieval Index)]
    PSE <--> RAG
    REV <--> RAG
    L <--> RAG
```

The key rule is that Lead, PSE and Review **communicate through durable engineering objects**, not merely through chat messages:

`Requirement → Spec → Issue → Task → Branch → PR → Review Evidence → CI Evidence → Merge → Project Update`

That is much more resilient to context-window exhaustion, session crashes, model changes or worker replacement.

### Gitea as the real-time coordination bus

Gitea is now materially more suitable for the design than it was earlier in 2026. Its project API work added APIs for creating/listing/editing projects and columns, assigning issues and moving issues. The merged implementation also added an API to list issues in a particular column so automation can verify the move it just performed. citeturn15view0turn17view0turn22view0

A recommended board is:

```mermaid
stateDiagram-v2
    [*] --> Intake

    Intake --> Specifying: Lead accepts intent
    Specifying --> SpecReady: constitution/spec/plan/tasks pass gate
    SpecReady --> InProgress: PSE claims task
    InProgress --> Review: PR opened + implementation evidence
    Review --> InProgress: Review requests changes
    Review --> MergeReady: acceptance + QA + security pass
    MergeReady --> Done: merge gate succeeds

    InProgress --> Blocked: dependency / environmental failure
    Review --> Blocked: external dependency
    Blocked --> InProgress: dependency resolved

    Done --> [*]
```

Each transition should be idempotent and recorded on the issue timeline. The Gitea project API implementation deliberately uses transaction-safe project assignment and creates project-related timeline comments, which is valuable for an autonomous system's audit history. citeturn15view0

Do **not** give every session an unrestricted token simply because the goal is autonomous merging. Gitea supports scoped API tokens around repositories, issues, organizations and related permission domains. citeturn13search3 A safer autonomous design is:

| Identity | Repository permissions | Issue/project permissions | Merge authority |
|---|---|---|---|
| Lead bot | Read code; create branches only when necessary | Write issues/projects/comments | No direct merge |
| PSE bot | Read/write assigned branches; create PR | Update assigned issue/project | No protected-main bypass |
| Review bot | Read code; ideally no implementation write | Review/comment/project state | Approval only |
| Merge service | Minimal write to protected target branch | Status/comment | **Yes, only after policy gate** |
| CI runner | Checkout + required test credentials only | Status/report | No general repo administration |

That still gives you continuous autonomous development; it simply moves autonomy into an enforceable state machine instead of distributing the equivalent of root access to every model session.

### Tool-call flow

```mermaid
sequenceDiagram
    participant Lead as Lead / Deep Agent
    participant Skills as Skills Registry
    participant Gitea as Gitea Adapter
    participant Spec as Spec Kit
    participant Exec as OpenHands Agent Server
    participant PSE as PSE Session
    participant Review as Review Session
    participant CI as Gitea Actions

    Lead->>Skills: Resolve required capability
    Skills-->>Lead: Gitea + Spec + execution tools

    Lead->>Spec: Build/validate constitution, spec, plan, tasks
    Spec-->>Lead: Versioned .specify artifacts

    Lead->>Gitea: Create/update issue + project state
    Lead->>Exec: Spawn isolated PSE workspace
    Exec->>PSE: task + spec revision + branch policy

    PSE->>Gitea: Post progress / move card
    PSE->>PSE: Implement + local tests
    PSE->>Gitea: Push branch + create/update PR

    Lead->>Exec: Spawn independent Review workspace
    Exec->>Review: spec + clean diff + test contract
    Review->>CI: Trigger/observe verification
    CI-->>Review: statuses + artifacts

    alt verification fails
        Review->>Gitea: Request changes + evidence
        Gitea-->>PSE: Requeue task
    else verification passes
        Review->>Gitea: Approve + MergeReady
        Gitea->>Gitea: policy-controlled squash/rebase merge
        Gitea-->>Lead: webhook / project Done
    end
```

For context engineering, use **two retrieval layers** rather than embedding everything indiscriminately. Deep Agents already handles conversational summarization and tool-output offloading, while LangGraph supports persistent working/long-term state. citeturn22view2turn19search0 Add a separate repository knowledge service for semantic retrieval.

A practical source-code context schema is:

```text
document_id
repository
commit_sha
branch
path
language
symbol_name
symbol_kind
start_line
end_line
content_hash
dependencies[]
issue_ids[]
spec_requirement_ids[]
embedding
```

For source code, chunk primarily on syntax/symbol boundaries—class, method, module, interface—not arbitrary equal token windows. For `.specify` artifacts, chunk by requirement, acceptance criterion, architecture decision and task. Every retrieval result should carry `commit_sha` so an agent cannot unknowingly reason over code from an obsolete revision. This is an architectural recommendation rather than a requirement imposed by the reviewed repositories.

## Implementation roadmap and reference configurations

The recommended implementation sequence intentionally introduces autonomy **after** the contracts and guardrails exist.

### Establish Spec Kit as the engineering contract

Initialize Spec Kit and commit the generated `.specify` infrastructure before letting coding workers operate. The Lead role should own the workflow:

```text
/speckit-constitution
        ↓
/speckit-specify
        ↓
/speckit-plan
        ↓
/speckit-tasks
        ↓
spec-ready gate
        ↓
/speckit-implement
        ↓
implementation / review loop
        ↓
/speckit-converge
```

Spec Kit explicitly supports this specification-to-convergence lifecycle. citeturn10view1turn0search12

For each feature, create durable traceability:

```text
.specify/
  memory/
    constitution.md

specs/
  042-agent-session-factory/
    spec.md
    plan.md
    tasks.md
    checklists/
      requirements.md
      security.md
      qa.md
```

Then require every Gitea implementation issue to contain identifiers such as:

```yaml
spec:
  feature: 042-agent-session-factory
  revision: "git:3f27b9a"
  requirements:
    - FR-001
    - FR-004
    - NFR-SEC-002

task:
  ids:
    - T014
    - T015

definition_of_done:
  spec_complete: true
  unit_tests: required
  integration_tests: required
  review_agent: required
  ci_green: required
```

This makes “100 percent spec completion” measurable rather than rhetorical.

### Deploy the Gitea control adapter

Gitea Actions lives under `.gitea/workflows/`, is designed for substantial GitHub Actions compatibility, and Gitea also supports absolute/self-hosted action references. citeturn13search1turn13search10 Current Gitea also serves an OpenAPI specification, so production code should generate or validate its API client against **your deployed Gitea version** rather than assume endpoints forever remain unchanged. citeturn14view1

A minimal typed Python adapter can look like this:

```python
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import httpx


@dataclass(frozen=True)
class RepoRef:
    owner: str
    repo: str


class GiteaClient:
    """Small least-privilege adapter intended to be exposed as agent tools."""

    def __init__(self, base_url: str, token: str, timeout: float = 30.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.client = httpx.Client(
            base_url=f"{self.base_url}/api/v1",
            headers={
                "Authorization": f"token {token}",
                "Accept": "application/json",
            },
            timeout=timeout,
        )

    def _request(
        self,
        method: str,
        path: str,
        *,
        json: dict[str, Any] | None = None,
    ) -> Any:
        response = self.client.request(method, path, json=json)
        response.raise_for_status()

        # Several Gitea mutation endpoints legitimately return an empty body.
        if not response.content:
            return None
        return response.json()

    def add_issue_comment(
        self,
        repo: RepoRef,
        issue_number: int,
        body: str,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/repos/{repo.owner}/{repo.repo}/issues/{issue_number}/comments",
            json={"body": body},
        )

    def list_projects(self, repo: RepoRef) -> list[dict[str, Any]]:
        return self._request(
            "GET",
            f"/repos/{repo.owner}/{repo.repo}/projects",
        )

    def list_project_columns(
        self,
        repo: RepoRef,
        project_id: int,
    ) -> list[dict[str, Any]]:
        return self._request(
            "GET",
            f"/repos/{repo.owner}/{repo.repo}/projects/{project_id}/columns",
        )

    def move_issue(
        self,
        repo: RepoRef,
        project_id: int,
        issue_id: int,
        column_id: int,
    ) -> Any:
        return self._request(
            "POST",
            (
                f"/repos/{repo.owner}/{repo.repo}/projects/"
                f"{project_id}/issues/{issue_id}/move"
            ),
            json={"column_id": column_id},
        )

    def close(self) -> None:
        self.client.close()


def from_environment() -> GiteaClient:
    base_url = os.environ["GITEA_URL"]
    token = os.environ["GITEA_TOKEN"]
    return GiteaClient(base_url, token)
```

Gitea's project API includes repository project and column endpoints and the explicit issue-movement API; the implementation also provides a column-issue listing endpoint so an autonomous client can read-after-write and verify the transition. citeturn15view0turn17view0turn22view0

In production, add idempotency semantics at your application layer:

```python
def ensure_issue_in_column(
    client: GiteaClient,
    repo: RepoRef,
    project_id: int,
    issue_id: int,
    target_column_id: int,
) -> None:
    # Pseudocode:
    # 1. GET current column membership.
    # 2. Return if already correct.
    # 3. POST move.
    # 4. GET target column issues.
    # 5. Assert issue_id is present.
    # 6. Emit audit event.
    ...
```

The read-after-write step is worthwhile because the merged Gitea implementation specifically added column placement verification for automation. citeturn22view0

### Wrap Gitea operations as agent tools

Keep the API adapter deterministic and expose only narrowly scoped operations to the model.

```python
from langchain_core.tools import tool

repo = RepoRef(owner="engineering", repo="product")
gitea = from_environment()


@tool
def report_progress(issue_number: int, summary: str) -> str:
    """Post a concise engineering progress update to the assigned Gitea issue."""
    gitea.add_issue_comment(
        repo,
        issue_number,
        body=f"### Agent progress\n\n{summary}",
    )
    return "Progress recorded."


@tool
def move_work_item(
    project_id: int,
    issue_id: int,
    column_id: int,
) -> str:
    """Move an issue to an allowed Gitea project column."""
    # In production, validate column_id against the caller's role policy first.
    gitea.move_issue(repo, project_id, issue_id, column_id)
    return "Project state updated."
```

Those functions can be registered with a Deep Agents/LangGraph control agent. Deep Agents supports regular tool-calling models and is designed so individual pieces of its harness can be replaced or extended. citeturn22view2

Do **not** expose a raw `http_request(url, method, body)` tool to Lead or PSE. A purpose-specific `move_work_item` tool is auditable and policy-checkable; an unrestricted HTTP tool lets the model redefine its own security perimeter.

### Build the internal skills registry

Use one normalized internal format based on the emerging Agent Skills convention:

```text
.skills/
  gitea-project-manager/
    SKILL.md
    scripts/
    references/
      gitea-project-state-machine.md

  speckit-architect/
    SKILL.md
    references/
      engineering-constitution.md

  implementation-engineer/
    SKILL.md
    references/
      coding-standards.md

  independent-reviewer/
    SKILL.md
    references/
      review-rubric.md
      security-gates.md

  context-retrieval/
    SKILL.md
    scripts/
      search_symbols.py
      semantic_search.py
```

A Lead skill could begin:

```markdown
---
name: gitea-project-manager
description: >
  Manage engineering work through Gitea issues, project columns,
  pull requests, CI evidence, and policy-controlled state transitions.
---

# Gitea Project Manager

## Invariants

1. Gitea is the authoritative work-state ledger.
2. Never mark a task In Progress without a valid spec revision.
3. Never mark a PR Merge Ready without independent Review evidence.
4. Never mark an issue Done until the target commit exists on the
   protected default branch.
5. Every state-changing tool call must be followed by a read-back check.

## Allowed transitions

Intake -> Specifying
Specifying -> Spec Ready
Spec Ready -> In Progress
In Progress -> Review
Review -> In Progress
Review -> Merge Ready
Merge Ready -> Done
```

Deep Agents uses a `SKILL.md`-style capability model with supporting scripts/references and progressive disclosure. Codex likewise documents skills as reusable workflows based on the open Agent Skills standard. citeturn3search6turn21search9 This means an internal skills library built around simple, portable folders is strategically safer than hard-coding every engineering procedure into a proprietary orchestrator.

### Enforce a spec-driven Gitea CI gate

A Gitea Actions workflow can enforce the existence and consistency of specification artifacts before code is mergeable. Gitea Actions is built into Gitea and intentionally resembles GitHub Actions; workflows live under `.gitea/workflows`. citeturn13search4turn13search10

```yaml
# .gitea/workflows/spec-driven-quality.yml
name: spec-driven-quality

on:
  pull_request:
    branches:
      - main
  push:
    branches:
      - "agent/**"
      - "feature/**"

jobs:
  spec-contract:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout
        uses: builtin:checkout
        with:
          fetch-depth: 0

      - name: Validate required specification artifacts
        shell: bash
        run: |
          set -euo pipefail

          test -f .specify/memory/constitution.md

          # Replace this with issue/branch metadata in production.
          SPEC_DIR="${SPEC_DIR:-specs}"

          test -d "$SPEC_DIR"

          # Fail if implementation specs contain obvious unfinished markers.
          if grep -RInE '(^|[^A-Z])(TODO|TBD|FIXME)([^A-Z]|$)' "$SPEC_DIR"; then
            echo "Unresolved specification markers found."
            exit 1
          fi

      - name: Validate spec-to-test traceability
        run: |
          python tools/validate_spec_traceability.py \
            --spec-root specs \
            --tests-root tests

  quality:
    runs-on: ubuntu-latest
    needs: spec-contract

    steps:
      - uses: builtin:checkout

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements-dev.txt

      - name: Static analysis
        run: |
          ruff check .
          mypy src

      - name: Unit and integration tests
        run: |
          pytest -q \
            --junitxml=artifacts/junit.xml \
            --cov=src \
            --cov-report=xml:artifacts/coverage.xml

  review-gate:
    runs-on: ubuntu-latest
    needs:
      - spec-contract
      - quality

    steps:
      - uses: builtin:checkout

      - name: Verify autonomous-review evidence
        run: |
          python tools/verify_review_evidence.py \
            --require-role Review \
            --require-spec-coverage \
            --require-no-open-blockers
```

`builtin:checkout` is a Gitea-specific built-in action supported by modern Gitea Actions; Gitea also permits absolute and `self:` references when you want your action dependencies mirrored internally rather than pulled from an external service. citeturn13search1

For higher-security repositories, add SAST, dependency scanning, secret detection, container-image scanning and possibly Codex Security as an additional Review input. Codex Security supports repository scans, validation of candidate findings, patching and CI-oriented structured output, but access to its inference-backed functionality is a separate deployment consideration rather than something to assume is universally available. citeturn21search10turn21search12

### Separate implementation and review workspaces

PSE and Review should not inspect exactly the same mutable workspace.

A preferred sequence is:

```text
PSE workspace
    ↓
implementation
    ↓
commit SHA abc123
    ↓
push PR
    ↓
immutable review target = base SHA + head SHA
    ↓
new Review workspace
    ↓
clean checkout
    ↓
reproduce tests
    ↓
derive additional tests from spec
    ↓
security/static checks
    ↓
approval or failure report
```

OpenHands explicitly supports workspace-oriented agent execution, while Codex's own security guidance similarly recommends maintaining project boundaries and using separate projects/worktrees rather than broadening filesystem access. citeturn3search4turn21search1

That separation is critical for a Principle QA Engineering role: Review should be able to detect “tests only pass because PSE's workspace contains uncommitted state,” polluted caches, generated secrets or untracked fixtures.

## Operating model, risks and final recommendation

The three roles should be defined less by impressive persona language and more by **exclusive responsibilities, tools and invariants**.

**Lead — Principal Architect / Repository Manager.** Lead owns user intent, specification quality, architecture, sequencing, dependency graphs, issue/project creation, risk classification and agent allocation. Its primary runtime should be Deep Agents because subagent delegation, isolated context and long-horizon state match the role well. citeturn22view2 Spec Kit is Lead's mandatory product/engineering methodology, and Gitea is its project ledger. Lead should not routinely write implementation code simply because it is capable of doing so; architectural authority is most useful when it remains independent from implementation pressure.

**PSE — Principal Software Engineer.** PSE owns the smallest coherent set of Spec Kit tasks that can be implemented and independently verified. OpenHands should be its primary execution substrate: it receives a branch/worktree, exact spec revision, allowed filesystem roots, relevant retrieved context and Gitea issue identifier. It writes code, tests locally, updates progress, pushes the candidate branch and produces a structured handoff such as:

```json
{
  "issue": 418,
  "spec_revision": "3f27b9a",
  "tasks_completed": ["T014", "T015"],
  "commit": "abc123",
  "tests": {
    "unit": "passed",
    "integration": "passed"
  },
  "changed_files": [
    "src/session/orchestrator.py",
    "tests/session/test_orchestrator.py"
  ],
  "known_risks": [],
  "review_requested": true
}
```

**Review — Principal Quality Assurance Engineer.** Review should start from the specification—not PSE's explanation of what PSE intended. It independently maps requirements → observable behavior → tests, reviews the patch, runs clean-room tests, checks architecture/security/non-functional requirements and publishes structured evidence. For elevated operations, the conceptual pattern used by Codex Auto-review is useful: the reviewer decides whether a boundary-crossing operation is justified but does **not** thereby inherit or broaden the implementer's permissions. citeturn21search7

The most important risks are architectural rather than model-specific.

First, **dual-orchestrator ambiguity** can arise if Deep Agents and OpenHands Automation are both allowed to independently schedule project work. Resolve this by making Deep Agents the engineering control plane and OpenHands the execution-plane resource manager. OpenHands Automation may translate external events into factory events, but it should not make conflicting product-state decisions.

Second, **agent communication can become unauditable** if sessions communicate mainly by free-form hidden context. Store requirements, plans, decisions, tool results, test evidence and rationale summaries in durable artifacts. There is no engineering need to persist private chain-of-thought; even Codex's reviewer architecture explicitly operates on surfaced transcript/tool evidence rather than hidden reasoning. citeturn21search7

Third, **RAG can create stale-code hallucinations** unless every indexed chunk is associated with repository identity and commit SHA. The retrieval service should reject or visibly label results whose revision differs from the session's target commit.

Fourth, **autonomous merge is unsafe if “autonomous” is interpreted as “all agents possess unrestricted merge tokens.”** The correct model is *autonomous policy execution*: Review and CI generate the required evidence, a deterministic merge service checks the evidence, and only that service can merge protected branches. Gitea's scoped authentication model and project/action APIs provide a good base for that separation. citeturn13search3turn16view0

Fifth, **CI runners themselves are an attack boundary**. Gitea's documentation explicitly warns that runners are deployed independently and therefore require security consideration. citeturn13search4 Untrusted PR code should not automatically receive production secrets or an all-powerful Gitea token.

The final recommended stack is therefore:

| Factory responsibility | Primary technology | Secondary / optional technology |
|---|---|---|
| Engineering methodology | **GitHub Spec Kit** | Internal Spec Kit extensions |
| Lead orchestration | **Deep Agents** | Explicit LangGraph nodes for hard state machines |
| Coding sessions | **OpenHands Agent Server/SDK** | Codex or SWE-agent specialist workers |
| Reusable capabilities | **Agent Skills-style internal registry** | Anthropic/OpenAI/CrewAI skills used as references |
| Source/project state | **Gitea 28.x REST + Git** | Gitea webhooks |
| Kanban synchronization | **Gitea Project APIs** | Issue labels as redundant machine-readable state |
| CI/CD | **Gitea Actions** | Self-hosted actions and hardened runners |
| Code context | Symbol/code search + semantic `.specify`/docs index | Vector store of choice |
| QA orchestration | **Independent Review agent** | Codex Security, fuzzing, browser/e2e specialist agents |
| Merge | **Deterministic policy-gated merge service** | Human escalation only for policy-defined classes |

The resulting software factory can sustain long-horizon autonomous development without making any single model session indispensable:

```text
User intent
   ↓
Lead
   ↓
Spec Kit artifacts
   ↓
Gitea issue + project card
   ↓
PSE / isolated OpenHands session
   ↓
branch + implementation + tests
   ↓
pull request
   ↓
Review / independent clean session
   ↓
CI + security + spec-conformance evidence
   ↓
policy gate
   ↓
automatic merge
   ↓
Gitea Done
   ↓
next dependency becomes eligible
```

That composition is the central research conclusion: **use Spec Kit to define truth, Deep Agents to coordinate work, OpenHands to execute work, and Gitea to remember work.** LangGraph is the underlying durability mechanism when stronger workflow determinism is required; Codex is the strongest optional coding/security specialist; Microsoft Agent Framework is the preferred alternative when AutoGen/Semantic Kernel lineage and Microsoft/.NET integration are strategic requirements. citeturn22view1turn22view2turn18search5turn19search0turn21search0turn22view3