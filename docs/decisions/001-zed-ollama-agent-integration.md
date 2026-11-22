# ADR-001: Exclusively Pinning Zed Agent Registry & Inference Engine to Ollama

> **Provenance.** Recovered verbatim from commit `594b2a8`, where this file was
> `.10x/adrs/001-zed-ollama-agent-integration.md` and formed part of a 12-role
> engineering-council delivery (spec → ADR → verification review → handoff). Those
> `.10x/` artifacts were removed from `main` by commit `5bdde53`; this decision record
> is re-published here on 2026-11-22 as a curated, durable record. Environment-specific
> claims below (model tags, `~/.config/zed/settings.json`, storage figures) describe the
> state at decision time and have **not** been re-verified. Do not treat them as a
> description of current machine state.

**Status:** Accepted
**Date:** 2026-11-22
**Feature:** `zed-ollama-agent`

## Context
Zed editor supports both internal language model providers (Anthropic, OpenAI, Ollama, Google) and external ACP (Agent Client Protocol) agent servers declared under `agent_servers`. The user requires Ollama to be the default and ONLY inference machine that can run the Zed Agent harness within the Agent Registry, purging non-Ollama ACP external agent servers, and installing both local and cloud models.

## Decision
1. Purge all third-party external ACP agent server definitions (`antigravity-acp`, `claude-acp`, `codex-acp`, `opencode-v2`) from `settings.json`, leaving `zed-agent` as the sole agent registered.
2. In `settings.json`, establish an explicit `language_models.ollama` configuration pointing to `http://localhost:11434` with all local and cloud models declared.
3. Set `agent.default_model` to `glm-5.3-flash:cloud` (Ollama provider) with thinking enabled.
4. Set `agent.inline_assistant_model` to `deepseek-v4.1-flash:cloud` (Ollama provider) with thinking enabled.
5. Populate `agent.favorite_models` with all 6 cloud models and all local models.
6. Pull all models through Ollama runtime.

## Consequences
- **Positive**: Strict privacy, zero accidental queries sent to unauthorized external ACP servers, unified model management through Ollama CLI and REST API.
- **Negative / Trade-offs**: Local models require sufficient RAM/VRAM and disk space (~26 GB download), which was validated against the system's 66 GB available storage.
