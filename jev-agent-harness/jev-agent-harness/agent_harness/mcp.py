"""Small synchronous MCP stdio server pinned to the 2025-06-18 protocol subset.

Tools, resources and prompts only; no sampling, arbitrary HTTP or operator tools.
"""

from __future__ import annotations

import json
import sys

from . import __version__
from .contracts import ContractError, RESOURCES, canonical, loads_json, render_story, schema_errors

PROTOCOL = "2025-06-18"
SUPPORTED = {PROTOCOL, "2024-11-05"}


def obj(properties=None, required=None):
    return {"type": "object", "properties": properties or {},
            "required": list(properties or {}) if required is None else required,
            "additionalProperties": False}


STORY = {"type": "string", "pattern": r"^[A-Z][A-Z0-9_-]{0,63}$"}
TOOLS = {
    "workflow_status": ("Read the story, exact revision and current implementation/review evidence.", obj({"story_id": STORY})),
    "evaluate_gate": ("Check deterministic requirements. This tool never forces a transition.", obj({"story_id": STORY, "gate": {"enum": ["implementation", "review", "complete"]}})),
    "claim_next_step": ("Atomically claim the next authorized step using this token's role/session.", obj({"story_id": STORY})),
    "heartbeat": ("Renew this session's current, unexpired claim.", obj({"story_id": STORY})),
    "release_claim": ("Release this session's claim without approving work.", obj({"story_id": STORY})),
    "suggest_skill": ("Discover configured breakdown skills. Discovery does not execute them.", obj()),
    "run_checks": ("Execute only operator-configured verification argv at a clean revision.", obj({"story_id": STORY})),
    "record_handoff": ("Bind task evidence and design handoff to actual checks, base/head and story hash.", obj({"story_id": STORY, "details": {"type": "object"}})),
    "record_review": ("Record a separate review session's scenario results and independently run checks.", obj({"story_id": STORY, "review": {"type": "object"}})),
    "evaluate_decision": ("Ask fixed typed Jev questions, if remote calls are enabled by the operator.", obj({"story_id": STORY, "reason": {"enum": ["criteria_semantics", "scope_ambiguity", "handoff_completeness"]}})),
    "local_advice": ("Ask the pinned local model for a bounded route recommendation; never authorization.", obj({"story_id": STORY})),
    "prepare_handoff_prompt": ("Build a bounded evidence-bound prompt for another session without sending it.", obj({"story_id": STORY, "target_role": {"enum": ["lead", "implementer", "reviewer"]}})),
}
PROMPTS = {
    "plan_story": "Use the canonical story template. Define the problem, goals/objectives and plan. Propose exactly four technology-independent numeric outcomes with explicit timeframes and measurement. Preserve actual Q4/Q16 answers and evidence. Discover and assess every available breakdown skill, record usage evidence for applicable skills, and create traced tasks and Given/When/Then acceptance scenarios. Leave confirmation to the operator. Do not invent missing answers.",
    "implementation_handoff": "Read the confirmed story and claim implementation. Implement the assigned tasks, commit the candidate, run configured checks, then record_handoff with design_summary, decisions, risks, review_focus and task_evidence for every task. Include current sources and actual evidence. A narrative of success is not a test result. Do not approve your own review.",
    "independent_review": "Claim review with a distinct actor/session. Read the story and fixed base/head patch directly. Check task and scenario coverage, architecture and failure paths. Independently run the configured checks. record_review with every scenario result, check IDs, findings and disposition. Request rework for blocking findings. Engineering completion does not establish achieved production outcomes.",
}


class Server:
    def __init__(self, controller, token):
        self.controller, self.token = controller, token
        controller.authorize(token)
        self.initialized = False
        self.ready = False

    def dispatch(self, method, params):
        c, token = self.controller, self.token
        if method == "initialize":
            if self.initialized:
                raise ContractError("Already initialized")
            self.initialized = True
            version = params.get("protocolVersion")
            return {"protocolVersion": version if version in SUPPORTED else PROTOCOL,
                    "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
                    "serverInfo": {"name": "jev-engineering-governor", "version": __version__},
                    "instructions": "Read workctl://template/session-instructions.md. No operator confirmation or policy tools are exposed."}
        if method == "ping":
            return {}
        if not self.initialized or not self.ready:
            raise ContractError("Initialize and send notifications/initialized first")
        if method == "tools/list":
            return {"tools": [{"name": name, "description": desc, "inputSchema": schema}
                              for name, (desc, schema) in TOOLS.items()]}
        if method == "tools/call":
            name, arguments = params.get("name"), params.get("arguments", {})
            if name not in TOOLS:
                raise ContractError("Unknown tool")
            try:
                errors = schema_errors(arguments, TOOLS[name][1])
                if errors:
                    raise ContractError("; ".join(errors))
                story_id = arguments.get("story_id")
                calls = {
                    "workflow_status": lambda: c.inspect(story_id),
                    "evaluate_gate": lambda: c.evaluate_gate(token, story_id, arguments["gate"]),
                    "claim_next_step": lambda: c.claim_next_step(token, story_id),
                    "heartbeat": lambda: c.heartbeat(token, story_id),
                    "release_claim": lambda: c.release_claim(token, story_id),
                    "suggest_skill": c.discover_skills,
                    "run_checks": lambda: c.run_checks(token, story_id),
                    "record_handoff": lambda: c.record_handoff(token, story_id, arguments["details"]),
                    "record_review": lambda: c.record_review(token, story_id, arguments["review"]),
                    "evaluate_decision": lambda: c.decision(token, story_id, arguments["reason"]),
                    "local_advice": lambda: c.advise(token, story_id),
                    "prepare_handoff_prompt": lambda: c.communication_packet(token, story_id, arguments["target_role"]),
                }
                result = calls[name]()
                return {"content": [{"type": "text", "text": canonical(result).decode()}], "isError": False}
            except (ContractError, OSError, ValueError, TypeError, KeyError) as exc:
                message = str(exc) if isinstance(exc, ContractError) else "Invalid input or inaccessible evidence"
                return {"content": [{"type": "text", "text": message}], "isError": True}
        if method == "resources/list":
            names = ["story-template.json", "success-criteria.md", "story.schema.json", "session-instructions.md"]
            return {"resources": [{"uri": "workctl://template/" + name, "name": name,
                                   "mimeType": "application/json" if name.endswith(".json") else "text/markdown"} for name in names]}
        if method == "resources/templates/list":
            return {"resourceTemplates": [{"uriTemplate": "workctl://story/{story_id}", "name": "Story contract", "mimeType": "text/markdown"}]}
        if method == "resources/read":
            uri = params.get("uri", "")
            if uri.startswith("workctl://template/"):
                name = uri.removeprefix("workctl://template/")
                if name not in ("story-template.json", "success-criteria.md", "story.schema.json", "session-instructions.md"):
                    raise ContractError("Unknown resource")
                text = (RESOURCES / name).read_text()
            elif uri.startswith("workctl://story/"):
                text = render_story(c.read_story(uri.removeprefix("workctl://story/")))
            else:
                raise ContractError("Unknown resource")
            return {"contents": [{"uri": uri, "mimeType": "application/json" if uri.endswith(".json") else "text/markdown", "text": text}]}
        if method == "prompts/list":
            return {"prompts": [{"name": name, "description": text, "arguments": [{"name": "story_id", "required": True}]} for name, text in PROMPTS.items()]}
        if method == "prompts/get":
            name, arguments = params.get("name"), params.get("arguments", {})
            if name not in PROMPTS:
                raise ContractError("Unknown prompt")
            errors = schema_errors(arguments, obj({"story_id": STORY}))
            if errors:
                raise ContractError("Invalid prompt arguments")
            story_id = arguments["story_id"]
            return {"messages": [{"role": "user", "content": {"type": "text", "text": PROMPTS[name] + "\nStory: " + story_id}}]}
        raise LookupError("Method not found")

    def handle(self, request):
        request_id = request.get("id") if isinstance(request, dict) else None
        error_code = -32600
        try:
            if (not isinstance(request, dict) or request.get("jsonrpc") != "2.0"
                    or not isinstance(request.get("method"), str)
                    or ("id" in request and type(request_id) not in (str, int))
                    or not isinstance(request.get("params", {}), dict)):
                raise ContractError("Invalid JSON-RPC request")
            method, params = request["method"], request.get("params", {})
            if "id" not in request:
                if method == "notifications/initialized" and self.initialized:
                    self.ready = True
                return None
            error_code = -32602
            result = self.dispatch(method, params)
            return {"jsonrpc": "2.0", "id": request_id, "result": result}
        except LookupError:
            return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": "Method not found"}}
        except (ContractError, ValueError, TypeError, OSError) as exc:
            message = str(exc) if isinstance(exc, ContractError) else "Invalid input or inaccessible evidence"
            return {"jsonrpc": "2.0", "id": request_id, "error": {"code": error_code, "message": message}}


def serve(controller, token):
    server = Server(controller, token)
    while True:
        line = sys.stdin.buffer.readline(1048577)
        if not line:
            break
        if len(line) > 1048576:
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Message too large"}}
            sys.stdout.write(canonical(response).decode() + "\n")
            sys.stdout.flush()
            return 1
        try:
            request = loads_json(line)
        except (ValueError, UnicodeDecodeError):
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Invalid JSON"}}
        else:
            response = server.handle(request)
        if response is not None:
            sys.stdout.write(canonical(response).decode() + "\n")
            sys.stdout.flush()
    return 0
