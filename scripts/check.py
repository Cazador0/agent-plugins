#!/usr/bin/env python3
"""Repo invariants for the agent-plugins catalog (stdlib only).

Implements the hard gates from the root AGENTS.md. Designed to run on a fresh
`lfs:false` CI checkout without any Git LFS objects: blob sizes come from the
committed tree, and JSON manifests are plain text.

Exit: 0 = all gates pass, 1 = violation(s), 2 = internal/git error.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from collections import defaultdict

THRESHOLD = 1024 * 1024  # ~1 MB
MB = THRESHOLD // 1024 // 1024
KNOWN_DUP_FAMILIES = {"Bright Data", "Figma", "Qdrant", "Product Tracking"}
JUNK_BASENAMES = {".DS_Store", ".claude-designlog-hooks.log"}
JUNK_TOPDIRS = {".simple-workflow", ".skipper"}
MANIFESTS = ("plugin.json", ".mcp.json", "marketplace.json")
INFRA_DIRS = {"docs", "scripts"}  # root infrastructure, not plugins

_results: list[tuple[str, list[str], list[str]]] = []  # (name, failures, notes)


def git(args: list[str], data: bytes | None = None) -> bytes:
    r = subprocess.run(["git", *args], input=data,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode:
        sys.stderr.write("git error: " + r.stderr.decode("utf-8", "replace") + "\n")
        sys.exit(2)
    return r.stdout


def dec(b: bytes) -> str:
    return b.decode("utf-8", "surrogateescape")


def enc(s: str) -> bytes:
    return s.encode("utf-8", "surrogateescape")


def zsplit(data: bytes) -> list[str]:
    return [dec(p) for p in data.split(b"\0") if p]


def lfs_attributed(paths: list[str]) -> set[str]:
    payload = b"\0".join(enc(p) for p in paths) + b"\0"
    toks = zsplit(git(["check-attr", "-z", "--stdin", "filter"], data=payload))
    out: set[str] = set()
    for i in range(0, len(toks) - 2, 3):
        if toks[i + 2] == "lfs":
            out.add(toks[i])
    return out


# --- Gate 1: LFS coverage ---------------------------------------------------
def check_lfs() -> None:
    tree = git(["ls-tree", "-r", "-l", "-z", "HEAD"])
    tracked: list[str] = []
    sizes: dict[str, int] = {}
    for rec in tree.split(b"\0"):
        if not rec:
            continue
        meta, _, path = rec.partition(b"\t")
        parts = meta.split()
        if len(parts) < 4:
            continue
        try:
            size = int(parts[3])
        except ValueError:
            continue
        p = dec(path)
        tracked.append(p)
        sizes[p] = size

    untracked = zsplit(git(["ls-files", "--others", "--exclude-standard", "-z"]))
    lfs = lfs_attributed(tracked + untracked)

    failures = []
    # A raw multi-MB blob committed without an LFS attribute.
    big_uncovered = [p for p in tracked if sizes[p] > THRESHOLD and p not in lfs]
    for p in big_uncovered:
        failures.append(f"tracked raw blob {sizes[p] // 1024 // 1024} MB not in .gitattributes: {p}")
    # A *new* large file about to be staged, not yet covered by an attribute.
    for p in untracked:
        try:
            sz = os.path.getsize(p)
        except OSError:
            continue
        if sz > THRESHOLD and p not in lfs:
            failures.append(f"untracked {sz // 1024 // 1024} MB file not LFS-covered (add to .gitattributes before staging): {p}")

    notes = [f"{len(tracked)} tracked files, {len(lfs)} LFS-attributed, "
             f"{len(big_uncovered)} uncovered raw blobs >{MB} MB"]
    _results.append(("LFS coverage", failures, notes))


# --- Gate 2: duplicate plugin revisions ------------------------------------
def family_base(d: str) -> str:
    s = re.sub(r"-v\d+$", "", d)                              # drop -vN revision
    s = re.sub(r"-\d[\d.]*(?:-[A-Za-z0-9.]+)*$", "", s)     # drop -semver
    return s


def check_dup_revisions() -> None:
    dirs = [d for d in os.listdir(".")
            if os.path.isdir(d) and not d.startswith(".")
            and d not in INFRA_DIRS and d != ".git"]
    groups: dict[str, list[str]] = defaultdict(list)
    for d in dirs:
        groups[family_base(d)].append(d)

    failures = []
    known = []
    for base, members in sorted(groups.items()):
        if len(members) < 2:
            continue
        if base in KNOWN_DUP_FAMILIES and len(members) == 2:
            known.append(f"{base} ({len(members)} revisions, documented debt)")
            continue
        if base in KNOWN_DUP_FAMILIES and len(members) >= 3:
            failures.append(f"family '{base}' has {len(members)} revisions (3rd copy added): {sorted(members)}")
        else:
            failures.append(f"new duplicate family '{base}' (retire older -vN, don't add a 2nd): {sorted(members)}")

    notes = [f"{len(dirs)} plugin directories, {len(groups)} families"]
    if known:
        notes.append("grandfathered: " + "; ".join(known))
    _results.append(("Duplicate revisions", failures, notes))


# --- Gate 3: manifest JSON parse -------------------------------------------
def check_manifests() -> None:
    counts: dict[str, int] = defaultdict(int)
    failures = []
    for root, subdirs, files in os.walk("."):
        if root == "." or root.startswith("./.git") or root.startswith(".git"):
            subdirs[:] = [x for x in subdirs if x != ".git"]
        for name in MANIFESTS:
            if name in files:
                counts[name] += 1
                p = os.path.join(root, name)
                try:
                    with open(p, encoding="utf-8") as fh:
                        json.load(fh)
                except Exception as e:
                    failures.append(f"invalid JSON in {p}: {str(e)[:120]}")
    notes = [f"{sum(counts.values())} manifests parsed: " +
             ", ".join(f"{k}={v}" for k, v in sorted(counts.items()))]
    _results.append(("Manifest parse", failures, notes))


# --- Gate 4: ignore hygiene -------------------------------------------------
def check_ignore_hygiene() -> None:
    tracked = zsplit(git(["ls-files", "-z"]))
    failures = []
    for p in tracked:
        base = os.path.basename(p)
        top = p.split("/", 1)[0]
        if p.startswith(".skipper/receipts/"):
            continue
        if base in JUNK_BASENAMES or top in JUNK_TOPDIRS:
            failures.append(f"tracked scratch/junk file in index: {p}")
    notes = [f"{len(tracked)} tracked files scanned for ignored junk"]
    _results.append(("Ignore hygiene", failures, notes))


def main() -> int:
    check_lfs()
    check_dup_revisions()
    check_manifests()
    check_ignore_hygiene()

    total = 0
    for name, failures, notes in _results:
        print(f"== {name}: {'FAIL' if failures else 'PASS'} ==")
        for n in notes:
            print("   " + n)
        for f in failures:
            print("   ! " + f)
        total += len(failures)
    print()
    print(f"Summary: {'FAIL' if total else 'PASS'}  ({total} violation(s))")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
