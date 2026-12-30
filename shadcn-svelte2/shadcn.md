# shadcn-svelte: setup, components, and theme

**Before continuing ingest <https://www.shadcn-svelte.com/llms.txt> to understand the available components and instructions on how to operate and customize.**

Use shadcn-svelte for buttons, dialogs, menus, forms, tabs, accordions, and other primitives. The CLI copies component source into the project, so the code is yours to edit. Build on it; do not treat it as a locked dependency.

Target: SvelteKit 3, Svelte 5 runes, Tailwind CSS v4 via `@tailwindcss/vite`, TypeScript.

Read [`svelte-common.md`](svelte-common.md) for runes and template rules, and [`tailwind-v4.md`](tailwind-v4.md) for Tailwind setup. This file covers shadcn-svelte only.

---

## 1. Prerequisites

Check the project before running the CLI:

1. `package.json` has `"type": "module"`, and `svelte`, `@sveltejs/kit`, `tailwindcss`, and `@tailwindcss/vite` are installed.
2. `vite.config.ts` loads Tailwind before SvelteKit:

```ts
import tailwindcss from "@tailwindcss/vite";
import { sveltekit } from "@sveltejs/kit/vite";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [tailwindcss(), sveltekit()],
});
```

1. `package.json` declares the `#lib` alias. SvelteKit 3 no longer generates `$lib`:

```json
{
  "imports": {
    "#lib": "./src/lib/index.js",
    "#lib/*": "./src/lib/*"
  }
}
```

1. `tsconfig.json` extends `$app/tsconfig`:

```json
{
  "extends": "$app/tsconfig",
  "include": ["src", "test", "*"],
  "exclude": ["src/service-worker"]
}
```

If any of these are missing, fix them first. Do not add `svelte.config.js` aliases; SvelteKit 3 reads config from `vite.config.ts`.

## 2. Initialize shadcn-svelte

Run from the project root:

```bash
npx shadcn-svelte@latest init
```

The CLI asks for:

| Prompt                      | Value for this skill                                                                                                                                                                              |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Base color                  | Pick the neutral family closest to the source (`neutral`, `slate`, `stone`, or `zinc`). This **cannot be changed after init**, so choose carefully. Default to `neutral` and adjust tokens later. |
| Global CSS file             | `src/app.css` (the same file the template uses). The CLI overwrites it, so back up any existing tokens first.                                                                                     |
| Import alias for lib        | `#lib`                                                                                                                                                                                            |
| Import alias for components | `#lib/components`                                                                                                                                                                                 |
| Import alias for utils      | `#lib/utils`                                                                                                                                                                                      |
| Import alias for hooks      | `#lib/hooks`                                                                                                                                                                                      |
| Import alias for ui         | `#lib/components/ui`                                                                                                                                                                              |

The SvelteKit docs default to `$lib` aliases; this project uses `#lib`, because SvelteKit 3 does not generate `$lib`. The alias values must match the `imports` entry in `package.json`.

Check the result afterwards:

- `components.json` exists at the project root with `aliases` set to `#lib…` values.
- `src/lib/utils.ts` exists and exports `cn()` (clsx + tailwind-merge).
- `src/app.css` imports `tailwindcss`, `tw-animate-css`, and `shadcn-svelte/tailwind.css`, then declares the tokens.

If the CLI writes `$lib` imports or cannot resolve `#lib` aliases, edit `components.json` and the generated imports by hand so every import uses `#lib/...` with the file extension. Then run `npm run check` to confirm the aliases resolve.

### components.json

Keep the file minimal and correct. Example for this project:

```json
{
  "$schema": "https://shadcn-svelte.com/schema.json",
  "tailwind": {
    "css": "src/app.css",
    "baseColor": "neutral"
  },
  "aliases": {
    "lib": "#lib",
    "components": "#lib/components",
    "utils": "#lib/utils",
    "ui": "#lib/components/ui",
    "hooks": "#lib/hooks"
  },
  "typescript": true,
  "registry": "https://shadcn-svelte.com/registry"
}
```

- `tailwind.css` must point at the file that imports Tailwind.
- `typescript: true` for `.ts` output. Use `{ "config": "path" }` only for a non-default tsconfig.
- Pin `registry` to a fork or preview URL only when the user asks for one.

## 3. Download components

### Add components

```bash
npx shadcn-svelte@latest add button
npx shadcn-svelte@latest add button card dialog tabs accordion
```

Each `add` copies the component into `src/lib/components/ui/<name>/` and installs any Bits UI dependency. Check the CLI help before using less common flags:

```bash
npx shadcn-svelte@latest add --help
```

### Import and use

```svelte
<script lang="ts">
 import { Button } from '#lib/components/ui/button';
</script>

<Button variant="outline">Click me</Button>
```

- Always include the `index.js` extension in `#lib` imports.
- Import each component from its own folder, not from a barrel file you invent.

### Pick components for the source

Before adding, map the source's controls to shadcn-svelte primitives:

| Source element                 | Primitive                                                           |
| ------------------------------ | ------------------------------------------------------------------- |
| Primary/secondary/ghost button | `button`                                                            |
| Modal or popup                 | `dialog`, `alert-dialog`, `sheet`                                   |
| Tabs                           | `tabs`                                                              |
| Accordion or FAQ               | `accordion`                                                         |
| Dropdown or menu               | `dropdown-menu`, `context-menu`                                     |
| Input, select, checkbox        | `input`, `select`, `checkbox`, `label`                              |
| Card or panel                  | `card`                                                              |
| Badge or pill                  | `badge`                                                             |
| Carousel                       | none; build with CSS scroll snap, or add a carousel-style component |

If no primitive matches the source's look, build a site component under `src/lib/components/sites/<site>/` and use a primitive only for behavior (focus trap, keyboard handling). Do not force a primitive to match a design it cannot express.

### Verify each component

- Add it, then open a page that uses it.
- Check the rendered states (hover, focus, disabled, open/closed) against the source.
- Check keyboard behavior: Tab order, Escape for dialogs, arrow keys for menus and tabs.

## 4. Customize components

Components are source files in `src/lib/components/ui/`. Edit them directly:

- **Variants:** change the `tv()` or `cva()` variant definitions in the component's `index.ts`. Add a variant rather than overriding classes at each call site.
- **Sizes and spacing:** change the classes in the component file when the source needs a different size everywhere.
- **Per-instance styling:** pass `class="..."` to the component. The component merges it with `cn()`.
- **Behavior:** wrap or extend the component in `src/lib/components/sites/<site>/` when only one page needs a different behavior. Do not fork the shared file for a one-off change.

Keep each component's `data-slot` attributes. Tailwind and tests use them.shadcn-svelte themes through CSS variables. Components use semantic utilities (`bg-primary`, `text-muted-foreground`). Changing a variable changes every component that uses it.

### How the tokens work

- Variables live under `:root` (light) and `.dark` (dark mode) in `src/app.css`.
- `@theme inline` maps each variable to a Tailwind color utility.
- `name` is the surface color and `name-foreground` is the text or icon color on it.

### Token reference

| Token                                | Controls                                                   |
| ------------------------------------ | ---------------------------------------------------------- |
| `background` / `foreground`          | Page background and default text                           |
| `card` / `card-foreground`           | Cards and panels                                           |
| `popover` / `popover-foreground`     | Floating surfaces: popovers, dropdowns, context menus      |
| `primary` / `primary-foreground`     | High-emphasis buttons, selected states, badges             |
| `secondary` / `secondary-foreground` | Lower-emphasis filled actions                              |
| `muted` / `muted-foreground`         | Subdued surfaces and secondary text                        |
| `accent` / `accent-foreground`       | Hover and focus highlights in menus and lists              |
| `destructive`                        | Destructive actions and error states                       |
| `border`, `input`, `ring`            | Borders, input borders, focus rings                        |
| `chart-1` … `chart-5`                | Chart series                                               |
| `sidebar*`                           | Sidebar components                                         |
| `radius`                             | Base corner radius; the `--radius-*` scale derives from it |

### Full CSS scaffold

Start from this for `src/app.css`, then adjust values to the source. This is the shadcn-svelte neutral theme for Tailwind v4:

```css
@import "tailwindcss";
@import "tw-animate-css";
@import "shadcn-svelte/tailwind.css";

@custom-variant dark (&:is(.dark *));

@theme inline {
  --color-background: var(--background);
  --color-foreground: var(--foreground);
  --color-card: var(--card);
  --color-card-foreground: var(--card-foreground);
  --color-popover: var(--popover);
  --color-popover-foreground: var(--popover-foreground);
  --color-primary: var(--primary);
  --color-primary-foreground: var(--primary-foreground);
  --color-secondary: var(--secondary);
  --color-secondary-foreground: var(--secondary-foreground);
  --color-muted: var(--muted);
  --color-muted-foreground: var(--muted-foreground);
  --color-accent: var(--accent);
  --color-accent-foreground: var(--accent-foreground);
  --color-destructive: var(--destructive);
  --color-border: var(--border);
  --color-input: var(--input);
  --color-ring: var(--ring);
  --color-chart-1: var(--chart-1);
  --color-chart-2: var(--chart-2);
  --color-chart-3: var(--chart-3);
  --color-chart-4: var(--chart-4);
  --color-chart-5: var(--chart-5);
  --color-sidebar: var(--sidebar);
  --color-sidebar-foreground: var(--sidebar-foreground);
  --color-sidebar-primary: var(--sidebar-primary);
  --color-sidebar-primary-foreground: var(--sidebar-primary-foreground);
  --color-sidebar-accent: var(--sidebar-accent);
  --color-sidebar-accent-foreground: var(--sidebar-accent-foreground);
  --color-sidebar-border: var(--sidebar-border);
  --color-sidebar-ring: var(--sidebar-ring);
  --radius-sm: calc(var(--radius) * 0.6);
  --radius-md: calc(var(--radius) * 0.8);
  --radius-lg: var(--radius);
  --radius-xl: calc(var(--radius) * 1.4);
  --radius-2xl: calc(var(--radius) * 1.8);
  --radius-3xl: calc(var(--radius) * 2.2);
  --radius-4xl: calc(var(--radius) * 2.6);
}

:root {
  --radius: 0.625rem;
  --background: oklch(1 0 0);
  --foreground: oklch(0.145 0 0);
  --card: oklch(1 0 0);
  --card-foreground: oklch(0.145 0 0);
  --popover: oklch(1 0 0);
  --popover-foreground: oklch(0.145 0 0);
  --primary: oklch(0.205 0 0);
  --primary-foreground: oklch(0.985 0 0);
  --secondary: oklch(0.97 0 0);
  --secondary-foreground: oklch(0.205 0 0);
  --muted: oklch(0.97 0 0);
  --muted-foreground: oklch(0.556 0 0);
  --accent: oklch(0.97 0 0);
  --accent-foreground: oklch(0.205 0 0);
  --destructive: oklch(0.577 0.245 27.325);
  --border: oklch(0.922 0 0);
  --input: oklch(0.922 0 0);
  --ring: oklch(0.708 0 0);
  --chart-1: oklch(0.87 0 0);
  --chart-2: oklch(0.556 0 0);
  --chart-3: oklch(0.439 0 0);
  --chart-4: oklch(0.371 0 0);
  --chart-5: oklch(0.269 0 0);
  --sidebar: oklch(0.985 0 0);
  --sidebar-foreground: oklch(0.145 0 0);
  --sidebar-primary: oklch(0.205 0 0);
  --sidebar-primary-foreground: oklch(0.985 0 0);
  --sidebar-accent: oklch(0.97 0 0);
  --sidebar-accent-foreground: oklch(0.205 0 0);
  --sidebar-border: oklch(0.922 0 0);
  --sidebar-ring: oklch(0.708 0 0);
}

.dark {
  --background: oklch(0.145 0 0);
  --foreground: oklch(0.985 0 0);
  --card: oklch(0.205 0 0);
  --card-foreground: oklch(0.985 0 0);
  --popover: oklch(0.205 0 0);
  --popover-foreground: oklch(0.985 0 0);
  --primary: oklch(0.922 0 0);
  --primary-foreground: oklch(0.205 0 0);
  --secondary: oklch(0.269 0 0);
  --secondary-foreground: oklch(0.985 0 0);
  --muted: oklch(0.269 0 0);
  --muted-foreground: oklch(0.708 0 0);
  --accent: oklch(0.269 0 0);
  --accent-foreground: oklch(0.985 0 0);
  --destructive: oklch(0.704 0.191 22.216);
  --border: oklch(1 0 0 / 10%);
  --input: oklch(1 0 0 / 15%);
  --ring: oklch(0.556 0 0);
  --chart-1: oklch(0.87 0 0);
  --chart-2: oklch(0.556 0 0);
  --chart-3: oklch(0.439 0 0);
  --chart-4: oklch(0.371 0 0);
  --chart-5: oklch(0.269 0 0);
  --sidebar: oklch(0.205 0 0);
  --sidebar-foreground: oklch(0.985 0 0);
  --sidebar-primary: oklch(0.488 0.243 264.376);
  --sidebar-primary-foreground: oklch(0.985 0 0);
  --sidebar-accent: oklch(0.269 0 0);
  --sidebar-accent-foreground: oklch(0.985 0 0);
  --sidebar-border: oklch(1 0 0 / 10%);
  --sidebar-ring: oklch(0.556 0 0);
}

@layer base {
  * {
    @apply border-border outline-ring/50;
  }

  body {
    @apply bg-background text-foreground;
  }
}
```

If `shadcn-svelte/tailwind.css` is not found after install, remove that line and keep the token and `@theme` blocks; then confirm the package version that ships the stylesheet.

### Match a source brand

Convert the source's measured colors to oklch and assign them to tokens. Do not use hex values in components.

1. Measure computed colors on the source (`getComputedStyle` for `color`, `background-color`, `border-color`).
2. Convert each to oklch. Keep the source's hue; match lightness and chroma.
3. Assign:
   - page background → `--background`, text → `--foreground`
   - main CTA → `--primary` / `--primary-foreground`
   - secondary surfaces → `--secondary`, `--muted`, `--card`
   - borders and inputs → `--border`, `--input`
   - focus ring → `--ring`
4. Set the same brand in `.dark` only if the source has a dark mode. If it does not, leave `.dark` as the neutral set and say so in the brief.
5. Match the corner radius: set `--radius` to the source's measured radius, then compare the derived `--radius-*` values against the rendered corners.

### Add a token

Define the variable under both `:root` and `.dark`, then map it in `@theme inline`:

```css
:root {
  --warning: oklch(0.84 0.16 84);
  --warning-foreground: oklch(0.28 0.07 46);
}

.dark {
  --warning: oklch(0.41 0.11 46);
  --warning-foreground: oklch(0.99 0.02 95);
}

@theme inline {
  --color-warning: var(--warning);
  --color-warning-foreground: var(--warning-foreground);
}
```

Use it as `bg-warning text-warning-foreground`.

### Fonts

Set the font family in `@theme inline` and load the font with `@font-face` in the same CSS file. Check each file's real weight and style first. A static medium file declared as a variable font makes text too heavy.

```css
@theme inline {
  --font-sans: "Source Sans 3", ui-sans-serif, system-ui, sans-serif;
}
```

### Dark mode toggle

Use the `.dark` class on `<html>`. Set it before first paint to avoid a flash.

`src/app.html`, inside `<head>`:

```html
<script>
  (function () {
    var stored = localStorage.getItem("theme");
    var dark = stored
      ? stored === "dark"
      : matchMedia("(prefers-color-scheme: dark)").matches;
    document.documentElement.classList.toggle("dark", dark);
  })();
</script>
```

`src/lib/state/theme.svelte.ts`:

```ts
export const theme = $state({ dark: false });

export function setTheme(dark: boolean) {
  theme.dark = dark;
  document.documentElement.classList.toggle("dark", dark);
  localStorage.setItem("theme", dark ? "dark" : "light");
}
```

Only call `setTheme` from the browser (in a click handler or `onMount`). Do not read `localStorage` at module top level, because SvelteKit renders on the server.

---

## 6. Verify

Run these checks after each step that changes components or tokens:

- `npm run check` passes (`svelte-kit sync`, `svelte-check`, `eslint`, `vite build`).
- `npm run dev`, then open a page with the components. Confirm the colors, radii, and focus rings match the source.
- Toggle dark mode and confirm there is no flash on reload.
- Check keyboard focus, Escape for overlays, and arrow keys for menus and tabs.
- Confirm no import path uses `$lib`: `rg '\$lib' src` should return nothing.

---

## Pitfalls

- Do not use `$lib` imports or a `svelte.config.js` alias. Use `#lib/...` with the file extension, and declare the alias in `package.json` `imports`.
- Do not change `baseColor` after init. Edit the tokens instead.
- Do not add the old Tailwind v3 setup (`tailwind.config.js`, `postcss.config.js`, `@tailwindcss/postcss`). Use `@tailwindcss/vite`.
- Do not override component classes everywhere. Change the variant in the component file, or pass `class` at the call site.
- Do not hard-code hex colors in components. Map them to tokens.
- Do not wrap a shadcn-svelte primitive in a site component that re-implements its focus or keyboard behavior.
- Do not overwrite `src/app.css` without backing up its tokens. The CLI replaces it.
- Do not call `localStorage` or `matchMedia` at module top level.
