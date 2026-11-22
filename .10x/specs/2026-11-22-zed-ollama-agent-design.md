# Spec: Zed Ollama Agent Harness Configuration & Inference Environment

**Date:** 2026-11-22
**Feature:** `zed-ollama-agent`
**Status:** Validated & Approved

## 1. Executive Summary & Objective
Transform the Zed editor environment into an exclusive, local/cloud Ollama inference workstation. The Zed Agent harness within the Agent Registry will rely exclusively on Ollama as its inference engine, disabling external ACP agents (Claude, Codex, Antigravity, OpenCode). All user-designated local models (`qwen3.5:9b`, `gemma4:12b`, `d1:3b`, `nimble-v3:9b`) and cloud models (`kimi-k3.1-pro:cloud`, `glm-5.3-flash:cloud`, `deepseek-v4.1-flash:cloud`, `hy4:cloud`, `kimi-k2.7-code:cloud`, `gpt-oss:120b:cloud`) are provisioned in Ollama and registered in Zed.

Additionally, a comprehensive, 100% accurate Future Technology Profile document is established covering the user's complete future engineering ecosystem.

## 2. Architectural Blueprint & Boundaries

### 2.1 Zed Agent & Inference Configuration (`~/.config/zed/settings.json`)
- **`agent_servers` (Agent Registry)**: Restrict to `zed-agent` only, setting Ollama as the underlying engine. Purge external ACP agents (`antigravity-acp`, `claude-acp`, `codex-acp`, `opencode-v2`).
- **`language_models.ollama`**: Explicitly configure endpoint `http://localhost:11434` with all local and cloud available models.
- **`agent` (Zed Agent Panel & Inline Assistant)**:
  - `default_model`: `{"provider": "ollama", "model": "glm-5.3-flash:cloud", "enable_thinking": true}`
  - `inline_assistant_model`: `{"provider": "ollama", "model": "deepseek-v4.1-flash:cloud", "enable_thinking": true}`
  - `favorite_models`: All designated cloud and local Ollama models.
- **`edit_predictions`**: Set provider to `ollama` with `api_url: "http://localhost:11434"`.

### 2.2 Ollama Runtime & Model Provisioning
- **Ollama Engine**: Local daemon at `127.0.0.1:11434`.
- **Cloud Models Pulled**:
  - `kimi-k3.1-pro:cloud`
  - `glm-5.3-flash:cloud`
  - `deepseek-v4.1-flash:cloud`
  - `hy4:cloud`
  - `kimi-k2.7-code:cloud`
  - `gpt-oss:120b:cloud`
- **Local Models Pulled**:
  - `qwen3.5:9b` (~6.1 GB)
  - `gemma4:12b` (~7.5 GB)
  - `d1:3b` (~3.5 GB)
  - `nimble-v3:9b` (~8.9 GB)
  Total storage allocation: ~26 GB well within the 66 GB available volume.

## 3. Technology Profile Scope
Comprehensive documentation and operational guide for:
1. Ollama (local daemon + cloud model routing)
2. Zed, Zed Agent, & Zed Agent Registry
3. Unsloth (LoRA/QLoRA post-training & fine-tuning)
4. Gemini ecosystem
5. OpenCode
6. Claude ecosystem
7. Codex ecosystem
8. LiteLLM (unified model gateway)
9. Obsidian (knowledge management & local markdown vaults)
10. Gitea (self-hosted local git version control)
11. OCaml (pure functional programming, opam, dune)
12. Python (modern toolchain, uv, virtual environments)
13. Rust (cargo, toolchain, systems engineering)
14. JavaScript & TypeScript (Node, Bun, modern ES)
15. JSON & JSONC schemas
16. Markdown & GFM standards
17. Vector Databases (Chroma, Qdrant, Milvus, LanceDB, pgvector)

## 4. Verification & Hard Gates
- Syntax & JSON validity of `~/.config/zed/settings.json` verified.
- `ollama list` confirms all cloud and local models active.
- `agent_servers` verification proves `zed-agent` is the sole registered agent server.
