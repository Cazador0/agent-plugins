# Reverse-engineering interfaces

How to take apart a web app, a website, or a desktop application and produce a spec faithful
enough to rebuild from.

The discipline: **work top-down through layers and resist jumping to CSS.** The reason an
interface works is usually two layers above the styling. A pixel-accurate clone of a screen
whose information architecture you did not understand will fall apart the moment real data or a
second screen arrives.

## Contents
- [Scope and ethics](#scope-and-ethics)
- [The seven layers](#the-seven-layers)
- [Web: capture](#web-capture)
- [Web: extracting the token system](#web-extracting-the-token-system)
- [Web: stack fingerprinting](#web-stack-fingerprinting)
- [Desktop applications](#desktop-applications)
- [From screenshot only](#from-screenshot-only)
- [Deliverable format](#deliverable-format)

## Scope and ethics

Legitimate: learning how something works, interoperating with it, migrating off it, documenting
your own product, rebuilding a pattern in your own design language, competitive analysis, or
recreating a UI you have rights to.

Not legitimate: copying proprietary assets (logos, icon sets, photography, licensed fonts,
marketing copy), reproducing trade dress closely enough that users could mistake the result for
the original, circumventing technical protection measures, or violating a terms-of-service you
are bound by. Also: do not build a pixel-perfect clone of a login page — that is a phishing
artifact regardless of intent.

When a request crosses the line, say which part does, and offer the version that does not:
"I'll spec the interaction model and layout system, and build it with your tokens and your icon
set rather than reproducing theirs."

## The seven layers

| Layer | Question | Output |
|---|---|---|
| 0. Capture | What does it actually look and behave like? | Screenshots at 3 widths, interaction recordings, DOM/computed styles |
| 1. Information architecture | What objects exist and how do they relate? | Object model + nav map + URL structure |
| 2. Layout system | How is space organized? | Container widths, grid, breakpoints, density tier |
| 3. Tokens | What are the underlying scales? | Type ramp, space ramp, color roles, radii, shadows |
| 4. Components | What repeats? | Inventory with variants and states |
| 5. Interaction & motion | What happens on input? | Durations, easings, optimistic vs blocking, error surfacing |
| 6. Stack | How is it built? | Framework, styling, component lib, data layer |
| 7. Rebuild & diff | Does it match? | Reconstruction + side-by-side comparison |

You rarely need all seven. Match depth to purpose: "why does their table feel faster than ours"
is layers 2 and 5; "rebuild this dashboard" is all of them.

## Web: capture

If browser tools are available in the session, use them — computed styles beat eyeballing every
time.

Screenshot at **375, 768, 1440**, plus full-page. Capture interaction states: hover, focus,
open menu, open modal, loading, empty, error, validation failure.

High-yield DevTools console snippets:

```js
// Every custom property in scope — the fastest path to their token system
[...document.styleSheets].flatMap(s => { try { return [...s.cssRules] } catch { return [] } })
  .filter(r => r.style)
  .flatMap(r => [...r.style].filter(p => p.startsWith('--')).map(p => [p, r.style.getPropertyValue(p).trim()]))
  .reduce((a,[k,v]) => (a[k] ??= v, a), {});

// Distinct font sizes actually in use, with counts -> reveals the type ramp
Object.entries([...document.querySelectorAll('*')]
  .map(e => getComputedStyle(e).fontSize)
  .reduce((a,v)=>(a[v]=(a[v]||0)+1,a),{}))
  .sort((a,b)=>parseFloat(a[0])-parseFloat(b[0]));

// Same trick for colors, spacing, radii, shadows
const tally = prop => Object.entries([...document.querySelectorAll('*')]
  .map(e => getComputedStyle(e)[prop])
  .reduce((a,v)=>(a[v]=(a[v]||0)+1,a),{})).sort((a,b)=>b[1]-a[1]).slice(0,25);
tally('color'); tally('backgroundColor'); tally('borderRadius'); tally('boxShadow'); tally('gap');

// Breakpoints declared in their CSS
[...document.styleSheets].flatMap(s => { try { return [...s.cssRules] } catch { return [] } })
  .filter(r => r.type === 4).map(r => r.conditionText).filter((v,i,a)=>a.indexOf(v)===i);

// Fonts loaded
[...document.fonts].map(f => `${f.family} ${f.weight} ${f.style}`);

// Animation/transition timings in use
tally('transitionDuration'); tally('transitionTimingFunction');
```

Also check: the Network tab for the data-fetch pattern (REST/GraphQL/RSC payloads/websockets),
the Elements tree for class-name style (utility classes vs BEM vs hashed CSS modules vs
styled-components), and Performance for what actually happens on interaction.

## Web: extracting the token system

The raw value dump is *not* the system. The job is to find the ramp underneath it.

1. Tally each property and sort by frequency. The top 5–10 values are the system; the long tail
   is drift and one-offs.
2. Check the ratio between adjacent type sizes — 1.2, 1.25, and 1.333 are the usual suspects.
3. Check whether spacing values are multiples of 4 or 8.
4. Convert colors to OKLCH and sort by lightness. A designed palette will show even lightness
   steps; you will see the ramp immediately.
5. Assign **roles** to the colors by where they are used (page bg, card bg, border, body text,
   muted text, primary action), not by their names.
6. Note what they *did not* do — no shadows at all, or no borders at all, is a deliberate
   elevation choice and is part of the spec.

Report the inferred ramp with a note where the original drifts from it. That is more useful than
a literal transcription, because the ramp is what you build from.

## Web: stack fingerprinting

| Evidence | Likely stack |
|---|---|
| `__next_f` / `self.__next_f.push` / `/_next/static/` | Next.js (App Router if RSC payload present) |
| `<div id="__next">` and `__NEXT_DATA__` script | Next.js Pages Router (older) |
| `data-reactroot`, `react-` DevTools hook | React |
| `__NUXT__` global, `/_nuxt/` assets | Nuxt |
| `data-v-` attributes on elements | Vue with scoped SFC styles |
| `data-svelte-h`, `__sveltekit_` | SvelteKit |
| `ng-version` attribute on root, `_ngcontent-` attributes | Angular |
| `_$HY` hydration global | SolidStart |
| `q:container`, `q:id` attributes | Qwik |
| `astro-island` custom elements | Astro with islands |
| Utility classes: `flex items-center gap-2 rounded-lg` | Tailwind |
| `@theme` / `--tw-` custom properties, no config file | Tailwind v4 |
| `data-radix-*`, `data-state="open"`, `data-side` | Radix or shadcn/ui |
| `data-base-ui-*` | Base UI (shadcn's default primitive since mid-2026) |
| `data-rac`, `react-aria-` ids | React Aria Components |
| `css-1a2b3c` class names | Emotion / styled-components |
| Hashed `styles_button__x7f2a` | CSS Modules |
| `<link rel="modulepreload">` clusters + `/assets/index-*.js` | Vite build |

Also useful: `document.querySelector('meta[name=generator]')`, the response headers
(`x-powered-by`, `server`, `x-vercel-id`, `cf-ray`), and the shape of the JSON in the Network tab.

## Desktop applications

First determine what kind of application it is, because it decides what tooling is available.

**Is it a web app in a wrapper?** Check for these:
- Electron: a `resources/app.asar` file in the install directory; `Electron` in the user-agent of
  its network calls; process names like `AppName Helper (Renderer)`; often a `chrome-devtools`
  port. Launch with `--remote-debugging-port=9222` or press the DevTools shortcut if not
  disabled — then it is a web app and everything above applies. `npx asar extract app.asar out/`
  reveals the whole front end.
- Tauri: a small binary (~5–15MB rather than 100MB+), a `WRY`/WebView2/WKWebView process, and
  Rust in the crash traces. Right-click → Inspect often works in dev builds; release builds
  usually disable it.
- Flutter desktop: a `flutter_windows.dll`/`libflutter` alongside the binary; everything renders
  to a single canvas, so nothing is inspectable via accessibility trees in the usual way.
- .NET MAUI / Blazor Hybrid: WebView2 + `.dll` files; inspectable via Edge DevTools attach.

**Native applications** are read differently — you cannot dump computed styles, so you use
accessibility trees plus platform design-system knowledge.

| Platform | Toolkit tells | Inspection tool |
|---|---|---|
| macOS | Cocoa/AppKit or SwiftUI; standard traffic lights, native sheet animation, SF Symbols | **Accessibility Inspector** (bundled with Xcode) — full element tree, roles, labels, frames |
| Windows | WinUI 3 / WPF / WinForms / Win32; Fluent acrylic, Mica, Segoe UI Variable | **Accessibility Insights for Windows**, **Inspect.exe** (Windows SDK), **Spy++** for Win32 handles |
| Linux | GTK4/libadwaita or Qt6; Adwaita vs Fusion styling | **Accerciser** (AT-SPI browser), `xprop`/`wmctrl` |
| Cross-platform | Qt (distinctive non-native widget metrics), Java Swing/JavaFX, Avalonia | Qt: `GammaRay`; Java: accessibility bridge |

What to extract from a native app:
1. **Window and layout structure** from the accessibility tree — hierarchy, roles, labels, and
   frame rectangles give you exact geometry.
2. **Platform HIG conformance** — is it following macOS HIG / Windows Fluent / GNOME HIG, or
   overriding it? Note every override; those are deliberate product decisions.
3. **Metrics from screenshots** — take a screenshot at known scale factor and measure. Toolkit
   defaults are strong priors: macOS 13pt system text and 22px toolbar items; Windows 14px Segoe
   UI body and 32px toolbar buttons; GNOME 15px Cantarell/Inter.
4. **Interaction model** — record video of the interactions, then step frame by frame to get
   durations. At 60fps, count frames: 12 frames ≈ 200ms.
5. **Resources** — icon and image assets can often be enumerated (`.icns`/`Assets.car` on macOS
   via `assetutil`, PE resources on Windows via Resource Hacker) for *analysis*. Extracting them
   for analysis is different from shipping them; do not ship them.
6. **Keyboard map** — walk the menus and record every accelerator. On a desktop app the shortcut
   set is a large part of the UX and is the thing most often lost in a web reimplementation.

**Translating desktop to web** is where most of this work ends up. The recurring gaps: menu bars
(become a top nav plus a command palette), multi-window (becomes tabs, panels, or actual popout
windows via `window.open`), right-click context menus (need explicit implementation and a
keyboard equivalent), keyboard accelerators (must not collide with browser shortcuts — avoid
⌘W/⌘T/⌘N/⌘L), local file access (File System Access API where available, upload elsewhere),
native scroll and drag physics, and offline state.

## From screenshot only

When all you have is an image:

1. **Establish scale.** Find a known element — a 16px icon, a body line of text, a standard
   40px input — and derive the pixel ratio from it. Everything else measures against that.
2. **Measure the grid.** Container width, gutter, column count, and the repeating gap. The gap
   is usually the most reliable read on their space scale.
3. **Sample colors** from flat regions, convert to OKLCH, and look for even lightness steps.
   Beware of screenshots with compression artifacts or a display profile applied — sample the
   center of a large flat area.
4. **Identify the type ramp** by measuring cap heights and comparing ratios rather than trusting
   absolute pixel reads.
5. **Name the font family** by looking at the distinguishing glyphs — the `g` (single vs double
   storey), the `a`, the `R` leg, the terminal cuts, and the digit `1`. Inter, Geist, SF, Segoe,
   Roboto, and Helvetica are all distinguishable at a glance once you know where to look.
6. **State the confidence.** Say which values are measured and which are inferred. A spec that
   silently guesses is worse than one that flags uncertainty.

## Deliverable format

Structure the output like this, cut down to whatever the purpose actually needs:

```
## What this interface is for
One paragraph: the user, the job, the primary object.

## Information architecture
Object model, navigation model, URL/screen map.

## Layout system
Container, grid, breakpoints, density tier.

## Design tokens
Type ramp / space ramp / color roles (in OKLCH) / radii / shadows / motion.
Note where the original drifts from its own system.

## Component inventory
Per component: anatomy, variants, states, dimensions.

## Interaction model
Per key interaction: trigger, feedback, duration, easing, optimistic or blocking,
error handling, keyboard equivalent.

## Stack
Framework, styling approach, component library, data-fetch pattern — with the evidence.

## Notable decisions
What they did that is unusual, and the likely reason.

## What I'd do differently
The parts that are worth copying vs the parts that are legacy or a mistake.

## Confidence
Which claims are measured, which are inferred.
```

That last section — measured vs inferred — is what makes the document trustworthy enough to
build from.
