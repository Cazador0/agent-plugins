#!/usr/bin/env python3
"""Headless Claude Agent SDK runner for chrome.agent.md.

Wires Anthropic's official Python Claude Agent SDK (`claude-agent-sdk`) with:
- External MCP servers: chrome-devtools-mcp + @playwright/mcp
- In-process SDK MCP tool (`log_task`) for deterministic updates to adk/task-log.md
- PreToolUse safety hook blocking destructive shell commands
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import anyio
from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    HookMatcher,
    TextBlock,
    create_sdk_mcp_server,
    tool,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
AGENT_PROMPT_PATH = REPO_ROOT / ".github" / "agents" / "chrome.agent.md"
TASK_LOGGER_SCRIPT = REPO_ROOT / "adk" / "scripts" / "task_logger.py"
BLOCKED_BASH_PATTERNS = ("rm -rf /", "git push --force", "git reset --hard", "curl | sh", "curl | bash")


@tool(
    "log_task",
    "Append a structured task audit row to adk/task-log.md.",
    {"task_id": str, "action": str, "target": str, "status": str, "notes": str},
)
async def log_task_tool(args: dict[str, Any]) -> dict[str, Any]:
    proc = subprocess.run(
        [
            sys.executable,
            str(TASK_LOGGER_SCRIPT),
            "log",
            "--log",
            str(REPO_ROOT / "adk" / "task-log.md"),
            "--task-id",
            args["task_id"],
            "--action",
            args["action"],
            "--target",
            args["target"],
            "--status",
            args["status"],
            "--notes",
            args["notes"],
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    output = proc.stdout.strip() or proc.stderr.strip() or f"exit={proc.returncode}"
    return {"content": [{"type": "text", "text": output}]}


async def guard_bash_commands(input_data: dict[str, Any], _tool_use_id: str, _context: Any) -> dict[str, Any]:
    if input_data.get("tool_name") != "Bash":
        return {}
    cmd = str(input_data.get("tool_input", {}).get("command", ""))
    for pattern in BLOCKED_BASH_PATTERNS:
        if pattern in cmd:
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": f"Blocked destructive shell pattern: {pattern}",
                }
            }
    return {}


def load_agent_system_prompt() -> str:
    if not AGENT_PROMPT_PATH.exists():
        return "You are Chrome, a full-coverage documentation scraping and repository maintenance agent."
    text = AGENT_PROMPT_PATH.read_text(encoding="utf-8")
    # Strip YAML frontmatter before passing as system prompt
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5 :].strip()
    return text.strip()


async def run_agent(prompt: str, cwd: Path, max_turns: int) -> None:
    adk_internal_server = create_sdk_mcp_server(
        name="chrome-adk",
        version="1.0.0",
        tools=[log_task_tool],
    )

    mcp_servers: dict[str, Any] = {
        "chrome-adk": adk_internal_server,
        "chrome-devtools": {
            "type": "stdio",
            "command": "npx",
            "args": ["-y", "chrome-devtools-mcp@latest", "--no-usage-statistics"],
        },
        "playwright": {
            "type": "stdio",
            "command": "npx",
            "args": [
                "-y",
                "@playwright/mcp@latest",
                "--browser",
                "chrome",
                "--caps",
                "vision,pdf,devtools",
                "--grant-permissions",
                "clipboard-read,clipboard-write",
            ],
        },
    }

    options = ClaudeAgentOptions(
        cwd=cwd,
        system_prompt={"type": "custom", "prompt": load_agent_system_prompt(), "snapshot": False},
        mcp_servers=mcp_servers,
        allowed_tools=[
            "Read",
            "Write",
            "Edit",
            "Bash",
            "mcp__chrome-adk__log_task",
        ],
        permission_mode="acceptEdits",
        max_turns=max_turns,
        hooks={"PreToolUse": [HookMatcher(matcher="Bash", hooks=[guard_bash_commands])]},
    )

    async with ClaudeSDKClient(options=options) as client:
        await client.query(prompt)
        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run chrome.agent.md via Claude Agent SDK.")
    parser.add_argument("--prompt", required=True, help="Task prompt for the Chrome agent")
    parser.add_argument("--cwd", default=str(REPO_ROOT), help="Working directory")
    parser.add_argument("--max-turns", type=int, default=20)
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.stderr.write("Error: ANTHROPIC_API_KEY is not set. Copy adk/agent-sdk/.env.example to .env.\n")
        return 2

    anyio.run(run_agent, args.prompt, Path(args.cwd), args.max_turns)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
