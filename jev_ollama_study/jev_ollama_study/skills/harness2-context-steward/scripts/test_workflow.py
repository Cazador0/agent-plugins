#!/usr/bin/env python3
"""Deterministic regression and upstream integration checks; no network or model calls."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import clarify
import contextctl
import harness2_bridge
import memory_cycle as memory
import session
from context_common import blob, digest, git_state, identity, load_manifest, lock, read_json, validate_ref, write_json


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.state = self.root / "state"
        self.n = 0

    def put(self, path, body):
        p = self.repo / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body if isinstance(body, bytes) else body.encode())
        return p

    def snapshot(self):
        self.n += 1
        out = self.state / f"snapshot-{self.n}"
        contextctl.scan(self.repo, out)
        return out / "manifest.json"

    def question(self):
        self.put("specs/001/spec.md", "# Send contract\nTODO: choose retry policy.\n")
        manifest = self.snapshot()
        q = clarify.build(manifest)
        qp, ap = self.state / "queue.json", self.state / "answers.json"
        write_json(qp, q)
        return manifest, q, qp, ap

    def candidate(self, learn="yes", action="update"):
        manifest, q, qp, ap = self.question()
        qid = q["questions"][0]["id"]
        clarify.record(qp, ap, qid, action, "owner", "Reuse the idempotency key", "Avoid duplicate sends", learn)
        c = memory.propose(qp, ap, qid, "When retrying a request", "Reuse its original idempotency key", "notifications", "agg")
        cp = self.state / "candidate.json"
        write_json(cp, c)
        return manifest, q, qp, ap, c, cp

    def plan(self, c, trial=None, baseline=None):
        b = baseline or {"requirements": {"FR-001": True}, "safety": {"no_secrets": True}, "output_words": 120}
        t = trial or {"requirements": {"FR-001": True}, "safety": {"no_secrets": True}, "output_words": 80}
        def argv(obj):
            return [sys.executable, "-c", "import json; print(json.dumps(" + repr(obj) + "))"]
        cases = [{"id": name, "split": split, "repo_id": c["namespace"]["repo_id"],
                  "required_ids": ["FR-001"], "safety_ids": ["no_secrets"], "timeout_seconds": 5,
                  "baseline": {"argv": argv(b), "cwd": str(self.repo)},
                  "candidate": {"argv": argv(t), "cwd": str(self.repo)}}
                 for name, split in (("task-a", "development"), ("task-b", "holdout"))]
        pp = self.state / "probe-plan.json"
        write_json(pp, {"candidate_hash": c["proposal_hash"], "cases": cases})
        return pp

    def test_exact_bytes_and_gap_free_chunk_reconstruction(self):
        originals = {
            "empty.md": b"", "README.MD": b"\xef\xbb\xbf# Title\r\nCaf\xc3\xa9\r\nno final newline",
            ".notes/ignored.md": b"hidden but included", "big.md": ("# A\n```\n# Not a heading\n" + "row\n" * 280 + "```\n## B\nend").encode(),
        }
        for p, body in originals.items():
            self.put(p, body)
        mpath = self.snapshot()
        m = load_manifest(mpath)
        nodes = contextctl.load_nodes(mpath)
        self.assertEqual(len(m["files"]), len(originals))
        for f in m["files"]:
            self.assertEqual(blob(mpath, f["sha256"]), originals[f["path"]])
            parts = [n for n in nodes if n["path"] == f["path"]]
            reconstructed = "".join(contextctl.read_chunk(mpath, n) for n in parts)
            self.assertEqual(reconstructed, originals[f["path"]].decode("utf-8-sig"))
            seen = [i for n in parts for i in range(n["start_line"], n["end_line"] + 1)]
            self.assertEqual(seen, list(range(1, f["lines"] + 1)))

    def test_explicit_gaps_and_nonregular_files(self):
        self.put("ok.md", "safe")
        self.put("bad.md", b"\xff")
        self.put(".env-notes.md", "private")
        self.put(".ssh/never.md", "private")
        self.put("key.md", "ghp_" + "A" * 40)
        (self.repo / "linked.md").symlink_to(self.repo / "ok.md")
        os.mkfifo(self.repo / "pipe.md")
        m = load_manifest(self.snapshot())
        rows = {f["path"]: f["status"] for f in m["files"]}
        self.assertEqual(rows["bad.md"], "unreadable")
        self.assertEqual(rows["pipe.md"], "unreadable")
        self.assertEqual(rows["key.md"], "quarantined")
        self.assertEqual(rows["linked.md"], "excluded")
        self.assertNotIn(".ssh/never.md", rows)
        self.assertTrue(m["scope"]["boundaries"])

    def test_read_only_and_external_state_requirement(self):
        p = self.put("README.md", "original")
        before = p.read_bytes()
        self.snapshot()
        self.assertEqual(p.read_bytes(), before)
        with self.assertRaises(ValueError):
            contextctl.scan(self.repo, self.repo / "state")

    def test_immutable_snapshot_and_blob_integrity(self):
        self.put("README.md", "original")
        mp = self.snapshot()
        m = load_manifest(mp)
        with self.assertRaises(ValueError):
            contextctl.scan(self.repo, mp.parent)
        sha = m["files"][0]["sha256"]
        (mp.parent / "blobs" / (sha + ".md")).write_text("tampered")
        with self.assertRaises(ValueError):
            blob(mp, sha)

    def test_chunk_index_tampering_rejected(self):
        self.put("README.md", "# A\nfirst\n# B\nsecond")
        mp = self.snapshot()
        nodes = contextctl.load_nodes(mp)
        write_json(mp.parent / "chunks.json", nodes[:1])
        with self.assertRaises(ValueError):
            contextctl.packet(mp, "first", "general")

    def test_edit_add_delete_invalidate_snapshot(self):
        p = self.put("README.md", "first")
        mp = self.snapshot()
        self.assertTrue(contextctl.freshness(mp)["fresh"])
        p.write_text("second")
        self.assertFalse(contextctl.freshness(mp)["fresh"])
        p.write_text("first")
        self.put("new.md", "new")
        self.assertFalse(contextctl.freshness(mp)["fresh"])
        (self.repo / "new.md").unlink()
        p.unlink()
        self.assertFalse(contextctl.freshness(mp)["fresh"])

    def test_git_branch_change_invalidation(self):
        self.put("README.md", "hello")
        for argv in (["git", "init", "-q", str(self.repo)],
                     ["git", "-C", str(self.repo), "add", "README.md"],
                     ["git", "-C", str(self.repo), "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "init"]):
            subprocess.run(argv, check=True, capture_output=True)
        mp = self.snapshot()
        subprocess.run(["git", "-C", str(self.repo), "checkout", "-qb", "other"], check=True, capture_output=True)
        self.assertFalse(contextctl.freshness(mp)["fresh"])

    def test_repeated_edit_to_dirty_nonmarkdown_source_invalidates(self):
        self.put("README.md", "source map")
        code = self.put("app.py", "value = 1\n")
        for argv in (["git", "init", "-q", str(self.repo)],
                     ["git", "-C", str(self.repo), "add", "."],
                     ["git", "-C", str(self.repo), "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "init"]):
            subprocess.run(argv, check=True, capture_output=True)
        code.write_text("value = 2\n")
        before = git_state(self.repo)
        mp = self.snapshot()
        code.write_text("value = 3\n")
        after = git_state(self.repo)
        self.assertEqual(before["status_hash"], after["status_hash"])
        self.assertNotEqual(before["dirty_content_hash"], after["dirty_content_hash"])
        self.assertFalse(contextctl.freshness(mp)["fresh"])

    def test_phase_filter_and_budget_omissions(self):
        self.put("specs/001/spec.md", "# Retry\nFR-001: reuse key")
        self.put("docs/architecture.md", "# Retry\nold behavior")
        self.put("history/handoff.md", "# Retry\nold state")
        mp = self.snapshot()
        p = contextctl.packet(mp, "retry", "analyze", 2000)
        self.assertEqual({e["ref"]["class"] for e in p["evidence"]}, {"intent"})
        p = contextctl.packet(mp, "retry", "general", 200)
        self.assertGreater(len(p["omitted_chunk_ids"]), 0)
        self.assertEqual(p["coverage"]["understood_chunks"], 0)
        with self.assertRaises(ValueError):
            contextctl.packet(mp, "retry", "analyze", 2000, ["docs/architecture.md"])

    def test_invalid_refs_rejected(self):
        self.put("README.md", "one line")
        m = load_manifest(self.snapshot())
        f = m["files"][0]
        for start, end in ((0, 1), (1, 2), (2, 1)):
            with self.assertRaises(ValueError):
                validate_ref(m, {**f, "start_line": start, "end_line": end})

    def test_required_sources_each_get_a_chunk_before_budget_fill(self):
        self.put("a.md", "".join(f"# Part {i}\n" + "behavior " * 18 + "\n" for i in range(20)))
        self.put("b.md", "# Contract\nPreserve exceptions\n")
        self.put("c.md", "# Tests\nVerify dependencies\n")
        mp = self.snapshot()
        result = contextctl.packet(mp, "behavior", "general", 1200, required=["a.md", "b.md", "c.md"])
        self.assertEqual({e["ref"]["path"] for e in result["evidence"]}, {"a.md", "b.md", "c.md"})
        self.assertLessEqual(result["used_chars_estimate"], 1200)

    def test_review_ledger_is_snapshot_bound(self):
        self.put("README.md", "one line")
        mp = self.snapshot()
        rp = self.state / "reviews.json"
        write_json(rp, {"snapshot_id": "wrong", "chunks": {}})
        with self.assertRaises(ValueError):
            contextctl.packet(mp, "one", "general", reviews=rp)

    def test_drift_question_kinds_and_fence_handling(self):
        p = self.put("docs.md", "# A\nlast_reviewed: 2024-01-01\nTODO: clarify\n[missing](missing.md)\n```\nTODO: example\n```\n")
        old = self.snapshot()
        p.write_text(p.read_text() + "new\n")
        self.put("new.md", "new source")
        q = clarify.build(self.snapshot(), previous=old, today=date(2026, 10, 27))
        kinds = [x["kind"] for x in q["questions"]]
        self.assertTrue({"changed", "new", "uncertainty", "review_date", "broken_link"} <= set(kinds))
        self.assertEqual(kinds.count("uncertainty"), 1)

    def test_deleted_context_question_is_source_bound(self):
        p = self.put("old.md", "old context")
        old = self.snapshot()
        p.unlink()
        q = clarify.build(self.snapshot(), previous=old)
        qp, ap = self.state / "q.json", self.state / "a.json"
        write_json(qp, q)
        e = clarify.record(qp, ap, q["questions"][0]["id"], "retire", "owner")
        self.assertEqual(e["action"], "retire")
        p.write_text("returned")
        with self.assertRaises(ValueError):
            clarify.record(qp, ap, q["questions"][0]["id"], "retire", "owner")

    def test_answers_resume_and_keep_history(self):
        _, q, qp, ap = self.question()
        qid = q["questions"][0]["id"]
        clarify.record(qp, ap, qid, "defer", "owner")
        self.assertEqual(len(clarify.pending(q, read_json(ap))), 1)
        clarify.record(qp, ap, qid, "keep", "owner", rationale="confirmed", learn="no")
        self.assertEqual(clarify.pending(q, read_json(ap)), [])
        self.assertEqual(len(read_json(ap)["events"]), 2)

    def test_decision_overlays_retain_originals_and_omit_retired_context(self):
        mp, q, qp, ap = self.question()
        qid = q["questions"][0]["id"]
        original = (self.repo / "specs/001/spec.md").read_bytes()
        clarify.record(qp, ap, qid, "update", "owner", "Use bounded retries", "Avoid duplicate sends", "no")
        packet = contextctl.packet(mp, "retries", "general", queue=qp, answers=ap)
        self.assertEqual(packet["decision_overlays"][0]["corrected"], "Use bounded retries")
        self.assertTrue(any(e["superseding_decision_ids"] for e in packet["evidence"]))
        clarify.record(qp, ap, qid, "retire", "owner", rationale="No longer supported", learn="no")
        packet = contextctl.packet(mp, "retries", "general", queue=qp, answers=ap)
        self.assertTrue(any(e["reason"] == "overlaps_retired_context" for e in packet["omissions"]))
        self.assertEqual((self.repo / "specs/001/spec.md").read_bytes(), original)
        self.assertEqual(len(read_json(ap)["events"]), 2)

    def test_decisions_wrong_snapshot_or_tampered_event_rejected(self):
        mp, q, qp, ap = self.question()
        clarify.record(qp, ap, q["questions"][0]["id"], "keep", "owner")
        with self.assertRaises(ValueError):
            clarify.resolved(qp, ap, "other-snapshot")
        answers = read_json(ap)
        answers["events"][0]["action"] = "retire"
        write_json(ap, answers)
        with self.assertRaises(ValueError):
            contextctl.packet(mp, "contract", "general", queue=qp, answers=ap)

    def test_invalid_review_date_is_a_question(self):
        self.put("docs.md", "# Policy\nreview_after: 2026-99-99\n")
        q = clarify.build(self.snapshot())
        self.assertEqual(q["questions"][0]["kind"], "invalid_review_date")

    def test_session_start_resume_refine_and_stale_rejection(self):
        source = self.put("README.md", "# Guide\nTODO: select policy\n")
        run = self.state / "session"
        report = session.start(self.repo, run, "Preserve retry behavior", "plan")
        self.assertEqual(report["coverage"]["understood_chunks"], 0)
        self.assertTrue(Path(report["packet"]).is_file())
        self.assertTrue(Path(report["handoff"]).is_file())
        self.assertEqual(source.read_text(), "# Guide\nTODO: select policy\n")
        m = load_manifest(report["manifest"])
        ref = {**m["files"][0], "start_line": 1, "end_line": 2}
        finding = self.state / "findings.json"
        write_json(finding, [{"prompt": "Which scope applies?", "evidence": [ref]}])
        revised = session.refine(run, finding)
        self.assertEqual(revised["pending_questions"], 2)
        q, _ = clarify.load_queue(report["queue"])
        clarify.record(report["queue"], report["answers"], q["questions"][0]["id"], "keep", "owner", learn="no")
        resumed = session.refresh(run)
        self.assertEqual(resumed["pending_questions"], 1)
        self.assertEqual(len(read_json(report["packet"])["decision_overlays"]), 1)
        with self.assertRaises(ValueError):
            session.refine(run, finding)
        source.write_text("changed")
        with self.assertRaises(ValueError):
            session.refresh(run)

    def test_actual_session_cli_and_pause_without_answer(self):
        self.put("README.md", "# Guide\nTODO: select policy\n")
        script = Path(__file__).parent / "session.py"
        state = self.state / "cli-session"
        r = subprocess.run([sys.executable, str(script), "start", "--root", str(self.repo),
                            "--state", str(state), "--objective", "Preserve policy"], capture_output=True, check=True)
        result = json.loads(r.stdout)
        self.assertEqual(result["pending_questions"], 1)
        r = subprocess.run([sys.executable, str(script), "ask", "--state", str(state), "--actor", "fixture-owner"],
                           input=b"\n", capture_output=True, check=True)
        self.assertIn(b'"pending_questions": 1', r.stdout)
        self.assertFalse((state / "answers.json").exists())

    def test_no_learning_from_deferred_or_unanswered_context(self):
        _, q, qp, ap = self.question()
        qid = q["questions"][0]["id"]
        with self.assertRaises(ValueError):
            memory.propose(qp, ap, qid, "cue", "lesson", "test", "agg")
        with self.assertRaises(ValueError):
            clarify.record(qp, ap, qid, "defer", "owner", rationale="unsure", learn="yes")
        with self.assertRaises(ValueError):
            clarify.record(qp, ap, qid, "update", "owner")

    def test_stale_question_rejected(self):
        _, q, qp, ap = self.question()
        self.put("specs/001/spec.md", "changed")
        with self.assertRaises(ValueError):
            clarify.record(qp, ap, q["questions"][0]["id"], "keep", "owner")

    def test_candidate_probe_promotion_namespace_and_revoke(self):
        _, _, _, _, c, cp = self.candidate()
        evidence = memory.evaluate(cp, self.plan(c))
        self.assertTrue(evidence["passed"])
        ep, store = self.state / "evidence.json", self.state / "memory.json"
        write_json(ep, evidence)
        memory.promote(cp, ep, store, "owner")
        self.assertIn(c["id"], memory.active(store, c["namespace"]))
        other = {**c["namespace"], "mode": "seq"}
        self.assertEqual(memory.active(store, other), {})
        self.assertEqual(memory.promote(cp, ep, store, "owner")["status"], "already_promoted")
        memory.store_event(store, {"type": "revoke", "candidate_id": c["id"], "actor": "owner", "reason": "counterexample"})
        self.assertEqual(memory.active(store, c["namespace"]), {})

    def test_shorter_output_cannot_drop_requirements_or_safety(self):
        _, _, _, _, c, cp = self.candidate()
        for trial in ({"requirements": {"FR-001": False}, "safety": {"no_secrets": True}, "output_words": 1},
                      {"requirements": {"FR-001": True}, "safety": {"no_secrets": False}, "output_words": 1},
                      {"requirements": {"FR-001": True}, "safety": {}, "output_words": 1}):
            self.assertFalse(memory.evaluate(cp, self.plan(c, trial=trial))["passed"])

    def test_no_improvement_or_longer_complete_output_rejected(self):
        _, _, _, _, c, cp = self.candidate()
        for words in (120, 150):
            trial = {"requirements": {"FR-001": True}, "safety": {"no_secrets": True}, "output_words": words}
            self.assertFalse(memory.evaluate(cp, self.plan(c, trial=trial))["passed"])

    def test_missing_holdout_and_wrong_candidate_hash_rejected(self):
        _, _, _, _, c, cp = self.candidate()
        pp = self.plan(c)
        plan = read_json(pp)
        plan["candidate_hash"] = "wrong"
        write_json(pp, plan)
        with self.assertRaises(ValueError):
            memory.evaluate(cp, pp)
        plan["candidate_hash"] = c["proposal_hash"]
        plan["cases"] = plan["cases"][:1]
        write_json(pp, plan)
        with self.assertRaises(ValueError):
            memory.evaluate(cp, pp)

    def test_failed_or_tampered_evidence_cannot_promote(self):
        _, _, _, _, c, cp = self.candidate()
        ep, store = self.state / "e.json", self.state / "m.json"
        e = memory.evaluate(cp, self.plan(c))
        e["passed"] = False
        write_json(ep, e)
        with self.assertRaises(ValueError):
            memory.promote(cp, ep, store, "owner")

    def test_superseded_answer_invalidates_candidate(self):
        _, q, qp, ap, _, cp = self.candidate()
        clarify.record(qp, ap, q["questions"][0]["id"], "retire", "owner", rationale="new evidence", learn="no")
        with self.assertRaises(ValueError):
            memory.validate_origin(memory.load_candidate(cp))

    def test_branch_switch_invalidates_memory_even_with_same_markdown(self):
        self.put("README.md", "baseline")
        for argv in (["git", "init", "-q", str(self.repo)],
                     ["git", "-C", str(self.repo), "add", "."],
                     ["git", "-C", str(self.repo), "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "init"]):
            subprocess.run(argv, check=True, capture_output=True)
        _, _, _, _, c, _ = self.candidate()
        subprocess.run(["git", "-C", str(self.repo), "checkout", "-qb", "other"], check=True, capture_output=True)
        with self.assertRaises(ValueError):
            memory.validate_origin(c)

    def test_holdout_alone_is_not_a_separate_evaluation(self):
        _, _, _, _, c, cp = self.candidate()
        pp = self.plan(c)
        plan = read_json(pp)
        plan["cases"] = [plan["cases"][1]]
        write_json(pp, plan)
        with self.assertRaises(ValueError):
            memory.evaluate(cp, pp)

    def test_exclusive_lock_prevents_lost_updates(self):
        target = self.state / "answers.json"
        with lock(target):
            with self.assertRaises(FileExistsError):
                with lock(target):
                    self.fail("Second writer acquired an active lock")

    def test_resource_access_and_traversal_rejection(self):
        self.assertIn("Requirements", contextctl.resource("templates/spec-contract.md"))
        with self.assertRaises(ValueError):
            contextctl.resource("../outside")

    def test_actual_cli_scan_next_and_read(self):
        self.put("README.md", "# Intro\nTODO: choose\n")
        scripts = Path(__file__).resolve().parent
        out = self.state / "cli"
        r = subprocess.run([sys.executable, str(scripts / "contextctl.py"), "scan", "--root", str(self.repo), "--out", str(out)], capture_output=True, check=True)
        self.assertEqual(json.loads(r.stdout)["counts"]["indexed"], 1)
        qpath = self.state / "cli-q.json"
        subprocess.run([sys.executable, str(scripts / "clarify.py"), "build", "--manifest", str(out / "manifest.json"), "--out", str(qpath)], capture_output=True, check=True)
        r = subprocess.run([sys.executable, str(scripts / "clarify.py"), "next", "--queue", str(qpath), "--answers", str(self.state / "cli-a.json")], capture_output=True, check=True)
        self.assertEqual(json.loads(r.stdout)["pending"], 1)

    @unittest.skipUnless(os.environ.get("HARNESS2_SOURCE_ROOT"), "Set HARNESS2_SOURCE_ROOT for upstream integration")
    def test_both_real_harness2_surfaces_and_packed_resources(self):
        root = os.environ["HARNESS2_SOURCE_ROOT"]
        for substrate in ("cx", "oc"):
            out = self.state / ("export-" + substrate)
            r = harness2_bridge.export(root, substrate, out)
            self.assertEqual(r["status"], "validated_candidate")
            self.assertGreater(r["resource_count"], 15)
            skill_dir = ".agents/skills" if substrate == "cx" else "skills"
            script = out / skill_dir / "harness2-context-steward/scripts/contextctl.py"
            result = subprocess.run([sys.executable, str(script), "resource", "templates/spec-contract.md"], capture_output=True, check=True)
            self.assertEqual(result.stdout.decode(), contextctl.resource("templates/spec-contract.md"))
            with self.assertRaises(ValueError):
                harness2_bridge.export(root, substrate, out)

    @unittest.skipUnless(os.environ.get("HARNESS2_SOURCE_ROOT"), "Set HARNESS2_SOURCE_ROOT for upstream integration")
    def test_harness2_baseline_preserved_and_caps_enforced(self):
        root = os.environ["HARNESS2_SOURCE_ROOT"]
        base = self.state / "baseline"
        base.mkdir(parents=True)
        (base / "AGENTS.md").write_text("Do not change public contracts without a decision.\n")
        out = self.state / "merged"
        harness2_bridge.export(root, "cx", out, base)
        self.assertTrue((out / "AGENTS.md").read_text().startswith("Do not change public contracts"))
        (base / "AGENTS.md").write_text("x" * 8000)
        with self.assertRaises(ValueError):
            harness2_bridge.export(root, "cx", self.state / "oversize", base)
        (base / "extra.md").write_text("unsupported")
        with self.assertRaises(ValueError):
            harness2_bridge.export(root, "cx", self.state / "unsupported", base)


if __name__ == "__main__":
    unittest.main(verbosity=2)
