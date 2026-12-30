# Svelte 5 rules shared by Svelte and SvelteKit

Applies to every `.svelte` and `.svelte.ts` file in the project, whether it is a plain Svelte component or a SvelteKit route.

## Syntax contract (runes only)

Write Svelte 5 runes syntax. Do not use Svelte 4 syntax:

| Do not use                                                           | Use instead                                        |
| -------------------------------------------------------------------- | -------------------------------------------------- |
| `export let prop`                                                    | `let { prop } = $props();`                         |
| `$: doubled = count * 2`                                             | `let doubled = $derived(count * 2);`               |
| `$: { sideEffect() }`                                                | `$effect(() => { sideEffect(); });`                |
| `on:click={fn}`                                                      | `onclick={fn}`                                     |
| `<slot>`, `$$slots`, `$$props`, `$$restProps`                        | snippets (`{@render children()}`), `$props()` rest |
| `createEventDispatcher()`                                            | callback props (`onselect`)                        |
| `writable()` / `readable()` / `derived()` stores for component state | `$state` in a `.svelte.ts` module                  |

## Runes

```svelte
<script lang="ts">
 import type { Snippet } from 'svelte';

 interface Props {
  title: string;
  open?: boolean;
  children: Snippet;
 }

 let { title, open = $bindable(false), children }: Props = $props();

 let count = $state(0);
 let doubled = $derived(count * 2);
 let label = $derived.by(() => (open ? 'Close' : 'Open'));

 $effect(() => {
  document.title = `${title} (${count})`;
  return () => {
   /* cleanup */
  };
 });
</script>
```

- `$state` holds local reactive values. Use `$state.raw` for large objects that you replace rather than mutate.
- `$derived` is for pure computation. `$derived.by` is for multi-statement bodies. Never assign state inside `$derived`.
- `$effect` is for side effects: DOM access, timers, observers, third-party libraries. Return a cleanup function. Do not use `$effect` to copy one state value into another; use `$derived`.
- `$bindable` makes a prop bindable (`bind:open` in the parent).
- `$props()` with a TypeScript `interface`. Give defaults in the destructuring.

## Template

```svelte
{#if open}
 <div class="panel">{@render children()}</div>
{:else}
 <button onclick={() => (open = true)}>Open</button>
{/if}

{#each items as item (item.id)}
 <li>{item.label}</li>
{:else}
 <li>No items</li>
{/each}

{#await promise}
 <p>Loading…</p>
{:then value}
 <p>{value}</p>
{/await}
```

- Events are attributes: `onclick`, `oninput`, `onkeydown`.
- Keyed `{#each}` whenever items can reorder or change: `(item.id)`.
- Render snippets with `{@render name()}`.
- Use `{@html}` only for trusted content.
- Use array or object `class` values, or `cn()` from `#lib/utils` for conditional Tailwind classes.

## Snippets

```svelte
<!-- Card.svelte -->
<script lang="ts">
 import type { Snippet } from 'svelte';
 let { header, children }: { header?: Snippet; children: Snippet } = $props();
</script>

<section>
 {#if header}{@render header()}{/if}
 {@render children()}
</section>

<!-- usage -->
<Card>
 {#snippet header()}<h3>Title</h3>{/snippet}
 <p>Body</p>
</Card>
```

## Shared state modules

Share state across components with a `.svelte.ts` module, not a `writable` store:

```ts
// src/lib/state/nav.svelte.ts
export const nav = $state({ open: false });
```

Mutate `nav.open` from any component. Do not reassign the exported binding.

## Document head

Use `<svelte:head>` for `<title>`, meta tags, and font preconnects. Do not use `document.title` for static head content.

## Checks

- `npx svelte-check --tsconfig ./tsconfig.json` catches rune misuse and type errors.
- `$inspect(value)` logs reactive values during debugging. Remove every `$inspect` and `console.log` before finishing.

## Pitfalls

- Do not use `$app/stores`, `svelte.config.js` options, `$lib` imports, or `invalidateAll` in new code. Use `$app/state`, `vite.config.ts` `sveltekit({...})`, `#lib/...`, and `refreshAll`.
- Do not use Svelte 4 syntax (`export let`, `$:`, `on:click`, `<slot>`). Use runes, `onclick`, and snippets.
- Do not use `<style>` for everything: Tailwind v4 utilities first, scoped CSS only when needed.
- Do not use `@tailwindcss/postcss`, `postcss.config.js`, or `tailwind.config.js`. Tailwind v4 uses the `@tailwindcss/vite` plugin and CSS config.

## Svelte MCP Tools

The Svelte MCP server (`svelte`) provides Svelte 5 and SvelteKit documentation and code analysis. Tools: `mcp__svelte__list_sections`, `mcp__svelte__get_documentation`, `mcp__svelte__svelte_autofixer`, `mcp__svelte__playground_link`.

1. **list-sections**: call FIRST for any Svelte/SvelteKit question. Analyze each section's `use_cases` and fetch ALL relevant ones with **get-documentation**.
2. **get-documentation**: fetch full content for the relevant sections. It is token-intensive, so try from own knowledge with the autofixer first.
3. **svelte-autofixer**: MUST be used whenever writing Svelte code before sending it to the user. Keep calling it until no issues or suggestions are returned. When passing a file path, it MUST be an absolute path (or pass the code directly).
4. **playground-link**: only after the user confirms they want a playground link, and NEVER if the code was written to files in the project.

## Testing

- Always start dev servers on a random port to prevent port collisions.

`
