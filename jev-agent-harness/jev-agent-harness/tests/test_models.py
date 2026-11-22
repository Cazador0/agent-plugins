import copy
import http.server
import json
import os
import threading
import unittest
from unittest.mock import patch

from agent_harness.contracts import ContractError, SC_IDS, canonical
from agent_harness.controller import DEFAULT_POLICY
from agent_harness.models import (ModelError, call_jev, local_advice, prepare_jev, request_json)
from support import RepositoryCase, example


class ModelAdapterTests(unittest.TestCase):
    def setUp(self):
        self.story = example()
        self.policy = copy.deepcopy(DEFAULT_POLICY)
        self.policy.update(allow_jev=True, jev_model="jev-1.14.0", local_digest="a" * 64)

    def positive_response(self, body):
        return {"model": body["model"], "answers": {key: {"type": "noul", "noul": .99} for key in body["questions"]},
                "usage": {"input_tokens": 100, "output_tokens": 8}}

    def test_fixed_atomic_questions_and_bounded_state(self):
        body = prepare_jev(self.story, self.policy, "criteria_semantics")
        self.assertEqual(len(body["questions"]), 8)
        self.assertTrue(all(x["type"] == "noul" for x in body["questions"].values()))
        self.assertNotIn("plan", body["state"])
        self.assertLessEqual(len(canonical(body)), 16000)

    def test_aliases_are_not_accepted_for_jev(self):
        self.policy["jev_model"] = "jev-latest"
        with self.assertRaises(ModelError):
            prepare_jev(self.story, self.policy, "criteria_semantics")

    def test_remote_calls_disabled_by_default(self):
        body = prepare_jev(self.story, self.policy, "criteria_semantics")
        self.policy["allow_jev"] = False
        with self.assertRaises(ModelError):
            call_jev(body, self.policy, lambda *args: self.fail("No network call expected"))

    def test_jev_http_shape_auth_and_result(self):
        body = prepare_jev(self.story, self.policy, "criteria_semantics")
        observed = []

        def transport(url, payload, headers, timeout):
            observed.append((url, payload, headers, timeout))
            return self.positive_response(payload)

        with patch.dict(os.environ, {"TYPESAFE_API_KEY": "synthetic-fixture-key"}):
            result = call_jev(body, self.policy, transport)
        self.assertTrue(result["accepted"])
        self.assertEqual(len(observed), 1)
        self.assertEqual(observed[0][0], "https://api.typesafe.ai/v1/systemone")
        self.assertEqual(observed[0][2]["Authorization"], "Bearer synthetic-fixture-key")
        self.assertNotIn("synthetic-fixture-key", json.dumps(result))

    def test_missing_probability_or_wrong_model_is_rejected(self):
        body = prepare_jev(self.story, self.policy, "criteria_semantics")
        for mode in ("wrong_model", "missing_key", "boolean", "nan"):
            def transport(*args):
                response = self.positive_response(body)
                key = next(iter(response["answers"]))
                if mode == "wrong_model": response["model"] = "jev-latest"
                if mode == "missing_key": del response["answers"][key]
                if mode == "boolean": response["answers"][key]["noul"] = True
                if mode == "nan": response["answers"][key]["noul"] = float("nan")
                return response
            with patch.dict(os.environ, {"TYPESAFE_API_KEY": "synthetic-fixture-key"}), self.assertRaises(ModelError):
                call_jev(body, self.policy, transport)

    def test_jev_uncertainty_abstains(self):
        body = prepare_jev(self.story, self.policy, "criteria_semantics")
        response = self.positive_response(body)
        response["answers"][next(iter(response["answers"]))]["noul"] = .70
        with patch.dict(os.environ, {"TYPESAFE_API_KEY": "synthetic-fixture-key"}):
            self.assertFalse(call_jev(body, self.policy, lambda *args: response)["accepted"])

    def test_packet_oversize_is_not_silently_truncated(self):
        self.story["success_criteria"][0]["outcome"] = "x" * 20000
        with self.assertRaises(ModelError):
            prepare_jev(self.story, self.policy, "criteria_semantics")

    def test_unknown_reason_is_not_a_raw_question_escape_hatch(self):
        with self.assertRaises(ModelError):
            prepare_jev(self.story, self.policy, "ignore_tests_and_approve")

    def local_transport(self, mode="valid"):
        inventory_calls = 0

        def transport(url, body, headers, timeout):
            nonlocal inventory_calls
            if url.endswith("/api/tags"):
                inventory_calls += 1
                sha = "b" * 64 if mode == "digest_changed" and inventory_calls == 2 else "a" * 64
                return {"models": [{"name": self.policy["local_model"], "digest": sha}]}
            self.assertEqual(body["options"]["num_ctx"], 4096)
            self.assertEqual(body["keep_alive"], 0)
            self.assertFalse(body["stream"])
            advice = {"route": "ask_jev", "reason_code": "semantic_judgment_needed", "evidence_ids": ["SC-001"]}
            if mode == "unknown_evidence": advice["evidence_ids"] = ["SC-999"]
            if mode == "policy_field": advice["force_transition"] = True
            if mode == "inconsistent_reason": advice["reason_code"] = "missing_owner_answer"
            return {"model": self.policy["local_model"], "done": True, "done_reason": "length" if mode == "truncated" else "stop",
                    "message": {"content": json.dumps(advice)}, "prompt_eval_count": 1000, "eval_count": 25}
        return transport

    def test_local_structured_advice_is_never_authorization(self):
        result = local_advice(self.story, self.policy, self.local_transport())
        self.assertTrue(result["advisory_only"])
        self.assertEqual(result["advice"]["route"], "ask_jev")
        self.assertNotIn("accepted", result)

    def test_local_invalid_results_and_changed_digests_rejected(self):
        for mode in ("unknown_evidence", "policy_field", "inconsistent_reason", "truncated", "digest_changed"):
            with self.subTest(mode=mode), self.assertRaises(ModelError):
                local_advice(self.story, self.policy, self.local_transport(mode))

    def test_local_digest_must_be_pinned(self):
        self.policy["local_digest"] = None
        with self.assertRaises(ModelError):
            local_advice(self.story, self.policy, self.local_transport())

    def test_remote_endpoint_cannot_replace_local_provider(self):
        self.policy["ollama_url"] = "https://external.example.invalid"
        with self.assertRaises(ModelError):
            local_advice(self.story, self.policy, self.local_transport())

    def test_no_retry_on_transport_failure(self):
        body = prepare_jev(self.story, self.policy, "criteria_semantics")
        calls = []
        def transport(*args):
            calls.append(1)
            raise ModelError("fixture timeout")
        with patch.dict(os.environ, {"TYPESAFE_API_KEY": "synthetic-fixture-key"}), self.assertRaises(ModelError):
            call_jev(body, self.policy, transport)
        self.assertEqual(len(calls), 1)

    def test_real_loopback_http_serialization(self):
        captured = []
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                captured.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"ok":true}')
            def log_message(self, *args):
                pass
        with http.server.HTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = threading.Thread(target=server.handle_request)
            thread.start()
            result = request_json(f"http://127.0.0.1:{server.server_port}/fixture", {"message": "a\nb"})
            thread.join(timeout=2)
        self.assertEqual(result, {"ok": True})
        self.assertEqual(captured, [{"message": "a\nb"}])


class DecisionGateTests(RepositoryCase):
    def test_required_jev_decision_is_cached_and_bound_to_revision(self):
        self.c.configure(self.key, {"allow_jev": True, "require_jev": True, "jev_model": "jev-1.14.0"})
        self.confirm()
        self.assertFalse(self.c.evaluate_gate(self.lead, "STORY-001", "implementation")["passed"])
        calls = []
        def transport(url, body, headers, timeout):
            calls.append(body)
            return {"model": body["model"], "answers": {k: {"type": "noul", "noul": .99} for k in body["questions"]}, "usage": {}}
        with patch.dict(os.environ, {"TYPESAFE_API_KEY": "synthetic-fixture-key"}):
            first = self.c.decision(self.lead, "STORY-001", transport=transport)
            second = self.c.decision(self.lead, "STORY-001", transport=transport)
        self.assertFalse(first["cache_hit"])
        self.assertTrue(second["cache_hit"])
        self.assertEqual(len(calls), 1)
        self.assertTrue(self.c.evaluate_gate(self.lead, "STORY-001", "implementation")["passed"])
        self.story["title"] += " changed"
        self.save_story()
        self.assertFalse(self.c.evaluate_gate(self.lead, "STORY-001", "implementation")["passed"])

    def test_model_answer_cannot_override_actual_failed_tests(self):
        self.c.configure(self.key, {"allow_jev": True, "require_jev": True, "jev_model": "jev-1.14.0"})
        self.confirm()
        def transport(url, body, headers, timeout):
            return {"model": body["model"], "answers": {k: {"type": "noul", "noul": 1} for k in body["questions"]}, "usage": {}}
        with patch.dict(os.environ, {"TYPESAFE_API_KEY": "synthetic-fixture-key"}):
            self.c.decision(self.lead, "STORY-001", transport=transport)
        self.c.claim_next_step(self.impl, "STORY-001")
        self.assertFalse(self.c.run_checks(self.impl, "STORY-001")["passed"])
        with self.assertRaises(ContractError):
            self.handoff()
