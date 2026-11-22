# Product Manager Decision: User Stories & Acceptance Criteria

- **User Story 1**: As an engineer in Zed, when I launch the Zed Agent harness, Ollama is the sole inference provider available in the Agent Registry.
- **User Story 2**: When coding in Zed, I can select from my curated list of local models and cloud models with sub-second switching.
- **User Story 3**: I have a comprehensive, 100% accurate reference profile for all technologies I will work with in the future.
- **Acceptance Criteria**:
  1. `settings.json` has `agent_servers` containing only `zed-agent`.
  2. `language_models.ollama` explicitly maps all local and cloud models.
  3. All 6 cloud models and all local models (`qwen3.5:9b`, `gemma4:12b`, `d1:3b`, `nimble-v3:9b`) are pulled and verified in Ollama.
  4. Technology profile markdown document is generated and archived.
