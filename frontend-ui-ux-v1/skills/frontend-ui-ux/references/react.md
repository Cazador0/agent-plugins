# React ecosystem (verified August 2026)

Versions and status as of Aug 2026. Check `package.json` before assuming — the project in front
of you may be older, and writing React 19 idioms into a React 18 codebase is worse than writing
React 18 idioms.

## Current state

| Thing | Version | Notes |
|---|---|---|
| React | 19.2.x | 19.2 added `<Activity />`, `useEffectEvent`, partial pre-rendering |
| React Compiler | 1.0 stable (Oct 2025) | Build-time auto-memoization. Lint rules now live in `eslint-plugin-react-hooks` |
| Next.js | 16.3.x | Turbopack is the default bundler; App Router is the direction |
| Tailwind | 4.3.x | CSS-first `@theme`; `tailwind.config.js` is legacy |
| shadcn/ui | CLI v4 | **Base UI is the default primitive since July 2026**; Radix still first-class via `init -b radix` |
| Base UI | `@base-ui/react` 1.7.x | v1.0 stable Feb 2026. Note the scope move from `@base-ui-components/react` |
| Radix UI | `radix-ui` 1.6.x | Actively maintained, still a fine choice |
| React Aria Components | 1.20.x | Best-in-class a11y, more verbose |

## React 19 idioms

**`ref` is a plain prop.** `forwardRef` is soft-deprecated — function components receive `ref`
directly. Don't write new `forwardRef` code.

```jsx
function Input({ ref, ...props }) { return <input ref={ref} {...props} /> }
```

**Server-first by default in the App Router.** Components are Server Components unless marked
`'use client'`. Push `'use client'` to the leaves — a client boundary near the root pulls the
whole tree into the bundle. The common mistake is marking a page client because one button needs
`onClick`; extract the button instead.

**Actions replace most form state plumbing:**

```jsx
'use client'
import { useActionState } from 'react'

function Form({ action }) {
  const [state, formAction, pending] = useActionState(action, { error: null })
  return (
    <form action={formAction}>
      <input name="email" type="email" required autoComplete="email"
             aria-invalid={!!state.error} aria-describedby={state.error ? 'err' : undefined} />
      {state.error && <p id="err" role="alert">{state.error}</p>}
      <button disabled={pending}>{pending ? 'Saving…' : 'Save'}</button>
    </form>
  )
}
```

`useFormStatus` reads pending state from a parent form without prop drilling — useful for a
shared `<SubmitButton>`. `useOptimistic` gives you immediate feedback with automatic rollback.

**`use()`** unwraps promises and context, and can be called conditionally (unlike hooks). Pair it
with `<Suspense>` for streaming.

**React Compiler** means you can mostly stop writing `useMemo`/`useCallback`/`memo`. Enable it
and delete the manual memoization rather than layering both. Where it bails out, it tells you.

**`<Activity />`** (19.2) keeps a subtree mounted but hidden with state preserved — the right
answer for tabs where losing scroll position and form state on switch is unacceptable.

## Next.js 16 specifics

- **Turbopack is default** for dev and build; `--webpack` opts out.
- **Cache Components** (`cacheComponents: true`) replaced `experimental.ppr` and
  `experimental.dynamicIO`. Caching is now opt-in via `"use cache"`.
- `middleware.ts` was renamed **`proxy.ts`** and runs on the Node runtime.
- `params`, `searchParams`, `cookies()`, `headers()` are **async** — await them.
- `revalidateTag(tag, profile)` requires a cacheLife profile. `updateTag()` gives read-your-writes;
  `refresh()` re-renders from a Server Action.
- `next lint` was removed — use Biome or ESLint directly.
- Requires Node 20.9+, TypeScript 5.1+.

Rendering choice, briefly: static for content that changes rarely; streamed dynamic with Suspense
boundaries for personalized content; client-side fetching only for things that genuinely cannot
be server-rendered (live cursors, editors). Streaming with a good skeleton usually beats a
client fetch on both perceived and real speed.

## Tailwind v4

Configuration is CSS now:

```css
@import "tailwindcss";

@theme {
  --font-sans: "Geist", ui-sans-serif, system-ui, sans-serif;
  --color-accent: oklch(0.55 0.19 262);
  --color-surface: oklch(1 0 0);
  --radius-card: 0.75rem;
  --spacing: 0.25rem;      /* the base unit the numeric scale multiplies */
  --ease-out-quint: cubic-bezier(0.16, 1, 0.3, 1);
}
```

Every `@theme` entry becomes both a CSS variable and a utility (`bg-accent`, `rounded-card`,
`ease-out-quint`), which is what makes tokens and utilities the same system rather than two.

Working with Tailwind well:
- **Define tokens in `@theme` and use semantic utilities.** `bg-surface` survives a rebrand;
  `bg-white dark:bg-zinc-900` scattered across 60 files does not.
- Extract a component the moment the same class string appears three times. Long class strings
  are fine; *duplicated* long class strings are the problem.
- `cn()` = `clsx` + `tailwind-merge`, so a `className` prop can override internal classes
  predictably.
- `cva` for variant APIs.
- Use the `dark:` variant with a `@custom-variant` bound to a `data-theme` attribute so a manual
  toggle works, not just the OS setting.
- Arbitrary values (`w-[437px]`) are an escape hatch and a smell. More than a handful means the
  scale is wrong.
- Don't reach for `@apply`. It recreates the CSS-file indirection Tailwind exists to remove.

## Choosing a component layer

| Need | Use |
|---|---|
| Own the code, ship fast, customize freely | **shadcn/ui** — components copied into your repo, Base UI underneath by default |
| Unstyled primitives, you bring all the CSS | **Base UI** or **Radix** |
| Highest a11y fidelity, complex widgets, i18n | **React Aria Components** |
| Design system already exists in Figma | Build primitives on Base UI and generate tokens |
| Internal tool, speed over identity | **Mantine** or **MUI** — accept their design language |

Do not hand-roll a select, combobox, dialog, menu, tooltip, or date picker. The keyboard and
screen-reader behavior for those is genuinely hard (roving tabindex, `aria-activedescendant`,
focus return, typeahead, collision-aware positioning), and every from-scratch version gets some
of it wrong. Style a primitive instead.

## State: pick by scope

| Scope | Tool |
|---|---|
| One component | `useState` / `useReducer` |
| A subtree | Context — but only for low-frequency values; every consumer re-renders on change |
| Server data | **TanStack Query** or the framework's own loader/cache. Server data is a cache, not state |
| URL-worthy state (filters, tabs, page, sort) | **The URL.** `nuqs` in Next |
| Global client state | **Zustand** (simple) or **Jotai** (atomic) |
| Complex forms | **React Hook Form** + **Zod** |
| Complex state machines | **XState** when there are genuinely many states and transitions |

The two most common state mistakes: putting server data in a global store and hand-writing the
cache invalidation, and keeping filter/tab/page state in `useState` so the view cannot be shared
or restored. If the user would expect a refresh or a link to preserve it, it belongs in the URL.

## Performance in React specifically

- Enable the compiler; delete manual memoization.
- Virtualize lists over ~100 rows (`@tanstack/virtual`).
- Code-split at route boundaries, plus `lazy()` for heavy leaves like editors and charts.
- Stabilize keys — index keys corrupt state on reorder.
- `next/image` or an equivalent for `srcset`, modern formats, and reserved dimensions.
- `next/font` (or self-hosted with `size-adjust`) so a font swap causes no shift.
- Watch bundle weight from date libraries, icon barrel files, and chart libraries — import icons
  individually or from a tree-shakeable entry.
