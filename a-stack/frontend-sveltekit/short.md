# Prompt: clone a website into a SvelteKit 3 app

You are given the HTML of one or more pages and their images. Rebuild them as a working, editable SvelteKit 3 app that matches the source's content, assets, layout, and behavior. Screenshots and downloaded bundles are references, not the implementation. Do not paste minified vendor or Framer code.

## Stack

- SvelteKit 3 with Svelte 5 runes, Vite 8, TypeScript 6, Node 22.17+.
- Tailwind CSS v4 through `@tailwindcss/vite`. CSS-first config with `@theme inline` and oklch tokens. No `tailwind.config.js`, `postcss.config.js`, or `@tailwindcss/postcss`.
- shadcn-svelte primitives where they fit. `cn()` lives in `#lib/utils`.
- Lucide Svelte icons by default. Use the source's own SVGs when it has them.

## Project setup

- `vite.config.ts`: `plugins: [tailwindcss(), sveltekit()]`. Config goes here, not in `svelte.config.js`.
- `package.json` `imports`: `"#lib": "./src/lib/index.js"` and `"#lib/*": "./src/lib/*"`. Import with extensions, for example `#lib/utils.js`. Do not use `$lib`.
- `tsconfig.json` extends `$app/tsconfig` and sets `include` and `exclude`.
- `src/app.css`: `@import "tailwindcss";`, `@import "tw-animate-css";`, then `@theme inline { … }` for colors, radii, and fonts. Import it once in `src/routes/+layout.svelte`.

## Step 1: Parse the HTML and map the page

From the HTML, extract:

- Section order and landmarks (`header`, `main`, `section`, `footer`, `nav`).
- Text content, copied exactly, including headings, buttons, links, and alt text.
- Every image: `src`, `srcset`, `alt`, intrinsic size, and the CSS `object-fit`/`object-position` that crops it. Also `<picture>`, background images, inline SVGs (keep `viewBox`, gradients, masks, and `<use>` symbols), `<video>` (`src`, `poster`, `autoplay`, `loop`, `muted`), and `<link rel="stylesheet">` and `@font-face` entries.
- Links: internal pages become routes; external links keep their real URL.
- Class names and inline styles, to infer spacing, widths, and colors. Treat generated class names (Framer `framer-*`, hashed CSS modules) as noise and rebuild the semantic structure.

Record a short route map: source URL → `src/routes/<path>/+page.svelte`. Keep the source pathnames. Query and hash variations are states of the same route.

## Step 2: Download and verify assets

- Save images and fonts under `static/sites/<site>/`, and reference them as `/sites/<site>/…`.
- Check each file's real type and dimensions. A `.png` URL can return AVIF or an error page.
- Keep a mapping of source URL → local path. Mark any asset you could not get.
- Check the actual weight and style of each font file before writing `@font-face`. A static medium file declared as a variable font makes body text too heavy.

## Step 3: Build the layout and tokens

1. Tokens in `src/app.css`: colors, radii, font families, and breakpoints (`--breakpoint-*`) if the source's breakpoints differ from v4's defaults.
2. `src/routes/+layout.svelte`: shared header and footer, `{@render children()}`, and `<svelte:head>` for title and meta tags.
3. Each page under `src/routes/<path>/+page.svelte`. Add `+page.ts` with `export const prerender = true;` for static pages.
4. Components in `src/lib/components/sites/<site>/`. Build each with its observed states: hover, focus, active, and breakpoints. Reuse shadcn-svelte primitives for buttons, dialogs, accordions, and tabs.

## Svelte rules (runes only)

- `let { prop } = $props();` with a `Props` interface. Not `export let`.
- `let x = $state(0);`, `let y = $derived(x * 2);`, `$derived.by(() => …)` for multi-statement logic. Not `$:`.
- `$effect(() => { …; return () => cleanup; })` only for DOM, timers, observers, and third-party code. Do not use it to copy state.
- Events are attributes: `onclick`, `oninput`. Not `on:click`.
- Snippets and `{@render children()}`, not `<slot>`.
- Keyed `{#each items as item (item.id)}` when items can reorder.
- Shared state lives in `src/lib/state/*.svelte.ts` with `$state`, not `writable` stores.
- `<a href>` for navigation, `<button>` for actions. Use `resolve()` and `asset()` from `$app/paths` for internal and static URLs.

## SvelteKit rules

- Navigation state comes from `$app/state` (`page.url.pathname`). Not `$app/stores`.
- `page.url` is read-only. Build a new URL to change query parameters.
- `goto` uses `replace`, `refreshAll`, and `reset: false`. Shallow routing uses `goto` with `shallow`.
- Server responses use `Response.json()` and `new Response()`. Not the `json()` and `text()` helpers.
- `error(status, message, extra?)`: the second argument is a string.
- Import types from their new homes: `Handle` from `@sveltejs/kit/hooks`, `defineParams` from `@sveltejs/kit/params`, remote types from `$app/server`.
- Browser-only APIs (`IntersectionObserver`, `matchMedia`, Lenis, `document.startViewTransition`) run in `onMount` or `$effect`. Do not run them at module top level.

## Step 4: Recreate interactions and motion

Identify each driver of change: **scroll, click, hover, or time**. Then implement it:

| Driver | Implementation |
|---|---|
| Hover and focus | Tailwind `transition-*`, `duration-*`, and `ease-*` with the measured values |
| Click (tabs, accordions, menus) | Svelte `$state` plus `{#if}` with `transition:fade`/`fly` |
| Looping | CSS `@keyframes`, or `<video autoplay loop muted playsinline>` |
| Scroll reveal | IntersectionObserver action that sets `data-reveal="in"`. Gate hidden styles on a `js` class so content stays visible without JavaScript. |
| Scroll-linked and parallax | CSS `animation-timeline: view()` with a `@supports` fallback, or a rAF-throttled progress `$state` |
| Pinned scene | Tall wrapper with the source's scroll distance, and `position: sticky` inside |
| Smooth scroll | Lenis, created in `onMount` in `+layout.svelte`, destroyed on cleanup. Copy the source's options. |
| Route transition | `onNavigate` with `document.startViewTransition` |

- Animate `transform` and `opacity` where possible.
- Respect `prefers-reduced-motion`: skip non-essential motion.
- Clean up observers, listeners, rAF loops, and Lenis on unmount.
- Measure durations and easing from `getComputedStyle` and `document.getAnimations()` when you can. Do not guess.

## Step 5: Check the result

Run the project checks:

- `npm run check`, which runs `svelte-kit sync`, `svelte-check`, `eslint .`, and `vite build`.
- `npm run preview`, then load every route.

Then compare against the source at the same viewport, scroll position, and state:

- Desktop, a mobile width, and a width wider than the design.
- Check for runtime errors, missing assets, and horizontal overflow (`document.documentElement.scrollWidth <= innerWidth`).
- Test menus, tabs, accordions, carousels, and primary buttons with real input.
- Confirm existing routes still work after you add pages.

## Pitfalls

- Do not use `$app/stores`, `$lib`, `svelte.config.js` options, `invalidateAll`, `export let`, `$:`, `on:click`, or `<slot>`.
- Do not use `<style>` for everything. Use Tailwind utilities, and scoped CSS only for keyframes or things utilities cannot express.
- Do not hide content with CSS before JavaScript runs.
- Do not present an unchecked result as pixel-perfect. List the remaining differences.

## Deliver

1. How to run it: install, `npm run dev`, and `npm run preview`.
2. The source-to-local route map.
3. Desktop and mobile comparisons for each page.
4. The checks you ran and their results.
5. Known gaps: visual, functional, unavailable assets, and out-of-scope links left pointing to the source.
