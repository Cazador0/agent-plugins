# Privacy Policy — design-dev-bridge

**Effective date:** 2026-07-13

design-dev-bridge is a plugin for Claude Code consisting of four skills
(instruction files). This policy explains what data the plugin handles.

## What this plugin collects

**Nothing.** design-dev-bridge contains no telemetry, no analytics, no
account system, and no server operated by the author. It consists solely
of skill instruction files (`SKILL.md`) that run inside your own Claude
Code session. The author receives no data of any kind from your use of
the plugin.

## How your data flows when the skills run

The skills instruct Claude Code to work with data you already control.
Two external parties may process data as part of that work — both under
your own accounts and configurations, not the author's:

- **Anthropic (Claude Code).** The skills run inside Claude Code, so any
  code or design data Claude reads while executing them is processed
  under your agreement with Anthropic, exactly as with any other Claude
  Code usage. See [Anthropic's Privacy Policy](https://www.anthropic.com/legal/privacy).
- **Figma (only for `figma-to-code` and `code-to-figma`).** These two
  skills use the Figma MCP server that *you* have configured in your own
  environment, authenticated with your own Figma account. Design data
  flows directly between Figma and your Claude Code session under
  [Figma's Privacy Policy](https://www.figma.com/legal/privacy/). The
  author is not in that path.

`handoff-to-code` and `write-design-system-doc` operate on local files
only and require no external service. `write-design-system-doc` is
deliberately designed to avoid third-party plugins, MCP servers, and
SaaS in its workflow.

## Data retention

The author retains no data because the author receives no data.

## Changes

Changes to this policy are published as commits to this repository:
https://github.com/hirokimu/design-dev-bridge

## Contact

Questions about this policy: open an issue at
https://github.com/hirokimu/design-dev-bridge/issues
