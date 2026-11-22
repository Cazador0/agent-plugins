#!/usr/bin/env python3
"""Start, resume and ask a spec-driven context session without network or model calls."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import date
from pathlib import Path

import clarify
import contextctl
from context_common import VERSION, finish, identity, load_manifest, lock, now, read_json, write_json


def load_run(state):
    state = Path(state).resolve(strict=True)
    run = read_json(state / "run.json")
    if run.get("schema_version") != VERSION or run.get("run_id") != identity({k: v for k, v in run.items() if k != "run_id"}):
        raise ValueError("Session configuration fingerprint mismatch")
    if state != Path(run["state"]) or state.is_relative_to(Path(run["root"]).resolve()):
        raise ValueError("Session state was moved or is inside the source folder; start a freshly bound run")
    m = load_manifest(run["manifest"])
    if m["root"] != run["root"] or m["snapshot_id"] != run["snapshot_id"]:
        raise ValueError("Session snapshot binding mismatch")
    return state, run, m


def status(state, limit=3):
    _, run, m = load_run(state)
    q, _ = clarify.load_queue(run["queue"])
    overlays, pending = clarify.resolved(run["queue"], run["answers"], m["snapshot_id"])
    nodes = contextctl.load_nodes(run["manifest"])
    reviews = read_json(run["reviews"]) if Path(run["reviews"]).exists() else {}
    if reviews and reviews.get("snapshot_id") != m["snapshot_id"]:
        raise ValueError("Review ledger belongs to another snapshot")
    by_id = {n["id"]: n for n in nodes}
    records = reviews.get("chunks", {})
    for cid, record in records.items():
        if cid not in by_id or record.get("ref") != by_id[cid]:
            raise ValueError("Review record is not bound to an actual source chunk")
    counts = Counter(r["state"] for r in records.values())
    fresh = contextctl.freshness(run["manifest"])
    return {
        "run_id": run["run_id"], "state": str(Path(state).resolve()),
        "root": m["root"], "snapshot_id": m["snapshot_id"], "freshness": fresh,
        "coverage": {"discovered_markdown": len(m["files"]),
                     "source_status": dict(Counter(f["status"] for f in m["files"])),
                     "retained_bytes": sum(f.get("bytes", 0) for f in m["files"]),
                     "total_chunks": len(nodes), "reviewed_chunks": len(records),
                     "understood_chunks": counts["understood"], "questioned_chunks": counts["questioned"],
                     "walk_errors": m["walk_errors"], "boundaries": m["scope"]["boundaries"]},
        "resolved_decisions": overlays, "pending_questions": len(pending),
        "questions": pending[:limit], "manifest": run["manifest"],
        "reviews": run["reviews"], "queue": run["queue"], "answers": run["answers"],
        "packet": run["packet"], "handoff": run["handoff"],
        "limits": ["Inventory is not semantic review. Read and interpret every in-scope chunk for a full-corpus review.",
                   "Heuristic questions are incomplete; add source-bound semantic findings before resolving context.",
                   "No model invocation, source edit, memory promotion or universal host hook runs automatically."]}


def refresh(state):
    state, run, _ = load_run(state)
    with lock(state / "session-write"):
        report = status(state)
        if not report["freshness"]["fresh"]:
            raise ValueError("Session sources changed; start a new state directory with --previous pointing to this manifest")
        packet = contextctl.packet(run["manifest"], run["objective"], run["phase"], run["budget_chars"],
                                   reviews=run["reviews"] if Path(run["reviews"]).exists() else None,
                                   queue=run["queue"], answers=run["answers"])
        write_json(run["packet"], packet)
        handoff = (read_json(run["handoff"]) if Path(run["handoff"]).exists()
                   else json.loads(contextctl.resource("templates/handoff.json")))
        coverage = report["coverage"]
        handoff.update(objective=run["objective"], host=run["host"], root=run["root"],
                       git_head=load_manifest(run["manifest"])["git"]["head"],
                       branch=load_manifest(run["manifest"])["git"]["branch"],
                       snapshot_manifest=run["manifest"], snapshot_id=run["snapshot_id"], phase=run["phase"],
                       review_coverage={"discovered_files": coverage["discovered_markdown"],
                                        "indexed_files": coverage["source_status"].get("indexed", 0),
                                        "total_chunks": coverage["total_chunks"],
                                        "understood_chunks": coverage["understood_chunks"],
                                        "questioned_chunks": coverage["questioned_chunks"],
                                        "excluded_boundaries": coverage["boundaries"]},
                       decisions=report["resolved_decisions"], queue_path=run["queue"], answers_path=run["answers"],
                       pending_question_ids=packet["pending_question_ids"])
        if coverage["reviewed_chunks"] < coverage["total_chunks"]:
            handoff["next_action"] = "Read remaining source chunks and record interpretations; add semantic findings."
        elif report["pending_questions"]:
            handoff["next_action"] = "Ask the next material questions and record actual answers."
        else:
            handoff["next_action"] = "Continue the source-backed specification task; evaluate only explicitly selected lessons."
        write_json(run["handoff"], handoff)
        return {**report, "packet_selected_chunks": packet["coverage"]["selected_chunks"],
                "packet_omitted_chunks": len(packet["omitted_chunk_ids"])}


def start(root, state, objective, phase="general", host="portable", budget=16000,
          exclude=(), max_bytes=8388608, findings=None, previous=None, today=None):
    root, state = Path(root).resolve(strict=True), Path(state).resolve()
    if not objective.strip() or budget < 200 or max_bytes < 1:
        raise ValueError("Set a nonempty objective, a budget >=200 and a positive max-bytes")
    if state.is_relative_to(root) or (state.exists() and any(state.iterdir())):
        raise ValueError("Choose a new, empty session state directory outside the source folder")
    state.mkdir(parents=True, mode=0o700, exist_ok=True)
    with lock(state / "initialize"):
        contextctl.scan(root, state / "snapshot", exclude, max_bytes)
        manifest = state / "snapshot/manifest.json"
        q = clarify.build(manifest, previous, findings, today)
        write_json(state / "questions.json", q, exclusive=True)
        m = load_manifest(manifest)
        run = {"schema_version": VERSION, "created_at": now(), "state": str(state), "root": str(root),
               "objective": objective, "phase": phase, "host": host, "budget_chars": budget,
               "snapshot_id": m["snapshot_id"], "manifest": str(manifest),
               "queue": str(state / "questions.json"), "answers": str(state / "answers.json"),
               "reviews": str(state / "reviews.json"), "packet": str(state / "context-packet.json"),
               "handoff": str(state / "handoff.json")}
        run["run_id"] = identity(run)
        write_json(state / "run.json", run, exclusive=True)
    return refresh(state)


def refine(state, findings):
    state, run, m = load_run(state)
    with lock(state / "session-write"), lock(run["answers"]):
        if not contextctl.freshness(run["manifest"])["fresh"]:
            raise ValueError("Sources changed; start a new run before refining questions")
        q, _ = clarify.load_queue(run["queue"])
        if clarify.decisions(run["answers"], q)["events"]:
            raise ValueError("Answers already exist; start a new run for a revised question set and retain this history")
        items = {x["id"]: x for x in q["questions"]}
        for f in read_json(findings):
            item = clarify.question(m, f.get("kind", "semantic_conflict"), f["prompt"], f["evidence"],
                                    f.get("priority", 1), f.get("choices"), f.get("detail", ""))
            items[item["id"]] = item
        revised = {**q, "created_at": now(), "questions": sorted(items.values(), key=lambda x: (x["priority"], x["id"]))}
        revised["queue_id"] = clarify.queue_fingerprint(revised)
        if revised["queue_id"] != q["queue_id"]:
            archive = state / "question-history" / (q["queue_id"] + ".json")
            if not archive.exists():
                write_json(archive, q, exclusive=True)
            write_json(run["queue"], revised)
    return refresh(state)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("start")
    p.add_argument("--root", required=True); p.add_argument("--state", required=True)
    p.add_argument("--objective", required=True); p.add_argument("--host", default="portable")
    p.add_argument("--phase", choices=["general", "constitution", "specify", "clarify", "plan", "checklist", "tasks", "analyze", "implement", "converge"], default="general")
    p.add_argument("--budget-chars", type=int, default=16000); p.add_argument("--max-bytes", type=int, default=8388608)
    p.add_argument("--exclude", action="append", default=[]); p.add_argument("--findings")
    p.add_argument("--previous"); p.add_argument("--today", type=date.fromisoformat)
    for name in ("status", "resume", "ask"):
        p = commands.add_parser(name); p.add_argument("--state", required=True)
        if name in ("status", "ask"):
            p.add_argument("--limit", type=int, default=3)
        if name == "ask":
            p.add_argument("--actor", required=True)
    p = commands.add_parser("refine")
    p.add_argument("--state", required=True); p.add_argument("--findings", required=True)
    args = parser.parse_args()
    if getattr(args, "limit", 3) not in (1, 2, 3):
        raise ValueError("Ask one to three questions per round")
    if args.command == "start":
        result = start(args.root, args.state, args.objective, args.phase, args.host, args.budget_chars,
                       args.exclude, args.max_bytes, args.findings, args.previous, args.today)
    elif args.command == "resume":
        result = refresh(args.state)
    elif args.command == "refine":
        result = refine(args.state, args.findings)
    elif args.command == "ask":
        _, run, _ = load_run(args.state)
        if not contextctl.freshness(run["manifest"])["fresh"]:
            raise ValueError("Session is stale; start a newly bound run before asking")
        clarify.ask(run["queue"], run["answers"], args.actor, args.limit)
        result = refresh(args.state)
    else:
        result = status(args.state, args.limit)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    finish(main)
