#!/usr/bin/env python3
"""Local evidence and dependency audit; never execute project content."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from datetime import datetime, timezone
from uuid import uuid4

DEFAULT_REGISTRY = ".specify/orchestration/registry.json"
PHASES = "constitution specify clarify plan checklist tasks analyze implement converge review".split()
DEFAULT_EXCLUDE = {".git", "node_modules", ".venv", "venv", "vendor", "dist", "build", "__pycache__", ".next", ".tox"}
DOC_NAMES = {"intake.md", "spec.md", "constitution.md"}
ENUMS = {
    "kind": {"intake", "constitution", "decision", "artifact", "code", "verification", "other"},
    "review_state": {"inventoried", "questioned", "reviewed"},
    "phase": set(PHASES), "status": {"pending", "active", "blocked", "done"},
    "disposition": {"in_scope", "deferred", "excluded", "superseded"},
    "type": {"risk", "drift", "conflict", "gap", "dependency", "unknown"},
    "severity": {"critical", "high", "medium", "low"},
    "state": {"open", "resolved", "accepted"},
}


def local_path(root, value):
    p = Path(value)
    if not value or p.is_absolute() or ".." in p.parts:
        raise ValueError(f"Require a root-relative path without '..': {value!r}")
    target = root / p
    for part in [target, *target.parents]:
        if part == root:
            break
        if part.is_symlink():
            raise ValueError(f"Symlink boundary: {value}")
    if not target.resolve().is_relative_to(root):
        raise ValueError(f"Path leaves project: {value}")
    return target


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(131072), b""):
            h.update(block)
    return h.hexdigest()


def string_list(value, label, nonempty=False):
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{label} must be a list of nonempty strings")
    if nonempty and not value:
        raise ValueError(f"{label} must not be empty")


def validate(data):
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Require a registry object with schema_version 1")
    for key in ("objective", "next_action"):
        if not isinstance(data.get(key), str):
            raise ValueError(f"{key} must be a string")
    if data.get("active_spec") is not None and not isinstance(data["active_spec"], str):
        raise ValueError("active_spec must be a spec ID or null")
    string_list(data.get("discovery_exclude", []), "discovery_exclude")
    fields = {
        "sources": ["id", "path", "kind", "sha256", "review_state"],
        "specs": ["id", "path", "phase", "status"],
        "requirements": ["id", "source", "locator", "text", "disposition"],
        "findings": ["id", "type", "severity", "state", "impact", "action", "owner"],
    }
    for collection, required in fields.items():
        rows = data.get(collection)
        if not isinstance(rows, list):
            raise ValueError(f"{collection} must be an array")
        seen = set()
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(f"Each {collection} record must be an object")
            for key in required:
                value = row.get(key)
                if not isinstance(value, str) or (key != "sha256" and not value.strip()):
                    raise ValueError(f"{collection}.{key} must be a nonempty string")
                if key in ENUMS and value not in ENUMS[key]:
                    raise ValueError(f"Invalid {collection}.{key}: {value}")
            if row["id"] in seen:
                raise ValueError(f"Duplicate {collection} ID: {row['id']}")
            seen.add(row["id"])
            if collection in {"sources", "findings"}:
                string_list(row.get("specs"), f"{row['id']}.specs", True)
            if collection == "specs":
                if type(row.get("priority", 100)) is not int:
                    raise ValueError(f"{row['id']}.priority must be an integer")
                string_list(row.get("review_evidence", []), f"{row['id']}.review_evidence")
                deps = row.get("depends_on", [])
                if not isinstance(deps, list):
                    raise ValueError("depends_on must be an array")
                for dep in deps:
                    if not isinstance(dep, dict) or dep.get("kind") not in {"hard", "soft"}:
                        raise ValueError("Each dependency needs a hard/soft kind")
                    if any(not isinstance(dep.get(k), str) or not dep[k].strip() for k in ("spec", "reason")):
                        raise ValueError("Each dependency needs a spec ID and reason")
                    string_list(dep.get("evidence"), "dependency.evidence", True)
            if collection == "requirements":
                mappings = row.get("mappings", [])
                if not isinstance(mappings, list):
                    raise ValueError("mappings must be an array")
                for mapping in mappings:
                    if not isinstance(mapping, dict) or not isinstance(mapping.get("spec"), str):
                        raise ValueError("Each mapping needs a spec ID")
                    if not isinstance(mapping.get("requirement", ""), str):
                        raise ValueError("mapping.requirement must be a string")
                    for key in ("tasks", "acceptance", "evidence"):
                        string_list(mapping.get(key, []), f"mapping.{key}")
            if collection == "findings":
                string_list(row.get("evidence"), "finding.evidence", True)
                string_list(row.get("resolution_evidence", []), "finding.resolution_evidence")
            if "decision" in row and not isinstance(row["decision"], str):
                raise ValueError("decision must be a reference string")


def discover(root, exclusions):
    excluded, boundaries, docs = [], [], []
    custom = {local_path(root, p) for p in exclusions}
    def walk_error(error):
        boundaries.append(f"{error.filename}: {error.strerror}")
    for base, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
        for name in list(dirs):
            p = Path(base) / name
            rel = p.relative_to(root).as_posix()
            if p.is_symlink():
                boundaries.append(f"symlink: {rel}")
                dirs.remove(name)
            elif name in DEFAULT_EXCLUDE or p in custom:
                excluded.append(rel)
                dirs.remove(name)
        for name in files:
            if name.casefold() in DOC_NAMES:
                p = Path(base) / name
                if p.is_symlink():
                    boundaries.append(f"symlink: {p.relative_to(root).as_posix()}")
                else:
                    docs.append(p.relative_to(root).as_posix())
    return {"documents": sorted(docs), "excluded_directories": sorted(excluded), "boundaries": sorted(boundaries)}


def graph(specs):
    deps = {sid: {d["spec"] for d in s.get("depends_on", []) if d["kind"] == "hard" and d["spec"] in specs} for sid, s in specs.items()}
    waves, remaining = [], set(specs)
    while remaining:
        wave = sorted((sid for sid in remaining if not (deps[sid] & remaining)), key=lambda sid: (specs[sid].get("priority", 100), sid))
        if not wave:
            break
        waves.append(wave)
        remaining.difference_update(wave)
    cycles, visited, stack = [], set(), []
    def visit(sid):
        if sid in stack:
            cycles.append(stack[stack.index(sid):] + [sid])
            return
        if sid in visited:
            return
        visited.add(sid)
        stack.append(sid)
        for parent in sorted(deps[sid]):
            visit(parent)
        stack.pop()
    for sid in sorted(specs):
        visit(sid)
    return deps, waves, cycles, sorted(remaining)


def unfinished_tasks(path):
    result, fence = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None and re.match(r"^\s*[-*+]\s+\[ \]\s+", line):
            result.append(line.strip())
    return result


def audit(root, data, registry_rel):
    validate(data)
    specs = {s["id"]: s for s in data["specs"]}
    sources = {s["id"]: s for s in data["sources"]}
    issues, observed = [], []
    def add(code, message, scope=None, severity="high"):
        issues.append({"severity": severity, "code": code, "message": message, "specs": list(scope or ["*"])})
    def scope_ok(scope):
        for sid in scope:
            if sid != "*" and sid not in specs:
                add("UNKNOWN_SCOPE", f"Unknown spec scope: {sid}")
    tracked = {}
    ledger_dir = Path(registry_rel).parent
    reserved = {registry_rel, (ledger_dir / "journal.jsonl").as_posix(), (ledger_dir / "status.md").as_posix()}
    for sid, source in sources.items():
        scope = source["specs"]
        scope_ok(scope)
        p = local_path(root, source["path"])
        rel = p.relative_to(root).as_posix()
        if rel in reserved:
            add("SELF_FINGERPRINT", f"Do not fingerprint generated ledger state: {rel}", scope)
        if rel in tracked:
            add("DUPLICATE_SOURCE", f"Duplicate source path: {rel}", scope)
        tracked[rel] = sid
        try:
            current = digest(p)
        except OSError as error:
            current = None
            add("MISSING_SOURCE", f"{rel}: {error.strerror}", scope)
        baseline = source["sha256"]
        fresh = current is not None and current == baseline and bool(re.fullmatch(r"[0-9a-f]{64}", baseline))
        reviewed = source["review_state"] == "reviewed"
        observed.append({"id": sid, "path": rel, "expected": baseline, "observed": current, "fresh": fresh, "reviewed": reviewed})
        if not fresh:
            add("STALE_SOURCE", f"Revalidate changed/unbaselined source {sid}: {rel}", scope)
        if not reviewed:
            add("UNREVIEWED_SOURCE", f"{sid} is {source['review_state']}: {rel}", scope)
    def refs_ok(refs, scope, label):
        for ref in refs:
            p = local_path(root, ref.split("#", 1)[0])
            rel = p.relative_to(root).as_posix()
            if not p.is_file():
                add("MISSING_EVIDENCE", f"{label}: missing {ref}", scope)
            elif rel not in tracked:
                add("UNTRACKED_EVIDENCE", f"Register and review evidence for {label}: {rel}", scope)
            else:
                declared = sources[tracked[rel]]["specs"]
                if "*" not in declared and ("*" in scope or not set(scope).issubset(declared)):
                    add("SOURCE_SCOPE_GAP", f"{label}: include all consumers in source scope for {rel}", scope)
    inventory = discover(root, data.get("discovery_exclude", []))
    for doc in inventory["documents"]:
        if doc not in tracked:
            add("UNREGISTERED_DOCUMENT", f"Read and register discovered document: {doc}")
        if Path(doc).name.casefold() == "spec.md" and not any(local_path(root, s["path"]) == (root / doc).parent for s in specs.values()):
            add("UNREGISTERED_SPEC", f"No registry spec owns {doc}")
    if inventory["boundaries"]:
        add("DISCOVERY_BOUNDARY", "Discovery has inaccessible/symlink boundaries; report limits and resolve relevant sources.", severity="medium")
    if not data["objective"].strip():
        add("NO_OBJECTIVE", "Record the actual session objective")
    if not sources:
        add("NO_SOURCES", "Read and register source evidence")
    if not specs:
        add("NO_SPECS", "Inventory existing specs or define the first spec")
    if not data["requirements"]:
        add("NO_REQUIREMENTS", "Extract source-linked requirements")
    if data.get("active_spec") is not None and data["active_spec"] not in specs:
        add("UNKNOWN_ACTIVE_SPEC", "active_spec does not exist")
    advanced = [sid for sid, s in specs.items() if PHASES.index(s["phase"]) >= PHASES.index("plan")]
    if advanced and not any(s["kind"] == "constitution" for s in sources.values()):
        add("NO_CONSTITUTION", "Establish/read the project constitution before planning", advanced)
    deps, waves, cycles, unscheduled = graph(specs)
    for cycle in cycles:
        add("DEPENDENCY_CYCLE", " -> ".join(cycle), cycle[:-1], "critical")
    spec_paths = set()
    for sid, spec in specs.items():
        directory = local_path(root, spec["path"])
        if directory in spec_paths:
            add("DUPLICATE_SPEC_PATH", f"Several specs use {spec['path']}")
        spec_paths.add(directory)
        rank = PHASES.index(spec["phase"])
        for dep in spec.get("depends_on", []):
            if dep["spec"] not in specs:
                add("UNKNOWN_DEPENDENCY", f"{sid} names missing prerequisite {dep['spec']}", [sid])
            elif dep["kind"] == "hard" and spec["status"] == "done" and specs[dep["spec"]]["status"] != "done":
                add("INVALID_COMPLETION_ORDER", f"{sid} claims done before prerequisite {dep['spec']}", [sid])
            refs_ok(dep["evidence"], [sid], f"dependency of {sid}")
        for filename, after in (("spec.md", "clarify"), ("plan.md", "checklist"), ("tasks.md", "analyze")):
            artifact = directory / filename
            rel = artifact.relative_to(root).as_posix()
            if rank >= PHASES.index(after) and not artifact.is_file():
                add("MISSING_ARTIFACT", f"{sid} needs {rel} before {spec['phase']}", [sid])
            if artifact.is_file() and rel not in tracked:
                add("UNTRACKED_ARTIFACT", f"Register {rel}", [sid])
        task_path = local_path(root, (directory / "tasks.md").relative_to(root).as_posix())
        if rank >= PHASES.index("converge") and task_path.is_file():
            pending = unfinished_tasks(task_path)
            if pending:
                add("OPEN_TASKS", f"{sid}: finish {len(pending)} open task(s) before {spec['phase']}", [sid])
        if spec["status"] == "blocked":
            add("MANUAL_BLOCK", f"{sid}: {spec.get('block_reason', 'See open findings and journal')}", [sid])
        if spec["status"] == "done":
            if spec["phase"] != "review" or not spec.get("review_evidence"):
                add("UNVERIFIED_COMPLETION", f"{sid}: done requires Review and review evidence", [sid])
            refs_ok(spec.get("review_evidence", []), [sid], f"review of {sid}")
    covered = 0
    for req in data["requirements"]:
        mappings = req.get("mappings", [])
        scope = [m["spec"] for m in mappings] or ["*"]
        scope_ok(scope)
        if req["source"] not in sources:
            add("UNKNOWN_REQUIREMENT_SOURCE", f"{req['id']}: unknown source {req['source']}", scope)
        else:
            declared = sources[req["source"]]["specs"]
            if "*" not in declared and ("*" in scope or not set(scope).issubset(declared)):
                add("SOURCE_SCOPE_GAP", f"{req['id']}: source scope omits consuming specs", scope)
        if req["disposition"] != "in_scope":
            if not req.get("decision"):
                add("UNAUTHORIZED_DISPOSITION", f"{req['id']}: {req['disposition']} needs an actual decision", scope)
            else:
                refs_ok([req["decision"]], scope, req["id"])
            continue
        if not mappings:
            add("UNCOVERED_REQUIREMENT", f"{req['id']}: no consuming spec", scope)
        else:
            covered += 1
        for mapping in mappings:
            sid = mapping["spec"]
            if sid not in specs:
                continue
            rank = PHASES.index(specs[sid]["phase"])
            if rank >= PHASES.index("clarify") and (not mapping.get("requirement") or not mapping.get("acceptance")):
                add("MISSING_ACCEPTANCE", f"{req['id']} -> {sid}: map native requirement and acceptance", [sid])
            if rank >= PHASES.index("analyze") and not mapping.get("tasks"):
                add("MISSING_TASK_MAPPING", f"{req['id']} -> {sid}: map native tasks", [sid])
            refs_ok(mapping.get("acceptance", []), [sid], f"acceptance for {req['id']}")
            if specs[sid]["status"] == "done" and not mapping.get("evidence"):
                add("UNVERIFIED_REQUIREMENT", f"{req['id']} -> {sid}: add actual verification evidence", [sid])
            refs_ok(mapping.get("evidence", []), [sid], f"verification for {req['id']}")
    for finding in data["findings"]:
        scope = finding["specs"]
        scope_ok(scope)
        refs_ok(finding["evidence"], scope, finding["id"])
        state = finding["state"]
        if state == "resolved":
            if not finding.get("resolution_evidence"):
                add("UNPROVEN_RESOLUTION", f"{finding['id']}: resolution needs evidence", scope)
            refs_ok(finding.get("resolution_evidence", []), scope, finding["id"])
        elif state == "accepted":
            if not finding.get("decision"):
                add("UNAUTHORIZED_ACCEPTANCE", f"{finding['id']}: acceptance needs an actual decision", scope)
            else:
                refs_ok([finding["decision"]], scope, finding["id"])
            if finding["type"] != "risk":
                add("UNRECONCILED_INTENT", f"{finding['id']}: reconcile intent before resolving {finding['type']}", scope)
            add("ACCEPTED_RISK", f"{finding['id']}: {finding['impact']}", scope, "low")
        else:
            add(f"OPEN_{finding['type'].upper()}", f"{finding['id']}: {finding['impact']} Next: {finding['action']}", scope, finding["severity"])
    blockers = {sid: [] for sid in specs}
    for issue in issues:
        if issue["severity"] not in {"critical", "high"}:
            continue
        affected = set(specs) if "*" in issue["specs"] else set(issue["specs"]) & set(specs)
        while True:
            expanded = affected | {sid for sid in specs if deps[sid] & affected}
            if expanded == affected:
                break
            affected = expanded
        for sid in sorted(affected):
            blockers[sid].append(f"{issue['code']}: {issue['message']}")
    for sid in specs:
        for parent in sorted(deps[sid]):
            if specs[parent]["status"] != "done" or blockers[parent]:
                blockers[sid].append(f"PREREQUISITE: {parent} must complete with fresh review evidence")
    ready = [sid for wave in waves for sid in wave if specs[sid]["status"] != "done" and not blockers[sid]]
    blocking = any(i["severity"] in {"critical", "high"} for i in issues)
    return {
        "verdict": "needs-attention" if blocking else "structurally-ready",
        "limitation": "Structural evidence only; semantic alignment, actual checks, checklist ownership, and approvals require agent review.",
        "objective": data["objective"], "active_spec": data.get("active_spec"), "next_action": data["next_action"],
        "inventory": inventory, "sources": observed,
        "coverage": {"sources": len(sources), "fresh_reviewed": sum(s["fresh"] and s["reviewed"] for s in observed), "in_scope_requirements": sum(r["disposition"] == "in_scope" for r in data["requirements"]), "mapped_requirements": covered},
        "specs": [{"id": sid, "phase": s["phase"], "status": s["status"], "dependencies": s.get("depends_on", [])} for sid, s in specs.items()],
        "waves": waves, "cycles": cycles, "unscheduled": unscheduled, "ready_specs": ready,
        "blockers": blockers, "issues": issues,
    }


def report(result):
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    cov = result["coverage"]
    lines = ["# Specify workflow status", "", f"{result['verdict']}: {result['limitation']}", "", f"Objective: {result['objective']}", f"Active spec: {result['active_spec'] or 'none'}", f"Next action: {result['next_action']}", "", f"Fresh reviewed sources: {cov['fresh_reviewed']}/{cov['sources']}; mapped in-scope requirements: {cov['mapped_requirements']}/{cov['in_scope_requirements']}.", "", "Ready specs (phase gates still apply): " + (", ".join(result["ready_specs"]) or "none"), "", "| Spec | Phase | Status | Hard prerequisites | Blockers |", "| --- | --- | --- | --- | --- |"]
    for spec in result["specs"]:
        parents = ", ".join(d["spec"] for d in spec["dependencies"] if d["kind"] == "hard") or "none"
        lines.append("| " + " | ".join(cell(x) for x in [spec["id"], spec["phase"], spec["status"], parents, "; ".join(result["blockers"][spec["id"]]) or "none"]) + " |")
    lines += ["", "## Theoretical dependency waves", ""]
    lines += [f"{n}. {', '.join(wave)}" for n, wave in enumerate(result["waves"], 1)] or ["No schedulable graph."]
    if result["unscheduled"]:
        lines += ["", "Cycle-blocked: " + ", ".join(result["unscheduled"])]
    lines += ["", "## Findings", "", "| Severity | Code | Affected specs | Evidence / action |", "| --- | --- | --- | --- |"]
    for issue in result["issues"]:
        lines.append("| " + " | ".join(cell(x) for x in [issue["severity"], issue["code"], ", ".join(issue["specs"]), issue["message"]]) + " |")
    inv = result["inventory"]
    lines += ["", "## Discovery limits", "", "Excluded directories: " + (", ".join(inv["excluded_directories"]) or "none"), "Boundaries: " + ("; ".join(inv["boundaries"]) or "none"), ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "hash", "audit", "event"):
        p = sub.add_parser(name)
        p.add_argument("--root", required=True)
        p.add_argument("--registry", default=DEFAULT_REGISTRY)
        if name == "hash":
            p.add_argument("--path", action="append", required=True)
        if name == "audit":
            p.add_argument("--json", action="store_true")
            p.add_argument("--report", help="Root-relative derived report path")
        if name == "event":
            p.add_argument("--kind", required=True, choices=["phase", "decision", "dependency", "drift", "baseline", "verification", "handoff"])
            p.add_argument("--spec", action="append", default=[])
            p.add_argument("--message", required=True)
            p.add_argument("--evidence", action="append", default=[])
    args = parser.parse_args()
    try:
        root = Path(args.root).resolve(strict=True)
        if not root.is_dir():
            raise ValueError("--root must be a project directory")
        registry = local_path(root, args.registry)
        if args.command == "init":
            template = Path(__file__).resolve().parent.parent / "assets/registry.json"
            registry.parent.mkdir(parents=True, exist_ok=True)
            with registry.open("x", encoding="utf-8") as stream:
                stream.write(template.read_text(encoding="utf-8"))
            print(f"Created {registry.relative_to(root)}; populate from actual source evidence.")
        elif args.command == "hash":
            print(json.dumps([{ "path": p, "sha256": digest(local_path(root, p))} for p in args.path], indent=2))
        elif args.command == "event":
            event = {"id": "evt-" + uuid4().hex, "at": datetime.now(timezone.utc).isoformat(), "kind": args.kind, "specs": args.spec, "message": args.message, "evidence": args.evidence}
            journal = local_path(root, (registry.parent / "journal.jsonl").relative_to(root).as_posix())
            journal.parent.mkdir(parents=True, exist_ok=True)
            with journal.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(event, ensure_ascii=False) + "\n")
            print(event["id"])
        else:
            data = json.loads(registry.read_text(encoding="utf-8"))
            result = audit(root, data, registry.relative_to(root).as_posix())
            rendered = report(result)
            if args.report:
                output = local_path(root, args.report)
                protected = {registry, registry.parent / "journal.jsonl"} | {local_path(root, s["path"]) for s in data["sources"]}
                if output in protected or output.name.casefold() in DOC_NAMES | {"plan.md", "tasks.md"}:
                    raise ValueError("--report must not overwrite registry, journal, source evidence, or native artifacts")
                if output.suffix.casefold() != ".md" or (output.exists() and not output.read_text(encoding="utf-8").startswith("# Specify workflow status\n")):
                    raise ValueError("--report requires a new Markdown file or a previously generated status report")
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_text(rendered, encoding="utf-8")
            print(json.dumps(result, indent=2, ensure_ascii=False) if args.json else rendered)
            return 1 if result["verdict"] == "needs-attention" else 0
        return 0
    except (OSError, ValueError, TypeError, RecursionError) as error:
        print(f"specflow: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
