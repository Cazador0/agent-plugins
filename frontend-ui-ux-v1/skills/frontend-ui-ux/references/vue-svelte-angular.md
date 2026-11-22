# Vue, Svelte, Angular, Solid, Astro, Qwik (verified August 2026)

Check the project's `package.json` before writing anything. Each of these frameworks has had a
paradigm shift recently, and mixing the old and new idiom is worse than consistently using
either one.

## Current versions

| Framework | Stable | Notes |
|---|---|---|
| Vue | 3.5.x | 3.6 is **RC only** — Vapor Mode rides in 3.6 and is incomplete |
| Nuxt | 4.5.x | No Nuxt 5 |
| Svelte | 5.56.x | **No Svelte 6.** Runes are the idiom |
| SvelteKit | 2.70.x | SvelteKit 3 is in public preview |
| Angular | 22.1.x | Zoneless default since v21; OnPush default since v22; Signal Forms stable in v22 |
| Solid | 1.9.x | Solid 2.0 at RC |
| Astro | 7.2.x | Rust compiler, Vite 8 |
| Qwik | 1.20 stable / 2.0 beta | v2 moved scope to `@qwik.dev/core` |
| Vite | 8.2.x | Rolldown is the single default bundler; Oxc replaced Babel in the React plugin |

## Vue 3

Composition API with `<script setup>` is the idiom. Options API still works and is not going
away, but do not mix them in one component.

```vue
<script setup lang="ts">
import { ref, computed, watchEffect } from 'vue'

const query = defineModel<string>()          // stable since 3.4 — two-way binding without emits
const { items } = defineProps<{ items: Item[] }>()
const selected = ref<Item | null>(null)
const filtered = computed(() =>
  items.filter(i => i.name.toLowerCase().includes((query.value ?? '').toLowerCase())))
</script>
```

Points that matter in practice:
- `ref` for everything; `reactive` loses reactivity on destructure and is worth avoiding as a
  default.
- `computed` over `watch` — a watcher that only derives a value is a bug waiting to happen.
- `<script setup>` gives compile-time props/emits typing; use it.
- Scoped styles (`<style scoped>`) add `data-v-*` attributes and are the reason Vue apps are easy
  to fingerprint.
- **Vapor Mode** (3.6, opt-in, per-component `<script setup vapor>`) compiles away the virtual
  DOM. It is RC and has real gaps — no Options API, no `getCurrentInstance()`, no `v-memo`,
  different custom-directive interface. Do not put it in production work without flagging that.
- UI libraries: **Reka UI** (the Radix port, and what shadcn-vue builds on), **PrimeVue**,
  **Nuxt UI**, **Vuetify** for Material.
- State: Pinia. Server data: `useFetch`/`useAsyncData` in Nuxt, or TanStack Query.

## Svelte 5

Runes replaced the `let`-is-reactive magic. This is the single biggest thing to get right —
Svelte 4 idioms in a Svelte 5 file will not react.

```svelte
<script lang="ts">
  let { items, onSelect }: { items: Item[], onSelect: (i: Item) => void } = $props();
  let query = $state('');
  let selected = $state<Item | null>(null);
  let filtered = $derived(items.filter(i => i.name.includes(query)));

  $effect(() => {
    // side effects only — never assign derived values here
    document.title = `${filtered.length} results`;
  });
</script>
```

- `$state` for mutable state, `$derived` for computed, `$effect` for side effects **only**,
  `$props` for props, `$bindable` for two-way binding.
- The Svelte 4 patterns `export let`, `$:`, and store `$` auto-subscription are legacy. `$:`
  especially — it silently means something different now.
- Deep reactivity works on plain objects and arrays via proxies; no more reassign-to-trigger.
- Snippets (`{#snippet}` / `{@render}`) replaced slots.
- SvelteKit: file-based routing, `load` functions running on server and client, form actions with
  progressive enhancement (`use:enhance`), and remote functions (stable in 2.x) for typed
  server calls. SvelteKit 3 preview adds shallow routing via `goto({state})`.

## Angular 22

Angular changed a great deal in v20–v22; anything written for v16 will look wrong.

- **Standalone components are the default.** NgModules still work but new code should not use them.
- **Signals** are the reactivity model: `signal()`, `computed()`, `effect()`, `linkedSignal()`,
  and `input()`/`output()`/`model()` replacing the decorators.
- **Zoneless is the default as of v21** — `zone.js` is out of new apps.
- **OnPush is the default change-detection strategy in v22** (the old default was renamed
  "Eager").
- **Built-in control flow**: `@if`, `@for` (with a required `track`), `@switch`, `@defer`.
  `*ngIf`/`*ngFor` are legacy. v22 adds spread/rest, multi-case `@switch`, and exhaustive `never`
  checks.
- **Signal Forms are stable in v22**, with Material and ARIA support — the recommended path for
  new forms over reactive forms.
- **Resource APIs** stabilized in v22: `resource()`, `rxResource()`, `httpResource()` for async
  data as signals.
- Requires TypeScript 6; Node 20 dropped; webpack builders deprecated in favor of esbuild/Vite.

```ts
@Component({
  selector: 'app-list',
  template: `
    @if (loading()) { <app-skeleton /> }
    @else if (items().length) {
      <ul>@for (item of items(); track item.id) { <li>{{ item.name }}</li> }</ul>
    } @else { <app-empty (create)="onCreate()" /> }
  `,
})
export class ListComponent {
  items = input.required<Item[]>();
  loading = signal(false);
  count = computed(() => this.items().length);
}
```

UI: **Angular Material** (now signal-aware), **PrimeNG**, **Spartan** for a shadcn-flavored stack.

## Solid

Fine-grained reactivity with no virtual DOM; JSX that looks like React but is not — components
run **once**, and the reactive graph does the updating.

```jsx
const [query, setQuery] = createSignal('');
const filtered = createMemo(() => items().filter(i => i.name.includes(query())));
// <For each={filtered()}>{item => <Row item={item} />}</For>
```

Never destructure props (it breaks the getters), use `<For>` and `<Show>` instead of `.map()` and
`&&`, and remember that anything outside a tracking scope will not update. Kobalte is the Radix
equivalent. Solid 2.0 is at RC — check before adopting.

## Astro

Content-first. Ship zero JS by default, hydrate islands where interaction is needed.

- Directives: `client:load` (immediately), `client:idle`, `client:visible` (best default for
  below-the-fold widgets), `client:media`, `client:only`.
- Mix framework components freely — React in one island, Svelte in another.
- Content Collections give typed frontmatter and are the reason to pick Astro for docs, blogs,
  and marketing.
- View Transitions API integration for cross-page animation.
- The failure mode is islands everywhere, which recreates a SPA with worse ergonomics. If more
  than about a third of the page is interactive, Astro is the wrong tool.

## Qwik

Resumability rather than hydration — serializes execution state into HTML and resumes on
interaction, so time-to-interactive stays roughly flat as the app grows. `$` suffixes mark lazy
boundaries. v2 is in beta under the `@qwik.dev/core` scope; the ecosystem is small. Choose it
when the constraint is genuinely first-interaction latency on large pages.

## Choosing a framework

| Situation | Pick |
|---|---|
| Team already knows one | That one. Framework choice is rarely the bottleneck |
| Content site, blog, docs, marketing | **Astro** |
| Full-stack app, largest ecosystem and hiring pool | **Next.js** |
| Full-stack app, smallest bundle, best DX | **SvelteKit** |
| Enterprise, large team, opinionated structure, long support horizon | **Angular** |
| Gentle learning curve, strong docs, good defaults | **Vue + Nuxt** |
| Maximum runtime performance, small team, comfortable with sharp edges | **Solid** |
| A widget embedded in someone else's page | **Web components** or Preact — no framework runtime to impose |
| Genuinely simple site | **No framework.** See `vanilla-css.md` |

The honest version: for most projects the framework matters far less than whether the team sets
up a token system, handles the state matrix, and tests with a keyboard. Do not spend a week on
this decision.
