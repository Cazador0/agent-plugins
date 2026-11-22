# CTO Decision: Zed Ollama Agent Exclusivity

- **Feature**: `zed-ollama-agent`
- **Verdict**: Build / Reconfigure locally.
- **Strategic Direction**: Consolidate Zed's inference layer strictly onto Ollama. Purging external ACP servers (`antigravity-acp`, `claude-acp`, `codex-acp`, `opencode-v2`) guarantees that Zed Agent harness runs with zero accidental egress or unwanted external dependencies.
- **Model Portfolio Strategy**: Deploy a balanced hybrid portfolio — fast cloud inference models (`glm-5.3-flash:cloud`, `deepseek-v4.1-flash:cloud`, `kimi-k3.1-pro:cloud`, `hy4:cloud`, `kimi-k2.7-code:cloud`, `gpt-oss:120b:cloud`) for deep reasoning and code completion alongside resilient local models (`qwen3.5:9b`, `gemma4:12b`, `d1:3b`, `nimble-v3:9b`) for offline capability.
