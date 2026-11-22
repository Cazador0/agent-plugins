# Architect Decision: Component Design & Schema Mapping

- **Boundary**: All model inference requests originate from Zed's `agent`, `assistant`, or `language_models` modules and route to `http://localhost:11434`.
- **Schema Mapping**:
  - `agent_servers`: Exclusively retain `"zed-agent"`.
  - `language_models`: Add `"ollama"` block.
  - `agent`: Restrict all models to `provider: "ollama"`.
- **Failure Modes & Fallback**: If local GPU memory is pressured during large tasks, the user can instantly switch to cloud-tagged Ollama models (`glm-5.3-flash:cloud`, `deepseek-v4.1-flash:cloud`) that consume near-zero local compute.
