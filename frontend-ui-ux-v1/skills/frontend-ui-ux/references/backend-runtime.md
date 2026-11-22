# Runtimes, data, and the server side of the front end (August 2026)

Where the front end meets the server. Most perceived front-end quality problems — slow first
paint, spinners everywhere, forms that lose data — are actually data-layer decisions.

## Runtimes

| Runtime | Current | Notes |
|---|---|---|
| **Node.js** | v24.19 Active LTS; v26.7 Current | From Node 27 the cycle becomes annual. Built-in test runner, watch mode, `.env` loading, and fetch are all native now |
| **Bun** | **1.4.0** (no 2.0) | Rewritten in Rust in 1.4. Ships bundler, test runner, `Bun.serve` with routes, a zero-config fullstack dev server, `Bun.sql`, S3, Redis, package catalogs, and `Bun.WebView` |
| **Deno** | **2.9.x** (no 3.0) | npm/`node_modules`/`package.json` compat is the default path. LTS was discontinued after April 2026 — track latest |

Choosing: **Node** for anything with an ecosystem or ops dependency. **Bun** when install and
test speed matter and the dependency surface is modern — its speed advantage on `bun install` and
`bun test` is large and real. **Deno** when you want secure-by-default permissions, built-in
TypeScript, and a standard library without a build step.

All three run on edge/serverless platforms with caveats: no persistent filesystem, cold starts,
and often a Web-standard-only API surface (no `fs`, no long-lived connections). Check what your
platform's edge runtime actually supports before writing code that assumes Node built-ins.

## Rendering strategy

Choose per route, not per app. Most real apps are a mix.

| Strategy | Use when | Cost |
|---|---|---|
| **Static (SSG/ISR)** | Content changing on a known cadence — marketing, docs, blogs | Stale until revalidated |
| **Server-rendered, streamed** | Personalized or fresh content — dashboards, feeds | Server cost; needs good Suspense boundaries |
| **Client-fetched (SPA)** | Highly interactive, post-login, SEO irrelevant | Slow first paint, waterfalls |
| **Islands** | Content pages with a few interactive widgets | Requires an islands-capable framework |
| **Resumable** | Very large pages where TTI is the binding constraint | Small ecosystem |

The default worth reaching for: static shell + streamed dynamic sections + client interactivity
only where it earns its place. Streaming with a well-matched skeleton beats a client fetch on
both real and perceived speed almost every time.

## Data fetching

**The waterfall is the enemy.** A component that fetches, renders a child, and that child fetches
serializes two round trips. Hoist fetches to the route level, start them in parallel, and pass
data down.

```js
// Bad: serial
const user = await getUser(id);
const posts = await getPosts(user.id);

// Good: parallel where possible
const [user, settings] = await Promise.all([getUser(id), getSettings(id)]);
```

Server-side patterns worth knowing:
- Fetch in a server component / loader / `+page.server.ts` and stream. The data never touches the
  client bundle.
- Suspense boundaries around slow sections so the fast parts paint first.
- Colocate data requirements with the component that needs them, but *execute* at the route level.

Client-side patterns:
- **Treat server data as a cache, not as state.** TanStack Query, SWR, or the framework's own
  cache. Hand-rolling this into Redux is the most common source of stale-data bugs.
- Stale-while-revalidate is the right default: show cached data instantly, refetch in the
  background, never blank out data you already have.
- Cancel in-flight requests with `AbortController` when the input changes or the component
  unmounts.
- Deduplicate concurrent identical requests.
- Prefetch on hover or viewport entry for likely navigations.

## Mutations and forms

Progressive enhancement is the reliable base: a `<form>` that posts to a server action or an
endpoint works before JavaScript loads, on a flaky connection, and when a bundle fails.

The pattern that holds across frameworks:
1. Validate on the client for immediate feedback.
2. **Validate on the server always** — client validation is a UX feature, never a security
   boundary. Share the schema (Zod, Valibot, Standard Schema) so the rules cannot drift.
3. Apply optimistically where success is near-certain; roll back visibly on failure.
4. Return field-level errors keyed by field name so the UI can attach them to inputs.
5. Never clear the form on error.
6. Revalidate the affected cache entries, not the whole cache.
7. Idempotency keys on anything that must not double-apply.

Framework equivalents: Next.js Server Actions + `useActionState`; SvelteKit form actions +
`use:enhance`; Remix/React Router actions; Nuxt server routes with `useFetch`; Angular Signal
Forms with an HTTP resource.

## API shape

| Shape | Good at | Bad at |
|---|---|---|
| **REST** | Cacheable, universally understood, HTTP semantics for free | Over/under-fetching, many round trips for composed views |
| **GraphQL** | Client-specified shape, one round trip, strong typing | Caching complexity, N+1 on the server, heavier client |
| **tRPC** | End-to-end types with zero codegen | TypeScript monorepos only |
| **RSC / server functions** | No API layer at all for internal use | Framework lock-in; not consumable by other clients |
| **Server-Sent Events** | One-way live updates — notifications, progress, tokens | No client→server channel |
| **WebSockets** | Bidirectional real-time — presence, collaboration | Connection state, reconnection, scaling, auth complexity |

For live data, prefer SSE over WebSockets unless you genuinely need client→server streaming — it
is plain HTTP, reconnects for free, and survives proxies.

## Auth, from the front end's perspective

- **httpOnly, Secure, SameSite cookies** for session tokens. A JWT in `localStorage` is readable
  by any XSS and is the most common avoidable auth vulnerability in SPAs.
- Check auth server-side on every protected route. Client-side redirects are UX, not security.
- Refresh tokens rotate; handle the refresh race so ten parallel 401s do not trigger ten
  refreshes.
- Design the *expired session* experience: preserve what the user typed, re-authenticate, and
  return them to exactly where they were. Losing a half-written form to a silent token expiry is
  a real and common failure.
- CSRF protection on cookie-authenticated mutations (SameSite=Lax plus a token for cross-site
  cases).

## Security touching the UI

- Never `innerHTML` / `dangerouslySetInnerHTML` with user content. Sanitize with DOMPurify if you
  must render HTML.
- A Content-Security-Policy with nonces, and no `unsafe-inline`.
- `rel="noopener noreferrer"` on `target="_blank"`.
- Validate uploads server-side by content, not by extension; cap size; strip EXIF.
- Do not put secrets in client bundles. Anything prefixed `NEXT_PUBLIC_`/`VITE_`/`PUBLIC_` is
  public, and people forget this constantly.

## Tooling

- **Vite 8** — Rolldown is now the single default bundler for dev and build (a large speedup),
  and Oxc replaced Babel for parsing and tree-shaking. Requires Node 20.19+/22.12+.
- **Biome 2.5** — one Rust binary replacing ESLint + Prettier for typical TS/JS/JSX/JSON work,
  including HTML a11y rules. Keep ESLint where you need deep type-aware rules or the long tail of
  framework plugins.
- **TypeScript** — `strict: true`, and prefer inference over annotation. Types on the boundaries
  (API responses, form schemas) pay for themselves; types on every local do not.
- **Testing** — Vitest for units, Playwright for end-to-end, `@axe-core/playwright` for
  accessibility in CI, and visual regression only where it will not be flaky.
