# Independent review handoff: Jev Agent Harness 0.1.0

Problem: coding sessions can invent confirmation, produce unmeasurable or technology-specific success criteria, omit required story work, or hand off claims without reproducible evidence. The implementation makes these artifacts and transitions explicit.

Goals: one template, explicit confirmation, narrow model communication, actual check evidence, separate review, and adoption hooks for multiple coding hosts. Objectives and requirement-to-task mappings are in [FEATURE-CONTRACT.md](FEATURE-CONTRACT.md).

## Source identity

This is a new portable source tree created in a scratch workspace, without a connected project repository. No existing project, global host configuration or Mac was modified. The distribution includes `SHA256SUMS` and `VALIDATION.json` to identify this build. The build has not received an independent code review. Synthetic workflow tests create separate registered sessions; they are not an independent review of this source.

## Design and implementation

| Area | Files | Decision and tradeoff |
|---|---|---|
| Contract | `contracts.py`, resource templates/schema | One structured story; Markdown is generated. Exact counts/traceability are deterministic. Novel technology names and semantic usefulness still require the owner's attestation or optional model review. |
| Authority | `controller.py` | External SQLite state, operator-only setup/confirmation, per-session role tokens, atomic claims. Filesystem isolation is the authority boundary; same-user shells are outside the threat model. |
| Evidence | `controller.py` | Clean committed revisions, executed static argv, hashed logs/task files, independent check records. Reviewers must assess whether the configured tests are meaningful. |
| Providers | `models.py`, `decision-questions.json` | Fixed Jev questions, pinned model/digests, bounded packets, finite probabilities, explicit abstention and no retries. Initial thresholds are uncalibrated defaults. |
| Interfaces | `cli.py`, `mcp.py`, `workctl.py` | Standard-library CLI plus synchronous stdio MCP subset pinned to 2025-06-18, with older-version negotiation. No HTTP MCP service, distributed transactions, sampling or task extension. |
| Handoff | `communication_packet` and MCP prompts | Role prompts carry artifact hashes and evidence pointers. Packets are returned, not automatically delivered or executed. |

## Acceptance scenarios exercised by tests

1. Given a story with fewer/more than four outcomes, a nonnumeric target, missing timeframe, missing Q4/Q16 answer or a named technology, when it is validated/confirmed, then readiness fails.
2. Given a valid but unconfirmed story, when an implementation session requests a claim, then no implementation step starts.
3. Given two authorized implementation sessions racing for one story, when they claim concurrently, then exactly one acquires it.
4. Given a positive simulated Jev result and actual failing code checks, when implementation submits a handoff, then the objective failure blocks it.
5. Given a changed story, policy, model identity, candidate head or verification log, when evidence is reused, then the relevant gate rejects it.
6. Given an implementation handoff, when the original implementation token tries to review, then authority rejects it; a separate review token must run its own checks.
7. Given every scenario assessed at the fixed head and all independent checks passing, when review approves, then engineering completion is recorded with product outcomes still unmeasured.
8. Given MCP initialization and typed calls, when a host lists tools/resources/prompts, then it receives the supported contracts and no operator-confirmation, policy-change or force-transition tool.

## Review focus for the next agent session

- Inspect exact requirement and scenario coverage, the confirmation hash binding, record freshness and claim/rework transitions. Try stale evidence and policy changes during requests.
- Inspect the trust boundary: workers must lack controller code/state/operator-key access. Verify the actual deployment rather than treating token names as OS isolation.
- Inspect check execution, timeouts, environment filtering and artifact paths. Static allowlisted commands still execute repository code under the host's existing permissions.
- Inspect provider schema/version behavior and failure handling. Mock coverage does not prove the chosen Jev version is available or that the installed Qwen/Bonsai runner supports every request property.
- Verify MCP compatibility with the actual host. The included subprocess tests exercise wire shape and initialization, not the host GUI or full protocol conformance.
- Assess whether the real product outcomes and Q4/Q16 answers are confirmed. Fictional fixtures and proposed percentages are not the user's decisions.

## Ready-to-use review prompt

> Review Jev Agent Harness 0.1.0 independently. Verify SHA256SUMS, read FEATURE-CONTRACT.md and this handoff, then run `python3 -m unittest discover -s tests -v` and `python3 tools/demo_workflow.py`. Inspect contracts, authority, concurrency, revision/evidence freshness, provider failures and MCP behavior directly from source. Attempt bypasses using the worker tools within the documented protected-controller deployment. Return concrete findings by severity, file/function and reproduction. Distinguish a code defect from missing deployment isolation or unverified provider/host behavior. Do not contact providers, change thresholds, approve fictional outcomes, merge or deploy as part of this review.

## Remaining deployment work

Select the real repository/worktree, controller principal, host adapters and trusted CI/ledger completion check. Supply the actual Q4/Q16 answers and obtain explicit confirmation of the four real outcomes. Configure meaningful checks, evaluate pinned local/remote providers on held-out cases, then validate the intended host and container permissions. These are integration facts unavailable in this session, not claims already satisfied by passing unit tests.
