---
name: tailwindcss4
description: Tailwind v4 is configured in CSS, through the Vite plugin. Covers setup, @theme tokens, oklch colors, v4 utility renames, variants, and verification for cloning sites.
---

# Tailwind CSS v4 for cloning

Tailwind v4 is configured in CSS, through the Vite plugin. Do not add `tailwind.config.js`, `postcss.config.js`, or `@tailwindcss/postcss` to SvelteKit projects.

## Setup

```bash
npm i -D tailwindcss @tailwindcss/vite
```

`vite.config.ts` (Tailwind plugin before `sveltekit()`):

```ts
import tailwindcss from "@tailwindcss/vite";
import { sveltekit } from "@sveltejs/kit/vite";
import { defineConfig } from "vite";

export default defineConfig({ plugins: [tailwindcss(), sveltekit()] });
```

`src/app.css`:

```css
@import "tailwindcss";
@import "tw-animate-css";

@custom-variant dark (&:where(.dark, .dark *));

:root {
  --background: oklch(0.145 0 0);
  --foreground: oklch(0.985 0 0);
  --radius: 0.625rem;
}

@theme inline {
  --color-background: var(--background);
  --color-foreground: var(--foreground);
  --radius-lg: var(--radius);
  --font-sans: "Inter", ui-sans-serif, system-ui, sans-serif;
}
```

Import `app.css` once in `src/routes/+layout.svelte`: `import '../app.css';`.

## Rules

- Design tokens go in `@theme` (or `@theme inline` when they reference other variables). Do not hard-code hex values in components when a token exists.
- Use `oklch()` values. Match measured colors from the source by converting computed `rgb()` values.
- Arbitrary values use brackets: `top-[117px]`, `grid-cols-[1fr_2fr]`, `bg-[url('/sites/x/hero.avif')]`. Prefer tokens when the value repeats.
- v4 renamed some utilities: `shadow` → `shadow-sm`, `shadow-sm` → `shadow-xs`, `rounded` → `rounded-sm`, `outline-none` → `outline-hidden`, `ring` default width is 1px. Check the v4 names before using a class.
- `bg-opacity-*`, `text-opacity-*` are removed; use `bg-black/50`.
- Variants: `dark:` uses the `dark` class via `@custom-variant` above. Container queries use `@container` and `@sm:` style variants.
- Use `tw-animate-css` for shadcn-svelte animations (`animate-in`, `fade-in-0`, `slide-in-from-top-2`).
- Use `cn()` from `#lib/utils` (clsx + tailwind-merge) for conditional classes.
- Scoped `<style>` is fine for `@keyframes` and selectors Tailwind cannot express. Keep it local to the component.

## Things to look out for

Ensure you are using shorthand like:

- Warning: The class top-[20rem] can be written as top-80
- Warning: The class h-[36rem] can be written as h-144
- Warning: The class top-[-10rem] can be written as -top-40

## Verification

- Load the page and compare computed styles (`getComputedStyle`) against the source for the key elements.
- Check breakpoints: v4 default breakpoints are `sm 40rem`, `md 48rem`, `lg 64rem`, `xl 80rem`, `2xl 96rem`. Compare against the source's own breakpoints and add `--breakpoint-*` tokens when they differ.
