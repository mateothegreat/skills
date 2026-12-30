# shadcn-svelte Theming & Customization

Theme configuration, OKLCH CSS variables, Tailwind CSS v4 registration, dark mode, and component customization for Svelte 5 apps.

## How It Works

1. CSS variables are defined in the global CSS file (`tailwind.css` in `components.json`, often `src/app.css`): `:root` for light, `.dark` for dark.
2. `@theme inline` in the same file registers them as Tailwind v4 colors, so `bg-primary` and `text-muted-foreground` exist as utilities.
3. Components use those utilities. Change a variable and every component that uses it changes.

There is no `tailwind.config.ts` for color mapping in v4. The CSS file is the config.

## Dark Mode Setup

Class-based. `.dark` on the root element switches the variables. In SvelteKit, use `mode-watcher`. It sets the class before first paint, so there's no flash.

**1. Install (through the CLI when `init` hasn't set it up):**
```bash
npm install mode-watcher
```

**2. Mount once in the root layout:**
```svelte
<!-- src/routes/+layout.svelte -->
<script lang="ts">
  import { ModeWatcher } from "mode-watcher";
  import { Toaster } from "$lib/components/ui/sonner";
  import type { Snippet } from "svelte";

  let { children }: { children: Snippet } = $props();
</script>

<ModeWatcher />
{@render children()}
<Toaster />
```

**3. Theme toggle:**
```svelte
<script lang="ts">
  import { toggleMode } from "mode-watcher";
  import { Button } from "$lib/components/ui/button";
  import SunIcon from "@lucide/svelte/icons/sun";
  import MoonIcon from "@lucide/svelte/icons/moon";
</script>

<Button variant="ghost" size="icon" onclick={toggleMode} aria-label="Toggle theme">
  <SunIcon class="dark:hidden" />
  <MoonIcon class="hidden dark:block" />
</Button>
```

Check the installed `mode-watcher` version for its exact exports (`toggleMode`, `setMode`, `mode`) before relying on them.

**Don't hand-roll dark mode.** Writing a `localStorage` key and toggling `document.documentElement.classList` in your own code duplicates what `mode-watcher` already does, and it gets the first-paint timing wrong.

**Dark variants in components.** Use semantic tokens (`bg-background`, `text-foreground`), not `dark:bg-gray-800`. The `dark:` variant still works for one-off surfaces. Define a custom variant in CSS when needed:

```css
@custom-variant dark (&:is(.dark *));
```

## Global CSS

shadcn-svelte's `init` writes this shape. Keep the structure and tune the values:

```css
/* src/app.css */
@import "tailwindcss";
@import "tw-animate-css";

@custom-variant dark (&:is(.dark *));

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
}

@theme inline {
  --radius-sm: calc(var(--radius) * 0.6);
  --radius-md: calc(var(--radius) * 0.8);
  --radius-lg: var(--radius);
  --radius-xl: calc(var(--radius) * 1.4);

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

The values above are the neutral defaults. Your `init` output or preset is the source of truth. Don't overwrite a customized file with this block. Diff it first.

## Color Format

Values use **OKLCH** (`oklch(L C H)`), with the color function written out in the variable. Don't wrap variables in `hsl()` or `hsl(var(...))`. That's the shadcn/Tailwind v3 pattern, and it doesn't apply here.

```css
--primary: oklch(0.205 0 0);            /* lightness, chroma, hue */
background: var(--primary);
background: oklch(from var(--primary) l c h / 0.5);  /* 50% alpha, relative color syntax */
```

Tailwind v4 also handles opacity modifiers on registered colors: `bg-primary/50`. Prefer that to hand-written alpha.

## Adding Custom Colors

Define the variable in `:root` / `.dark`, then register it in `@theme inline`:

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

```svelte
<div class="bg-warning text-warning-foreground">Warning</div>
```

Tailwind v3 projects register colors in `tailwind.config.js` instead. Don't mix the two. This skill targets v4.

## Color Customization

### Method 1: Update CSS Variables

Change colors by changing variables in the global CSS file:

```css
:root {
  --primary: oklch(0.488 0.243 264.376);            /* blue-600-ish */
  --primary-foreground: oklch(0.985 0 0);
}

.dark {
  --primary: oklch(0.707 0.165 254.624);
  --primary-foreground: oklch(0.205 0 0);
}
```

### Method 2: Preset or Theme Builder

Use a preset from the design-system builder on https://shadcn-svelte.com and apply it with:

```bash
npx shadcn-svelte@latest init --preset <code>
```

Re-running `init` with a preset can overwrite files. Confirm the overwrite list before accepting.

### Method 3: Multiple Themes

Scope variables under a data attribute, and apply the attribute to a subtree:

```css
[data-theme="violet"] {
  --primary: oklch(0.606 0.25 292.717);
  --primary-foreground: oklch(0.969 0.016 293.756);
}

[data-theme="rose"] {
  --primary: oklch(0.645 0.246 16.439);
  --primary-foreground: oklch(0.969 0.015 12.422);
}
```

```svelte
<div data-theme="violet">
  <Button>Violet theme</Button>
</div>
```

The subtree inherits the variables. `.dark` still applies on top, so test each theme in both modes.

## Component Customization

Components live in your codebase. Edit them directly.

### Customize Variants

shadcn-svelte variants are built with `tailwind-variants` (`tv`). Open the installed component file to confirm the shape before editing:

```ts
// src/lib/components/ui/button/button.svelte.ts (or the file your install created)
import { tv, type VariantProps } from "tailwind-variants";

export const buttonVariants = tv({
  base: "inline-flex shrink-0 items-center justify-center gap-2 rounded-lg text-sm font-medium whitespace-nowrap transition-all outline-none focus-visible:ring-[3px] disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg:not([class*='size-'])]:size-4",
  variants: {
    variant: {
      default: "bg-primary text-primary-foreground hover:bg-primary/90",
      destructive: "bg-destructive text-white hover:bg-destructive/90",
      outline: "border bg-background shadow-xs hover:bg-accent hover:text-accent-foreground",
      // Add a custom variant
      gradient: "bg-linear-to-r from-purple-500 to-pink-500 text-white hover:opacity-90",
    },
    size: {
      default: "h-9 px-4 py-2 has-[>svg]:px-3",
      sm: "h-8 gap-1.5 rounded-md px-3",
      lg: "h-10 rounded-md px-6",
      // Add a custom size
      xl: "h-14 rounded-xl px-10 text-lg",
      icon: "size-9",
    },
  },
  defaultVariants: {
    variant: "default",
    size: "default",
  },
});

export type ButtonVariant = VariantProps<typeof buttonVariants>["variant"];
```

Usage:
```svelte
<Button variant="gradient" size="xl">Custom Button</Button>
```

The class strings above are a close shape of the shadcn-svelte button. Read the installed file and change only the lines you need.

### Customize Styles

Edit the base string of the component file in place. Keep the `cn()` merge so callers can still override classes:

```svelte
<!-- src/lib/components/ui/card/card.svelte -->
<script lang="ts">
  import { cn } from "$lib/utils.js";
  import type { HTMLAttributes } from "svelte/elements";

  let { class: className, children, ...restProps }: HTMLAttributes<HTMLDivElement> = $props();
</script>

<div
  class={cn("rounded-xl border bg-card text-card-foreground shadow-lg", className)}
  {...restProps}
>
  {@render children?.()}
</div>
```

### Override with class

Pass classes at the call site. `cn()` uses `tailwind-merge`, so the last conflicting utility wins:

```svelte
<Card.Root class="border-2 border-purple-500 shadow-2xl hover:scale-105 transition-transform">
  Custom styled card
</Card.Root>
```

Don't override component colors or typography with `class`. Use a variant or a token. The `shadcn-svelte` rules put it as: `class` for layout, not styling.

## Base Color Presets

`init` offers base colors: `neutral`, `stone`, `zinc`, `mauve`, `olive`, `mist`, `taupe` (via `--base-color`). Pick one at init, or change the variables later.

## Radius Customization

Control radius globally with `--radius` in `:root`:

```css
:root {
  --radius: 0.625rem;  /* default */
  --radius: 0rem;      /* sharp corners */
  --radius: 1rem;      /* rounded */
}
```

Components derive from it through the `@theme inline` radius scale (`--radius-sm`, `--radius-md`, `--radius-lg`, `--radius-xl`). For a brand radius scale that doesn't fit the multipliers, pin each step directly in `@theme inline`:

```css
@theme inline {
  --radius-sm: 4px;
  --radius-md: 6px;
  --radius-lg: 8px;
  --radius-xl: 12px;
}
```

Confirm which `rounded-*` classes the installed components use before changing the scale.

## Best Practices

1. **Use CSS variables**: enables runtime theme switching and one place to change the brand.
2. **Pair every color with its foreground**: `--primary` with `--primary-foreground`.
3. **Test both themes**: check components in light and dark, and in every custom theme.
4. **Semantic naming**: `destructive`, not `red`. `muted`, not `gray`.
5. **Accessibility**: keep WCAG AA contrast. See `shadcn-accessibility.md`.
6. **Component overrides**: use `class` for one-off layout, a variant for repeated patterns.
7. **Register, don't duplicate**: one `:root` variable and one `@theme inline` entry per token.
