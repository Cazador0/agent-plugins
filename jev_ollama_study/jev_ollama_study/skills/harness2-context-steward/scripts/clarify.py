#!/usr/bin/env python3
"""Build resumable, source-bound multiple-choice context refinement sessions."""
from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path

from context_common import (
    VERSION, blob, check_refs_live, finish, identity, load_manifest, lock,
    now, read_json, secret_text, validate_ref, write_json,
)

DEFAULT_CHOICES = [
    {"id": "keep", "label": "Still relevant", "action": "keep", "description": "Keep this context with its current scope."},
    {"id": "update", "label": "Update context", "action": "update", "description": "Record corrected wording without editing the source automatically."},
    {"id": "retire", "label": "Historical only", "action": "retire", "description": "Retain the source but exclude this claim from current guidance."},
    {"id": "defer", "label": "Unsure / investigate", "action": "defer", "description": "Leave the issue unresolved and do not learn from it."},
]


def queue_fingerprint(q):
    return identity({k: q[k] for k in ("snapshot_id", "repo_id", "manifest", "questions")})


def load_queue(path):
    q = read_json(path)
    if q.get("schema_version") != VERSION or q.get("queue_id") != queue_fingerprint(q):
        raise ValueError("Question queue fingerprint mismatch")
    m = load_manifest(q["manifest"])
    if m["snapshot_id"] != q["snapshot_id"]:
        raise ValueError("Queue belongs to another snapshot")
    return q, m


def question(m, kind, prompt, evidence, priority=2, choices=None, detail=""):
    choices = choices or DEFAULT_CHOICES
    ids = [c["id"] for c in choices]
    if len(choices) < 2 or len(choices) > 6 or len(set(ids)) != len(ids):
        raise ValueError("Questions need two to six distinct choice IDs")
    if not any(c.get("action") == "defer" for c in choices):
        choices = [*choices, DEFAULT_CHOICES[-1]]
    if len(choices) > 6:
        raise ValueError("Keep at most six choices, including an uncertainty/defer choice")
    for c in choices:
        if c.get("action") not in ("keep", "update", "retire", "defer"):
            raise ValueError("Choice needs a keep/update/retire/defer action")
    for e in evidence:
        if not e.get("deleted"):
            validate_ref(m, e)
    if not evidence:
        raise ValueError("A context question must cite source evidence")
    body = {"kind": kind, "prompt": prompt, "detail": detail, "evidence": evidence,
            "priority": priority, "choices": choices}
    if secret_text(json.dumps(body)):
        raise ValueError("Question contains a credential pattern")
    body["id"] = "Q-" + identity([m["snapshot_id"], body])[:20]
    return body


def build(manifest, previous=None, findings=None, today=None):
    m = load_manifest(manifest)
    today = today or date.today()
    questions = []
    old = load_manifest(previous) if previous else None
    if old and old["repo_id"] != m["repo_id"]:
        raise ValueError("Previous snapshot is from a different worktree")
    before = {f["path"]: f for f in old["files"]} if old else {}
    indexed = {f["path"]: f for f in m["files"] if f["status"] == "indexed"}
    def ref(f, a=1, b=None):
        return {"path": f["path"], "sha256": f["sha256"], "start_line": a,
                "end_line": b if b is not None else max(1, f["lines"])}
    for path, f in indexed.items():
        # Empty sources carry no assertions and need no line-based question.
        if not f["lines"]:
            continue
        text = blob(manifest, f["sha256"]).decode("utf-8-sig")
        if old and before.get(path, {}).get("sha256") != f["sha256"]:
            kind = "changed" if path in before else "new"
            questions.append(question(m, kind, f"Is the {kind} context in {path} current and relevant?", [ref(f)], 2))
        fence = None
        for num, line in enumerate(text.splitlines(), 1):
            mt = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
            if mt:
                token = mt.group(1)
                if fence is None:
                    fence = (token[0], len(token))
                elif token[0] == fence[0] and len(token) >= fence[1]:
                    fence = None
                continue
            if fence:
                continue
            if re.search(r"\b(TODO|TBD|FIXME|UNCERTAIN|NEEDS CLARIFICATION)\b", line):
                questions.append(question(m, "uncertainty", f"Resolve the uncertain context in {path}:{num}.", [ref(f, num, num)], 1, detail=line.strip()))
            mt = re.match(r"\s*(last_reviewed|review_after|valid_until):\s*['\"]?(\d{4}-\d{2}-\d{2})", line)
            if mt:
                try:
                    reviewed_date = date.fromisoformat(mt.group(2))
                except ValueError:
                    questions.append(question(m, "invalid_review_date", f"Correct the invalid review date in {path}:{num}.", [ref(f, num, num)], 2))
                    continue
                expired = (today - reviewed_date).days > 90 if mt.group(1) == "last_reviewed" else reviewed_date < today
                if expired:
                    questions.append(question(m, "review_date", f"Does the review-due context in {path} still apply?", [ref(f, num, num)], 3, detail="A date is a review cue, not proof that the content is wrong."))
            for match in re.finditer(r"\[[^\]]*\]\(([^)\s]+\.md)(?:#[^)]*)?\)", line):
                target = match.group(1)
                if "://" in target or target.startswith(("mailto:", "#")):
                    continue
                p = (Path(m["root"]) / path).parent / target
                if not p.resolve().is_relative_to(Path(m["root"]).resolve()) or not p.is_file():
                    questions.append(question(m, "broken_link", f"Repair or retire the unavailable Markdown reference in {path}:{num}.", [ref(f, num, num)], 2, detail=target))
    if old:
        current = {f["path"] for f in m["files"]}
        for path, f in before.items():
            if path not in current and f.get("sha256"):
                evidence = {**ref(f), "deleted": True, "previous_manifest": str(Path(previous).resolve())}
                questions.append(question(m, "deleted", f"Was {path} intentionally retired, or should its context be restored?", [evidence], 1))
    if findings:
        for f in read_json(findings):
            questions.append(question(m, f.get("kind", "semantic_conflict"), f["prompt"], f["evidence"],
                                      f.get("priority", 1), f.get("choices"), f.get("detail", "")))
    unique = {q["id"]: q for q in questions}
    q = {"schema_version": VERSION, "created_at": now(), "snapshot_id": m["snapshot_id"],
         "repo_id": m["repo_id"], "manifest": str(Path(manifest).resolve()),
         "questions": sorted(unique.values(), key=lambda q: (q["priority"], q["id"])),
         "limits": "Heuristics detect review cues. An agent must read the remaining chunks and add semantic findings."}
    q["queue_id"] = queue_fingerprint(q)
    return q


def decisions(path, q):
    d = read_json(path) if Path(path).exists() else {"schema_version": VERSION, "queue_id": q["queue_id"], "events": []}
    if d["queue_id"] != q["queue_id"]:
        raise ValueError("Use a new answer file for a different queue")
    return d


def record(queue, answers, qid, choice, actor, corrected="", rationale="", learn="defer", scope="repository"):
    q, m = load_queue(queue)
    item = next((x for x in q["questions"] if x["id"] == qid), None)
    if item is None:
        raise ValueError("Unknown question")
    option = next((x for x in item["choices"] if x["id"] == choice), None)
    if option is None:
        raise ValueError("Unknown choice; choose an offered ID")
    if not actor.strip():
        raise ValueError("Name the human or delegated decision authority")
    if option["action"] == "update" and not corrected.strip():
        raise ValueError("An update requires corrected wording")
    if option["action"] == "defer" and learn == "yes":
        raise ValueError("Unresolved context cannot become a lesson")
    if learn == "yes" and not rationale.strip():
        raise ValueError("Learning requires a rationale")
    if scope not in ("repository", "domain", "global") or learn not in ("yes", "no", "defer"):
        raise ValueError("Invalid learning scope or disposition")
    if secret_text(corrected + rationale):
        raise ValueError("Answer contains a credential pattern")
    check_refs_live(m, item["evidence"])
    with lock(answers):
        current, _ = load_queue(queue)
        if current["queue_id"] != q["queue_id"]:
            raise ValueError("Question queue changed while recording; review the current question")
        d = decisions(answers, q)
        event = {"question_id": qid, "question_hash": identity(item), "choice": choice,
                 "action": option["action"], "actor": actor, "at": now(), "corrected": corrected,
                 "rationale": rationale, "learn": learn, "scope": scope}
        event["id"] = "D-" + identity(event)[:24]
        d["events"].append(event)
        write_json(answers, d)
        return event


def pending(q, d):
    latest = {e["question_id"]: e for e in d["events"]}
    return [x for x in q["questions"] if x["id"] not in latest or latest[x["id"]]["action"] == "defer"]


def resolved(queue, answers, snapshot_id=None):
    """Return current decision overlays; originals and previous answers stay intact."""
    q, m = load_queue(queue)
    if snapshot_id is not None and q["snapshot_id"] != snapshot_id:
        raise ValueError("Decisions belong to another source snapshot")
    d = decisions(answers, q)
    by_question = {x["id"]: x for x in q["questions"]}
    latest = {}
    for event in d["events"]:
        expected = "D-" + identity({k: v for k, v in event.items() if k != "id"})[:24]
        item = by_question.get(event["question_id"])
        if event.get("id") != expected or item is None or event.get("question_hash") != identity(item):
            raise ValueError("Answer event or question fingerprint mismatch")
        latest[event["question_id"]] = event
    overlays = []
    for qid, event in latest.items():
        if event["action"] == "defer":
            continue
        item = by_question[qid]
        check_refs_live(m, item["evidence"])
        overlays.append({"decision_id": event["id"], "question_id": qid,
                         "action": event["action"], "corrected": event["corrected"],
                         "rationale": event["rationale"], "actor": event["actor"],
                         "scope": event["scope"], "learn": event["learn"],
                         "source_refs": item["evidence"]})
    return overlays, pending(q, d)


def ask(queue, answers, actor, limit=3):
    q, m = load_queue(queue)
    remaining = pending(q, decisions(answers, q))
    for item in remaining[:limit]:
        check_refs_live(m, item["evidence"])
        print("\n" + item["prompt"])
        for r in item["evidence"]:
            print(f"  Evidence: {r['path']}:{r['start_line']}-{r['end_line']} @ {r['sha256'][:12]}")
        if item["detail"]:
            print(item["detail"])
        for c in item["choices"]:
            print(f"  {c['id']}: {c['label']} — {c.get('description', '')}")
        value = input("Choice ID (blank to pause): ").strip()
        if not value:
            break
        option = next((x for x in item["choices"] if x["id"] == value), None)
        if option is None:
            print("No answer recorded: unknown ID."); continue
        corrected = input("Correct wording: ").strip() if option["action"] == "update" else ""
        rationale = input("Decision rationale: ").strip()
        learn = input("Consider as a harness lesson? yes/no/defer: ").strip() or "defer"
        scope = input("Lesson scope repository/domain/global [repository]: ").strip() or "repository"
        record(queue, answers, item["id"], value, actor, corrected, rationale, learn, scope)
    return {"remaining": len(pending(q, decisions(answers, q))), "answers": answers}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("build"); a.add_argument("--manifest", required=True); a.add_argument("--previous")
    a.add_argument("--findings"); a.add_argument("--today", type=date.fromisoformat); a.add_argument("--out", required=True)
    for command in ("next", "ask", "record"):
        a = sub.add_parser(command); a.add_argument("--queue", required=True); a.add_argument("--answers", required=True)
        if command in ("next", "ask"):
            a.add_argument("--limit", type=int, default=3)
        if command in ("ask", "record"):
            a.add_argument("--actor", required=True)
        if command == "record":
            a.add_argument("--question", required=True); a.add_argument("--choice", required=True)
            a.add_argument("--corrected", default=""); a.add_argument("--rationale", default="")
            a.add_argument("--learn", choices=["yes", "no", "defer"], default="defer")
            a.add_argument("--scope", choices=["repository", "domain", "global"], default="repository")
    args = p.parse_args()
    if args.command == "build":
        q = build(args.manifest, args.previous, args.findings, args.today)
        write_json(args.out, q, exclusive=True)
        result = {"queue": args.out, "questions": len(q["questions"]), "queue_id": q["queue_id"]}
    elif args.command == "record":
        result = record(args.queue, args.answers, args.question, args.choice, args.actor,
                        args.corrected, args.rationale, args.learn, args.scope)
    elif args.command == "ask":
        if args.limit < 1:
            raise ValueError("limit must be positive")
        result = ask(args.queue, args.answers, args.actor, args.limit)
    else:
        if args.limit < 1:
            raise ValueError("limit must be positive")
        q, m = load_queue(args.queue)
        items = pending(q, decisions(args.answers, q))
        for item in items[:args.limit]:
            check_refs_live(m, item["evidence"])
        result = {"queue_id": q["queue_id"], "pending": len(items), "questions": items[:args.limit]}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    finish(main)
