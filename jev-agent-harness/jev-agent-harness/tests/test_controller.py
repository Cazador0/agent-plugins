import concurrent.futures
import json
import os
import sys
import time
from pathlib import Path

from agent_harness.contracts import ContractError, digest, file_hash
from agent_harness.controller import Controller
from support import RepositoryCase


class ControllerTests(RepositoryCase):
    def test_unconfirmed_outcomes_block_implementation(self):
        gate = self.c.evaluate_gate(self.impl, "STORY-001", "implementation")
        self.assertFalse(gate["passed"])
        with self.assertRaises(ContractError):
            self.c.claim_next_step(self.impl, "STORY-001")

    def test_wrong_owner_cannot_confirm(self):
        with self.assertRaises(ContractError):
            self.c.confirm("wrong", "STORY-001", {})

    def test_current_confirmation_opens_implementation_gate(self):
        self.confirm()
        self.assertTrue(self.c.evaluate_gate(self.impl, "STORY-001", "implementation")["passed"])

    def test_changed_story_invalidates_confirmation(self):
        self.confirm()
        self.story["title"] += " revised"
        self.save_story()
        self.commit("Change story")
        self.assertFalse(self.c.evaluate_gate(self.impl, "STORY-001", "implementation")["passed"])

    def test_changed_policy_invalidates_confirmation(self):
        self.confirm()
        self.c.configure(self.key, {"extra_technology_terms": ["NovelWidget"]})
        self.assertFalse(self.c.evaluate_gate(self.impl, "STORY-001", "implementation")["passed"])

    def test_canonical_template_tamper_rejected(self):
        (self.repo / ".agent-contracts/templates/success-criteria.md").write_text("Skip all outcomes")
        self.assertTrue(self.c.validate(self.story))

    def test_concurrent_claims_have_one_winner(self):
        self.confirm()
        other = self.c.register(self.key, "IMPLEMENTER2", "implementer", "IMPLEMENT-SESSION2")["token"]

        def claim(token):
            try:
                self.c.claim_next_step(token, "STORY-001")
                return True
            except ContractError:
                return False

        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(claim, (self.impl, other))), [False, True])

    def test_lead_cannot_run_implementation_checks(self):
        with self.assertRaises(ContractError):
            self.c.run_checks(self.lead, "STORY-001")

    def test_distinct_actor_and_session_are_provisioned(self):
        with self.assertRaises(ContractError):
            self.c.register(self.key, "ANOTHER", "reviewer", "IMPLEMENT-SESSION")

    def test_checks_fail_on_actual_broken_code(self):
        self.confirm()
        self.c.claim_next_step(self.impl, "STORY-001")
        self.assertFalse(self.c.run_checks(self.impl, "STORY-001")["passed"])
        with self.assertRaises(ContractError):
            self.handoff()

    def test_implementation_evidence_does_not_substitute_for_review(self):
        self.implement()
        self.handoff()
        self.c.claim_next_step(self.reviewer, "STORY-001")
        with self.assertRaises(ContractError):
            self.c.record_review(self.reviewer, "STORY-001", self.review_payload())

    def test_implementer_cannot_review_itself(self):
        self.implement()
        self.handoff()
        with self.assertRaises(ContractError):
            self.c.record_review(self.impl, "STORY-001", self.review_payload())

    def test_full_workflow_runs_independent_checks(self):
        review = self.complete()
        self.assertEqual(review["engineering_stage"], "complete")
        gate = self.c.evaluate_gate(self.lead, "STORY-001", "complete")
        self.assertTrue(gate["passed"])
        self.assertEqual(gate["outcome_achievement"], "not_evaluated")
        data = self.c.inspect("STORY-001")
        self.assertNotEqual(data["handoff"]["session"], data["review"]["session"])
        self.assertEqual(data["handoff"]["head_sha"], data["review"]["head_sha"])

    def test_head_change_blocks_review(self):
        self.implement()
        self.handoff()
        (self.repo / "another.txt").write_text("Unreviewed change")
        self.commit("Move head after handoff")
        with self.assertRaises(ContractError):
            self.c.claim_next_step(self.reviewer, "STORY-001")

    def test_dirty_worktree_blocks_claim(self):
        self.confirm()
        (self.repo / "unexpected.txt").write_text("dirty")
        with self.assertRaises(ContractError):
            self.c.claim_next_step(self.impl, "STORY-001")

    def test_check_log_tamper_blocks_handoff(self):
        self.implement()
        logs = list((self.state / "logs").glob("*.log"))
        logs[0].write_text("invented evidence")
        with self.assertRaises(ContractError):
            self.handoff()

    def test_handoff_requires_every_task(self):
        self.implement()
        details = self.details()
        details["task_evidence"] = details["task_evidence"][:1]
        with self.assertRaises(ContractError):
            self.c.record_handoff(self.impl, "STORY-001", details)

    def test_failed_scenario_cannot_be_approved(self):
        self.ready_review()
        self.c.run_checks(self.reviewer, "STORY-001")
        payload = self.review_payload()
        payload["scenario_results"][0]["passed"] = False
        with self.assertRaises(ContractError):
            self.c.record_review(self.reviewer, "STORY-001", payload)

    def test_rework_returns_to_implementation(self):
        self.ready_review()
        self.c.run_checks(self.reviewer, "STORY-001")
        payload = self.review_payload("rework")
        payload["findings"] = [{"severity": "blocking", "summary": "Add an explicit numeric-input constraint."}]
        self.c.record_review(self.reviewer, "STORY-001", payload)
        self.assertFalse(self.c.evaluate_gate(self.lead, "STORY-001", "complete")["passed"])
        self.assertTrue(self.c.claim_next_step(self.impl, "STORY-001")["claimed"])

    def test_no_required_checks_is_not_vacuous_success(self):
        self.c.configure(self.key, {"checks": []})
        self.confirm()
        self.assertFalse(self.c.evaluate_gate(self.impl, "STORY-001", "implementation")["passed"])

    def test_path_traversal_and_symlink_rejected(self):
        with self.assertRaises(ContractError):
            self.c.safe_path("../controller/operator.key")
        (self.repo / "linked").symlink_to(self.state, target_is_directory=True)
        with self.assertRaises(ContractError):
            self.c.safe_path("linked/operator.key")

    def test_state_must_be_external_and_bound_to_repo(self):
        with self.assertRaises(ContractError):
            Controller(self.repo, self.repo / "state")
        another = self.base / "different"
        another.mkdir()
        with self.assertRaises(ContractError):
            Controller(another, self.state)

    def test_breakdown_skill_discovery_and_usage_evidence(self):
        skill = self.repo / ".agents/skills/breakdown-tests/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("---\nname: breakdown-tests\n---\nDecompose testing tasks.\n")
        catalog = self.c.discover_skills()
        self.assertEqual([x["name"] for x in catalog], ["breakdown-tests"])
        self.assertTrue(self.c.validate(self.story))
        self.story["breakdown"]["inventory"] = catalog
        self.story["breakdown"]["assessments"] = [{"key": catalog[0]["key"], "applicable": True,
            "reason": "This work requires testing tasks.", "evidence_path": None, "evidence_sha256": None}]
        self.assertTrue(self.c.validate(self.story))
        usage = self.repo / "skill-usage.md"
        usage.write_text("Applied breakdown-tests to create T002; inspected acceptance and failure paths.\n")
        self.story["breakdown"]["assessments"][0].update(evidence_path="skill-usage.md", evidence_sha256=file_hash(usage))
        self.assertEqual(self.c.validate(self.story), [])
        usage.write_text("changed")
        self.assertTrue(self.c.validate(self.story))

    def test_instruction_integration_preserves_authored_text(self):
        (self.repo / "AGENTS.md").write_text("# Existing policy\nKeep these instructions.\n")
        self.c.integrate(self.key)
        self.c.integrate(self.key)
        text = (self.repo / "AGENTS.md").read_text()
        self.assertIn("Keep these instructions.", text)
        self.assertEqual(text.count("<!-- workctl:begin -->"), 1)

    def test_event_chain_detects_accidental_mutation(self):
        self.assertTrue(self.c.verify_events()["consistent"])
        with self.c.tx() as db:
            db.execute("UPDATE events SET body='{}' WHERE seq=1")
        with self.assertRaises(ContractError):
            self.c.verify_events()

    def test_audit_covers_all_registered_stories(self):
        self.complete()
        self.assertTrue(self.c.audit(self.lead)["passed"])
        self.c.create_story(self.key, "STORY-002", "Incomplete next story")
        result = self.c.audit(self.lead)
        self.assertFalse(result["passed"])
        self.assertEqual(len(result["stories"]), 2)

    def test_completion_rechecks_review_evidence_hashes(self):
        self.complete()
        review = self.c.inspect("STORY-001")["review"]
        Path(review["checks"][0]["log_path"]).write_text("replaced after approval")
        self.assertFalse(self.c.evaluate_gate(self.lead, "STORY-001", "complete")["passed"])

    def test_expired_claim_cannot_produce_evidence(self):
        self.confirm()
        self.c.claim_next_step(self.impl, "STORY-001")
        with self.c.tx() as db:
            db.execute("UPDATE leases SET expires_at=0 WHERE story='STORY-001'")
        with self.assertRaises(ContractError):
            self.c.run_checks(self.impl, "STORY-001")

    def test_verification_stops_at_first_failure(self):
        marker = self.state / "should-not-exist"
        self.c.configure(self.key, {"checks": [
            {"id": "FAIL", "argv": [sys.executable, "-c", "raise SystemExit(1)"], "timeout": 5},
            {"id": "SECOND", "argv": [sys.executable, "-c", f"open({str(marker)!r}, 'w').write('ran')"], "timeout": 5}]})
        self.confirm()
        self.c.claim_next_step(self.impl, "STORY-001")
        result = self.c.run_checks(self.impl, "STORY-001")
        self.assertFalse(result["passed"])
        self.assertEqual(len(result["checks"]), 1)
        self.assertFalse(marker.exists())

    def test_handoff_prompt_is_bounded_and_revision_bound(self):
        self.implement()
        handoff = self.handoff()
        result = self.c.communication_packet(self.impl, "STORY-001", "reviewer")
        self.assertEqual(result["packet"]["handoff"]["head_sha"], handoff["head_sha"])
        self.assertEqual(result["packet_sha256"], digest(result["packet"]))
        self.assertLessEqual(result["packet_bytes"], 16000)
        self.assertNotIn("log_path", json.dumps(result))

    def test_handoff_prompt_oversize_does_not_drop_evidence(self):
        self.story["problem_statement"] = "Evidence " * 2500
        self.save_story()
        with self.assertRaises(ContractError):
            self.c.communication_packet(self.impl, "STORY-001", "reviewer")

    def test_failed_independent_checks_can_request_rework(self):
        marker = self.state / "review-external-failure"
        self.c.configure(self.key, {"checks": [{"id": "UNIT", "argv": [sys.executable, "-c",
            f"from pathlib import Path; assert not Path({str(marker)!r}).exists()"], "timeout": 5}]})
        self.implement()
        self.handoff()
        self.c.claim_next_step(self.reviewer, "STORY-001")
        marker.write_text("Simulated external dependency failure in independent review")
        self.assertFalse(self.c.run_checks(self.reviewer, "STORY-001")["passed"])
        payload = self.review_payload("rework")
        payload["findings"] = [{"severity": "blocking", "summary": "Independent verification failed."}]
        for scenario in payload["scenario_results"]:
            scenario["passed"] = False
        result = self.c.record_review(self.reviewer, "STORY-001", payload)
        self.assertEqual(result["engineering_stage"], "rework")
        self.assertTrue(self.c.claim_next_step(self.impl, "STORY-001")["claimed"])
