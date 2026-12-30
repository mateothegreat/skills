---
name: svelte5
description: Component-level implementation for plain Svelte and for SvelteKit components. Covers bindings, element attachments and actions, transitions, list animation, and numeric motion with Svelte 5 runes.
---

# Svelte 5 component implementation

Component-level implementation for plain Svelte and for SvelteKit components.

## Prerequisites

- You must learn the common rules and instructions at [../svelte-common/SKILL.md](../svelte-common/SKILL.md) before proceeding.

## Bindings

- `bind:value`, `bind:checked`, `bind:group` for form controls. Bind to `$state` variables or `$bindable` props.
- Parent-to-child two-way binding requires the child prop to be declared with `$bindable`.
- Child-to-parent notifications use callback props (`onselect`, `onchange`), not `createEventDispatcher`.

## Element lifecycle

- `{@attach fn}` attaches behavior to an element and returns a cleanup. Use it for new code on Svelte versions that support attachments.
- `use:action` still works and is the right choice for existing libraries that expose actions.
- Attachments and actions run on the client only. Browser APIs belong inside them, not at component top level.

```svelte
<script lang="ts">
 import { reveal } from '#lib/motion/reveal.js';
</script>

<h2 {@attach (node) => reveal(node, { once: false })}>Heading</h2>
```

## Dynamic elements

- `<svelte:element this={tag}>` for a tag that is chosen at runtime.
- `<svelte:head>` is covered in [svelte-common.md](svelte-common.md).

## Transitions

Use directives from `svelte/transition` for mount and unmount:

```svelte
<script lang="ts">
 import { fade, fly } from 'svelte/transition';
 let { open } = $props();
</script>

{#if open}
 <div in:fly={{ y: 16, duration: 300 }} out:fade={{ duration: 150 }}>Panel</div>
{/if}
```

- `transition:` runs both directions. `in:` and `out:` run one direction each.
- Add `|local` (`transition:fade|local`) so nested blocks do not animate when a parent toggles.
- Transitions run once per mount or unmount. They do not respond to scroll.

## List animation

`animate:flip` from `svelte/animate` animates reordering. It works only inside a keyed `{#each}`:

```svelte
{#each items as item (item.id)}
 <li animate:flip={{ duration: 250 }}>{item.label}</li>
{/each}
```

## Numeric motion

- `Tween` and `Spring` classes from `svelte/motion` animate numbers. Use them for values that drive styles, such as a progress value.
- Use `Spring` for interactive, physics-based motion and `Tween` for fixed-duration motion with an easing curve.

## Motion beyond Svelte

Scroll-linked, pinned, and route-level motion is in [framer-and-motion.md](framer-and-motion.md). Use CSS keyframes or Tailwind utilities for simple looping motion.
