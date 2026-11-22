#!/usr/bin/env python3
"""Behavioral checks with disposable project files; no network or native tools."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True

SCRIPT = Path(__file__).with_name("specflow.py")
spec = importlib.util.spec_from_file_location("specflow", SCRIPT)
flow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(flow)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.data = {
            "schema_version": 1, "objective": "Deliver an offline CSV export and viewer",
            "active_spec": "export", "next_action": "Implement export after reviewed foundation",
            "discovery_exclude": [], "sources": [], "requirements": [], "specs": [], "findings": []}
        self.add_source("intake.md", "# Intake\nExport CSV offline; the viewer consumes it.\n", ["*"], "intake")
        self.add_source(".specify/memory/constitution.md", "# Constitution\nPreserve user data.\n", ["*"], "constitution")
        # Declaration and directory numbering deliberately oppose dependency order.
        for sid, directory, parent in (("viewer", "specs/010-viewer", "export"), ("export", "specs/020-export", "foundation"), ("foundation", "specs/900-foundation", None)):
            for name, text in (("spec.md", "# Acceptance\nFR-001: offline data contract.\n"), ("plan.md", "# Design\nVersioned local schema.\n"), ("tasks.md", "# Tasks\n- [x] T001 Verify local behavior.\n"), ("review.md", "# Review\nSelf-review: focused check passed in this synthetic fixture.\n")):
                self.add_source(f"{directory}/{name}", text, [sid], "verification" if name == "review.md" else "artifact")
            done = sid == "foundation"
            self.data["specs"].append({"id": sid, "path": directory, "phase": "review" if done else "specify", "status": "done" if done else "pending", "priority": 1,
                "depends_on": [] if parent is None else [{"spec": parent, "kind": "hard", "reason": "Consumes the producer's contract", "evidence": [f"{directory}/spec.md#acceptance"]}],
                "review_evidence": [f"{directory}/review.md"] if done else []})
        self.data["requirements"].append({"id": "REQ-001", "source": "SRC-001", "locator": "Intake", "text": "Export and view data offline", "disposition": "in_scope", "decision": "", "mappings": [
            {"spec": s["id"], "requirement": "FR-001", "tasks": ["T001"], "acceptance": [f"{s['path']}/spec.md#acceptance"], "evidence": [f"{s['path']}/review.md"]}
            for s in self.data["specs"]]})

    def add_source(self, path, text, consumers, kind="artifact"):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        self.data["sources"].append({"id": f"SRC-{len(self.data['sources']) + 1:03d}", "path": path, "kind": kind, "sha256": flow.digest(target), "review_state": "reviewed", "specs": consumers})

    def refresh(self, path):
        source = next(s for s in self.data["sources"] if s["path"] == path)
        source["sha256"] = flow.digest(self.root / path)

    def run_audit(self):
        return flow.audit(self.root, self.data, flow.DEFAULT_REGISTRY)

    def codes(self, result):
        return {issue["code"] for issue in result["issues"]}

    def save_registry(self):
        path = self.root / flow.DEFAULT_REGISTRY
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.data), encoding="utf-8")
        return path

    def cli(self, command, *args):
        return subprocess.run([sys.executable, str(SCRIPT), command, "--root", str(self.root), *args], text=True, capture_output=True)

    def test_dependency_order_beats_directory_and_declaration_order(self):
        result = self.run_audit()
        self.assertEqual(result["verdict"], "structurally-ready")
        self.assertEqual(result["waves"], [["foundation"], ["export"], ["viewer"]])
        self.assertEqual(result["ready_specs"], ["export"])
        self.assertTrue(result["blockers"]["viewer"])

    def test_stale_producer_invalidates_transitive_consumers_without_changing_registry(self):
        before = copy.deepcopy(self.data)
        (self.root / "specs/900-foundation/spec.md").write_text("Changed contract\n")
        result = self.run_audit()
        self.assertIn("STALE_SOURCE", self.codes(result))
        self.assertEqual(result["ready_specs"], [])
        self.assertTrue(all(result["blockers"][sid] for sid in ("foundation", "export", "viewer")))
        self.assertEqual(self.data, before)

    def test_global_intake_drift_blocks_all_specs(self):
        (self.root / "intake.md").write_text("New explicit requirement\n")
        result = self.run_audit()
        self.assertTrue(all(result["blockers"].values()))

    def test_cycles_report_actual_path_and_block_consumers(self):
        foundation = self.data["specs"][2]
        foundation["depends_on"] = [{"spec": "viewer", "kind": "hard", "reason": "Contradictory dependency", "evidence": ["specs/900-foundation/spec.md"]}]
        result = self.run_audit()
        self.assertIn("DEPENDENCY_CYCLE", self.codes(result))
        self.assertEqual(set(result["cycles"][0][:-1]), {"foundation", "export", "viewer"})
        self.assertEqual(result["cycles"][0][0], result["cycles"][0][-1])
        self.assertEqual(result["ready_specs"], [])

    def test_missing_dependency_is_a_blocker_not_a_ready_root(self):
        self.data["specs"][1]["depends_on"][0]["spec"] = "missing"
        result = self.run_audit()
        self.assertIn("UNKNOWN_DEPENDENCY", self.codes(result))
        self.assertEqual(result["ready_specs"], [])

    def test_nested_case_variant_intake_cannot_be_silently_omitted(self):
        p = self.root / "docs/team/INTAKE.md"
        p.parent.mkdir(parents=True)
        p.write_text("Additional mandatory constraint\n")
        result = self.run_audit()
        self.assertIn("docs/team/INTAKE.md", result["inventory"]["documents"])
        self.assertIn("UNREGISTERED_DOCUMENT", self.codes(result))

    def test_unfinished_real_tasks_block_review_but_fenced_examples_do_not(self):
        path = "specs/900-foundation/tasks.md"
        (self.root / path).write_text("# Tasks\n```text\n- [ ] T999 Example only\n```\n- [x] T001 Done\n")
        self.refresh(path)
        self.assertNotIn("OPEN_TASKS", self.codes(self.run_audit()))
        with (self.root / path).open("a") as stream:
            stream.write("- [ ] T002 Required integration check\n")
        self.refresh(path)
        self.assertIn("OPEN_TASKS", self.codes(self.run_audit()))

    def test_unauthorized_deferral_and_uncovered_obligation_are_visible(self):
        self.data["requirements"][0]["disposition"] = "deferred"
        self.assertIn("UNAUTHORIZED_DISPOSITION", self.codes(self.run_audit()))
        self.data["requirements"][0]["disposition"] = "in_scope"
        self.data["requirements"][0]["mappings"] = []
        self.assertIn("UNCOVERED_REQUIREMENT", self.codes(self.run_audit()))

    def test_accepted_drift_cannot_override_original_intent(self):
        self.add_source("decisions.md", "# D-001\nUser accepted the schedule risk.\n", ["export"], "decision")
        self.data["findings"].append({"id": "D1", "type": "drift", "severity": "high", "state": "accepted", "specs": ["export"], "evidence": ["intake.md"], "impact": "Offline constraint omitted", "action": "Reconcile intent", "owner": "agent", "decision": "decisions.md#D-001"})
        result = self.run_audit()
        self.assertIn("UNRECONCILED_INTENT", self.codes(result))
        self.assertTrue(result["blockers"]["viewer"])

    def test_done_consumer_of_unfinished_producer_cannot_unlock_its_consumer(self):
        self.data["specs"][2]["status"] = "pending"
        export = self.data["specs"][1]
        export.update(status="done", phase="review", review_evidence=["specs/020-export/review.md"])
        result = self.run_audit()
        self.assertIn("INVALID_COMPLETION_ORDER", self.codes(result))
        self.assertNotIn("viewer", result["ready_specs"])

    def test_source_scope_cannot_omit_a_requirement_consumer(self):
        self.data["sources"][0]["specs"] = ["foundation"]
        self.assertIn("SOURCE_SCOPE_GAP", self.codes(self.run_audit()))

    def test_cli_audit_is_read_only_and_report_is_protected(self):
        path = self.save_registry()
        before = {p.relative_to(self.root).as_posix(): flow.digest(p) for p in self.root.rglob("*") if p.is_file()}
        result = self.cli("audit", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["ready_specs"], ["export"])
        after = {p.relative_to(self.root).as_posix(): flow.digest(p) for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        self.assertEqual(self.cli("audit", "--report", "intake.md").returncode, 2)
        report = self.cli("audit", "--report", ".specify/orchestration/status.md")
        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertTrue((path.parent / "status.md").is_file())

    def test_cli_init_refuses_overwrite_and_event_appends(self):
        first = self.cli("init")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(self.cli("init").returncode, 2)
        self.assertEqual(self.cli("audit").returncode, 1)
        for text in ("Started review", "Recorded check results"):
            result = self.cli("event", "--kind", "phase", "--message", text)
            self.assertEqual(result.returncode, 0, result.stderr)
        lines = (self.root / ".specify/orchestration/journal.jsonl").read_text().splitlines()
        self.assertEqual([json.loads(line)["message"] for line in lines], ["Started review", "Recorded check results"])

    def test_cli_rejects_malformed_input_and_symlink_escape_without_traceback(self):
        self.data["specs"][0]["depends_on"] = "invalid"
        self.save_registry()
        result = self.cli("audit", "--json")
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)
        (self.root / "escape").symlink_to(self.root.parent, target_is_directory=True)
        result = self.cli("hash", "--path", "escape/secret")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Symlink boundary", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
