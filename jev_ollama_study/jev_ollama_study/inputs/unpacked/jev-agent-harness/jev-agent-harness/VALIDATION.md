# Validation

Validated October 28, 2026, on Linux with Python 3.12.14. Intended Mac runtime requires Python 3.10+ and Git; live macOS behavior remains to be checked.

| Check | Result |
|---|---|
| Contract, authority, freshness, concurrency, workflow, provider, CLI/MCP and scorer tests | 80 passed |
| Offline end-to-end demo | Passed: missing confirmation and broken code rejected; implementation and separate review checks executed; completion gate passed |
| Installable wheel build without network/dependency resolution | Passed |
| Isolated wheel imports, CLI help, canonical resources and exported schema | Passed |
| Source syntax and JSON parsing | Passed |
| Live TypeSafe account/model availability | Not run; credentials unavailable |
| Live Qwen/Bonsai behavior and Mac memory/performance | Not run; no connection to the user's Mac |
| Actual host GUI and factory/SCM deployment | Not run |
| Independent review of this source | Pending; review prompt and design handoff included |

`VALIDATION.json` preserves the executed checks and machine-readable results. `unit_and_integration.log` records the individual tests. Provider results in tests are simulated; an HTTP wire test uses a disposable loopback server. These checks do not establish real model quality, calibrated semantic thresholds, production outcome attainment or universal host compliance.

The failure-path regression verifies that a reviewer with failed independent checks can request rework while approval still requires all checks to pass.
