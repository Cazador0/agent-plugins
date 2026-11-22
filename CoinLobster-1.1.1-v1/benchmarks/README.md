# Crypto data sources for AI agents: a reproducible keyless benchmark

20 trader-shaped questions asked against three sources, live, with every raw call and response recorded in `raw/`.

- **Run date:** 2026-07-30, 11:14 to 11:25 UTC. All numbers below carry that window.
- **Keyless:** no API keys anywhere. Both MCP servers were called exactly as an anonymous agent would call them.
- **Paced:** roughly 1 request per second, 26 network calls total.
- **No fabricated cells:** every failed call is recorded as failed (there were four: one CoinGecko `tools/list` rejected for a missing session header, one 404 on a pool-trades call, two TypeScript parameter-shape errors in the CoinGecko execute sandbox; all in `raw/`).
- **Reproducibility:** re-running reproduces the method and the YES/PARTIAL/NO capability cells. The market numbers are a snapshot of the run window and will differ on your run.

## Sources

**A. CoinLobster hosted MCP** `POST https://coinlobster.com/mcp`
Standard JSON-RPC `tools/call`, no handshake required, SSE-framed responses. The production server at run time exposed 7 tools: `whale_tape`, `whale_radar`, `flag_outcomes`, `whale_flow`, `liquidations`, `market_snapshot`, `crypto_news`. An incoming build takes that to 17 registered tools (16 canonical plus `whale_tape`, a deprecated alias of `whale_trades`): the 7 above stay live and 10 more land, namely `market_history`, `market_overview`, `market_screener`, `market_extremes`, `whale_context`, `trade_context`, `funding_matrix`, `liq_zones`, `squeeze_score` and `whale_trades`. That build was **not** live at run time and is **not** scored; questions it would additionally answer are marked "post-deploy" with no invented results. It has since shipped, and the tool set has kept growing since (call `tools/list` for the current one), so this benchmark understates current coverage rather than overstating it. The scores are left exactly as they were recorded; rerunning them is the only honest way to raise them.

**B. CoinGecko hosted MCP (keyless)** `POST https://mcp.api.coingecko.com/mcp`
Documented at docs.coingecko.com/reference/mcp-server. Finding: the keyless server exists and works, but it is not a fixed-tool server. It exposes exactly 2 tools, `search_docs` and `execute` (a TypeScript sandbox over their SDK), and requires the full MCP initialize handshake plus an `Mcp-Session-Id` header on every call (a bare `tools/list` returns a -32000 error). An agent must write and debug code to get data out of it; two of our first attempts failed on parameter shapes before succeeding (recorded in `raw/q17.md`).

**C. No tools**
What an LLM can say from general knowledge, honestly marked. It cannot state any current number.

## Scorecard

| # | Question | CoinLobster | CoinGecko | No tools |
|---|----------|-------------|-----------|----------|
| 1 | Whales on BTC right now | **YES** (trades + radar) | NO (no endpoint) | NO |
| 2 | Coins with unusual whale activity | **YES** (radar flags) | NO | NO |
| 3 | BTC longs vs shorts liquidated today | PARTIAL (0 in recent window) | NO | NO |
| 4 | BTC funding + $50k carry per day | **YES** ($10.88/day at quoted rate) | PARTIAL (rate, interval unstated) | PARTIAL (mechanics only) |
| 5 | Did whales buy or sell the last move | **YES** (net sold the up-move) | NO | NO |
| 6 | Whale-spike flag worth it, with n | PARTIAL (n=2 in 48h, no aggregate) | NO | NO |
| 7 | BTC price and 24h range | **YES** (64,581) | **YES** (64,513, any of ~17k coins) | NO |
| 8 | Biggest single whale trade, 24h | **YES** ($5.05M DEX swap) | NO | NO |
| 9 | SOL flow vs its own normal | PARTIAL (flow yes, baseline locked) | NO | NO |
| 10 | Venues publishing BTC liquidations | PARTIAL (empty window) | NO | NO |
| 11 | BTC open interest now | **YES** ($14.63B total) | **YES** (per-market) | NO |
| 12 | News sentiment for BTC | **YES** (score + 20 headlines) | PARTIAL (community votes) | NO |
| 13 | Last 5 fired signals with outcomes | **YES** (incl. honest pendings) | NO | NO |
| 14 | ETH CEX vs on-chain flow split | **YES** (per-bucket split) | NO | NO |
| 15 | BTC whale net flow, last 6h | **YES** (-$1.08M) | NO | NO |
| 16 | Top coins by volume right now | NO (post-deploy) | **YES** (full universe) | NO |
| 17 | On-chain whale swaps > $250K now | **YES** (cross-chain sweep) | PARTIAL (one named pool at a time) | NO |
| 18 | Fraction of BTC whale volume bought | **YES** (32.4% of $27.57M/24h) | NO | NO |
| 19 | Liquidation cascade risk signals | PARTIAL (inputs only, no read) | PARTIAL (inputs only) | NO |
| 20 | Depth of recorded history | **YES** (self-reported in payloads) | PARTIAL (docs only) | NO |

**Totals (20 questions):**

| Source | YES | PARTIAL | NO | Only source with a YES |
|--------|-----|---------|----|------------------------|
| CoinLobster MCP | 14 | 5 | 1 | 11 questions (1, 2, 5, 8, 12, 13, 14, 15, 17, 18, 20) |
| CoinGecko keyless MCP | 3 | 5 | 12 | 1 question (16) |
| No tools | 0 | 1 | 19 | 0 |

## Honest findings

**Where CoinGecko wins.** Price, range and volume ranking across its full listed universe (~17,000 coins) in one call: Q7 and Q16 are CoinGecko territory, and Q16 is unanswerable on CoinLobster's live 7-tool set. Its per-market derivatives table (funding and open interest per venue, Q11) is broad and clean. If your agent's questions are "what is X trading at" across many long-tail coins, use CoinGecko.

**Where only CoinLobster answers.** Everything trade-attributed: whale trades, buy/sell direction, flow baselines, CEX vs on-chain splits, cross-chain DEX sweeps without naming a pool, and a signal ledger with fire-time prices and outcome columns that stay null until the clock runs (Q13's two newest flags showed pending outcomes, and one outcome was recorded as failed rather than filled in). 11 of 20 questions had no other source.

**The CoinGecko keyless MCP is a coding task, not a data faucet.** It works, and that is a real offer, but the agent must complete an MCP handshake, hold a session header, then write TypeScript against an SDK it has to discover via `search_docs`. Our run needed 2 failed attempts before the on-chain trades call succeeded, and that call is per-pool: asking "any whale swaps above $250K right now" requires already knowing which pool to ask.

**Empty results were kept.** BTC liquidations were zero in CoinLobster's recent window at 11:14 UTC (Q3, Q10 scored PARTIAL, not YES) and the top trending pool on CoinGecko had zero trades above $250K in its 24h window (Q17). An empty window is data; it is recorded as such.

**Waiting on the CoinLobster deploy that takes production from 7 tools to 17 registered, 16 canonical** (no results invented for these): Q16 (`market_overview`, `market_screener`), Q9 (`whale_context` flow-vs-own-baseline), Q3/Q10 (`market_history` daily liquidation totals, archived since 2026-03-18), Q4 (`trade_context` carry arithmetic with `position_usd`), Q19 (`liq_zones` projection book, `squeeze_score` with a key), Q20 (`market_history` self-stated archive depth: daily pair metrics since 2026-03-18, daily whale flow since 2026-06-18). Re-run this benchmark after deploy before citing any of those cells as YES.

**Keyless shaping applies to CoinLobster.** The free data shape (BTC/USD and $1M+ CEX trades live, other pairs delayed 15 min, DEX $250K+, non-BTC radar magnitudes blurred) is stated in the tool descriptions and noted per question where it matters (Q2, Q8, Q9, Q14).

## Reproduce it

Each file in `raw/` contains the exact calls. The two transports:

**CoinLobster (single call, no session):**
```bash
curl -s -X POST https://coinlobster.com/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"market_snapshot","arguments":{"pair":"BTC/USD"}}}' \
  | grep '^data:' | tail -1 | sed 's/^data: //' | jq -r '.result.content[0].text' | jq .
```

**CoinGecko handshake (session required):**
```bash
CG=https://mcp.api.coingecko.com/mcp
# 1. initialize, capture the session id from the response headers
SID=$(curl -s -D - -o /dev/null -X POST $CG \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"bench","version":"1.0"}}}' \
  | grep -i '^mcp-session-id:' | tr -d '\r' | awk '{print $2}')
# 2. initialized notification
curl -s -X POST $CG -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -H "Mcp-Session-Id: $SID" -d '{"jsonrpc":"2.0","method":"notifications/initialized"}' -o /dev/null
# 3. now tools/list and tools/call work; pass the TypeScript from the raw/ files as the "code" argument of the execute tool
```

Rules used for scoring: YES means the source returned the asked-for answer in the run window; PARTIAL means real data arrived but the question was not fully answered keyless; NO means no capability (or an honest "no data" for the no-tools column). A failed call never upgrades a cell.
