# Model and session evidence

## Model record

For each candidate retain the request string, registry URL and date, publisher checkpoint and configuration, local manifest digest or remote revision if exposed, format and quantization, backend/build, template, capabilities, seed and sampling options. Check which settings the provider honors. An alias or a model response string can change. A missing digest or version reduces reproducibility. Keep the catalog's download bytes separate from RAM, resident allocations and peak working set.

Trace the computation through tokenizer, input template, embedding, decoder or encoder-decoder blocks and next-token output. Look up dense versus routed expert layers, total versus active parameters, attention or recurrent layers, KV layout, position limits, post-training and tool-call templates. State what is unpublished. Architecture suggests experiments, while correction retention, valid calls and independently verified task success determine utility in this workload.

## Comparative experiment

Use frozen, versioned cases with matched visibility, timeout, tool budgets and context. Partition by task family to limit near-duplicate leakage. Reserve fresh conversations for repeats. Compare single-turn, multi-turn without tools, portable evidence lookup, and native tools as independently identified arms. Separate retrieval gains from model gains by keeping one of these fixed. For chunking, compare exact symbol/heading spans with token-capped chunks and a summary-plus-source variant under the same input budget. Measure required-span recall, citation accuracy, constraint retention, byte or token count and latency.

Sample macOS memory pressure, swap delta and running-model size through the whole local session. Do not add GPU allocation to process RSS on unified memory. Record load, first user-visible output, prompt evaluation, decode duration and full completion or timeout. Treat unavailable telemetry as unknown. Attribute model, retrieval, network, schema and harness failures separately.

Estimate task success as passed independent cases divided by attempted cases. Keep timeout, unsupported capability and infrastructure outcomes visible. For a binary Jev question with independent labels, Brier score = mean((p-y)^2). For a threshold, report false accepts over actual negatives, precision among accepted, coverage over all cases, abstentions and sample sizes. Undefined denominators stay undefined. Hold out cases by family and use paired resampling by task, keeping repeats together. For measured rankings, sort eligible candidates on task performance, then measured user latency and cost, and report uncertainty. Calibration on one workflow does not transfer to another without evidence.

## Source starting points

- Official model tags and installed payloads. https://ollama.com/library and https://docs.ollama.com/api/tags
- Local context, remote execution and tool loops. https://docs.ollama.com/context-length and https://docs.ollama.com/cloud and https://docs.ollama.com/capabilities/tool-calling
- Typed decisions, identity and account model listing. https://docs.typesafe.ai/introduction/quickstart and https://docs.typesafe.ai/models
- Use the verified local revision of the user's Harness², Ollama and any orchestration repository for code facts. Link immutable file references. Treat private logs as local until the user designates specific evidence for an external service.

## Resume the owner's November 2026 study

When the user asks to resume the M4 Pro comparison, open their current copies of the [evaluation client](https://chatgpt.com/library?file_id=libfile_32aed4c8764081918f69b9214c344f50&account_id=personal), [proposed criteria](https://chatgpt.com/library?file_id=libfile_eccdc963b7208191a0933b7d1b00cf8e&account_id=personal) and [study evidence](https://chatgpt.com/library?file_id=libfile_59e022d26c408191ad82273752202c87&account_id=personal). The [research paper](https://chatgpt.com/library?file_id=libfile_1bf1808f96b48191ab093386c12674a0&account_id=personal) gives the paired experiment and a Mac runbook. Keep these user-specific sources within the authorized project.

Use the client's self-test and offline criteria check to establish local readiness. Execute jev-check on the device with the owner's key. The criteria-check --live option sends four draft criteria to TypeSafe. The run command sends fictional cases and uses a new output file for each trace. Confirm the actual host and tag before reporting inference measurements. Compare the reserved source-retrieval cases with fresh independent cases before recommending a chunking change.
