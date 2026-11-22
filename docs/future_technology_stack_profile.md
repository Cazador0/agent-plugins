# Comprehensive Future Technology & Software Stack Profile

**Authoritative Technical Reference & Architecture Guide**
**Compiled for:** Cazador the First
**Date:** 2026-11-22

---

## Table of Contents
1. [Inference & Local Model Engines: Ollama (Local & Cloud)](#1-ollama-local--cloud)
2. [Editor & Agent Harness: Zed, Zed Agent, & Agent Registry](#2-zed-zed-agent--agent-registry)
3. [Fine-Tuning & Post-Training: Unsloth](#3-unsloth)
4. [Foundation Frontier Models: Gemini, Claude, Codex, OpenCode](#4-foundation-frontier-models)
5. [Inference Gateways & Orchestration: LiteLLM](#5-litellm)
6. [Knowledge Management & Second Brain: Obsidian](#6-obsidian)
7. [Local Version Control Infrastructure: Gitea](#7-gitea)
8. [Core Programming Languages: OCaml, Python, Rust, JavaScript & TypeScript](#8-core-programming-languages)
9. [Data & Documentation Formats: JSON, JSONC, Markdown & GFM](#9-data--documentation-formats)
10. [Vector Databases & Semantic Retrieval](#10-vector-databases)
11. [Integrated Architecture & Workflow Diagram](#11-integrated-architecture--workflow-diagram)

---

## 1. Ollama (Local & Cloud)

### Core Overview
Ollama is a lightweight, extensible framework designed to run, manage, and serve large language models locally and via hybrid cloud proxies. On macOS, it leverages Apple Silicon Metal performance shaders to deliver high-throughput, low-latency inference directly in unified memory.

### Local vs. Cloud Architecture
* **Local Models (`qwen3.5:9b`, `gemma4:12b`, `d1:3b`, `nimble-v3:9b`)**: Model weights (GGUF format, typically Q4_K_M or Q8 quantizations) reside entirely in local storage (`~/.ollama/models`). Computation executes on local GPU/NPU cores without network egress.
* **Cloud Proxy Models (`:cloud` tag, e.g., `glm-5.3-flash:cloud`, `deepseek-v4.1-flash:cloud`, `kimi-k3.1-pro:cloud`, `hy4:cloud`, `kimi-k2.7-code:cloud`, `gpt-oss:120b:cloud`)**: Ollama acts as a transparent, zero-footprint bridge. Only tiny manifests (~300 bytes) reside locally; inference requests stream securely through Ollama's authenticated upstream endpoints with standard OpenAI-compatible streaming.

### Key Commands & Modelfile Customization
```bash
# Daemon & Service Lifecycle
ollama serve              # Start daemon (default port 11434)
ollama list               # List all installed local and cloud manifests
ollama show <model>       # Inspect architecture, context window, parameters
ollama run <model>        # Interactive REPL session
ollama rm <model>         # Delete model weights

# Custom Modelfile Example (Context & Parameter Tuning)
# File: Modelfile
FROM qwen3.5:9b
PARAMETER num_ctx 16384
PARAMETER temperature 0.2
PARAMETER stop "```"
SYSTEM "You are an expert compiler and systems engineer."
# Build command:
ollama create custom-qwen -f ./Modelfile
```

---

## 2. Zed, Zed Agent, & Agent Registry

### Core Overview
Zed is a high-performance, multiplayer code editor engineered in Rust, utilizing the GPUI framework for GPU-accelerated 120 FPS rendering.

### Agent Architecture & ACP
Zed separates AI interaction into three distinct paradigms:
1. **Inline Assistant (`Cmd+I`)**: Focused, diff-based in-buffer transformations.
2. **Zed Agent Panel (`Cmd+?` or Agent Dock)**: Multi-turn, tool-assisted agent workflow supporting workspace navigation, multi-file edits, terminal command execution, and MCP tool invocations.
3. **Agent Registry & ACP (Agent Client Protocol)**:
   * **ACP Standard**: A JSON-RPC stdio protocol standardizing bidirectional communication between editor clients and coding agent engines.
   * **`agent_servers` in `settings.json`**: Dictates active external ACP harnesses. By setting `zed-agent` as the sole server and configuring Ollama as its engine, external third-party daemons are eliminated, guaranteeing 100% inference exclusivity.

### Zed Settings Schema (`~/.config/zed/settings.json`)
```jsonc
{
  "agent_servers": {
    "zed-agent": {
      "default_config_options": { "mode": "bypassPermissions" },
      "type": "registry"
    }
  },
  "language_models": {
    "ollama": {
      "api_url": "http://localhost:11434",
      "available_models": [
        { "name": "glm-5.3-flash:cloud", "display_name": "GLM 5.3 Flash (Cloud)", "max_tokens": 131072 },
        { "name": "deepseek-v4.1-flash:cloud", "display_name": "DeepSeek V4.1 Flash (Cloud)", "max_tokens": 131072 },
        { "name": "kimi-k3.1-pro:cloud", "display_name": "Kimi K3.1 Pro (Cloud)", "max_tokens": 131072 },
        { "name": "hy4:cloud", "display_name": "HY4 (Cloud)", "max_tokens": 131072 },
        { "name": "kimi-k2.7-code:cloud", "display_name": "Kimi K2.7 Code (Cloud)", "max_tokens": 131072 },
        { "name": "gpt-oss:120b:cloud", "display_name": "GPT OSS 120B (Cloud)", "max_tokens": 131072 },
        { "name": "qwen3.5:9b", "display_name": "Qwen 3.5 9B (Local)", "max_tokens": 32768 },
        { "name": "gemma4:12b", "display_name": "Gemma 4 12B (Local)", "max_tokens": 32768 },
        { "name": "d1:3b", "display_name": "D1 3B (Local)", "max_tokens": 16384 },
        { "name": "nimble-v3:9b", "display_name": "Nimble V3 9B (Local)", "max_tokens": 32768 }
      ]
    }
  },
  "agent": {
    "default_model": {
      "provider": "ollama",
      "model": "glm-5.3-flash:cloud",
      "enable_thinking": true
    },
    "inline_assistant_model": {
      "provider": "ollama",
      "model": "deepseek-v4.1-flash:cloud",
      "enable_thinking": true
    }
  }
}
```

---

## 3. Unsloth

### Core Overview
Unsloth is an ultra-fast, open-source LLM post-training and fine-tuning framework that rewrites PyTorch attention modules and backpropagation kernels in Triton. It delivers:
* **2x to 5x faster training** speeds.
* **70% to 80% reduction in VRAM utilization**.
* Exact mathematical accuracy with zero loss in precision (unlike naive pruning).

### Primary Capabilities
* **Fine-Tuning Techniques**:
  * **LoRA (Low-Rank Adaptation)**: Freezes base weights; trains rank decomposition matrices across target modules (`q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`).
  * **QLoRA (Quantized LoRA)**: Loads the base model in 4-bit NormalFloat (NF4) with double quantization, enabling fine-tuning of 70B models on a single consumer GPU.
  * **Post-Training Alignment**: Native support for DPO (Direct Preference Optimization), GRPO (Group Relative Policy Optimization for reasoning models), and ORPO.
* **Deployment Pipeline to Ollama**:
  Unsloth includes native one-click export to GGUF (16-bit, Q8_0, Q4_K_M), which can be dropped directly into an Ollama Modelfile:
  ```python
  model.save_pretrained_gguf("my_model_finetuned", tokenizer, quantization_method="q4_k_m")
  ```

---

## 4. Foundation Frontier Models

### Gemini (Google DeepMind)
* **Strengths**: Giant multimodal context windows (up to 2M tokens), native audio/video/document reasoning, fast structured outputs.
* **Role**: Primary broad-spectrum reasoning, large repository analysis, complex architecture planning.

### Claude (Anthropic)
* **Strengths**: Unmatched coding precision, nuanced instruction adherence, extended thinking mode, artifact generation.
* **Role**: High-stakes code generation, security audits, automated refactoring.

### Codex (OpenAI)
* **Strengths**: Deep algorithmic reasoning, competitive coding problem solving, concise syntactical completion.
* **Role**: Micro-optimizations, algorithmic puzzle decomposition.

### OpenCode
* **Strengths**: Open-weights community fine-tunes designed for local execution and permissive enterprise licensing.
* **Role**: Sovereign, air-gapped code intelligence.

---

## 5. LiteLLM

### Core Overview
LiteLLM is a lightweight, unified proxy and Python SDK that acts as an abstraction gateway across 100+ LLM APIs and local engines (Ollama, vLLM, Bedrock, OpenAI, Anthropic, Gemini).

### Architecture & Value
* **Standardized Format**: Translates any upstream request/response into standard OpenAI format (`/v1/chat/completions`).
* **Resilience Features**:
  * Automatic retries and exponential backoff.
  * Tiered fallbacks: if an API rate-limits, failover to local Ollama seamlessly.
  * Context window trimming and cost tracking.
* **Proxy Deployment**:
  ```bash
  litellm --model ollama/glm-5.3-flash:cloud --port 4000
  ```

---

## 6. Obsidian

### Core Overview
Obsidian is a private, local-first markdown knowledge base and personal wiki that operates directly on a local folder of `.md` text files (Vault).

### Architectural Synergy
* **Local Sovereignty**: Zero cloud requirement; completely compatible with local Git tracking via Gitea.
* **Bi-Directional Graph**: Supports `[[Wikilinks]]` for conceptual associative graphs.
* **Engineering Extensions**:
  * **Dataview**: SQL-like query language over markdown frontmatter.
  * **Canvas**: Spatial diagramming and mental mapping.
  * **Local LLM Copilot**: Connects via REST to the local Ollama daemon (`http://localhost:11434`) for offline document summarization, QA, and indexing.

---

## 7. Gitea

### Core Overview
Gitea is an exceptionally fast, self-hosted Git version control platform written in Go. Running locally as a single binary or container, it provides a full-featured alternative to GitHub.

### Operational Characteristics
* **Minimal Footprint**: Low RAM (<100 MB idle) and minimal CPU consumption.
* **Full Developer Suite**: Local Git HTTP/SSH repositories, Pull Request reviews, issue boards, milestone tracking, and user permission hierarchies.
* **Gitea Actions**: Integrated CI/CD runner compatible with GitHub Actions workflows, allowing automated testing, linting, and verification entirely on your local machine.

---

## 8. Core Programming Languages

### OCaml (Functional Systems & Compilers)
* **Philosophy**: Pragmatic statically-typed functional programming with full Hindley-Milner type inference, immutable data structures, algebraic data types, and pattern matching.
* **Ecosystem**:
  * `opam`: Package manager for OCaml libraries.
  * `dune`: Composable, blazingly fast build system.
  * Applications: Compilers, domain-specific languages (DSLs), formal verification, and mission-critical systems.

### Python (AI, Tooling, & Rapid Automation)
* **Philosophy**: Expressive, dynamic, ubiquitous standard for AI/ML engineering, data science, and scripting.
* **Modern Toolchain**: `uv` (Rust-based hyper-fast package manager), `Ruff` (fast linter/formatter), `PyTorch`, `HuggingFace`.

### Rust (High-Performance Systems & Native Daemons)
* **Philosophy**: Memory safety without garbage collection, zero-cost abstractions, data-race freedom through ownership and borrow semantics.
* **Modern Toolchain**: `cargo`, `rustup`, `clippy`, `tokio` (asynchronous runtime), `GPUI` (the engine powering Zed).

### JavaScript & TypeScript (Web & Tool Ecosystems)
* **Philosophy**: Universal application language; TypeScript adds compile-time type safety, interfaces, generics, and strict null checking.
* **Modern Runtimes**: Node.js, Bun (fast all-in-one JavaScript runtime & package manager), Deno.

---

## 9. Data & Documentation Formats

### JSON & JSONC
* **JSON**: Universal RFC 8259 serialization standard for data interchange across APIs, REST payloads, and CLI configuration.
* **JSONC (JSON with Comments)**: Extends standard JSON to allow single-line (`//`) and multi-line (`/* */`) comments plus trailing commas. Native format for Zed configuration (`settings.json`).

### Markdown & GFM (GitHub Flavored Markdown)
* **Structure**: Human-readable, machine-parseable plain text documentation.
* **GFM Extensions**: Task lists (`- [x]`), syntax-highlighted code fences, tables, strikethrough, and autolinked references.
* **Mermaid Integration**: Native diagramming syntax for flowcharts, sequence diagrams, and architecture state machines.

---

## 10. Vector Databases

### Purpose & Architecture
Vector databases store dense mathematical embeddings generated by neural models (e.g., 768 or 1536-dimensional vectors) and perform Approximate Nearest Neighbor (ANN) search via indexing algorithms such as HNSW (Hierarchical Navigable Small World) or IVF-PQ (Inverted File with Product Quantization).

### Comparative Taxonomy
| Vector DB | Architecture | Primary Strength | Ideal Use Case |
| :--- | :--- | :--- | :--- |
| **Qdrant** | Rust-native, standalone service | Ultra-fast filtering + payload search, low memory | Production semantic search, local Docker deployment |
| **Chroma** | Python/TypeScript embedded | Zero-setup, developer-friendly | Quick prototypes, local Obsidian/Ollama RAG |
| **LanceDB** | Serverless, columnar (Lance format) | Disk-based ANN, multi-modal storage | Large datasets without loading all vectors to RAM |
| **pgvector** | PostgreSQL extension | ACID transactions + relational joins with vectors | Single unified SQL database architecture |
| **Milvus** | Distributed Go/C++ cluster | Scalable to billions of vectors | Enterprise-scale distributed RAG |

---

## 11. Integrated Architecture & Workflow Diagram

```mermaid
flowchart TD
    subgraph UI_Layer ["Developer Workstation & Interfaces"]
        ZED["Zed Editor (GPU Accelerated)"]
        OBS["Obsidian (Local Knowledge Vault)"]
    end

    subgraph Agent_Layer ["Agent & Inference Harness"]
        ZA["Zed Agent Harness (agent_servers: zed-agent)"]
        LLM_GW["LiteLLM Gateway (:4000)"]
    end

    subgraph Inference_Engine ["Ollama Daemon (:11434)"]
        OM_LOCAL["Local Weights (Metal GPU)\n- qwen3.5:9b\n- gemma4:12b\n- d1:3b\n- nimble-v3:9b"]
        OM_CLOUD["Cloud Proxy Streams\n- glm-5.3-flash:cloud\n- deepseek-v4.1-flash:cloud\n- kimi-k3.1-pro:cloud\n- hy4:cloud\n- kimi-k2.7-code:cloud\n- gpt-oss:120b:cloud"]
    end

    subgraph Training_Layer ["Training & Adaptation"]
        UNSLOTH["Unsloth (QLoRA / Triton Kernels)"]
        GGUF_EXP["GGUF Export"]
    end

    subgraph Storage_Layer ["Data & Repository Infrastructure"]
        GITEA["Gitea (Local Git Server)"]
        VEC["Vector DB (Qdrant / Chroma)"]
    end

    ZED --> ZA
    ZA -->|Exclusively Routes To| OM_LOCAL
    ZA -->|Exclusively Routes To| OM_CLOUD
    OBS -.->|RAG Queries| VEC
    UNSLOTH --> GGUF_EXP -->|Model Deployment| OM_LOCAL
    ZED -.->|Local Git Sync| GITEA
    LLM_GW -.->|Fallback Routing| OM_LOCAL
```

---
*Verified against environment standards and archived under `.10x/` specifications.*
