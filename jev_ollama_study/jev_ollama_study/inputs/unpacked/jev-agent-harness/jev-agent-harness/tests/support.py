import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from agent_harness.contracts import SC_IDS, digest, load_json
from agent_harness.controller import Controller, write_json

PACKAGE = Path(__file__).resolve().parents[1]


def example():
    return copy.deepcopy(load_json(PACKAGE / "examples/story.proposed.json"))


class RepositoryCase(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.repo, self.state = self.base / "repo", self.base / "controller"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "user.name", "Fixture")
        Controller.bootstrap(self.repo, self.state)
        self.c = Controller(self.repo, self.state)
        self.key = (self.state / "operator.key").read_text().strip()
        (self.repo / ".gitignore").write_text("__pycache__/\n*.pyc\n")
        (self.repo / "product.py").write_text("def total(values):\n    raise NotImplementedError\n")
        (self.repo / "tests").mkdir()
        (self.repo / "tests/test_product.py").write_text(
            "import unittest\nfrom product import total\n"
            "class ProductTest(unittest.TestCase):\n"
            "    def test_empty(self): self.assertEqual(total([]), 0)\n"
            "    def test_values(self): self.assertEqual(total([1, -2, 5]), 4)\n")
        self.c.configure(self.key, {"checks": [{"id": "UNIT", "argv": [sys.executable, "-m", "unittest", "discover", "-s", "tests"], "timeout": 20}]})
        self.story = example()
        self.save_story()
        self.commit("Initial specification and failing fixture")
        self.lead = self.c.register(self.key, "LEAD", "lead", "PLAN-SESSION")["token"]
        self.impl = self.c.register(self.key, "IMPLEMENTER", "implementer", "IMPLEMENT-SESSION")["token"]
        self.reviewer = self.c.register(self.key, "REVIEWER", "reviewer", "REVIEW-SESSION")["token"]

    def git(self, *args):
        return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null",
                               "-C", str(self.repo), *args], check=True, capture_output=True).stdout.decode().strip()

    def commit(self, message):
        self.git("add", ".")
        self.git("commit", "-qm", message)

    def save_story(self):
        write_json(self.c.story_path("STORY-001"), self.story)

    def confirm(self):
        self.c.confirm(self.key, "STORY-001", {
            "story_sha256": digest(self.story), "confirmed_by": "FICTIONAL-FIXTURE-OWNER",
            "evidence_reference": "Synthetic test authorization, not actual user confirmation",
            "criterion_ids": SC_IDS, "confirmed": True,
            "technology_independent": True, "outcome_focused": True,
        })

    def implement(self, run_checks=True):
        self.confirm()
        self.c.claim_next_step(self.impl, "STORY-001")
        (self.repo / "product.py").write_text("def total(values):\n    return sum(values, 0)\n")
        self.commit("Implement totals and empty-input behavior")
        if run_checks:
            self.assertTrue(self.c.run_checks(self.impl, "STORY-001")["passed"])

    def details(self):
        return {"design_summary": "Compute the total while preserving the empty-input identity.",
                "decisions": ["Use the additive identity for empty input."],
                "risks": ["Only numeric inputs are specified by this fictional fixture."],
                "review_focus": ["Inspect empty and mixed-sign input coverage."],
                "task_evidence": [{"task_id": task["id"], "paths": ["product.py", "tests/test_product.py"]}
                                  for task in self.story["tasks"]]}

    def handoff(self):
        return self.c.record_handoff(self.impl, "STORY-001", self.details())

    def review_payload(self, disposition="approve"):
        return {"disposition": disposition, "summary": "Independently reviewed the fixed candidate and fixture cases.",
                "findings": [], "scenario_results": [
                    {"id": row["id"], "passed": True, "check_ids": ["UNIT"],
                     "notes": "Synthetic scenario mapping; product test executed independently."}
                    for row in self.story["acceptance_scenarios"]]}

    def ready_review(self):
        self.implement()
        self.handoff()
        self.c.claim_next_step(self.reviewer, "STORY-001")

    def complete(self):
        self.ready_review()
        self.assertTrue(self.c.run_checks(self.reviewer, "STORY-001")["passed"])
        return self.c.record_review(self.reviewer, "STORY-001", self.review_payload())
