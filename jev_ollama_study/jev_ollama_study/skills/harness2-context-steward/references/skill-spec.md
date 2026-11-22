# Skill behavior specification

| ID | Required behavior | Verification |
|---|---|---|
| FR-001 | Enumerate arbitrary folder Markdown, including ignored/untracked files | Corpus fixture with hidden and mixed-case paths |
| FR-002 | Retain exact source bytes and gap-free chunk line coverage | CRLF, BOM, Unicode, no-terminal-newline, large/fenced sections |
| FR-003 | Disclose exclusions, quarantines, symlinks and unreadable paths | Protected-boundary, token-signature, bad UTF-8 and size fixtures |
| FR-004 | Keep discovery passive and generated state outside sources | Root-byte comparison and external-state requirement |
| FR-005 | Invalidate source/branch/dirty changes | Changed, new/deleted file and Git state checks |
| FR-006 | Bind source refs to actual valid lines and hashes | Invalid line/hash rejection |
| FR-007 | Track semantic review separately from inventory | Review-ledger snapshot binding and explicit actor/note |
| FR-008 | Produce a concise whole-chunk context packet with omitted IDs | Small-budget and required-source failure cases |
| FR-009 | Preserve normative read-only phase scope | Analyze/checklist exclude general documentation/history |
| FR-010 | Detect deterministic drift cues and accept semantic findings | TODO outside fences, changed/deleted/dated/broken refs and custom findings |
| FR-011 | Offer resumable multiple-choice questions with uncertainty | Queue/choice/answer events, defer remains pending |
| FR-012 | Require real decision and separate learning disposition | No learning from unanswered, deferred, stale or superseded decisions |
| FR-013 | Preserve a candidate's source, rule, cue, scope and TTL | Candidate fingerprint and namespace tests |
| FR-014 | Execute matched baseline/candidate probes and holdout | Actual local subprocess execution with typed output |
| FR-015 | Reject incomplete requirements, safety loss and unsupported word-count optimization | Negative probe cases |
| FR-016 | Promote only bound passed evidence and valid decisions | Wrong/tampered/failed evidence rejection |
| FR-017 | Support versioned revocation and expiry | Event replay, expired/stale isolation |
| FR-018 | Avoid silent concurrent lost writes | Exclusive-lock failure and history preservation |
| FR-019 | Export through actual upstream editable surface | Codex and OpenCode validate/read/write round trips |
| FR-020 | Retain references/templates in Harness² exports | Packed resources and text reconstruction checks |
| FR-021 | Preserve baseline rules, trigger skill and enforce caps | Baseline merge, collision/oversize/rejected paths |
| FR-022 | Avoid native memory adoption forgery and grading leakage | Bridge guards plus explicit separate memory store |
| FR-023 | Preserve six supplied originals and provenance | Source catalog hashes and original DOCX |
| FR-024 | Preserve concise rationale and handoff, without private chain-of-thought | Templates and independent skill-use evaluation |
| FR-025 | State actual host/testing limits | No claim of live Zed/Ollama/model validation from local tests |
| FR-026 | Start/resume a managed session and expose bounded questions, packet and handoff | Actual session CLI, pause, refine and stale-source cases |
| FR-027 | Carry current decisions into retrieval without overwriting originals | Correction overlays, retired-chunk omissions and invalid event rejection |
| FR-028 | Detect repeated edits to already-dirty non-Markdown Git sources | Same porcelain status with different content fingerprints |
| FR-029 | Reserve a whole chunk for each required source before general selection | Multi-document budget-starvation regression |
| FR-030 | Treat malformed review metadata as uncertainty | Invalid calendar date yields a source-bound question |

The test suite validates deterministic behavior and the inspected upstream surface. It does not prove perfect understanding, model quality improvement, complete secret detection, host policy enforcement or correctness of arbitrary external tests. Use realistic host/model task evaluations before claiming those properties.
