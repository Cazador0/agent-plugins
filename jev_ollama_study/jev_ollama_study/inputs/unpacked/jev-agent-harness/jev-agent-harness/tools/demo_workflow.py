#!/usr/bin/env python3
"""Disposable, offline example. No real approvals, providers or user repositories."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent_harness.contracts import SC_IDS, digest, load_json
from agent_harness.controller import Controller, write_json


def demo():
    with tempfile.TemporaryDirectory(prefix="workctl-demo-") as directory:
        parent = Path(directory)
        repo, state = parent / "repo", parent / "controller"
        repo.mkdir()

        def git(*args):
            return subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false", "-C", str(repo), *args],
                                  check=True, capture_output=True)

        git("init", "-q")
        git("config", "user.email", "demo@example.invalid")
        git("config", "user.name", "Fictional demo")
        Controller.bootstrap(repo, state)
        c = Controller(repo, state)
        key = (state / "operator.key").read_text().strip()
        c.configure(key, {"checks": [{"id": "ACCEPTANCE", "argv": [sys.executable, "verify.py"], "timeout": 15}]})
        story = load_json(Path(__file__).resolve().parents[1] / "examples/story.proposed.json")
        write_json(c.story_path(story["id"]), story)
        (repo / ".gitignore").write_text("__pycache__/\n")
        (repo / "product.py").write_text("def total(values):\n    raise NotImplementedError\n")
        (repo / "verify.py").write_text("from product import total\nassert total([]) == 0\nassert total([1,-2,5]) == 4\nprint('2 acceptance probes passed')\n")
        git("add", ".")
        git("commit", "-qm", "Fictional specification and failing example")
        impl = c.register(key, "DEMO-ENGINEER", "implementer", "DEMO-BUILD")["token"]
        review = c.register(key, "DEMO-REVIEWER", "reviewer", "DEMO-REVIEW")["token"]
        unconfirmed_blocked = not c.evaluate_gate(impl, story["id"], "implementation")["passed"]
        c.confirm(key, story["id"], {"story_sha256": digest(story), "confirmed_by": "FICTIONAL-DEMO-OWNER",
                    "evidence_reference": "Demo-only synthetic authorization. No real user confirmation.",
                    "criterion_ids": SC_IDS, "confirmed": True, "technology_independent": True, "outcome_focused": True})
        c.claim_next_step(impl, story["id"])
        broken_rejected = not c.run_checks(impl, story["id"])["passed"]
        (repo / "product.py").write_text("def total(values):\n    return sum(values, 0)\n")
        git("add", ".")
        git("commit", "-qm", "Implement numeric totals")
        implementation_checks = c.run_checks(impl, story["id"])["passed"]
        c.record_handoff(impl, story["id"], {"design_summary": "Use an additive identity for empty inputs.",
            "decisions": ["The fictional fixture accepts numeric values."], "risks": ["Non-numeric validation is outside this fixture."],
            "review_focus": ["Check empty and mixed-sign inputs independently."],
            "task_evidence": [{"task_id": t["id"], "paths": ["product.py", "verify.py"]} for t in story["tasks"]]})
        packet = c.communication_packet(impl, story["id"], "reviewer")
        c.claim_next_step(review, story["id"])
        review_checks = c.run_checks(review, story["id"])["passed"]
        c.record_review(review, story["id"], {"disposition": "approve", "summary": "Independent demo checks passed at the fixed head.",
            "findings": [], "scenario_results": [{"id": s["id"], "passed": True, "check_ids": ["ACCEPTANCE"],
                "notes": "Synthetic scenario evidence, not measurement of real product outcomes."} for s in story["acceptance_scenarios"]]})
        gate = c.audit(review)
        return {"demo_only": True, "provider_calls": 0, "unconfirmed_outcomes_blocked": unconfirmed_blocked,
                "actual_broken_code_rejected": broken_rejected, "implementation_checks_passed": implementation_checks,
                "independent_review_checks_passed": review_checks, "engineering_complete": gate["passed"],
                "handoff_packet_bytes": packet["packet_bytes"], "outcome_achievement": "not_evaluated",
                "audit_chain_consistent": c.verify_events()["consistent"]}


if __name__ == "__main__":
    result = demo()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if all(result[x] for x in ("unconfirmed_outcomes_blocked", "actual_broken_code_rejected",
        "implementation_checks_passed", "independent_review_checks_passed", "engineering_complete", "audit_chain_consistent")) else 1)
