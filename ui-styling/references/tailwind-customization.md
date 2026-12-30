# Tailwind CSS v4 Customization

CSS-first configuration: `@theme` tokens, custom utilities and variants, plugins, sources, and the legacy `@config` escape hatch.

Tailwind v4 has no `tailwind.config.js` by default. Configuration lives in the main CSS file.

## Setup

**Vite / SvelteKit:**
```bash
npm install -D tailwindcss @tailwindcss/vite
```

```ts
// vite.config.ts
import { sveltekit } from "@sveltejs/kit/vite";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [tailwindcss(), sveltekit()],
});
```

```css
/* src/app.css */
@import "tailwindcss";
```

Content detection is automatic. Tailwind scans the project and ignores `.gitignore`d paths. Add paths outside that with `@source` (see Sources).

## @theme Directive

Every theme variable is a utility source. Declaring `--color-brand-500` creates `bg-brand-500`, `text-brand-500`, and so on. Namespace prefixes decide which utilities get created:

| Prefix | Generates |
| --- | --- |
| `--color-*` | `bg-*`, `text-*`, `border-*`, `ring-*`, and every color utility |
| `--font-*` | `font-*` |
| `--text-*` | `text-*` size utilities |
| `--spacing-*` | padding, margin, gap, width, height and the rest of the spacing scale |
| `--breakpoint-*` | responsive variants like `tablet:` or `3xl:` |
| `--container-*` | `max-w-*` for named container sizes |
| `--radius-*` | `rounded-*` |
| `--shadow-*` | `shadow-*` |
| `--blur-*`, `--drop-shadow-*`, `--ease-*`, `--animate-*` | `blur-*`, `drop-shadow-*`, `ease-*`, `animate-*` |

```css
@import "tailwindcss";

@theme {
  /* Colors */
  --color-brand-50: oklch(0.97 0.02 264);
  --color-brand-500: oklch(0.55 0.22 264);
  --color-brand-900: oklch(0.25 0.15 264);

  /* Fonts */
  --font-display: "Satoshi", "Inter", sans-serif;
  --font-body: "Inter", system-ui, sans-serif;

  /* Spacing (the base is --spacing, default 0.25rem) */
  --spacing-navbar: 4.5rem;

  /* Breakpoints */
  --breakpoint-3xl: 120rem;
  --breakpoint-tablet: 48rem;

  /* Shadows and radius */
  --shadow-glow: 0 0 20px rgb(139 92 246 / 0.3);
  --radius-large: 1.5rem;
}
```

```svelte
<div class="bg-brand-500 font-display shadow-glow rounded-large">
  Custom themed element
</div>

<div class="tablet:grid-cols-2 3xl:grid-cols-6">
  Custom breakpoints
</div>
```

**Spacing scale.** `--spacing` sets the base unit, and every numeric spacing class is a multiple of it (`p-4` = `calc(var(--spacing) * 4)`). Don't define `--spacing-4` by hand unless you want to replace that step.

**Replacing vs. extending.** Declaring `--color-brand-500` adds it. To remove the whole default palette for a namespace, set it to `initial`:

```css
@theme {
  --color-*: initial;   /* drops every default color; declare the ones you use */
  --color-brand-500: oklch(0.55 0.22 264);
}
```

Use `--*: initial;` only for a deliberately locked-down design system.

**`@theme inline`.** Use it when a token points at another CSS variable (the shadcn pattern). It inlines the reference, so runtime changes to the underlying variable still apply:

```css
@theme inline {
  --color-primary: var(--primary);
}
```

## Color Customization

### Full Color Scale

```css
@theme {
  --color-primary-50: oklch(0.98 0.02 250);
  --color-primary-100: oklch(0.95 0.05 250);
  --color-primary-200: oklch(0.90 0.10 250);
  --color-primary-300: oklch(0.85 0.15 250);
  --color-primary-400: oklch(0.75 0.18 250);
  --color-primary-500: oklch(0.65 0.22 250);
  --color-primary-600: oklch(0.55 0.22 250);
  --color-primary-700: oklch(0.45 0.20 250);
  --color-primary-800: oklch(0.35 0.18 250);
  --color-primary-900: oklch(0.25 0.15 250);
  --color-primary-950: oklch(0.15 0.10 250);
}
```

Generate a scale with `scripts/tailwind_config_gen.py --colors primary:#3b82f6`. It writes the same `--color-*` block.

### Semantic Colors

```css
@theme {
  --color-success: oklch(0.65 0.18 145);
  --color-warning: oklch(0.75 0.15 85);
  --color-error: oklch(0.60 0.22 25);
  --color-info: oklch(0.65 0.18 240);
}
```

```svelte
<div class="bg-success text-white">Success message</div>
<div class="border-error">Error state</div>
```

Prefer semantic names (`success`, `warning`) over raw hues (`green`, `yellow`) in product code. Components should consume the semantic token.

## Typography Customization

### Fonts

```css
@theme {
  --font-sans: "Inter", system-ui, sans-serif;
  --font-serif: "Merriweather", Georgia, serif;
  --font-mono: "JetBrains Mono", Consolas, monospace;
  --font-display: "Playfair Display", serif;
}
```

```svelte
<h1 class="font-display">Display heading</h1>
<p class="font-sans">Body text</p>
<code class="font-mono">Code block</code>
```

Load the font files with `@font-face` or `@fontsource-variable/*` before relying on the stack. A font name in `--font-*` does nothing if the font isn't loaded.

### Font Sizes

Font sizes are `--text-*`. Each size can carry a line height as a second variable:

```css
@theme {
  --text-jumbo: 4rem;
  --text-jumbo--line-height: 1.1;
  --text-jumbo--letter-spacing: -0.02em;
}
```

```svelte
<h1 class="text-jumbo font-display">Hero</h1>
```

## Spacing Customization

```css
@theme {
  /* Named spacing for layout */
  --spacing-header: 4rem;
  --spacing-footer: 3rem;
  --spacing-section: 6rem;

  /* Explicit step if the default multiplier doesn't fit */
  --spacing-18: 4.5rem;
}
```

```svelte
<div class="p-18">Custom padding</div>
<section class="py-section">Section spacing</section>
```

## Containers and Breakpoints

```css
@theme {
  --breakpoint-3xl: 120rem;
  --container-prose: 65ch;
  --container-8xl: 88rem;
}
```

```svelte
<div class="mx-auto max-w-8xl px-4">Wide layout</div>
```

The `container` utility is the default width-per-breakpoint helper. Use `--container-*` for named max-widths instead of extending it.

## Custom Utilities

Use `@utility` for reusable classes. It replaces the v3 `@layer utilities` pattern, and the classes work with variants (`hover:glass`, `md:text-balance`).

```css
@utility content-auto {
  content-visibility: auto;
}

@utility glass {
  background: rgb(255 255 255 / 0.1);
  backdrop-filter: blur(10px);
  border: 1px solid rgb(255 255 255 / 0.2);
}

/* Functional utility: tab-4, tab-8, ... */
@theme {
  --tab-size-4: 4;
  --tab-size-8: 8;
}
@utility tab-* {
  tab-size: --value(--tab-size-*);
}
```

```svelte
<div class="content-auto">Optimized rendering</div>
<pre class="tab-4">Code with 4-space tabs</pre>
<div class="glass md:glass-none">Glassmorphism effect</div>
```

## Custom Variants

`@custom-variant` declares a new variant. The v3 `addVariant` plugin API is replaced by this CSS syntax.

```css
@custom-variant theme-midnight (&:where([data-theme="midnight"] *));
@custom-variant aria-checked (&[aria-checked="true"]);
@custom-variant required (&:required);
@custom-variant dark (&:where(.dark, .dark *));
```

```svelte
<div data-theme="midnight">
  <div class="theme-midnight:bg-navy-900">Applies in midnight theme</div>
</div>

<input class="required:border-red-500" required />
```

Redefining `dark` is the standard way to get class-based dark mode in v4. This replaces `darkMode: ["class"]` from v3.

## Layers

Tailwind v4 keeps `@layer base` for global element styles. It does not have a `components` layer. Reusable classes go in `@utility`.

```css
@layer base {
  h1 {
    @apply text-4xl font-bold tracking-tight;
  }

  h2 {
    @apply text-3xl font-semibold;
  }

  body {
    @apply bg-background text-foreground antialiased;
  }
}
```

Where v3 used `@layer components { .btn { @apply ... } }`, use `@utility btn { ... }` in v4:

```css
@utility btn {
  @apply px-4 py-2 rounded-lg font-medium transition-colors;
}

@utility btn-primary {
  @apply bg-brand-600 text-white hover:bg-brand-700;
}
```

Plain CSS classes outside a layer still work, but Tailwind's variant stacking (`hover:`, `md:`) only applies to `@utility` classes.

Utilities that need no custom code go in `@layer utilities` as plain CSS, but the `@utility` form is preferred because it's sorted and variant-aware:

```css
@utility text-balance {
  text-wrap: balance;
}

@utility scrollbar-hide {
  -ms-overflow-style: none;
  scrollbar-width: none;
  &::-webkit-scrollbar {
    display: none;
  }
}
```

## @apply Directive

`@apply` in v4 accepts Tailwind utilities and `@utility` classes. It doesn't accept plain CSS class names.

```css
.btn-primary {
  @apply bg-brand-600 hover:bg-brand-700 active:bg-brand-800 text-white font-semibold px-6 py-3 rounded-lg shadow-md hover:shadow-lg transition-all duration-200 focus-visible:ring-3 focus-visible:ring-brand-300;
}

.input-field {
  @apply w-full px-4 py-2 border border-input rounded-md focus-visible:ring-2 focus-visible:ring-ring disabled:bg-muted disabled:cursor-not-allowed;
}
```

Prefer components and `@utility` over `@apply`. Use `@apply` for a short, repeated stack that a component can't take as a prop.

## Sources

Content detection scans your project. Add paths that detection misses, such as a shared UI package or a `node_modules` package:

```css
@import "tailwindcss";
@source "../../packages/ui/src";
@source not "../src/legacy";
```

To keep a class that only appears in data (like a value from a CMS), generate it with `@source inline()`:

```css
@source inline("bg-red-500 bg-green-500 bg-blue-500");
@source inline("{hover:,}bg-brand-{50,500,900}");
```

`@source inline()` replaces the v3 `safelist`. The `{a,b}` brace expansion is supported in the argument. v4.1 or later is required.

## Plugins

Official plugins load with `@plugin` in CSS. No `require()`:

```bash
npm install -D @tailwindcss/typography @tailwindcss/forms
```

```css
@import "tailwindcss";
@plugin "@tailwindcss/typography";
@plugin "@tailwindcss/forms";
```

**Typography** (`prose` for long-form content):
```svelte
<article class="prose lg:prose-xl">
  <h1>Styled article</h1>
  <p>Automatically styled prose content</p>
</article>
```

**Forms** (baseline reset for raw form elements). shadcn-svelte's inputs are already styled, so skip this plugin in a shadcn-svelte project to avoid double styling.

Container queries are built into v4. Use the `@container` class on the parent and `@md:` / `@lg:` variants on children. No plugin needed.

**Plugin options** pass in a block:

```css
@plugin "@tailwindcss/typography" {
  /* plugin-specific options, see the plugin's README */
}
```

## Custom Plugin

Custom plugin code (`plugin(function ...)`) is replaced by `@utility`, `@custom-variant` and `@theme` in v4. For a plugin that needs real JS (a generator, a build-time lookup), write a JS plugin and load it with `@plugin`:

```js
// plugins/text-shadow.js
export default function ({ matchUtilities, theme }) {
  matchUtilities(
    {
      "text-shadow": (value) => ({ textShadow: value }),
    },
    { values: theme("textShadow") },
  );
}
```

```css
@import "tailwindcss";
@plugin "./plugins/text-shadow.js";
@theme {
  --text-shadow-sm: 1px 1px 2px rgb(0 0 0 / 0.1);
  --text-shadow-lg: 4px 4px 8px rgb(0 0 0 / 0.2);
}
```

Most custom plugins are unnecessary in v4. Try `@utility` first.

## Legacy JS Config (@config)

v4 does not load `tailwind.config.js` or `.ts` automatically. If you must keep one (for a plugin or a `theme()` lookup you haven't migrated), load it explicitly in the CSS file, with a path relative to that file:

```css
@import "tailwindcss";
@config "../tailwind.config.js";
```

Treat this as temporary. Move values into `@theme`, plugins into `@plugin`, and variants into `@custom-variant` as you touch them. `safelist`, `darkMode`, and `container.screens` are v3-only. Their v4 replacements are `@source inline()`, `@custom-variant dark`, and `--breakpoint-*` / `--container-*`.

## Migrating v3 Config to v4

| v3 (`tailwind.config.js`) | v4 (CSS) |
| --- | --- |
| `theme.extend.colors` | `@theme { --color-*: … }` |
| `theme.extend.fontFamily` | `@theme { --font-*: … }` |
| `theme.extend.spacing` | `@theme { --spacing-*: … }` |
| `theme.extend.screens` / `screens` | `@theme { --breakpoint-*: … }` |
| `theme.extend.borderRadius` | `@theme { --radius-*: … }` |
| `theme.extend.boxShadow` | `@theme { --shadow-*: … }` |
| `theme.extend.keyframes` + `animation` | `@theme { --animate-*: …; @keyframes … }` |
| `darkMode: ["class"]` | `@custom-variant dark (&:where(.dark, .dark *));` |
| `content: [...]` | automatic detection, or `@source` |
| `safelist` | `@source inline("…")` |
| `plugins: [require("…")]` | `@plugin "…";` |
| `addUtilities` / `addComponents` | `@utility` |
| `addVariant` | `@custom-variant` |
| `theme('colors.brand.500')` | `var(--color-brand-500)` |
| `hsl(var(--primary))` in config | `var(--primary)` with OKLCH values in `:root` |

### Class renames that affect markup

v4 changed some default scales. Update the classes in existing markup:

| v3 class | v4 class |
| --- | --- |
| `shadow-sm` | `shadow-xs` |
| `shadow` | `shadow-sm` |
| `rounded-sm` | `rounded-xs` |
| `rounded` | `rounded-sm` |
| `blur-sm` | `blur-xs` |
| `outline-none` | `outline-hidden` (`outline-none` now sets `outline-style: none`) |
| `ring` (3px) | `ring-3` (`ring` is now 1px) |
| `bg-gradient-to-r` | `bg-linear-to-r` |
| `flex-shrink-0` | `shrink-0` |
| `flex-grow` | `grow` |
| `space-x-4` | `flex gap-4` (also a shadcn-svelte rule) |

Other v4 defaults to know:
- `border` with no color uses `currentColor`, not gray-200. shadcn's base layer sets `* { @apply border-border; }` to fix this.
- Default placeholder color is `currentColor` at 50% opacity.

## Dark Mode

```css
@custom-variant dark (&:where(.dark, .dark *));
```

```svelte
<!-- Class-based: html.dark toggles -->
<div class="bg-white dark:bg-gray-900">
  Responds to the .dark class
</div>

<!-- Media-based: redefine dark for the system preference -->
<!-- @custom-variant dark (@media (prefers-color-scheme: dark)); -->
```

In a shadcn-svelte project, prefer semantic tokens (`bg-background`) over `dark:` utilities. Use `dark:` only for one-off surfaces.

## Best Practices

1. **Use `@theme` for tokens**: colors, fonts, spacing, breakpoints. One source of truth in the CSS file.
2. **Use `@utility` for repeated classes**, not `@apply` in a component layer.
3. **Use `@source` for content outside detection**, not a `content` array.
4. **Keep `@config` temporary**: migrate values as you touch them.
5. **Use `@plugin` for plugins**, not `require()`.
6. **Test dark mode**: check custom colors in both themes.
7. **Document custom utilities**: a one-line comment above each `@utility`.
8. **Semantic naming**: `primary`, not `blue`.
</content>
