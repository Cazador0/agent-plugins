# Staff Engineer Guidance: Safe In-Place Configuration

- **Safety Rule**: Create an automated timestamped backup of `~/.config/zed/settings.json` prior to mutation.
- **JSON Structure**: Preserve all existing non-AI preferences (telemetry, toolbar, bracket colorization, ssh connections, tool permissions) while surgically modifying `agent_servers`, `agent`, `language_models`, and `edit_predictions`.
