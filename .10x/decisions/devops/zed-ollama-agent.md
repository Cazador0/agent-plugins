# DevOps Runbook: Zed & Ollama Service Management

- **Ollama Daemon Management**:
  - Check status: `curl http://localhost:11434/api/tags`
  - Start daemon (if inactive): `ollama serve` (or launch Ollama macOS menu-bar app).
  - List active models: `ollama list`
- **Rollback Procedure**:
  - In the event of configuration discrepancy, restore previous Zed settings:
    `cp ~/.config/zed/settings.json.bak-<timestamp> ~/.config/zed/settings.json`
