# Ollama tuning and benchmark kit: Qwen3.8 27B and Bonsai 2 27B

Prepared October 28, 2026. Working hardware assumption: Apple M4 Pro with 24 GB unified memory, from the supplied Gemini diagnosis. No inference measurements from that Mac were performed in this session. The scripts were validated against a simulated local API; see VALIDATION.md. All suggested capacities are candidates until measured on the installed release and model digest.

## Recommendation

Start Bonsai at 16,384 context tokens for routine local agent work. Test 32,768 only after 16K survives near-budget code prompts, tool round trips and a repeated-request soak. Use Qwen at 4,096 as a diagnostic candidate for short focused tasks; the pasted memory figures do not establish that even 4K is stable. Keep one resident model and one active inference request. Sequence Lead, Engineer and Review turns on this machine rather than keeping separate large models resident.

These choices favor reliable completed coding tasks. Bonsai's smaller weight representation is a memory advantage; its coding quality and speed still need measurement. The two models share an architecture family, but that does not prove identical loaded state, KV layout, quality, or runtime support.

## What the pasted diagnosis establishes, and what it does not

The pasted text reports OOMs, a 24 GB Mac, approximately 18.17 GB of Qwen weights, a 17.3 GiB available scheduling figure, and oversized client requests. Those are supplied observations, not logs independently inspected here. The three attached research documents are architecture proposals rather than fresh machine telemetry.

Important qualifications:

- Model download size is not measured peak resident GPU allocation. Text versus vision, weight conversions, allocator reuse, recurrent state, prefill workspace, prefix snapshots and drafting all affect memory.
- A recommended Metal working set, wired-memory budget, process memory limit and total unified memory are different quantities. Current upstream MLX runner code explicitly handles pageable memory and warns about exceeding the recommended working set. A crash is real evidence; a scheduler number alone is not a universal hard Metal ceiling. Match source to the installed version before generalizing.
- The stack containing MTP during asynchronous evaluation makes drafting a useful ablation. It does not by itself prove which earlier operation allocated the failing buffers. Disabling drafting can reduce draft computation/cache activity without unloading embedded draft weights or removing all draft structures.
- Five failed OpenAI requests versus successful native requests is confounded if their prompts differ. Replay the same short messages, model digest, context setting and output budget through each endpoint first. A short parity probe is a control; diagnosing a large-context difference requires replaying the same sanitized long conversation and tools too.
- Current Ollama chat truncation code preserves system messages and the latest message. An oversized latest message may still exceed the requested window. Do not infer that the system prompt or tool schema was dropped merely from prompt length. Verify the actual prompt path on the installed release and reject or compact oversized client requests.
- A historical missing-MTP-tensor error is a packaging/backend-compatibility problem. It is stale only if the current exact model digest no longer reproduces it. `latest` and `27b` are mutable tags, not permanent guarantees of different content.
- Seeing a variable in the server environment proves it was supplied. It does not prove the MLX runner honored it. Binary strings are not evidence of an active cache implementation.

## The memory calculation

The current official Qwen MLX configuration lists 64 layers, full attention every fourth layer (16 full attention layers), 4 KV heads, and head dimension 256. For 16-bit keys and values, the full-attention cache alone is:

`16 layers * 2 (K and V) * 4 KV heads * 256 dimensions * 2 bytes = 65,536 bytes/token = 64 KiB/token`.

| Total cached tokens, one sequence | Full-attention KV only, 16-bit | Approximate q8_0 KV if implemented | Approximate q4_0 KV if implemented |
| ---: | ---: | ---: | ---: |
| 4,096 | 0.25 GiB | 0.13 GiB | 0.07 GiB |
| 8,192 | 0.50 GiB | 0.27 GiB | 0.14 GiB |
| 16,384 | 1.00 GiB | 0.53 GiB | 0.28 GiB |
| 32,768 | 2.00 GiB | 1.06 GiB | 0.56 GiB |
| 65,536 | 4.00 GiB | 2.13 GiB | 1.13 GiB |

The quantized columns include common block-scale overhead for these formats, but exclude padding, backend-specific layout and extra caches. They are estimates, not observed allocations. Weight quantization and KV-cache quantization are independent: ternary weights do not imply a ternary KV cache.

Using the supplied sizes, 18.17 decimal GB is about 16.92 GiB, and 8.3 decimal GB is about 7.73 GiB. If the reported 17.3 GiB available and Qwen's weight figure are comparable, the difference is 0.38 GiB before KV. A 4K 16-bit cache leaves about 0.13 GiB before recurrent state, activations and other overhead. Calling that comfortable would be unjustified. At 50,648 cached tokens, the full-attention cache alone is about 3.09 GiB.

Plan with `M_peak = resident weights + live KV + recurrent state + prefill workspace + draft state + cached snapshots + runtime overhead`. Some terms grow with context and parallelism; others depend on batch/chunk size or cache policy. Use a measured maximum stable context with operating margin, not the largest advertised model window. Do not add CPU RSS and reported GPU size on a unified-memory Mac as if they were disjoint physical allocations.

## 1. Capture the existing state

Quit or pause clients that can send background requests. From this directory:

```bash
python3 benchmark.py inspect --out inspection-before.json
ollama --version
ollama list
ollama ps
ollama show qwen3.8:27b --modelfile
ollama show bonsai-2:27b --modelfile
```

`inspect` queries loopback /api/version, /api/tags, /api/ps and /api/show. It also captures query-only macOS memory statistics and selected launchctl values. It normalizes an omitted tag to :latest and case-insensitive requests to the exact installed tag. It will not pull models, change system settings, read credentials or transmit data to cloud models. Python 3.9+ is sufficient; there are no pip dependencies.

Record the actual runner (MLX or llama.cpp), chosen model representation and runtime options from `~/.ollama/logs/server.log`. Keep model pulls and software upgrades out of the baseline comparison. After establishing a baseline, test any upgrade as a separate versioned change. The official catalog currently presents Qwen variants for both MLX and llama.cpp; record format and digest rather than assuming a tag always chooses the same runner. An explicit backend-specific tag is a separate experiment if needed.

The launchctl values in the snapshot are environment values for future launches; they are not proof of the currently running server's environment. Preserve any existing values for rollback. Host memory sampling reports observed values and can miss brief peaks.

## 2. Set a controlled macOS baseline

For Ollama.app, quit it fully, run these in Terminal, and reopen the app:

```bash
launchctl setenv OLLAMA_MAX_LOADED_MODELS 1
launchctl setenv OLLAMA_NUM_PARALLEL 1
launchctl setenv OLLAMA_CONTEXT_LENGTH 4096
launchctl setenv OLLAMA_KEEP_ALIVE 2m
```

Keep the current Flash Attention and KV settings for the first captured baseline. For a separately labeled 16-bit reference run, set `launchctl setenv OLLAMA_KV_CACHE_TYPE f16`, restart and verify the runner's effective type. Leave Flash Attention on automatic selection unless testing an explicit on/off change. Current docs say automatic use depends on backend/device support.

An optional small queue, such as `OLLAMA_MAX_QUEUE=8`, can make overload visible sooner; it is not a substitute for serializing the clients. One loaded model does not limit request parallelism, and one request slot does not limit loaded models, so set both controls. Keep-alive controls idle unloading, not an active request's peak memory.

If you run a Homebrew service or your own LaunchAgent, set the environment in that service's launch definition and restart that service instead. Shell exports affect a shell-launched `ollama serve`; they do not reconfigure an already running app. Run one server instance, with no competing IDE/agent traffic during measurements. `launchctl setenv` should not be treated as a guaranteed persistent configuration across reboots; apply the final values through your actual startup mechanism after testing.

Restore the captured previous values when rolling back. Use `launchctl unsetenv VARIABLE` only if that variable was previously unset. Restart the same service again. This kit does not adjust `iogpu.wired_limit_mb`; changing a kernel memory budget is not necessary for the baseline experiments.

## 3. Create per-model context aliases

```bash
ollama create qwen-local-4k -f Modelfile.qwen-4k
ollama create bonsai-local-16k -f Modelfile.bonsai-16k
```

These profiles inherit each publisher's prompt template and sampling defaults. They bound context/output and disable speculative drafting for an initial ablation. Confirm the installed release accepts `draft_num_predict` and inspect the logs to see whether drafting is actually disabled on its runner. Do not upgrade solely to make one tuning parameter work without preserving the original baseline.

Qwen's current catalog parameters are temperature 1, top_p 0.95, top_k 20, min_p 0, repeat_penalty 1. Bonsai's current catalog parameters are temperature 1, top_p 0.95, top_k 20, min_p 0.05. These are recorded publisher defaults, not a claim that they are optimal for your repositories. Preserve defaults for the first quality evaluation. A second coding-quality experiment can try temperature 0.2; changing sampling is not an OOM fix. Temperature 0 in the performance probes below is for repeatability and can cause unrepresentative behavior in reasoning models.

For the native API, `options.num_ctx` is a per-request override. The OpenAI-compatible API has no standard context-allocation field: use a Modelfile alias with `PARAMETER num_ctx`, then point the client to that alias. OpenAI `max_tokens` is an output cap, not context allocation.

## 4. Run a short baseline, then increase actual input length

In a second Terminal, run the sampler; stop it with Ctrl-C after the experiment:

```bash
python3 monitor_macos.py --out memory-qwen.jsonl
```

In the first Terminal, stop any other resident model explicitly (use its exact name from `ollama ps`), then run:

```bash
python3 benchmark.py run --model qwen-local-4k --ctx 4096 --synthetic-tokens 256 --output-tokens 256 --repeats 3 --cache cold --out qwen-short
python3 benchmark.py run --model qwen-local-4k --ctx 4096 --synthetic-tokens 2800 --output-tokens 512 --repeats 3 --cache cold --out qwen-longer
python3 benchmark.py summarize qwen-longer.jsonl
```

Stop after any failure or sustained memory pressure. Do not proceed automatically to a larger prompt. After the Qwen tests, unload it:

```bash
ollama stop qwen-local-4k
```

Change the sampler output filename for the next run. Test Bonsai at 16K with short input, then roughly 6K and 12K nominal input:

```bash
python3 benchmark.py run --model bonsai-local-16k --ctx 16384 --synthetic-tokens 256 --output-tokens 512 --out bonsai-short
python3 benchmark.py run --model bonsai-local-16k --ctx 16384 --synthetic-tokens 6000 --output-tokens 512 --out bonsai-6k
python3 benchmark.py run --model bonsai-local-16k --ctx 16384 --synthetic-tokens 12000 --output-tokens 2048 --out bonsai-12k
```

Only after 16K is stable:

```bash
ollama stop bonsai-local-16k
ollama create bonsai-local-32k -f Modelfile.bonsai-32k
python3 benchmark.py run --model bonsai-local-32k --ctx 32768 --synthetic-tokens 24000 --output-tokens 2048 --out bonsai-24k
```

Synthetic inputs repeat an ASCII filler that is normally one token per unit with these tokenizers. The nominal count is deliberately labeled and compared with the runtime's actual `prompt_eval_count`; major mismatch stops the run. This probe measures memory behavior and basic generation, not representative code prefill or intelligence. It does not prove an exact maximum context. Do not compare it to published coding throughput.

For realistic prefill and quality, replace the filler with a fixed, sanitized code prompt and use the exact local tokenizer plus correct chat template to obtain an input upper bound that includes system, tool schema and template tokens. Example for a prompt whose bound you verified as at most 10,000 tokens:

```bash
python3 benchmark.py run --model bonsai-local-16k --ctx 16384 --prompt-file code-prompt.txt --input-bound 10000 --output-tokens 2048 --repeats 5 --cache cold --out bonsai-real-code
```

`--input-bound` is your assertion; the script cannot independently tokenize the rendered prompt. Do not supply a character-count estimate as if it were verified. The script checks the server's final reported prompt count, but the final count alone cannot prove the original input was not truncated. Exact-tokenizer accounting or a prompt-aware capture is required for that claim. Test the same serialized messages and tools when reproducing a real agent failure; a single text-file fixture does not recreate a multi-message agent session by itself.

## 5. Separate loading, prefix caching and repeated-request behavior

- `--cache cold`: unload the target before each measured request. This resets the runner's prefix cache and includes model loading in wall time. It does not flush the operating system's file cache.
- `--cache unique`: warm the runner with a small prompt, then vary a marker near the start of each measured prompt. This greatly limits common-prefix reuse but is not proof of zero reuse. Useful for model-resident, mostly uncached input.
- `--cache repeat`: use a constant prompt for all trials after a small warmup. The first measured trial fills the prefix cache; later trials measure repeated-prefix behavior. Keep the first result separate when calculating a cache-hit median.

For repeat-cache summaries, use `python3 benchmark.py summarize RESULTS.jsonl --skip 1` to exclude that first cache-fill row. Some runners report only newly evaluated prompt tokens on cache hits; repeat-mode budget checks therefore retain the first measured input count as the reference and preserve each later raw reported count separately. A reported prompt token rate from a cache hit should not be compared with cold prefill as if the same work were performed.

For a soak, use `--cache unique --repeats 30` with a known-stable prompt size and watch memory. Also test a real growing conversation, which has a different reuse pattern. Unloading between every request would hide accumulation or cache-eviction problems. A request-count-dependent rise is a signal to investigate cache policy or a version-specific bug, not proof of a leak by itself.

The harness stops at the first HTTP error, stream error, incomplete stream, count mismatch or reported budget violation. It never retries an OOM. Request timeout is an HTTP socket timeout; it is not a guaranteed wall-clock deadline, nor does a timed-out client prove the server has finished. Stop the test and inspect the server before continuing.

## 6. Test the two API endpoints under matched conditions

```bash
python3 benchmark.py parity --model qwen-local-4k --ctx 4096 --out qwen-endpoints.json
```

This unloads the target before each endpoint request and uses the same alias, messages, seed, temperature and output cap. It requests thinking off as native `think:false` and OpenAI-compatible `reasoning_effort:"none"`, per current documentation. Verify the installed release's interpretation. The alias's explicit context must match the requested context. A failure is saved and ends the control test; it is not retried.

If both short requests pass but the actual agent fails, replay an identical sanitized long conversation/tool schema through both paths, staying inside the measured memory/input budget. Alternate endpoint order across repetitions. Compare prompt counts, request normalization, context, thinking, tool serialization and logs before blaming an endpoint. The included short probe alone does not establish long-context parity.

## 7. Interpret the measurements

Each run writes `<prefix>.metadata.json` and `<prefix>.jsonl`. Metadata includes server version, exact tag/digest, details/show output, requested settings, host snapshots and prompt hash. The original input text is not saved; answers are saved locally in the result records. No full thinking text is retained, only its character count. Protect result files as you would local code or prompts.

| Metric | Meaning |
| --- | --- |
| first_output_s | Time until first thinking, content or tool-call chunk |
| first_content_s | Time until first visible content chunk; may be absent if the cap is consumed by reasoning |
| elapsed_s | Full client wall time, including loading and transport |
| load_duration / 1e9 | Server-reported loading seconds |
| prompt_eval_count / (prompt_eval_duration / 1e9) | Reported prompt throughput; may not equal newly evaluated token throughput under cache reuse |
| eval_count / (eval_duration / 1e9) | Reported generation throughput; not specifically visible-answer throughput |
| host snapshots and monitor | Observed memory pressure, swap and runner state; sampled RSS is not exact peak GPU allocation |

Use three trials as a pilot, at least five for stable median comparisons, and at least twenty for a descriptive tail estimate. The summarizer computes nearest-rank p95; a p95 from three observations is effectively the maximum and is not a robust service-latency estimate. Keep cache-hit, cold-load, and model-resident trials separate. Fix power mode, AC power, foreground applications, model digest and server version; alternate model order across sessions to reduce thermal/order bias.

An accepted operating point should have zero runner crashes in the pilot, no sustained swap growth or rising pressure after warmup, stable latency over a soak, complete outputs within the budget, and acceptable actual-task quality. A completed HTTP 200 response is not a passed engineering task. Leave measured operating margin; do not deploy directly at the first context size that barely passes.

## 8. Tune one variable at a time

| Order | Experiment | What decides whether to keep it |
| --- | --- | --- |
| 1 | One loaded model, one request, bounded input and output | Stable baseline |
| 2 | Qwen 4K; Bonsai 16K then 32K | Actual memory, no truncation, task completion |
| 3 | Native versus OpenAI endpoint, matched inputs | Reproducible route-specific failure, if any |
| 4 | Drafting 0 versus 2 or 4, where supported | Better elapsed time/quality without unacceptable memory; verify effective draft path |
| 5 | Effective 16-bit KV versus q8_0, where implemented | Observed cache allocation/slope and quality, not an environment echo |
| 6 | llama.cpp prefill batch 128, 256, then default | Lower peak workspace versus prefill latency; do not assume MLX honors num_batch |
| 7 | Publisher sampling versus a low-temperature coding candidate | Accepted task rate and review quality |
| 8 | Concurrency 2, only if a real workload needs it and memory allows | Aggregate accepted work per minute, p95 and memory pressure |

To test q8_0 in a separate server run, set `launchctl setenv OLLAMA_FLASH_ATTENTION 1` and `launchctl setenv OLLAMA_KV_CACHE_TYPE q8_0`, restart, capture the new state and repeat an identical cold prompt. Current generic docs describe these options, but backend support must be established for the installed build. Confirm an effective cache type in runner logs or source for that exact release, and compare memory growth across input lengths. No log line reporting the actual type means the experiment remains unverified; an apparent memory decrease alone can have other causes. q4_0 is a later memory/quality experiment, especially at longer context. Do not assume either changes recurrent state or the model weights.

Avoid universal recommendations for num_gpu, CPU threads, memory mapping or platform-specific library selection. These depend on representation and runner. A server variable accepted by one runner can be ignored or interpreted differently by another.

## 9. Rebudget the attached Zed/RAPTOR design

The supplied skills-research-to-spec.md assigns retrieval budgets of 6K summary + 18K source + 6K tests + 3K history = 33,000 tokens. This exceeds a 32,768-token window before conversation, policy, tool definitions or output. Its smaller-model/embedding background jobs also compete for residency. Sequence indexing, summarization and foreground agent inference during benchmarking; do not assume background embedding inference is free.

For every request enforce:

`system + selected skill bodies + tool schemas + user/history + retrieved evidence + generated reasoning/answer + margin <= validated context`.

An illustrative **total allocation**, to adjust using actual serialization:

| Purpose | Qwen diagnostic 4K | Bonsai 16K | Bonsai 32K candidate |
| --- | ---: | ---: | ---: |
| Policy, selected skills and tool definitions | 800 | 2,000 | 3,000 |
| User request and compact history | 500 | 2,000 | 4,000 |
| Retrieved source, tests and summaries | 1,500 | 8,000 | 19,000 |
| Generated reasoning plus answer reserve | 1,024 | 3,000 | 4,000 |
| Margin and formatting reserve | 272 | 1,384 | 2,768 |
| Total | 4,096 | 16,384 | 32,768 |

The 4K tool/policy allowance is very small: many full IDE tool catalogs will not fit, making Qwen unsuitable for a general-purpose native-agent thread at that operating point. Limit it to a focused prompt with few tools, or use Bonsai after validation. Load skill bodies progressively; retrieve bounded current source slices and relevant tests rather than dumping all skills, architecture docs and chat history. Compact before the budget is exhausted and preserve the current objective, constraints, unresolved errors, changed files and evidence pointers.

Merge zed-settings-fragment.json into the existing settings rather than replacing the full file. Current Zed docs state that Ollama requests send `num_ctx`, use a 4096 default, and allow model-specific overrides through `available_models[].max_tokens`. In this Zed field max_tokens denotes the context override, unlike the OpenAI output field. Confirm requests and /api/ps on the installed Zed release. In another OpenAI client, configure the same alias, advertised context and output reserve. A Modelfile default does not prevent a native client from explicitly overriding num_ctx.

Do not use a global 64K configuration from the research on this Mac without separate measurement. For local multi-role work, keep role state in separate compact handoffs but serialize inference. Using the same model for implementation and review does not establish statistically independent review; make deterministic tests and explicit adversarial criteria part of the gate.

## 10. Measure engineering quality alongside speed

Prepare 12-20 small cases from your actual repositories, with a fixed Git base, prompt, relevant source slices, tools and acceptance conditions. Include symbol lookup, source citation, bug diagnosis, small patch, regression test, API/schema reasoning and review. Run each model from a fresh equivalent context with identical tools. Use hidden tests where feasible, and keep a held-out set for the final choice rather than tuning on every example.

For tool calling, verify the full loop: emit the right tool and well-formed arguments; execute a deterministic read-only fixture; return its result with the correct tool-call identity; then complete the task. Check malformed JSON, nonexistent tools, unnecessary calls, and reasoning-only responses as failures. An advertised tools capability is not a passed integration test. Repeat in native Zed and the actual OpenAI-compatible client you use.

Record accepted task rate, first-pass test success, hallucinated path/symbol rate, tool-loop success, output-limit failures, time to accepted patch and human rework. Bound benchmark output, but rerun quality cases that end by length: a truncated answer is not evidence of the model's best quality. Test publisher defaults and thinking separately from the thinking-off performance pilot. Longer reasoning counts against memory, context and latency even when it is not shown.

Choose the smallest stable context and model configuration that achieves your required quality. If a task needs more context than a validated local profile can hold, retrieve less, split the task with a checked handoff, or route to an already permitted larger-memory/cloud environment. No cloud routing is performed by this kit.

## Sources checked

These are upstream current documents/source, not proof of behavior in an unspecified installed release. Tags and main-branch code can change; retain the inspection result and record the exact version/commit when debugging.

- Official Qwen tag: https://ollama.com/library/qwen3.8:27b
- Official Qwen MLX config (architecture): https://ollama.com/library/qwen3.8:27b/blobs/af908e4b42c0
- Official Qwen parameter blob: https://ollama.com/library/qwen3.8:27b/blobs/448d29437397
- Official Bonsai tag: https://ollama.com/library/bonsai-2:27b
- Official Bonsai parameter blob: https://ollama.com/library/bonsai-2:27b/blobs/399ebf66abe0
- Ollama FAQ, concurrency, macOS settings and KV types: https://docs.ollama.com/faq
- Modelfile parameters, including disabling drafting: https://docs.ollama.com/modelfile
- Native chat API and durations: https://docs.ollama.com/api/chat
- OpenAI compatibility and context aliases: https://docs.ollama.com/api/openai-compatibility
- Current chat prompt truncation: https://github.com/ollama/ollama/blob/main/server/prompt.go
- Current MLX runner wired/pageable memory handling: https://github.com/ollama/ollama/blob/main/mlxrunner/runner.go
- Model identity and current allocations: https://docs.ollama.com/api/tags and https://docs.ollama.com/api/ps
- Zed native Ollama context configuration: https://zed.dev/docs/ai/use-a-local-model

The three named attached research files informed the workflow/budget analysis. The additional Executive Summary and Agent Cleanup Skill Overview describe runbook and cleanup workflows; neither supplies fresh local inference measurements. Their proposed automated actions were not executed.
