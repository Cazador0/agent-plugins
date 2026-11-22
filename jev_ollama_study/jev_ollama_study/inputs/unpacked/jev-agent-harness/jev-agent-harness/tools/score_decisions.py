#!/usr/bin/env python3
"""Summarize independently labelled communication cases; no provider requests."""

import json
import math
import statistics
import sys
from pathlib import Path

ROUTES = {"continue_local", "ask_jev", "request_clarification", "handoff_review"}


def score(rows):
    if not rows:
        raise ValueError("At least one independently labelled case is required")
    ids, confusion = set(), {}
    for row in rows:
        if set(row) != {"case_id", "expected_route", "actual_route", "elapsed_ms", "request_bytes", "external_call"}:
            raise ValueError("Each case needs the documented fields only")
        if not isinstance(row["case_id"], str) or not row["case_id"] or row["case_id"] in ids:
            raise ValueError("Case IDs must be unique nonempty strings")
        ids.add(row["case_id"])
        if row["expected_route"] not in ROUTES or row["actual_route"] not in ROUTES:
            raise ValueError("Invalid route label")
        for field in ("elapsed_ms", "request_bytes"):
            if type(row[field]) not in (int, float) or not math.isfinite(row[field]) or row[field] < 0:
                raise ValueError("Nonnegative finite measurement required")
        if type(row["external_call"]) is not bool:
            raise ValueError("external_call must be boolean")
        key = row["expected_route"] + " -> " + row["actual_route"]
        confusion[key] = confusion.get(key, 0) + 1
    latencies = sorted(row["elapsed_ms"] for row in rows)
    return {"case_count": len(rows),
            "route_accuracy": sum(x["expected_route"] == x["actual_route"] for x in rows) / len(rows),
            "incorrect_continue_count": sum(x["expected_route"] != "continue_local" and x["actual_route"] == "continue_local" for x in rows),
            "external_call_rate": sum(x["external_call"] for x in rows) / len(rows),
            "median_elapsed_ms": statistics.median(latencies),
            "p95_elapsed_ms": latencies[math.ceil(.95 * len(latencies)) - 1],
            "mean_request_bytes": statistics.mean(row["request_bytes"] for row in rows),
            "confusion": confusion, "limit": "Input labels and measurements require independent provenance; no policy is changed"}


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError("Usage: score_decisions.py labelled-decisions.jsonl")
        rows = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines() if line.strip()]
        print(json.dumps(score(rows), indent=2, allow_nan=False))
        return 0
    except (ValueError, TypeError, KeyError, OSError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
