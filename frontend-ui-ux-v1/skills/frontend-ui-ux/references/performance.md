# Front-end performance (August 2026)

Performance is a UX property, not an engineering vanity metric. The thresholds below are the ones
users actually feel.

## Core Web Vitals

Three metrics, measured at the **75th percentile** of real users. INP replaced FID in 2024 and is
still the responsiveness metric; no fourth vital has been promoted.

| Metric | Good | Poor | Measures |
|---|---|---|---|
| **LCP** | ≤ 2.5s | > 4.0s | When the largest content element renders |
| **INP** | ≤ 200ms | > 500ms | Worst interaction latency across the visit |
| **CLS** | ≤ 0.1 | > 0.25 | Unexpected layout movement |

Lab tools (Lighthouse 13.4.x, in Chrome DevTools and PageSpeed Insights) approximate; field data
comes from CrUX and is what actually counts. A perfect Lighthouse score with bad field data means
your synthetic conditions do not match your users.

## LCP

The LCP element is almost always a hero image, a heading, or a large text block. Find it in the
Performance panel before optimizing anything.

- **Preload the LCP image** and give it `fetchpriority="high"`. Never `loading="lazy"` on it —
  that is the single most common self-inflicted LCP regression.
- Serve AVIF/WebP with `srcset` and `sizes`. Correct `sizes` matters more than format.
- Eliminate render-blocking resources: inline critical CSS, defer the rest, `defer` or `type=module`
  on scripts.
- Fonts: self-host, subset, `font-display: swap`, `<link rel="preload" as="font" crossorigin>`,
  and a metric-matched fallback via `size-adjust`/`ascent-override` so the swap causes no shift.
- Server response time is often the real problem. TTFB above ~800ms caps LCP no matter what you
  do on the client. Cache, stream, and move work off the critical path.
- Streaming SSR with Suspense lets the shell paint before slow data resolves.

## INP

INP measures the worst interaction in the session, so a single bad handler ruins the score.

- **Break up long tasks.** Anything over 50ms blocks input. `await scheduler.yield()` (or
  `setTimeout(0)`) between chunks of work.
- Do the visual response first, the expensive work after. Paint the pressed state, then compute.
- `startTransition` / `useDeferredValue` in React (and equivalents elsewhere) to keep typing
  responsive while a heavy list re-renders.
- Debounce expensive work, but **never** debounce the visual feedback — the input should update
  immediately even if the search does not.
- Virtualize long lists. Rendering 5,000 rows is an INP problem before it is a memory problem.
- Move genuinely heavy computation to a Web Worker.
- Watch third-party scripts: analytics, chat widgets, and tag managers are frequently the largest
  contributors to INP and are usually the easiest thing to defer.
- `content-visibility: auto` with `contain-intrinsic-size` skips rendering work for offscreen
  sections.

## CLS

Almost entirely preventable:

- `width`/`height` or `aspect-ratio` on every image, video, iframe, and ad slot.
- Reserve space for anything async — banners, consent bars, lazily-loaded widgets.
- Never insert content above existing content after load.
- Font swaps: metric-matched fallback, as above.
- Animate `transform`, never `top`/`left`/`height`.
- Skeletons must match the final layout's dimensions, or they cause the shift they exist to
  prevent.

## Bundle

- **Measure first.** `vite-bundle-visualizer`, `@next/bundle-analyzer`, or `npx source-map-explorer`.
  Optimizing without a treemap is guessing.
- Route-level code splitting is the highest-value split. Then lazy-load heavy leaves: rich text
  editors, charts, maps, PDF viewers, date pickers.
- Common weight offenders and their fixes: moment → `Intl.DateTimeFormat` or `date-fns`; lodash →
  individual imports or native; icon barrel imports → per-icon imports; a full chart library for
  one sparkline → inline SVG.
- Check `bundlephobia` before adding a dependency, and check whether the platform already does it
  (`Intl` for dates/numbers/plurals/lists, `structuredClone`, `URLSearchParams`, `AbortController`,
  `crypto.randomUUID`).
- Ship modern syntax. Transpiling to ES5 in 2026 inflates bundles for no living browser.

## Images and media

- Format: AVIF first, WebP fallback, JPEG last. AVIF is typically 30–50% smaller than WebP.
- Responsive: `srcset` + `sizes`, and get `sizes` right — a wrong `sizes` downloads a 2000px
  image for a 300px slot.
- `loading="lazy"` below the fold only; `decoding="async"`.
- Always dimensions or `aspect-ratio`.
- A blur-up placeholder (a ~20-byte base64 LQIP) is better than a grey box for large images.
- SVG for icons and diagrams; inline it when you need to style it with `currentColor`.
- Video: `preload="metadata"`, a `poster`, and never autoplay with sound.

## Network

- HTTP/2 or 3, Brotli compression, a CDN with a sane cache policy.
- Immutable hashed assets: `Cache-Control: public, max-age=31536000, immutable`.
- `<link rel="preconnect">` for the origins on the critical path, `dns-prefetch` for the rest.
- Prefetch likely next routes on hover or viewport entry — a navigation that feels instant is
  usually just a prefetch.
- Service worker for offline and repeat-visit speed, if the product warrants it.

## Runtime rendering cost

- Avoid layout thrash: batch reads then writes, or use `requestAnimationFrame`.
- `ResizeObserver`/`IntersectionObserver` instead of scroll and resize handlers.
- `will-change` sparingly and temporarily — a permanent `will-change` wastes memory on every
  layer.
- `contain: layout style paint` on independent widgets bounds the work the browser must redo.
- Passive listeners for scroll and touch.

## Measuring

1. **Field first.** CrUX / PageSpeed Insights / your RUM. Real users on real devices.
2. **Lab for diagnosis.** Lighthouse, and the DevTools Performance panel with 4× CPU throttling
   and Slow 4G — desktop-on-fiber numbers hide almost everything.
3. **Budget and enforce.** Set a bundle-size budget and fail CI on regression; performance decays
   by a hundred small commits, not one big one.
4. Test on an actual mid-range Android device once. It reorders your priorities faster than any
   report.
