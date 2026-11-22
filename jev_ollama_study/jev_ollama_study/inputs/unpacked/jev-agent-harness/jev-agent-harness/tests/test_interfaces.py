import json
import os
import subprocess
import sys

from agent_harness.mcp import Server
from support import PACKAGE, RepositoryCase


class InterfaceTests(RepositoryCase):
    def initialized(self):
        server = Server(self.c, self.lead)
        response = server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "clientInfo": {"name": "fixture", "version": "1"}, "capabilities": {}}})
        self.assertEqual(response["result"]["protocolVersion"], "2025-06-18")
        self.assertIsNone(server.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}))
        return server

    def test_mcp_never_exposes_operator_authority(self):
        server = self.initialized()
        response = server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {x["name"] for x in response["result"]["tools"]}
        self.assertTrue({"evaluate_gate", "claim_next_step", "record_handoff", "local_advice"}.issubset(names))
        self.assertTrue({"confirm", "configure", "register", "force_transition", "raw_typesafe_request"}.isdisjoint(names))

    def test_mcp_initialization_order_enforced(self):
        response = Server(self.c, self.lead).handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        self.assertIn("error", response)

    def test_mcp_input_validation_and_tool_failures(self):
        server = self.initialized()
        response = server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "evaluate_gate", "arguments": {"story_id": "../../secret", "gate": "complete", "force": True}}})
        self.assertTrue(response["result"]["isError"])
        response = server.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "run_checks", "arguments": {"story_id": "STORY-001"}}})
        self.assertTrue(response["result"]["isError"])

    def test_mcp_resources_and_prompts(self):
        server = self.initialized()
        resource = server.handle({"jsonrpc": "2.0", "id": 2, "method": "resources/read", "params": {"uri": "workctl://template/success-criteria.md"}})
        self.assertIn("{target}", resource["result"]["contents"][0]["text"])
        story = server.handle({"jsonrpc": "2.0", "id": 3, "method": "resources/read", "params": {"uri": "workctl://story/STORY-001"}})
        self.assertIn("### SC-004", story["result"]["contents"][0]["text"])
        prompt = server.handle({"jsonrpc": "2.0", "id": 4, "method": "prompts/get", "params": {"name": "independent_review", "arguments": {"story_id": "STORY-001"}}})
        self.assertIn("Independently", prompt["result"]["messages"][0]["content"]["text"])

    def test_mcp_unknown_method_is_protocol_error(self):
        response = self.initialized().handle({"jsonrpc": "2.0", "id": 2, "method": "operator/confirm"})
        self.assertEqual(response["error"]["code"], -32601)

    def cli(self, *args, input=None):
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "WORKCTL_TOKEN": self.lead}
        return subprocess.run([sys.executable, "-m", "agent_harness", "--repo", str(self.repo), "--state", str(self.state), *args],
                              cwd=PACKAGE, env=env, input=input, capture_output=True, text=True, timeout=15)

    def test_stdio_subprocess_has_only_protocol_on_stdout(self):
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "workflow_status", "arguments": {"story_id": "STORY-001"}}},
        ]
        result = self.cli("mcp", input="\n".join(json.dumps(x) for x in requests) + "\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        messages = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([x["id"] for x in messages], [1, 2, 3])
        self.assertTrue(all(x["jsonrpc"] == "2.0" for x in messages))

    def test_cli_gate_failure_has_nonzero_exit_status(self):
        result = self.cli("gate", "--story", "STORY-001", "--gate", "implementation")
        self.assertEqual(result.returncode, 1)
        self.assertFalse(json.loads(result.stdout)["passed"])

    def test_guarded_run_blocks_unready_implementation(self):
        os.environ["WORKCTL_TOKEN"] = self.impl
        try:
            env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
            result = subprocess.run([sys.executable, "-m", "agent_harness", "--repo", str(self.repo), "--state", str(self.state),
                                     "run", "--story", "STORY-001", "--", sys.executable, "-c", "print('SHOULD_NOT_RUN')"],
                                    cwd=PACKAGE, env=env, capture_output=True, text=True)
        finally:
            os.environ.pop("WORKCTL_TOKEN", None)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("SHOULD_NOT_RUN", result.stdout)
