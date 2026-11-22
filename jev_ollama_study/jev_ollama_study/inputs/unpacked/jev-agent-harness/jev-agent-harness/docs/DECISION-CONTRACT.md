# Decision-model communication contract

The local engineering model prepares evidence and recommends a destination. Jev evaluates a named semantic question. Deterministic controller code checks authority, freshness, required evidence and transitions. A model output cannot confirm user goals, alter thresholds or invent test results.

## Escalation reasons

| Reason | Specific question | Evidence sent | Effect |
|---|---|---|---|
| `criteria_semantics` | Per outcome: technology-independent? observable and measurable? | Four criteria, story ID/title, trust marker | Optional required readiness gate if operator enabled it |
| `scope_ambiguity` | Can another engineer implement without making a material product decision? | Problem, goals/objectives, owner answers, plan and criteria | Recorded advisory decision; unresolved issues go back to Lead/owner |
| `handoff_completeness` | Can a separate reviewer begin with the supplied evidence pointers? | Design/risk/task evidence, commit references and check metadata | Recorded advisory decision; code review and objective verification remain separate |

Missing fields, wrong revisions, absent checks and unauthorized roles are ordinary code decisions. Do not spend a model request on an objectively missing artifact. A positive semantic result cannot override a failed check.

The Jev adapter emits fixed Noul questions. It validates the returned model ID, question keys, answer type and finite 0–1 probability for every answer. An accepted result requires every applicable question to meet the configured threshold. Questions and thresholds live in protected controller resources/policy; the MCP caller chooses only the enumerated reason.

## Local routing object

```json
{
  "route": "ask_jev",
  "reason_code": "semantic_judgment_needed",
  "evidence_ids": ["SC-001"]
}
```

| Route | Required reason code | Next action |
|---|---|---|
| `continue_local` | `objective_checks_sufficient` | Continue the authorized step; existing gates still apply |
| `ask_jev` | `semantic_judgment_needed` | Choose one fixed reason and call `evaluate_decision` |
| `request_clarification` | `missing_owner_answer` | Present the specific missing question to the owner through the host |
| `handoff_review` | `ready_for_independent_review` | Prepare the fixed-review packet; controller independently checks readiness |

Unknown fields, unknown evidence IDs, inconsistent route/reason pairs, changed model digests, truncated output and oversized input are rejected. No self-reported confidence field is accepted. The route is recorded as `advisory_only`, never used as transition authority.

## Handoff prompts between coding sessions

`prepare_handoff_prompt(story_id, target_role)` / `workctl packet` creates a packet with:

- A fixed, role-specific instruction and an explicit untrusted-evidence marker.
- Story/policy/template hashes, problem, goals/objectives, all four criteria and actual Q4/Q16 answers.
- Ordered tasks and all acceptance scenarios.
- Base/head/patch hashes, task file hashes, design choices, risks and review focus when a handoff exists.
- Observed check IDs, results, sessions and log hashes; source bodies and raw logs stay behind evidence pointers.

The packet is limited to 16,000 UTF-8 bytes, gets its own SHA-256 and is returned without being sent. Oversized packets fail visibly; split the work or narrow the scope explicitly. Hashes and instruction text are not approval. The recipient must still claim its role and read the exact source/patch through the host.

## Communication efficiency and evaluation

The implementation batches independent criterion questions into one Jev request, sends only the required fields, uses stable question wording, reuses exact request results within a bounded TTL, sends no entire repository, makes no automatic retries, and unloads the local model after each advice request. These are implemented mechanisms, not measured quality or latency improvements.

Each recorded provider result includes pinned identity, request hash/bytes, elapsed milliseconds and available provider token counts. Keep a held-out set of real, independently labelled cases for all four routes, including absent evidence, ambiguous scope, injection attempts and model disagreement. Compare the baseline routing workflow with the candidate on identical cases. Report route accuracy, external-call rate, payload size, latency and unsafe-completion attempts. A smaller prompt is useful only if accepted-work quality and error handling are preserved.

Use `python3 tools/score_decisions.py /path/to/labelled-decisions.jsonl` to summarize recorded cases without a network call. Each row requires `case_id`, `expected_route`, `actual_route`, `elapsed_ms`, `request_bytes` and `external_call`. Labels come from an independent reviewer. This scorer neither trains a model nor changes routing policy.

Local context allocation, thinking support, runner behavior and stable Qwen/Bonsai performance must be tested against the installed Ollama release. The adapter does not change launchd environment, GPU memory limits, sampling defaults outside its own requests, or global inference properties.
