#!/usr/bin/env python3
"""Deterministic coverage and integrity verifier for scraped Markdown corpora."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


def split_frontmatter(text: str) -> tuple[str, str]:
    if not text.startswith("---\n"):
        return "", text
    end = text.find("\n---\n", 4)
    if end == -1:
        return "", text
    return text[4:end], text[end + 5 :].lstrip("\n")


def verify_file(md_path: Path, expected_sha256: str | None) -> list[str]:
    issues: list[str] = []
    if not md_path.exists():
        return [f"missing_file: {md_path}"]

    text = md_path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)
    if not fm:
        issues.append("missing_yaml_frontmatter")
    else:
        for req_key in ("title:", "source_url:", "content_sha256:"):
            if req_key not in fm:
                issues.append(f"missing_frontmatter_key:{req_key[:-1]}")

    if len(body.strip()) < 100:
        issues.append(f"body_too_short:{len(body.strip())}")

    if not re.search(r"^#\s+\S+", body, re.M):
        issues.append("missing_h1_heading")

    fence_count = len(re.findall(r"^```", body, re.M))
    if fence_count % 2 != 0:
        issues.append(f"unclosed_code_fence:count={fence_count}")

    actual_sha = hashlib.sha256(body.encode("utf-8")).hexdigest()
    if expected_sha256 and actual_sha != expected_sha256:
        issues.append(f"sha256_mismatch:expected={expected_sha256[:12]},actual={actual_sha[:12]}")

    return issues


def verify_manifest(manifest_path: Path, index_urls: list[str] | None = None) -> dict[str, Any]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    root = manifest_path.parent
    pages: dict[str, dict[str, Any]] = data.get("pages", {})

    failures: dict[str, list[str]] = {}
    blocked: list[str] = []
    passed = 0

    for url, meta in pages.items():
        status = meta.get("status", "unknown")
        if status == "blocked":
            blocked.append(url)
            continue
        if status != "completed":
            failures[url] = [f"non_completed_status:{status}"]
            continue
        rel = meta.get("file")
        if not rel:
            failures[url] = ["missing_file_field"]
            continue
        issues = verify_file(root / rel, meta.get("content_sha256"))
        if issues:
            failures[url] = issues
        else:
            passed += 1

    missing_from_manifest: list[str] = []
    if index_urls:
        known = set(pages.keys())
        missing_from_manifest = sorted(u for u in index_urls if u not in known)

    total = len(pages)
    coverage_pct = round((passed / total) * 100.0, 2) if total else 0.0
    return {
        "manifest": str(manifest_path),
        "total_pages": total,
        "passed": passed,
        "blocked": len(blocked),
        "failed": len(failures),
        "coverage_pct": coverage_pct,
        "missing_from_manifest": missing_from_manifest,
        "blocked_urls": blocked,
        "failures": failures,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify scraped documentation coverage and integrity.")
    parser.add_argument("--manifest", required=True, help="Path to _manifest.json")
    parser.add_argument("--index-urls", help="Optional newline-delimited list of expected canonical URLs")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any blocked URLs exist")
    args = parser.parse_args()

    index_urls = None
    if args.index_urls:
        index_urls = [
            line.strip()
            for line in Path(args.index_urls).read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]

    report = verify_manifest(Path(args.manifest), index_urls=index_urls)
    print(json.dumps(report, indent=2))

    if report["failed"] > 0 or report["missing_from_manifest"]:
        return 1
    if args.strict and report["blocked"] > 0:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
