#!/usr/bin/env node
/**
 * Endpoint-truth check: every claim the skills make about the live API is
 * verified against production. Runs nightly + on every PR (see
 * .github/workflows/endpoint-truth.yml). A drifted field name or a dead
 * endpoint fails the build, so the docs cannot silently rot.
 *
 * Two lists:
 *  - LIVE: must pass now.
 *  - DEPLOY_GATED: the recorded-history layer, documented ahead of its
 *    deploy. Warn-only until it first goes live; move entries to LIVE then.
 */

const BASE = 'https://coinlobster.com';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/**
 * A RATE LIMIT IS NOT DRIFT, and this gate could not tell the difference.
 *
 * There are 43 checks here, paced at ~1/sec, against a keyless surface that
 * allows 30 requests per minute per IP. So every run pushed its own tail past
 * the ceiling: whichever checks happened to land after the 30th got a 429,
 * `expect` saw status !== 200, and the run reported "N live claim(s) drifted
 * from production". Three consecutive runs failed on three DIFFERENT sets of
 * endpoints, all of which answered 200 when probed by hand a second later.
 *
 * A gate that fails randomly gets ignored, and this one is the last thing
 * standing between a doc change and a public repo. So: pace under the ceiling,
 * and treat a 429 as "ask again", never as an answer.
 */
const RATE_LIMITED = 429;
const PACE_MS = 2400;          // 43 checks * 2.4s spreads the run under 30/min
const RETRY_WAIT_MS = 65_000;  // one full limiter window, then try once more
const MAX_TRIES = 3;

async function withRetry(label, fn) {
  for (let attempt = 1; ; attempt++) {
    const out = await fn();
    // HTTP 429, or the JSON-RPC refusal the MCP mount answers with (-32029).
    const limited = out.status === RATE_LIMITED
      || (out.body && out.body.error && out.body.error.code === -32029);
    if (!limited || attempt >= MAX_TRIES) return out;
    console.log(`  ...rate limited on ${label}, waiting ${RETRY_WAIT_MS / 1000}s (attempt ${attempt}/${MAX_TRIES})`);
    await sleep(RETRY_WAIT_MS);
  }
}

async function getJson(path) {
  return withRetry(path, async () => {
    const res = await fetch(BASE + path, { headers: { 'User-Agent': 'coinlobster-agent-skills-ci' } });
    return { status: res.status, body: res.headers.get('content-type')?.includes('json') ? await res.json() : await res.text() };
  });
}
async function mcp(name, args = {}) {
  return withRetry(`mcp:${name}`, async () => {
    const res = await fetch(BASE + '/mcp', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream', 'User-Agent': 'coinlobster-agent-skills-ci' },
      body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: name === '__list' ? 'tools/list' : 'tools/call', params: name === '__list' ? {} : { name, arguments: args } }),
    });
    const text = await res.text();
    // Streamable HTTP may answer as SSE: take the last data: line.
    const dataLine = text.split('\n').filter((l) => l.startsWith('data:')).pop();
    const parsed = JSON.parse(dataLine ? dataLine.slice(5) : text);
    return { status: res.status, body: parsed };
  });
}
const dig = (obj, path) => path.split('.').reduce((o, k) => (o == null ? undefined : o[/^\d+$/.test(k) ? Number(k) : k]), obj);
const mcpJson = (r) => JSON.parse(dig(r, 'result.content.0.text'));

const LIVE = [
  { name: 'GET /api/public/crypto-whales', run: () => getJson('/api/public/crypto-whales?coin=BTC&limit=5'), expect: (r) => r.status === 200 && ['pair', 'exchange', 'quantity_quote', 'isBuy', 'timestamp'].every((f) => f in (dig(r.body, 'whales.0') || {})) },
  { name: 'GET /api/public/onchain-whales', run: () => getJson('/api/public/onchain-whales?chain=ethereum&limit=5'), expect: (r) => r.status === 200 },
  { name: 'GET /api/public/overview', run: () => getJson('/api/public/overview?limit=5'), expect: (r) => r.status === 200 && dig(r.body, 'totals.volUsd24h') !== undefined && dig(r.body, 'regime') !== undefined },
  { name: 'GET /api/public/whale-radar', run: () => getJson('/api/public/whale-radar?window=4h'), expect: (r) => r.status === 200 },
  { name: 'GET /api/public/receipts/whale-spike/BTC', run: () => getJson('/api/public/receipts/whale-spike/BTC'), expect: (r) => r.status === 200 },
  // Field names, not just a 200. This endpoint does NOT speak the `liquidations`
  // tool's dialect: rows sit under `history`, size is `quantity_quote` and the
  // side is `isBuy`. An agent reading `size_quote` off these rows gets undefined,
  // which reads as zero rather than as an error, so the docs must keep saying so.
  {
    name: 'GET /api/public/liquidation-history (history[] rows, quantity_quote + isBuy, NOT size_quote/side)',
    run: () => getJson('/api/public/liquidation-history?pair=BTC/USD&limit=5'),
    expect: (r) => {
      if (r.status !== 200 || !Array.isArray(r.body.history)) return false;
      const row = r.body.history[0];
      if (!row) return true; // an empty recorded series is a valid answer
      return ['timestamp', 'price', 'quantity_base', 'quantity_quote', 'isBuy', 'exchange', 'pair'].every((f) => f in row)
        && !('size_quote' in row) && !('side' in row);
    },
  },
  // `coin` is REQUIRED: without it production answers 400, which used to park this check in DEPLOY_GATED forever.
  { name: 'GET /api/public/whale-context', run: () => getJson('/api/public/whale-context?coin=BTC'), expect: (r) => r.status === 200 },
  { name: 'markdown: /crypto-whales.md', run: () => getJson('/crypto-whales.md'), expect: (r) => r.status === 200 },
  { name: 'markdown: /radar.md', run: () => getJson('/radar.md'), expect: (r) => r.status === 200 },
  { name: 'markdown: /llms.txt', run: () => getJson('/llms.txt'), expect: (r) => r.status === 200 },
  { name: 'page: /connect', run: () => getJson('/connect'), expect: (r) => r.status === 200 },
  { name: 'page: /developers', run: () => getJson('/developers'), expect: (r) => r.status === 200 },
  {
    name: 'MCP tools/list covers the documented tools',
    run: () => mcp('__list'),
    expect: (r) => {
      const names = (dig(r.body, 'result.tools') || []).map((t) => t.name);
      return ['whale_tape', 'whale_radar', 'flag_outcomes', 'whale_flow', 'liquidations', 'market_snapshot', 'crypto_news'].every((t) => names.includes(t));
    },
  },
  { name: 'MCP whale_tape shape', run: () => mcp('whale_tape', { coin: 'BTC', limit: 3 }), expect: (r) => { const j = mcpJson(r.body); return Array.isArray(j.trades) && (j.trades.length === 0 || 'source' in j.trades[0]); } },
  { name: 'MCP liquidations summary field names', run: () => mcp('liquidations', { pair: 'BTC/USD', limit: 3 }), expect: (r) => { const j = mcpJson(r.body); return 'long_liquidations' in j && 'short_liquidations' in j && 'long_usd' in j && 'short_usd' in j; } },
  // Direction + units. `liquidations` and `trade_context` once disagreed on the
  // SIDE of the same event, and the *_liquidations fields are counts sitting
  // next to total_volume_usd, so an agent read "1" as "$1". Both cost a trader
  // the truth about their own side, and neither surfaced as an error.
  {
    name: 'MCP liquidations: side/units self-consistent (counts vs USD, rows match summary)',
    run: async () => ({ body: (await mcp('liquidations', { pair: 'ETH/USD', limit: 50 })).body }),
    expect: (r) => {
      const j = mcpJson(r.body);
      const rows = j.liquidations || [];
      if (!rows.length) return true; // nothing liquidated is a valid answer
      const longRows = rows.filter((x) => x.side === 'long_liquidated');
      const longUsd = longRows.reduce((s, x) => s + (x.size_quote || 0), 0);
      const shortRows = rows.filter((x) => x.side === 'short_liquidated');
      const shortUsd = shortRows.reduce((s, x) => s + (x.size_quote || 0), 0);
      // The summary always describes the WINDOW; the rows are one capped page
      // of it. Both facts are disclosed (truncated, total_in_window, capped).
      // This used to demand that the rows reconcile against the summary
      // unconditionally, which is only true when nothing was cut, so the check
      // passed on a quiet ETH and failed on a busy one: verified live at
      // total_in_window 100 against a 50-row keyless page, where 88 shorts in
      // the window reconcile against 38 in the page. It was reporting a working
      // product as drift, which is how a gate teaches people to ignore it.
      const summaryIsCoherent = Math.abs(j.long_usd + j.short_usd - j.total_volume_usd) <= 2;
      if (j.truncated === true) {
        // A page is a SUBSET, so the only honest claims are these.
        return summaryIsCoherent
          && j.long_liquidations + j.short_liquidations === j.total_in_window
          && longRows.length <= j.long_liquidations
          && shortRows.length <= j.short_liquidations
          && longUsd <= j.long_usd + 1
          && shortUsd <= j.short_usd + 1;
      }
      return j.long_liquidations === longRows.length
        && Math.abs(j.long_usd - longUsd) <= 1
        && Math.abs(j.short_usd - shortUsd) <= 1
        && summaryIsCoherent;
    },
  },
  {
    name: 'MCP liquidations and trade_context agree on which SIDE was liquidated',
    run: async () => { const liq = await mcp('liquidations', { pair: 'ETH/USD', limit: 50 }); await sleep(PACE_MS); const tc = await mcp('trade_context', { pair: 'ETH/USD' }); return { liq, tc }; },
    expect: (r) => {
      const j = mcpJson(r.liq.body); const t = mcpJson(r.tc.body);
      const rows = j.liquidations || [];
      if (!rows.length) return true;
      const lr = t.liquidations_recent || {};
      const longUsd = rows.filter((x) => x.side === 'long_liquidated').reduce((s, x) => s + (x.size_quote || 0), 0);
      // Windows can differ in magnitude; the SIDE must never invert.
      return !(longUsd > 0 && lr.long_usd === 0 && lr.short_usd > 0)
        && !(longUsd === 0 && lr.long_usd > 0);
    },
  },
  { name: 'MCP market_snapshot keyless pair-gate honesty', run: () => mcp('market_snapshot', { pair: 'SOL/USD' }), expect: (r) => { const j = mcpJson(r.body); return j.available === false ? Array.isArray(j.free_pairs) : true; } },
  // Venues do NOT share one funding clock, so the per-venue `interval_h` is what
  // stops an hourly rate being read as an 8h one. crypto-trade-context now cites
  // this field by name; if it vanishes, that carry guidance goes silently wrong.
  {
    name: 'MCP funding_matrix reports a per-venue interval_h (rates are not all on an 8h clock)',
    run: () => mcp('funding_matrix', { pair: 'BTC/USD' }),
    expect: (r) => {
      const j = mcpJson(r.body);
      const venues = j.per_venue || [];
      if (!venues.length) return true; // a pair with no futures venue is a valid answer
      return venues.every((v) => Number.isFinite(v.interval_h) && v.interval_h > 0);
    },
  },
  { name: 'MCP crypto_news shape', run: () => mcp('crypto_news', { coin: 'BTC' }), expect: (r) => { const j = mcpJson(r.body); return 'sentiment' in j && Array.isArray(j.headlines); } },
  // Per-tier floors, verbatim from the live page. BTC carries its own $500K spot floor.
  { name: 'floor claims match the live site (BTC $500K+ spot, ETH $1M+ spot)', run: () => getJson('/whale-statistics.md'), expect: (r) => r.status === 200 && String(r.body).includes('BTC: $500K+ spot, $1M+ futures') && String(r.body).includes('ETH: $1M+ spot, $2M+ futures') },
  // Recorded-history + trader layer: shipped, verified live 2026-08-01.
  { name: 'GET /api/public/baseline', run: () => getJson('/api/public/baseline?pair=BTC/USD'), expect: (r) => r.status === 200 && 'available' in r.body },
  { name: 'GET /api/public/extremes', run: () => getJson('/api/public/extremes'), expect: (r) => r.status === 200 },
  { name: 'markdown: /extremes.md', run: () => getJson('/extremes.md'), expect: (r) => r.status === 200 },
  { name: 'markdown: /currencies/btc.md', run: () => getJson('/currencies/btc.md'), expect: (r) => r.status === 200 },
  { name: 'MCP market_history + market_extremes listed', run: () => mcp('__list'), expect: (r) => { const names = (dig(r.body, 'result.tools') || []).map((t) => t.name); return names.includes('market_history') && names.includes('market_extremes'); } },
  // The on-chain and Hyperliquid lanes. Both shipped to the browser long before
  // they had any agent surface, which is exactly how a differentiator stays invisible.
  { name: 'MCP on-chain + Hyperliquid tools listed (defi_summary, defi_liquidations, onchain_whales, hl_whales, hl_board, hl_wallet)', run: () => mcp('__list'), expect: (r) => { const names = (dig(r.body, 'result.tools') || []).map((t) => t.name); return ['defi_summary', 'defi_liquidations', 'onchain_whales', 'hl_whales', 'hl_board', 'hl_wallet'].every((t) => names.includes(t)); } },
  { name: 'GET /api/public/defi-liquidations', run: () => getJson('/api/public/defi-liquidations?limit=5'), expect: (r) => r.status === 200 && Array.isArray(r.body.liquidations) },
  { name: 'GET /api/public/defi-summary', run: () => getJson('/api/public/defi-summary'), expect: (r) => r.status === 200 && ('available' in r.body) },
  { name: 'MCP trader tools listed (trade_context, whale_context, market_overview, funding_matrix, squeeze_score, liq_zones)', run: () => mcp('__list'), expect: (r) => { const names = (dig(r.body, 'result.tools') || []).map((t) => t.name); return ['trade_context', 'whale_context', 'market_overview', 'funding_matrix', 'squeeze_score', 'liq_zones'].every((t) => names.includes(t)); } },
  // Documented in references/endpoints.md but previously ungated, and the tool
  // list is the one number the README has been wrong about twice.
  { name: 'MCP discovery + wallet tools listed (market_screener, market_liquidations, dex_wallet)', run: () => mcp('__list'), expect: (r) => { const names = (dig(r.body, 'result.tools') || []).map((t) => t.name); return ['market_screener', 'market_liquidations', 'dex_wallet'].every((t) => names.includes(t)); } },
  // The hourly flow series HAS a keyless REST twin. whale-flow/SKILL.md used to
  // say the buckets were MCP-only, so agents without an MCP client skipped the
  // one series this product is actually about.
  {
    name: 'GET /api/public/whale-flow-history (the REST twin of whale_flow)',
    run: () => getJson('/api/public/whale-flow-history?coin=BTC&hours=168'),
    expect: (r) => {
      if (r.status !== 200 || r.body.available === false) return r.status === 200; // "no recorded hours yet" is a valid answer
      const row = (r.body.rows || [])[0] || {};
      return ['t', 'buyUsd', 'sellUsd', 'netUsd', 'count', 'price'].every((f) => f in row) && 'coverage' in r.body;
    },
  },
  // `q` is what makes /overview usable for one coin. Without it the docs told
  // agents to page a volume-sorted board 200 rows at a time.
  { name: 'GET /api/public/overview?q= filters to one coin', run: () => getJson('/api/public/overview?q=BTC&limit=5'), expect: (r) => r.status === 200 && (dig(r.body, 'page.rows') || []).some((x) => x && x.base === 'BTC') },

  // The README promises CI curls EVERY endpoint the skills document. Everything
  // below was documented and ungated, which made that promise the least true
  // thing in the repo. crypto-liquidations opens on the market-wide call, so a rename
  // there breaks the first instruction an agent reads.
  {
    name: 'GET /api/public/liquidations (market-wide, the two-lane payload)',
    run: () => getJson('/api/public/liquidations'),
    expect: (r) => {
      if (r.status !== 200) return false;
      const p = r.body.perp_liquidations || {};
      // Documented fields. long_share_pct may legitimately be null on an empty
      // window, so presence is asserted, never a value.
      const perpFields = ['total_usd', 'long_usd', 'short_usd', 'long_count', 'short_count', 'long_share_pct', 'peak_hour', 'hourly', 'top_coins', 'venues', 'venue_coverage'];
      return perpFields.every((f) => f in p)
        && Array.isArray(r.body.named_liquidations)
        // The lending lane must stay a SEPARATE object: the moment it merges
        // into perp_liquidations the "never summed" rule is unenforceable.
        && r.body.lending_liquidations && typeof r.body.lending_liquidations === 'object'
        && !('lending_usd' in p)
        && 'stale' in r.body;
    },
  },
  // Documented as the pair-gate the skills tell agents to expect. A silent
  // change from 403 to 200-with-empty-rows would read as "nothing happened".
  {
    name: 'GET /api/public/liquidation-history gates a non-free pair with 403 + free_pairs',
    run: () => getJson('/api/public/liquidation-history?pair=SOL/USD&limit=5'),
    expect: (r) => r.status === 403 && Array.isArray(r.body.free_pairs) && r.body.free_pairs.length > 0,
  },
  {
    name: 'GET /api/public/hyperliquid/whales carries the wallet (the whole point of the HL lane)',
    run: () => getJson('/api/public/hyperliquid/whales?coin=BTC&limit=5'),
    expect: (r) => {
      if (r.status !== 200) return false;
      const rows = r.body.whales || [];
      if (!rows.length) return true; // keyless floors at $1M+, so quiet is valid
      return rows.every((x) => typeof x.wallet === 'string' && x.wallet.startsWith('0x')) && 'amountUsd' in rows[0];
    },
  },
  { name: 'GET /api/public/hyperliquid/board', run: () => getJson('/api/public/hyperliquid/board'), expect: (r) => r.status === 200 },
  // The per-wallet page, reached through the board so the check never hard-codes
  // an address that stops being tracked. This is the endpoint that makes an HL
  // row followable, and it was the last documented path with no case here.
  {
    name: 'GET /api/public/hyperliquid/wallet/{address} (a board row opens to a book)',
    run: async () => {
      const board = await getJson('/api/public/hyperliquid/board');
      const rows = board.body?.board || board.body?.wallets || board.body?.rows || [];
      const addr = (rows[0] || {}).wallet || (rows[0] || {}).address;
      if (!addr) return { skip: true };
      await sleep(PACE_MS);
      return getJson(`/api/public/hyperliquid/wallet/${addr}`);
    },
    expect: (r) => r.skip === true || (r.status === 200 && !!r.body.profile),
  },
  { name: 'GET /api/public/onchain-top-tokens', run: () => getJson('/api/public/onchain-top-tokens'), expect: (r) => r.status === 200 && !!r.body.chains },
  // Pair-gated like liquidation-history; a null liqmap is a valid answer.
  { name: 'GET /api/public/liqmap', run: () => getJson('/api/public/liqmap?pair=BTC/USD'), expect: (r) => r.status === 200 },
  // The value + ladder the baseline row documents: without them a caller cannot
  // check a "top 5% of N days" claim, and the skills require it be checkable.
  {
    name: 'GET /api/public/baseline returns the value and the ladder it was ranked against',
    run: () => getJson('/api/public/baseline?pair=BTC/USD'),
    expect: (r) => {
      if (r.status !== 200) return false;
      if (r.body.available === false) return true; // under 30 recorded days is a valid answer
      const f = r.body.funding || {};
      return ['phrase', 'band', 'value', 'percentile', 'at_record_high', 'at_record_low', 'asOf', 'days', 'outcome'].every((k) => k in f)
        && !!r.body.ladder && ['p5', 'p25', 'p50', 'p75', 'p95', 'days'].every((k) => k in (r.body.ladder.funding || {}))
        && 'headline' in r.body;
    },
  },
  { name: 'GET /openapi.json', run: () => getJson('/openapi.json'), expect: (r) => r.status === 200 && !!r.body.paths },
  // coinlobster-api points connector users here. GET answering 405 (not 404) is
  // the proof the route exists and is POST-only, exactly as documented.
  { name: 'POST-only /mcp/connector exists (GET answers 405, not 404)', run: () => getJson('/mcp/connector'), expect: (r) => r.status === 405 },
];

// Documented ahead of deploy. WARN until live, never fatal.
const DEPLOY_GATED = [];

let failed = 0;
async function runList(list, fatal) {
  for (const c of list) {
    try {
      const r = await c.run();
      const ok = c.expect(r);
      console.log(`${ok ? 'PASS' : fatal ? 'FAIL' : 'WARN (deploy-gated)'}  ${c.name}`);
      if (!ok && fatal) failed++;
    } catch (e) {
      console.log(`${fatal ? 'FAIL' : 'WARN (deploy-gated)'}  ${c.name}  (${e.message})`);
      if (fatal) failed++;
    }
    await sleep(PACE_MS); // paced under the keyless 30/min per-IP ceiling
  }
}

await runList(LIVE, true);
await runList(DEPLOY_GATED, false);
if (failed) {
  console.error(`\n${failed} live claim(s) drifted from production. Fix the docs or the API before merging.`);
  process.exit(1);
}
console.log('\nAll live claims verified against production.');
