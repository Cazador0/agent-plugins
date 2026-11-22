# SDE Decision: What Was Built & Configuration Changes Applied

- **Changes Applied**:
  1. Updated `~/.config/zed/settings.json` with JSONC parser.
  2. Stripped third-party ACP servers (`claude-acp`, `codex-acp`, `antigravity-acp`, `opencode-v2`) from `agent_servers`, retaining exclusively `zed-agent`.
  3. Inserted `language_models.ollama` block pointing to `http://localhost:11434` with all 10 local and cloud models.
  4. Configured `agent.default_model` to `glm-5.3-flash:cloud` and `inline_assistant_model` to `deepseek-v4.1-flash:cloud`.
  5. Established `edit_predictions` pointing to `ollama` with `qwen3.5:9b`.
  6. Pulled all 6 cloud models and local models (`d1:3b`, `qwen3.5:9b`, `gemma4:12b`, `nimble-v3:9b`).
  7. Authored `docs/future_technology_stack_profile.md` containing the exhaustive 17-technology architectural reference.
