---
name: ui-styling
description: Create beautiful, accessible user interfaces with shadcn-svelte components (built on Bits UI + Tailwind), Tailwind CSS v4 utility styling with CSS-first @theme configuration, and canvas-based visual designs. Use when building Svelte or SvelteKit user interfaces, implementing design systems, creating responsive layouts, adding accessible components (dialogs, dropdowns, forms, tables), customizing themes and colors, implementing dark mode, generating visual designs and posters, or establishing consistent styling patterns across applications.
argument-hint: "[component or layout]"
license: MIT
metadata:
  author: claudekit
  version: "2.0.0"
---

# UI Styling Skill

Comprehensive skill for creating beautiful, accessible user interfaces combining shadcn-svelte components, Tailwind CSS v4 utility styling, and canvas-based visual design systems. Targets Svelte 5 (runes, snippets) and SvelteKit.

## Reference

- shadcn-svelte: <https://shadcn-svelte.com> (companion skill: `shadcn-svelte`)
- Tailwind CSS v4: <https://tailwindcss.com/docs>
- Svelte 5: <https://svelte.dev/docs/svelte>

## When to Use This Skill

Use when:

- Building UI with Svelte 5 or SvelteKit
- Implementing accessible components (dialogs, forms, tables, navigation)
- Styling with utility-first CSS (Tailwind CSS v4)
- Creating responsive, mobile-first layouts
- Implementing dark mode and theme customization
- Building design systems with consistent tokens
- Generating visual designs, posters, or brand materials
- Rapid prototyping with immediate visual feedback
- Adding complex UI patterns (data tables, charts, command palettes)

## Core Stack

### Component Layer: shadcn-svelte

- Pre-built accessible components via Bits UI primitives (headless Svelte, WAI-ARIA)
- Copy-paste distribution model (components live in your codebase as `.svelte` + `index.ts`)
- TypeScript-first, Svelte 5 runes and snippets
- Composable namespace imports (`Card.Root`, `Dialog.Content`)
- CLI-based installation and management

### Styling Layer: Tailwind CSS v4

- CSS-first configuration: `@theme`, `@utility`, `@custom-variant`, `@plugin`, `@source`
- Vite plugin (`@tailwindcss/vite`), no PostCSS config needed
- Build-time processing with zero runtime overhead
- Mobile-first responsive design, built-in container queries
- Consistent design tokens as CSS variables (OKLCH)

### Visual Design Layer: Canvas

- Museum-quality visual compositions
- Philosophy-driven design approach
- Sophisticated visual communication
- Minimal text, maximum visual impact
- Systematic patterns and refined aesthetics

## Script Paths

Script paths in this skill and its `references/` are relative to the directory that contains this SKILL.md, not to the project: `scripts/<file>` is this skill's own `scripts/` folder, and `../<skill>/scripts/<file>` is a sibling sub-skill installed alongside it. Build the full path from that directory (Claude Code reports it as the skill's base directory when the skill loads) and keep the working directory at the project root. The scripts read and write project files such as `components.json`, `src/app.css`, or `src/lib/components/ui/` relative to it.

## Quick Start

### Component + Styling Setup (SvelteKit)

**Create the project and init shadcn-svelte:**

```bash
npx sv create my-app
cd my-app
npx shadcn-svelte@latest init
```

`init` configures Tailwind CSS v4, the global CSS file, `components.json`, and the `cn()` helper. Choose a preset with `--preset <code>` (copy the code from the design-system builder on shadcn-svelte.com).

**Add components:**

```bash
npx shadcn-svelte@latest add button card dialog field
```

**Use components with utility styling:**

```svelte
<script lang="ts">
  import * as Card from "$lib/components/ui/card";
  import { Button } from "$lib/components/ui/button";
</script>

<div class="container mx-auto grid gap-6 p-6 md:grid-cols-2 lg:grid-cols-3">
  <Card.Root class="transition-shadow hover:shadow-lg">
    <Card.Header>
      <Card.Title class="text-2xl font-bold">Analytics</Card.Title>
    </Card.Header>
    <Card.Content class="grid gap-4">
      <p class="text-muted-foreground">View your metrics</p>
      <Button class="w-full">View Details</Button>
    </Card.Content>
  </Card.Root>
</div>
```

### Alternative: Tailwind-Only Setup (Vite / SvelteKit)

Use this when you don't need shadcn-svelte components.

```bash
npm install -D tailwindcss @tailwindcss/vite
```

```ts
// vite.config.ts
import tailwindcss from "@tailwindcss/vite";
import { sveltekit } from "@sveltejs/kit/vite";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [tailwindcss(), sveltekit()],
});
```

```css
/* src/app.css */
@import "tailwindcss";
```

Import the CSS once in `src/routes/+layout.svelte`: `import "../app.css";`.

## Component Library Guide

**Comprehensive component catalog with usage patterns, installation, and composition examples.**

See: `references/shadcn-components.md`

Covers:

- Form & input components (Button, Input, Field, Select, Checkbox, Date Picker, Toggle Group)
- Layout & navigation (Card, Tabs, Accordion, Navigation Menu)
- Overlays & dialogs (Dialog, Drawer, Popover, Toast via svelte-sonner, Command)
- Feedback & status (Alert, Progress, Skeleton)
- Display components (Table, Avatar, Badge)

## Theme & Customization

**Theme configuration, OKLCH CSS variables, dark mode with mode-watcher, and component customization.**

See: `references/shadcn-theming.md`

Covers:

- Dark mode setup with mode-watcher
- The global CSS shape: `:root`, `.dark`, `@theme inline`
- Color customization and presets
- Component variant customization (tailwind-variants)
- Theme toggle implementation

## Accessibility Patterns

**ARIA patterns, keyboard navigation, screen reader support, and accessible component usage.**

See: `references/shadcn-accessibility.md`

Covers:

- Bits UI accessibility features
- Keyboard navigation patterns
- Focus management and reduced motion (CSS and Svelte transitions)
- Screen reader announcements
- Form validation accessibility

## Tailwind Utilities

**Core utility classes for layout, spacing, typography, colors, borders, and shadows (v4).**

See: `references/tailwind-utilities.md`

Covers:

- Layout utilities (Flexbox, Grid, positioning)
- Spacing system (padding, margin, gap)
- Typography (font sizes, weights, alignment, line height)
- Colors and backgrounds (`bg-linear-*` gradients)
- Borders and shadows (v4 scale: `shadow-xs` through `shadow-2xl`)
- Arbitrary values for custom styling

## Responsive Design

**Mobile-first breakpoints, responsive utilities, and adaptive layouts.**

See: `references/tailwind-responsive.md`

Covers:

- Mobile-first approach
- Breakpoint system (sm, md, lg, xl, 2xl) and custom breakpoints in `@theme`
- Responsive utility patterns
- Container queries (`@container`, `@md:`), built in
- Max-width queries
- Custom breakpoints

## Tailwind Customization

**CSS-first configuration: `@theme`, `@utility`, `@custom-variant`, `@plugin`, `@source`, and migration from v3.**

See: `references/tailwind-customization.md`

Covers:

- The `@theme` directive for custom tokens (colors, fonts, spacing, breakpoints, radius, shadows)
- Custom utilities with `@utility` and variants with `@custom-variant`
- Layer organization (`@layer base`; reusable classes in `@utility`)
- `@apply` rules in v4
- `@source` and `@source inline()` in place of content globs and safelists
- `@plugin` for official plugins
- v3 → v4 migration table and class renames

## Visual Design System

**Canvas-based design philosophy, visual communication principles, and sophisticated compositions.**

See: `references/canvas-design-system.md`

Covers:

- Design philosophy approach
- Visual communication over text
- Systematic patterns and composition
- Color, form, and spatial design
- Minimal text integration
- Museum-quality execution
- Multi-page design systems

## Utility Scripts

**Python automation for component installation and Tailwind theme generation.**

### shadcn_add.py

Add shadcn-svelte components with dependency handling. It wraps `npx shadcn-svelte@latest add`:

```bash
python scripts/shadcn_add.py button card dialog
```

### tailwind_config_gen.py

Generate a Tailwind v4 theme as CSS `@theme` variables. Writes a CSS file, not a JS config:

```bash
python scripts/tailwind_config_gen.py --colors brand:#3b82f6 --fonts display:"Playfair Display,serif"
python scripts/tailwind_config_gen.py --plugins --output src/theme.css
```

Import the generated file from the main CSS (the `tailwind.css` path in `components.json`), after the `tailwindcss` import:

```css
/* src/app.css */
@import "tailwindcss";
@import "./theme.css";
```

The generator refuses to replace an existing output file. Review the existing file first, then pass `--force` only when replacing it is intentional:

```bash
python scripts/tailwind_config_gen.py --colors brand:#3b82f6 --force
```

## Best Practices

1. **Component Composition**: Build complex UIs from simple, composable primitives
2. **Utility-First Styling**: Use Tailwind classes directly; extract components only for true repetition
3. **Mobile-First Responsive**: Start with mobile styles, layer responsive variants
4. **Accessibility-First**: Leverage Bits UI primitives, add focus states, use semantic HTML
5. **Design Tokens**: Use the semantic color tokens and the spacing/typography scale; don't hardcode values
6. **Dark Mode Consistency**: Use semantic tokens so both themes work without `dark:` overrides
7. **Performance**: Keep class names static; Tailwind's scanner can't see dynamically built names
8. **TypeScript**: Use full type safety for better DX
9. **Visual Hierarchy**: Let composition guide attention, use spacing and color intentionally
10. **Expert Craftsmanship**: Every detail matters - treat UI as a craft

## Reference Navigation

**Component Library**

- `references/shadcn-components.md` - Complete component catalog (Svelte)
- `references/shadcn-theming.md` - Theming and customization
- `references/shadcn-accessibility.md` - Accessibility patterns

**Styling System**

- `references/tailwind-utilities.md` - Core utility classes
- `references/tailwind-responsive.md` - Responsive design
- `references/tailwind-customization.md` - CSS-first configuration and migration

**Visual Design**

- `references/canvas-design-system.md` - Design philosophy and canvas workflows

**Automation**

- `scripts/shadcn_add.py` - Component installation
- `scripts/tailwind_config_gen.py` - Theme CSS generation

## Common Patterns

**Form with validation (Svelte 5):**

```svelte
<script lang="ts">
  import * as Field from "$lib/components/ui/field";
  import { Input } from "$lib/components/ui/input";
  import { Button } from "$lib/components/ui/button";

  let email = $state("");
  let error = $derived(email && !email.includes("@") ? "Enter a valid email." : "");

  function onsubmit(e: SubmitEvent) {
    e.preventDefault();
    if (error || !email) return;
    // submit
  }
</script>

<form {onsubmit} class="grid gap-6">
  <Field.FieldGroup>
    <Field.Field data-invalid={!!error}>
      <Field.FieldLabel for="email">Email</Field.FieldLabel>
      <Input id="email" type="email" bind:value={email} aria-invalid={!!error} />
      {#if error}
        <Field.FieldError>{error}</Field.FieldError>
      {/if}
    </Field.Field>
  </Field.FieldGroup>
  <Button type="submit" class="w-full">Sign In</Button>
</form>
```

**Responsive layout with semantic tokens:**

</script>

<form {onsubmit} class="grid gap-6">
  <Field.FieldGroup>
    <Field.Field data-invalid={!!error}>
      <Field.FieldLabel for="email">Email</Field.FieldLabel>
      <Input id="email" type="email" bind:value={email} aria-invalid={!!error} />
      {#if error}
        <Field.FieldError>{error}</Field.FieldError>
      {/if}
    </Field.Field>
  </Field.FieldGroup>
  <Button type="submit" class="w-full">Sign In</Button>
</form>
```

**Responsive layout with semantic tokens:**

```svelte
<div class="min-h-screen bg-background text-foreground">
  <div class="container mx-auto px-4 py-8">
    <div class="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
      <Card.Root>
        <Card.Content class="p-6">
          <h3 class="text-xl font-semibold">Content</h3>
        </Card.Content>
      </Card.Root>
    </div>
  </div>
</div>
```

## Resources

- shadcn-svelte Docs: <https://shadcn-svelte.com>
- Tailwind CSS Docs: <https://tailwindcss.com>
- Bits UI: <https://bits-ui.com>
- Svelte Docs: <https://svelte.dev>
- Tailwind UI: <https://tailwindui.com>
