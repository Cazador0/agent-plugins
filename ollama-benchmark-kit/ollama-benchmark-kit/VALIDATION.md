# Validation

Validated in this session on Linux with Python against an isolated, simulated loopback API. No Ollama installation, Apple GPU or access to the user's Mac was available. The simulated responses and their numbers are implementation fixtures, not inference benchmark results.

Ten integration checks passed:

1. Cold requests unload before each trial, parse streamed metrics and summarize successfully.
2. Identical messages and alias are sent in the native/OpenAI endpoint control, with an unload between routes.
3. Existing output files are preserved on a second invocation.
4. HTTP 500 is saved as a failure and stops the run without retrying.
5. An incomplete stream is not treated as a successful response.
6. Nonlocal or credential-bearing endpoint URLs are rejected.
7. A competing resident model blocks the benchmark before inference begins.
8. Repeat-cache mode retains the first input-count reference if later responses report only newly evaluated tokens; summary can omit the cache-fill trial.
9. A streamed runner error is saved and stops at the first trial.
10. Model-resident unique-prefix mode performs one warmup and varies measured request prefixes.

Both Python scripts passed syntax compilation, the Zed fragment parsed as JSON, and the final ZIP archive passed its integrity check. macOS command availability, installed runner option support, actual memory behavior, context enforcement, tool calling and model quality remain machine-side validation steps described in README.md.
