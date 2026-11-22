#!/usr/bin/env python3
"""Inventory all Markdown in a root, retain exact sources, and retrieve concise evidence."""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

from context_common import (
    VERSION, blob, check_refs_live, digest, finish, git_state, identity,
    load_manifest, lock, now, read_json, safe_rel, secret_text, sensitive_path, stable_bytes, under,
    write_bytes, write_json,
)


def classify(path):
    p = path.lower()
    if p.endswith("agents.md") or p.endswith("constitution.md"):
        return "policy"
    if p.startswith(("specs/", ".specify/")):
        return "intent"
    if any(x in p.split("/") for x in ("adr", "decisions")):
        return "decision"
    if any(x in p for x in ("handoff", "memory", "runs/", "cache/")):
        return "historical_or_generated"
    return "documentation"


def chunks(path, sha, text, max_lines=120):
    lines = text.splitlines(keepends=True)
    if not lines:
        return []
    starts, fence = [0], None
    for i, line in enumerate(lines):
        m = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if m:
            token = m.group(1)
            if fence is None:
                fence = (token[0], len(token))
            elif token[0] == fence[0] and len(token) >= fence[1]:
                fence = None
            continue
        if fence is None and re.match(r"^#{1,6}\s+", line) and i > starts[-1]:
            starts.append(i)
    starts.append(len(lines))
    out = []
    for a, b in zip(starts, starts[1:]):
        for start in range(a, b, max_lines):
            end = min(start + max_lines, b)
            out.append({
                "id": identity([path, sha, start + 1, end])[:24],
                "path": path, "sha256": sha, "start_line": start + 1, "end_line": end,
                "heading": lines[a].strip()[:180] if lines[a].lstrip().startswith("#") else "preamble",
                "class": classify(path), "continuation": start != a,
            })
    return out


def inventory(root, exclude=(), max_bytes=8 * 1024 * 1024):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Select a folder or repository")
    rows, contents, errors, boundaries = [], {}, [], []
    def walk_error(e):
        errors.append({"path": str(e.filename), "error": str(e)})
    for directory, dirs, names in os.walk(root, followlinks=False, onerror=walk_error):
        dirs.sort()
        kept = []
        for name in dirs:
            p = Path(directory) / name
            rel = p.relative_to(root).as_posix()
            if sensitive_path(rel) or p.is_symlink():
                boundaries.append({"path": rel, "reason": "protected_directory" if sensitive_path(rel) else "symlink_directory"})
            else:
                kept.append(name)
        dirs[:] = kept
        for name in sorted(names):
            if not name.lower().endswith(".md"):
                continue
            p = Path(directory) / name
            rel = p.relative_to(root).as_posix()
            row = {"path": rel, "class": classify(rel)}
            rows.append(row)
            if any(fnmatch.fnmatchcase(rel, x) for x in exclude):
                row.update(status="excluded", reason="explicit_pattern")
                continue
            if p.is_symlink():
                row.update(status="excluded", reason="symlink_file")
                continue
            if sensitive_path(rel):
                row.update(status="excluded", reason="sensitive_path")
                continue
            try:
                b = stable_bytes(p, max_bytes)
                text = b.decode("utf-8-sig")
                if "\x00" in text:
                    raise ValueError("NUL byte in Markdown")
                if secret_text(text):
                    row.update(status="quarantined", reason="credential_pattern")
                    continue
                sha = digest(b)
                row.update(status="indexed", sha256=sha, bytes=len(b), lines=len(text.splitlines()), authority="unreviewed_source")
                contents[sha] = b
            except (OSError, UnicodeError, ValueError) as e:
                row.update(status="unreadable", reason=str(e))
    return root, sorted(rows, key=lambda x: x["path"]), contents, errors, boundaries


def scan(root, out, exclude=(), max_bytes=8 * 1024 * 1024):
    root = Path(root).resolve(strict=True)
    out = Path(out).resolve()
    if out.is_relative_to(root):
        raise ValueError("Keep generated state outside the scanned root")
    if out.exists() and any(out.iterdir()):
        raise ValueError("Use a new output directory; prior snapshots are immutable")
    out.mkdir(parents=True, mode=0o700, exist_ok=True)
    with lock(out / "manifest.json"):
        before = git_state(root)
        root, files, contents, errors, boundaries = inventory(root, exclude, max_bytes)
        after = git_state(root)
        if before != after:
            errors.append({"path": ".", "error": "Git state changed during scan; rescan"})
        scope = {"extensions": [".md (case-insensitive)"], "gitignore_respected": False,
                 "exclude": list(exclude), "max_bytes": max_bytes, "boundaries": boundaries}
        m = {"schema_version": VERSION, "created_at": now(), "root": str(root),
             "repo_id": digest(str(root)), "git": after, "scope": scope,
             "files": files, "walk_errors": errors}
        m["snapshot_id"] = identity({k: m[k] for k in ("root", "git", "scope", "files", "walk_errors")})
        nodes = []
        for f in files:
            if f["status"] == "indexed":
                b = contents[f["sha256"]]
                write_bytes(out / "blobs" / (f["sha256"] + ".md"), b)
                nodes += chunks(f["path"], f["sha256"], b.decode("utf-8-sig"))
        write_json(out / "chunks.json", nodes)
        write_json(out / "manifest.json", m, exclusive=True)
        report = {"snapshot_id": m["snapshot_id"], "manifest": str(out / "manifest.json"),
                  "counts": dict(Counter(f["status"] for f in files)), "chunks": len(nodes),
                  "walk_errors": len(errors), "scope_boundaries": len(boundaries),
                  "all_discovered_markdown_indexed": all(f["status"] == "indexed" for f in files) and not errors,
                  "semantic_understanding": "not_assessed"}
        write_json(out / "coverage.json", report)
        return report


def read_chunk(manifest_path, node):
    m = load_manifest(manifest_path)
    check_refs_live(m, [node])
    text = blob(manifest_path, node["sha256"]).decode("utf-8-sig")
    return "".join(text.splitlines(keepends=True)[node["start_line"] - 1:node["end_line"]])


def load_nodes(manifest_path):
    m = load_manifest(manifest_path)
    expected = []
    for f in m["files"]:
        if f["status"] == "indexed":
            expected += chunks(f["path"], f["sha256"], blob(manifest_path, f["sha256"]).decode("utf-8-sig"))
    nodes = read_json(Path(manifest_path).parent / "chunks.json")
    if nodes != expected:
        raise ValueError("Chunk index does not match retained sources")
    return nodes


def freshness(path):
    m = load_manifest(path)
    _, files, _, errors, boundaries = inventory(m["root"], m["scope"]["exclude"], m["scope"]["max_bytes"])
    current = {f["path"]: f for f in files}
    old = {f["path"]: f for f in m["files"]}
    changed = sorted(p for p in old.keys() | current.keys() if old.get(p) != current.get(p))
    g = git_state(m["root"])
    return {"fresh": not changed and g == m["git"] and not errors and not m["walk_errors"] and boundaries == m["scope"]["boundaries"],
            "changed_paths": changed, "git_changed": g != m["git"], "walk_errors": errors}


def packet(manifest_path, query, phase, budget=16000, required=(), reviews=None, queue=None, answers=None):
    m = load_manifest(manifest_path)
    state = freshness(manifest_path)
    if not state["fresh"]:
        raise ValueError("Snapshot is stale or incomplete; rescan before creating a packet")
    nodes = load_nodes(manifest_path)
    if bool(queue) != bool(answers):
        raise ValueError("Provide both queue and answers to apply context decisions")
    overlays, unresolved = [], []
    if queue:
        from clarify import resolved
        overlays, unresolved = resolved(queue, answers, m["snapshot_id"])
    decision_cost = len(json.dumps(overlays, ensure_ascii=False)) if overlays else 0
    if decision_cost > budget:
        raise ValueError("Decision evidence exceeds the context budget; raise the budget")
    def overlaps(node, ref):
        return (not ref.get("deleted") and node["path"] == ref["path"]
                and node["sha256"] == ref["sha256"]
                and node["start_line"] <= ref["end_line"] and ref["start_line"] <= node["end_line"])
    terms = set(re.findall(r"[\w-]+", query.lower()))
    allowed = {"policy", "intent", "decision", "documentation", "historical_or_generated"}
    if phase in ("analyze", "checklist"):
        allowed = {"policy", "intent"}
    candidates, omissions = [], []
    for n in nodes:
        if n["class"] not in allowed:
            omissions.append({"id": n["id"], "reason": "outside_phase"})
            continue
        retired = [d["decision_id"] for d in overlays if d["action"] == "retire"
                   and any(overlaps(n, ref) for ref in d["source_refs"])]
        if retired:
            omissions.append({"id": n["id"], "reason": "overlaps_retired_context", "decision_ids": retired})
            continue
        body = blob(manifest_path, n["sha256"]).decode("utf-8-sig").splitlines(keepends=True)
        text = "".join(body[n["start_line"] - 1:n["end_line"]])
        low = (n["path"] + " " + n["heading"] + " " + text).lower()
        rank = sum(1 for t in terms if t in low) + (3 if n["class"] == "policy" else 0)
        forced = n["path"] in required
        candidates.append((not forced, -rank, n["path"], n["start_line"], n, text))
    selected, selected_ids, used, represented = [], set(), decision_cost, set()
    def cost_of(candidate):
        return len(candidate[5]) + len(candidate[4]["path"]) + 150
    def take(candidate):
        nonlocal used
        n, text = candidate[4], candidate[5]
        used += cost_of(candidate)
        selected_ids.add(n["id"])
        represented.add(n["path"])
        updated = [d["decision_id"] for d in overlays if d["action"] == "update"
                   and any(overlaps(n, ref) for ref in d["source_refs"])]
        selected.append({"ref": n, "text": text, "superseding_decision_ids": updated})
    # Reserve a whole chunk for every required path before filling by relevance.
    # Otherwise one long required document can starve later required sources.
    groups = {p: sorted(c for c in candidates if c[4]["path"] == p) for p in dict.fromkeys(required)}
    if any(not group for group in groups.values()):
        raise ValueError("A required source is absent, retired or outside this phase")
    minimum = {p: min(map(cost_of, group)) for p, group in groups.items()}
    if used + sum(minimum.values()) > budget:
        raise ValueError("Required whole source chunks exceed the context budget")
    reserve = sum(minimum.values())
    for path, group in groups.items():
        reserve -= minimum[path]
        chosen = next(c for c in group if used + cost_of(c) + reserve <= budget)
        take(chosen)
    for candidate in sorted(candidates):
        n = candidate[4]
        if n["id"] in selected_ids:
            continue
        if used + cost_of(candidate) > budget:
            omissions.append({"id": n["id"], "reason": "budget"})
            continue
        take(candidate)
    missing = [p for p in required if p not in represented]
    if missing:
        raise ValueError(f"Required sources absent, retired, out of phase, or over budget: {missing}")
    review = read_json(reviews) if reviews else {}
    if review and review.get("snapshot_id") != m["snapshot_id"]:
        raise ValueError("Review ledger belongs to another snapshot")
    reviewed = review.get("chunks", {})
    return {"schema_version": VERSION, "snapshot_id": m["snapshot_id"], "manifest": str(Path(manifest_path).resolve()),
            "phase": phase, "objective": query, "budget_chars": budget, "used_chars_estimate": used,
            "evidence": selected, "omitted_chunk_ids": [x["id"] for x in omissions], "omissions": omissions,
            "decision_overlays": overlays, "pending_question_ids": [x["id"] for x in unresolved],
            "coverage": {"total_chunks": len(nodes), "selected_chunks": len(selected),
                         "understood_chunks": sum(v["state"] == "understood" for v in reviewed.values()),
                         "source_status": dict(Counter(f["status"] for f in m["files"]))},
            "limits": ["Markdown evidence only; retrieve code, callers, tests, and runtime evidence separately.",
                       "Retirement omits whole overlapping chunks; inspect their original sources for unaffected statements.",
                       "For updated ranges, use the recorded correction as intent; original text remains historical evidence.",
                       "File retention is lossless within declared scope; summaries do not guarantee semantic recall."]}


def resource(key):
    key = safe_rel(key)
    base = Path(__file__).resolve().parent.parent
    p = under(base, key)
    if p.is_file():
        return p.read_text(encoding="utf-8")
    packed = Path(__file__).parent / "resources.json"
    if packed.is_file():
        data = read_json(packed)
        entry = data.get(key)
        if entry is None or entry.get("encoding") != "utf-8":
            raise ValueError("Resource is unavailable as text; use the original installed package")
        if digest(entry["text"]) != entry["sha256"]:
            raise ValueError("Resource integrity mismatch")
        return entry["text"]
    raise ValueError("Unknown resource")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="command", required=True)
    a = s.add_parser("scan"); a.add_argument("--root", required=True); a.add_argument("--out", required=True)
    a.add_argument("--exclude", action="append", default=[]); a.add_argument("--max-bytes", type=int, default=8388608)
    a = s.add_parser("fresh"); a.add_argument("--manifest", required=True)
    a = s.add_parser("read"); a.add_argument("--manifest", required=True); a.add_argument("--chunk", required=True)
    a = s.add_parser("packet"); a.add_argument("--manifest", required=True); a.add_argument("--query", required=True)
    a.add_argument("--phase", choices=["general", "constitution", "specify", "clarify", "plan", "checklist", "tasks", "analyze", "implement", "converge"], default="general")
    a.add_argument("--budget-chars", type=int, default=16000); a.add_argument("--required-path", action="append", default=[])
    a.add_argument("--reviews"); a.add_argument("--queue"); a.add_argument("--answers"); a.add_argument("--out", required=True)
    a = s.add_parser("review"); a.add_argument("--manifest", required=True); a.add_argument("--chunk", required=True)
    a.add_argument("--state", choices=["read", "understood", "questioned"], required=True)
    a.add_argument("--note", required=True); a.add_argument("--actor", required=True); a.add_argument("--out", required=True)
    a = s.add_parser("resource"); a.add_argument("key")
    args = p.parse_args()
    if args.command == "scan":
        if args.max_bytes < 1:
            raise ValueError("max-bytes must be positive")
        result = scan(args.root, args.out, args.exclude, args.max_bytes)
    elif args.command == "fresh":
        result = freshness(args.manifest)
    elif args.command in ("read", "review"):
        nodes = load_nodes(args.manifest)
        node = next((n for n in nodes if n["id"] == args.chunk), None)
        if node is None:
            raise ValueError("Unknown chunk ID")
        body = read_chunk(args.manifest, node)
        if args.command == "read":
            sys.stdout.write(body); return
        if not args.note.strip() or not args.actor.strip():
            raise ValueError("Review needs a nonempty interpretation and actor")
        m = load_manifest(args.manifest)
        with lock(args.out):
            r = read_json(args.out) if Path(args.out).exists() else {"schema_version": VERSION, "snapshot_id": m["snapshot_id"], "chunks": {}}
            if r["snapshot_id"] != m["snapshot_id"]:
                raise ValueError("Use a separate review ledger for the new snapshot")
            r["chunks"][args.chunk] = {"state": args.state, "note": args.note, "actor": args.actor, "at": now(), "ref": node}
            write_json(args.out, r)
        result = {"reviewed": args.chunk, "state": args.state}
    elif args.command == "packet":
        if args.budget_chars < 200:
            raise ValueError("budget-chars must be at least 200")
        result = packet(args.manifest, args.query, args.phase, args.budget_chars, args.required_path, args.reviews, args.queue, args.answers)
        write_json(args.out, result)
        result = {"packet": args.out, "coverage": result["coverage"], "omitted": len(result["omitted_chunk_ids"])}
    else:
        sys.stdout.write(resource(args.key)); return
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    finish(main)
