"""Operator CLI and guarded agent interface. Run from this tree or install workctl."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from .contracts import ContractError, load_json, render_story
from .controller import Controller


def parser():
    result = argparse.ArgumentParser(prog="workctl")
    result.add_argument("--repo", default=os.environ.get("WORKCTL_REPO", os.getcwd()))
    result.add_argument("--state", default=os.environ.get("WORKCTL_STATE"))
    result.add_argument("--operator-key-file", help="Operator-only commands; never expose this file to worker sessions")
    sub = result.add_subparsers(dest="command", required=True)
    for command in ("bootstrap", "integrate", "discover", "events", "mcp"):
        sub.add_parser(command)
    p = sub.add_parser("configure")
    p.add_argument("--file", required=True)
    p = sub.add_parser("register")
    for field in ("actor", "role", "session"):
        p.add_argument("--" + field, required=True)
    p = sub.add_parser("new")
    p.add_argument("--story", required=True)
    p.add_argument("--title", required=True)
    for command in ("inspect", "claim", "release", "heartbeat", "checks", "advise"):
        p = sub.add_parser(command)
        p.add_argument("--story", required=True)
    for command in ("confirm", "handoff", "review"):
        p = sub.add_parser(command)
        p.add_argument("--story", required=True)
        p.add_argument("--file", required=True)
    p = sub.add_parser("render")
    p.add_argument("--story", required=True)
    p.add_argument("--out")
    p = sub.add_parser("decision")
    p.add_argument("--story", required=True)
    p.add_argument("--reason", default="criteria_semantics", choices=("criteria_semantics", "scope_ambiguity", "handoff_completeness"))
    p = sub.add_parser("packet")
    p.add_argument("--story", required=True)
    p.add_argument("--target-role", choices=("lead", "implementer", "reviewer"), required=True)
    for command in ("gate", "audit"):
        p = sub.add_parser(command)
        if command == "gate":
            p.add_argument("--story", required=True)
        p.add_argument("--gate", choices=("implementation", "review", "complete"), default="complete")
    p = sub.add_parser("run")
    p.add_argument("--story", required=True)
    p.add_argument("argv", nargs=argparse.REMAINDER, help="-- followed by an explicitly chosen agent command")
    return result


def main(argv=None):
    args = parser().parse_args(argv)
    root = Path(args.repo).resolve()
    state = Path(args.state).expanduser().resolve() if args.state else (
        Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state"))) /
        "jev-agent-harness" / hashlib.sha256(str(root).encode()).hexdigest()[:16])
    try:
        if args.command == "bootstrap":
            value = Controller.bootstrap(root, state)
        else:
            controller = Controller(root, state)
            token = os.environ.get("WORKCTL_TOKEN", "")

            def operator_key():
                path = Path(args.operator_key_file) if args.operator_key_file else state / "operator.key"
                return path.read_text().strip()

            command = args.command
            if command == "configure":
                value = controller.configure(operator_key(), load_json(Path(args.file)))
            elif command == "register":
                value = controller.register(operator_key(), args.actor, args.role, args.session)
            elif command == "new":
                value = controller.create_story(operator_key(), args.story, args.title)
            elif command == "integrate":
                value = controller.integrate(operator_key())
            elif command == "confirm":
                value = controller.confirm(operator_key(), args.story, load_json(Path(args.file)))
            elif command == "inspect":
                value = controller.inspect(args.story)
            elif command == "discover":
                value = controller.discover_skills()
            elif command == "events":
                value = controller.verify_events()
            elif command == "render":
                text = render_story(controller.read_story(args.story))
                if args.out:
                    Path(args.out).write_text(text)
                    value = {"path": str(Path(args.out).resolve())}
                else:
                    sys.stdout.write(text)
                    return 0
            elif command == "mcp":
                from .mcp import serve
                return serve(controller, token)
            elif command == "gate":
                value = controller.evaluate_gate(token, args.story, args.gate)
            elif command == "audit":
                value = controller.audit(token, args.gate)
            elif command == "claim":
                value = controller.claim_next_step(token, args.story)
            elif command == "release":
                value = controller.release_claim(token, args.story)
            elif command == "heartbeat":
                value = controller.heartbeat(token, args.story)
            elif command == "checks":
                value = controller.run_checks(token, args.story)
            elif command == "advise":
                value = controller.advise(token, args.story)
            elif command == "decision":
                value = controller.decision(token, args.story, args.reason)
            elif command == "packet":
                value = controller.communication_packet(token, args.story, args.target_role)
            elif command == "handoff":
                value = controller.record_handoff(token, args.story, load_json(Path(args.file)))
            elif command == "review":
                value = controller.record_review(token, args.story, load_json(Path(args.file)))
            elif command == "run":
                chosen = args.argv[1:] if args.argv[:1] == ["--"] else args.argv
                if not chosen:
                    raise ContractError("Specify an agent executable after --")
                controller.claim_next_step(token, args.story)
                try:
                    process = subprocess.run(chosen, cwd=root, shell=False)
                finally:
                    controller.release_claim(token, args.story)
                return process.returncode
            else:
                raise ContractError("Unknown command")
        print(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False))
        return 1 if isinstance(value, dict) and value.get("passed") is False else 0
    except (ContractError, ValueError, TypeError, KeyError, OSError) as exc:
        message = str(exc) if isinstance(exc, (ContractError, OSError)) else "Malformed input"
        print(json.dumps({"error": message}), file=sys.stderr)
        return 2
