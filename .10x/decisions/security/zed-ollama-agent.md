# Security Audit: Inference Isolation & Data Sovereignty

- **ACP Agent Purge**: Pruning `antigravity-acp`, `claude-acp`, `codex-acp`, and `opencode-v2` prevents unmonitored external socket or stdio connections initiated by third-party extension agents.
- **Local Sovereignty**: Local models (`qwen3.5:9b`, `gemma4:12b`, `d1:3b`, `nimble-v3:9b`) run strictly against `127.0.0.1:11434` with zero external network egress.
- **Credential Safety**: No raw API secrets are exposed in plaintext dotfiles; cloud routing relies on Ollama's unified authorization protocol.
