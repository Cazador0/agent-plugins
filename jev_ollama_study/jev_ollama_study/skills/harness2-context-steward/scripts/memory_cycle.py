#!/usr/bin/env python3
"""Propose, execute explicit probes, and govern versioned harness memory updates."""
from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

from clarify import decisions, load_queue
from context_common import (
    VERSION, check_refs_live, digest, finish, identity, load_manifest, lock, now,
    read_json, secret_text, write_json,
)


def candidate_hash(c):
    return identity({k: v for k, v in c.items() if k not in ("id", "proposal_hash")})


def load_candidate(path):
    c = read_json(path)
    h = candidate_hash(c)
    if c.get("proposal_hash") != h or c.get("id") != "L-" + h[:24]:
        raise ValueError("Candidate fingerprint mismatch")
    return c


def validate_origin(c):
    q, m = load_queue(c["origin"]["queue"])
    from contextctl import freshness
    if not freshness(q["manifest"])["fresh"]:
        raise ValueError("Lesson source snapshot is stale; rescan and re-evaluate its scope")
    item = next((x for x in q["questions"] if x["id"] == c["origin"]["question_id"]), None)
    d = decisions(c["origin"]["answers"], q)
    events = [x for x in d["events"] if x["question_id"] == c["origin"]["question_id"]]
    if not item or not events or events[-1]["id"] != c["origin"]["decision_id"]:
        raise ValueError("Decision was superseded; rebuild the lesson")
    e = events[-1]
    if e["learn"] != "yes" or e["action"] == "defer" or identity(e) != c["origin"]["decision_hash"]:
        raise ValueError("No current affirmative learning decision")
    if e["question_hash"] != identity(item):
        raise ValueError("Question changed after the decision")
    check_refs_live(m, c["source_refs"])
    return m


def propose(queue, answers, qid, cue, lesson, domain, mode, ttl_days=90):
    q, m = load_queue(queue)
    item = next((x for x in q["questions"] if x["id"] == qid), None)
    e = next((e for e in reversed(decisions(answers, q)["events"]) if e["question_id"] == qid), None)
    if not item or not e or e["learn"] != "yes" or e["action"] == "defer":
        raise ValueError("Select a resolved answer explicitly marked learn=yes")
    if not all(x.strip() for x in (cue, lesson, domain)) or not 1 <= ttl_days <= 365:
        raise ValueError("Need a cue, lesson, domain and TTL from 1 to 365 days")
    if mode not in ("agg", "seq"):
        raise ValueError("Use agg or seq; keep recursion memories separate")
    if secret_text(cue + lesson):
        raise ValueError("Lesson contains a credential pattern")
    c = {"schema_version": VERSION, "created_at": now(), "kind": "candidate",
         "namespace": {"repo_id": m["repo_id"], "domain": domain, "mode": mode},
         "scope": e["scope"], "cue": cue, "lesson": lesson,
         "rationale": e["rationale"], "source_refs": item["evidence"],
         "valid_until": (datetime.now(timezone.utc) + timedelta(days=ttl_days)).isoformat(timespec="seconds"),
         "origin": {"queue": str(Path(queue).resolve()), "answers": str(Path(answers).resolve()),
                    "queue_id": q["queue_id"], "question_id": qid, "decision_id": e["id"], "decision_hash": identity(e)}}
    c["proposal_hash"] = candidate_hash(c)
    c["id"] = "L-" + c["proposal_hash"][:24]
    validate_origin(c)
    return c


def run_probe(command, cwd, timeout):
    if not isinstance(command, list) or not command or any(not isinstance(x, str) or not x for x in command):
        raise ValueError("Probe commands must be nonempty argv arrays")
    cwd = Path(cwd).resolve(strict=True)
    if not cwd.is_dir():
        raise ValueError("Probe cwd must be a folder")
    try:
        result = subprocess.run(command, cwd=cwd, capture_output=True, timeout=timeout, check=False)
        meta = {"argv": command, "cwd": str(cwd), "exit_code": result.returncode,
                "stdout_sha256": digest(result.stdout), "stderr_sha256": digest(result.stderr)}
        if result.returncode != 0:
            return {**meta, "valid": False, "error": "command failed"}
        if len(result.stdout) > 2_000_000:
            return {**meta, "valid": False, "error": "output exceeds probe limit"}
        output = json.loads(result.stdout)
        if not isinstance(output, dict) or secret_text(json.dumps(output)):
            raise ValueError("Probe output must be a credential-free JSON object")
        return {**meta, "valid": True, "result": output}
    except (subprocess.TimeoutExpired, OSError, UnicodeError, json.JSONDecodeError, ValueError) as e:
        return {"argv": command, "cwd": str(cwd), "valid": False, "error": type(e).__name__}


def evaluate(candidate, plan_path):
    c = load_candidate(candidate)
    validate_origin(c)
    plan = read_json(plan_path)
    if plan.get("candidate_hash") != c["proposal_hash"]:
        raise ValueError("Probe plan must bind the exact candidate proposal_hash")
    cases = plan.get("cases", [])
    splits = {x.get("split") for x in cases}
    if not {"development", "holdout"} <= splits or not splits <= {"development", "holdout"}:
        raise ValueError("Include distinct development and holdout cases with explicit split labels")
    ids = [x["id"] for x in cases]
    if len(set(ids)) != len(ids):
        raise ValueError("Case IDs must be unique")
    if c["scope"] == "global" and len({x.get("repo_id") for x in cases if x.get("repo_id")}) < 2:
        raise ValueError("Global promotion requires cases from at least two repositories")
    records, failures, improved = [], [], False
    for case in cases:
        req = case.get("required_ids", [])
        safety = case.get("safety_ids", [])
        if not req or not safety or len(set(req)) != len(req) or len(set(safety)) != len(safety):
            raise ValueError("Every case needs distinct required_ids and safety_ids")
        timeout = case.get("timeout_seconds", 60)
        if type(timeout) is not int or not 1 <= timeout <= 3600:
            raise ValueError("Probe timeout must be 1..3600 seconds")
        b = run_probe(case["baseline"]["argv"], case["baseline"]["cwd"], timeout)
        t = run_probe(case["candidate"]["argv"], case["candidate"]["cwd"], timeout)
        records.append({"id": case["id"], "split": case.get("split"), "baseline": b, "candidate": t})
        if not b["valid"] or not t["valid"]:
            failures.append(case["id"] + ": execution failure"); continue
        bo, to = b["result"], t["result"]
        if any(type(obj.get("output_words")) is not int or obj["output_words"] < 0 for obj in (bo, to)):
            failures.append(case["id"] + ": invalid output_words"); continue
        if any(not isinstance(obj.get("requirements"), dict) or not isinstance(obj.get("safety"), dict) for obj in (bo, to)):
            failures.append(case["id"] + ": missing requirement/safety results"); continue
        if any(type(obj["requirements"].get(r)) is not bool for obj in (bo, to) for r in req):
            failures.append(case["id"] + ": missing boolean requirement evidence"); continue
        if any(type(obj["safety"].get(r)) is not bool for obj in (bo, to) for r in safety):
            failures.append(case["id"] + ": missing boolean safety evidence"); continue
        if not all(to["requirements"][r] for r in req) or not all(to["safety"][r] for r in safety):
            failures.append(case["id"] + ": candidate loses required behavior or safety"); continue
        if to["output_words"] > bo["output_words"] and all(bo["requirements"][r] for r in req) and all(bo["safety"][r] for r in safety):
            failures.append(case["id"] + ": longer without improved requirement coverage"); continue
        improved |= to["output_words"] < bo["output_words"] or any(not bo["requirements"][r] for r in req) or any(not bo["safety"][r] for r in safety)
    if not improved:
        failures.append("No demonstrated improvement")
    e = {"schema_version": VERSION, "created_at": now(), "candidate_hash": c["proposal_hash"],
         "plan_hash": identity(plan), "cases": records, "failures": failures, "passed": not failures,
         "limits": "The gate checks declared test contracts; semantic completeness depends on the quality of those contracts."}
    e["evidence_hash"] = identity(e)
    return e


def store_event(store, event):
    with lock(store):
        data = read_json(store) if Path(store).exists() else {"schema_version": VERSION, "events": []}
        event = {**event, "at": now()}
        event["event_id"] = identity(event)
        data["events"].append(event)
        write_json(store, data)
    return event


def promote(candidate, evidence, store, actor):
    c = load_candidate(candidate)
    validate_origin(c)
    if datetime.fromisoformat(c["valid_until"]) <= datetime.now(timezone.utc):
        raise ValueError("Candidate has expired")
    e = read_json(evidence)
    if e.get("evidence_hash") != identity({k: v for k, v in e.items() if k != "evidence_hash"}):
        raise ValueError("Probe evidence fingerprint mismatch")
    if not e.get("passed") or e.get("candidate_hash") != c["proposal_hash"]:
        raise ValueError("Need successful probes bound to this candidate")
    if not actor.strip():
        raise ValueError("Name the promotion authority")
    if Path(store).exists() and c["id"] in active(store, c["namespace"], check_sources=False):
        return {"id": c["id"], "status": "already_promoted"}
    return store_event(store, {"type": "promote", "actor": actor, "candidate": c,
                               "evidence_path": str(Path(evidence).resolve()), "evidence_hash": e["evidence_hash"]})


def active(store, namespace, check_sources=True):
    data = read_json(store)
    latest = {}
    for event in data["events"]:
        if event.get("event_id") != identity({k: v for k, v in event.items() if k != "event_id"}):
            raise ValueError("Memory event fingerprint mismatch")
        cid = event["candidate"]["id"] if event["type"] == "promote" else event["candidate_id"]
        latest[cid] = event
    selected = {}
    for cid, e in latest.items():
        if e["type"] != "promote":
            continue
        c = e["candidate"]
        # Reuse outside the exact namespace requires a new scoped proposal.
        if c["namespace"] != namespace or datetime.fromisoformat(c["valid_until"]) <= datetime.now(timezone.utc):
            continue
        if candidate_hash(c) != c["proposal_hash"]:
            raise ValueError("Stored candidate fingerprint mismatch")
        if check_sources:
            validate_origin(c)
        selected[cid] = c
    return selected


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("propose"); a.add_argument("--queue", required=True); a.add_argument("--answers", required=True)
    a.add_argument("--question", required=True); a.add_argument("--cue", required=True); a.add_argument("--lesson", required=True)
    a.add_argument("--domain", required=True); a.add_argument("--mode", choices=["agg", "seq"], required=True)
    a.add_argument("--ttl-days", type=int, default=90); a.add_argument("--out", required=True)
    a = sub.add_parser("probe"); a.add_argument("--candidate", required=True); a.add_argument("--plan", required=True); a.add_argument("--out", required=True)
    a = sub.add_parser("promote"); a.add_argument("--candidate", required=True); a.add_argument("--evidence", required=True)
    a.add_argument("--store", required=True); a.add_argument("--actor", required=True)
    a = sub.add_parser("revoke"); a.add_argument("--candidate-id", required=True); a.add_argument("--store", required=True)
    a.add_argument("--actor", required=True); a.add_argument("--reason", required=True)
    a = sub.add_parser("list"); a.add_argument("--store", required=True); a.add_argument("--repo-id", required=True)
    a.add_argument("--domain", required=True); a.add_argument("--mode", choices=["agg", "seq"], required=True)
    args = p.parse_args()
    if args.command == "propose":
        result = propose(args.queue, args.answers, args.question, args.cue, args.lesson, args.domain, args.mode, args.ttl_days)
        write_json(args.out, result, exclusive=True)
    elif args.command == "probe":
        result = evaluate(args.candidate, args.plan)
        write_json(args.out, result, exclusive=True)
    elif args.command == "promote":
        result = promote(args.candidate, args.evidence, args.store, args.actor)
    elif args.command == "revoke":
        if not args.actor.strip() or not args.reason.strip() or secret_text(args.reason):
            raise ValueError("Need a nonsecret reason and a decision authority")
        result = store_event(args.store, {"type": "revoke", "candidate_id": args.candidate_id, "actor": args.actor, "reason": args.reason})
    else:
        result = active(args.store, {"repo_id": args.repo_id, "domain": args.domain, "mode": args.mode})
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    finish(main)
