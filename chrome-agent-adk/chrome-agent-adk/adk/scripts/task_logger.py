#!/usr/bin/env python3
"""Deterministic CLI logger for adk/task-log.md.

Appends structured session blocks and task audit rows without corrupting
existing Markdown tables.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
from pathlib import Path

VALID_STATUSES = ("IN_PROGRESS", "COMPLETED", "PARTIAL", "BLOCKED", "FAILED")


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def default_session_id() -> str:
    return f"SES-{dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d-%H%M%S')}"


def sanitize_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}")
    tmp.write_text(content, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def ensure_log_exists(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8")
    scaffold = (
        "# Chrome Agent Session Task Log (`task-log.md`)\n\n"
        "## Session Index\n\n"
        "| Session ID | Date (UTC) | Target / Scope | Output Root | Coverage | Status |\n"
        "|---|---|---|---|---|---|\n\n"
        "## Session Log Entries\n"
    )
    atomic_write(path, scaffold)
    return scaffold


def cmd_start(args: argparse.Namespace) -> int:
    log_path = Path(args.log)
    text = ensure_log_exists(log_path)
    ts = utc_now()
    session_id = args.session or default_session_id()

    index_row = (
        f"| `{sanitize_cell(session_id)}` | {ts} | "
        f"{sanitize_cell(args.target)} | `{sanitize_cell(args.output_root)}` | "
        f"pending | `IN_PROGRESS` |"
    )

    marker = "## Session Log Entries"
    if marker in text:
        head, tail = text.split(marker, 1)
        head = head.rstrip() + "\n" + index_row + "\n\n"
        text = head + marker + tail
    else:
        text = text.rstrip() + "\n" + index_row + "\n"

    session_block = (
        f"\n### Session `{session_id}` — {sanitize_cell(args.target)}\n\n"
        f"- **Started (UTC)**: `{ts}`\n"
        f"- **Agent**: `chrome.agent.md`\n"
        f"- **Target**: {sanitize_cell(args.target)}\n"
        f"- **Output Root**: `{sanitize_cell(args.output_root)}`\n\n"
        "| Timestamp (UTC) | Task ID | Action | Target / Path | Result | Notes |\n"
        "|---|---|---|---|---|---|\n"
        f"| `{ts}` | `T-000` | `SESSION_START` | `{sanitize_cell(args.target)}` | `IN_PROGRESS` | Session initialized |\n"
    )
    text = text.rstrip() + "\n" + session_block
    atomic_write(log_path, text)
    print(session_id)
    return 0


def cmd_log(args: argparse.Namespace) -> int:
    log_path = Path(args.log)
    text = ensure_log_exists(log_path)
    ts = utc_now()
    row = (
        f"| `{ts}` | `{sanitize_cell(args.task_id)}` | `{sanitize_cell(args.action)}` | "
        f"`{sanitize_cell(args.target)}` | `{args.status}` | {sanitize_cell(args.notes)} |"
    )

    if args.session:
        header = f"### Session `{args.session}`"
        idx = text.find(header)
        if idx != -1:
            next_idx = text.find("\n### Session `", idx + len(header))
            if next_idx == -1:
                text = text.rstrip() + "\n" + row + "\n"
            else:
                text = text[:next_idx].rstrip() + "\n" + row + "\n\n" + text[next_idx:].lstrip("\n")
            atomic_write(log_path, text)
            print(row)
            return 0

    text = text.rstrip() + "\n" + row + "\n"
    atomic_write(log_path, text)
    print(row)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Append deterministic session/task entries to task-log.md")
    sub = parser.add_subparsers(dest="command", required=True)

    p_start = sub.add_parser("start", help="Start a new session block")
    p_start.add_argument("--log", default="adk/task-log.md")
    p_start.add_argument("--session", default="")
    p_start.add_argument("--target", required=True)
    p_start.add_argument("--output-root", default="knowledge/scraped")
    p_start.set_defaults(func=cmd_start)

    p_log = sub.add_parser("log", help="Append a task row to a session")
    p_log.add_argument("--log", default="adk/task-log.md")
    p_log.add_argument("--session", default="")
    p_log.add_argument("--task-id", default="T-001")
    p_log.add_argument("--action", required=True)
    p_log.add_argument("--target", required=True)
    p_log.add_argument("--status", choices=VALID_STATUSES, default="COMPLETED")
    p_log.add_argument("--notes", default="")
    p_log.set_defaults(func=cmd_log)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
