# shadcn-svelte Accessibility Patterns

ARIA patterns, keyboard navigation, screen reader support, and accessible component usage in Svelte 5 with Tailwind CSS v4.

## Foundation: Bits UI Primitives

shadcn-svelte is built on Bits UI, a headless Svelte component library that follows WAI-ARIA design patterns. Components are unstyled behavior plus ARIA, and shadcn-svelte adds the Tailwind styling on top.

Benefits:
- Keyboard navigation built-in
- Screen reader announcements
- Focus management
- ARIA attributes applied automatically
- Tested against accessibility standards

Your job is what the primitives can't know: labels, error text, copy, focus order in your layout, and contrast in your palette.

## Keyboard Navigation

### Focus Management

**Focus visible states** (Tailwind v4 keeps the `focus-visible:` variant):
```svelte
<Button class="focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2">
  Accessible Button
</Button>
```

shadcn-svelte components already ship focus-visible rings. Only add yours to custom elements.

**Skip to content:**
```svelte
<a
  href="#main-content"
  class="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 focus:z-50 focus:px-4 focus:py-2 focus:bg-background focus:text-foreground"
>
  Skip to content
</a>

<main id="main-content">
  {@render children()}
</main>
```

### Dialog/Modal Navigation

Dialogs trap focus automatically through Bits UI. Focus returns to the trigger on close.

```svelte
<script lang="ts">
  import * as Dialog from "$lib/components/ui/dialog";
  import { Button } from "$lib/components/ui/button";
  import { Input } from "$lib/components/ui/input";
  let open = $state(false);
</script>

<Dialog.Root bind:open>
  <Dialog.Trigger>
    {#snippet child({ props })}
      <Button {...props}>Open</Button>
    {/snippet}
  </Dialog.Trigger>
  <Dialog.Content>
    <Dialog.Header>
      <Dialog.Title>Rename file</Dialog.Title>
      <Dialog.Description>Pick a new name. It must be unique.</Dialog.Description>
    </Dialog.Header>
    <Input aria-label="File name" />
    <Button>Save</Button>
  </Dialog.Content>
</Dialog.Root>
```

Features:
- Focus trapped within the dialog
- Esc closes
- Tab cycles through focusable elements
- Focus returns to the trigger on close
- `Dialog.Title` is required. Use `class="sr-only"` to hide it.

### Dropdown/Menu Navigation

```svelte
<script lang="ts">
  import * as DropdownMenu from "$lib/components/ui/dropdown-menu";
  import { Button } from "$lib/components/ui/button";
</script>

<DropdownMenu.Root>
  <DropdownMenu.Trigger>
    {#snippet child({ props })}
      <Button variant="outline" {...props}>Account</Button>
    {/snippet}
  </DropdownMenu.Trigger>
  <DropdownMenu.Content>
    <DropdownMenu.Group>
      <DropdownMenu.Item>Profile</DropdownMenu.Item>
      <DropdownMenu.Item>Settings</DropdownMenu.Item>
    </DropdownMenu.Group>
    <DropdownMenu.Separator />
    <DropdownMenu.Item>Logout</DropdownMenu.Item>
  </DropdownMenu.Content>
</DropdownMenu.Root>
```

Keyboard shortcuts:
- `Space/Enter`: Open menu
- `Arrow Up/Down`: Navigate items
- `Esc`: Close menu
- `Tab`: Close and move focus

### Command Palette Navigation

```svelte
<script lang="ts">
  import * as Command from "$lib/components/ui/command";
</script>

<Command.Root>
  <Command.Input placeholder="Search..." />
  <Command.List>
    <Command.Group heading="Suggestions">
      <Command.Item>Calendar</Command.Item>
      <Command.Item>Search</Command.Item>
    </Command.Group>
  </Command.List>
</Command.Root>
```

Features:
- Type to filter
- Arrow keys to navigate
- Enter to select
- Esc to close

## Screen Reader Support

### Semantic HTML

Use proper HTML elements:

```svelte
<!-- Good: Semantic HTML -->
<button onclick={handler}>Click me</button>
<nav><a href="/">Home</a></nav>

<!-- Avoid: Div soup -->
<div onclick={handler}>Click me</div>
```

A `div` with `onclick` gets no keyboard support, no role, and no focus. Use a `button`.

### ARIA Labels

**Label interactive elements:**
```svelte
<script lang="ts">
  import { Button } from "$lib/components/ui/button";
  import { Input } from "$lib/components/ui/input";
  import XIcon from "@lucide/svelte/icons/x";
</script>

<Button variant="ghost" size="icon" aria-label="Close dialog">
  <XIcon />
</Button>

<Input aria-label="Email address" type="email" />
```

**Describe elements:**
```svelte
<Button aria-describedby="delete-description">Delete Account</Button>
<p id="delete-description" class="sr-only">
  This action permanently deletes your account and cannot be undone
</p>
```

### Screen Reader Only Text

Use the `sr-only` utility (Tailwind v4 ships it):

```svelte
<script lang="ts">
  import { Button } from "$lib/components/ui/button";
  import Trash2Icon from "@lucide/svelte/icons/trash-2";
</script>

<Button variant="ghost" size="icon">
  <Trash2Icon />
  <span class="sr-only">Delete item</span>
</Button>
```

### Live Regions

Announce dynamic content:

```svelte
<div aria-live="polite" aria-atomic="true">
  {message}
</div>

<!-- For urgent updates -->
<div role="alert">
  {error}
</div>
```

Toasts from `svelte-sonner` already announce through a live region:

```svelte
<script lang="ts">
  import { toast } from "svelte-sonner";
  toast.success("Profile updated");   // announced to screen readers
</script>
```

Use `toast` for confirmations. Use `Alert` with `role="alert"` for errors the user has to read in context.

## Form Accessibility

### Labels and Descriptions

**Always label inputs:**
```svelte
<script lang="ts">
  import * as Field from "$lib/components/ui/field";
  import { Input } from "$lib/components/ui/input";
</script>

<Field.Field>
  <Field.FieldLabel for="email">Email</Field.FieldLabel>
  <Input id="email" type="email" />
</Field.Field>
```

**Add descriptions:**
```svelte
<Field.Field>
  <Field.FieldLabel for="username">Username</Field.FieldLabel>
  <Input id="username" aria-describedby="username-help" />
  <Field.FieldDescription id="username-help">
    Your public display name
  </Field.FieldDescription>
</Field.Field>
```

### Error Handling

Announce errors and tie them to the control:

```svelte
<script lang="ts">
  import * as Field from "$lib/components/ui/field";
  import { Input } from "$lib/components/ui/input";

  let email = $state("");
  let error = $derived(email && !email.includes("@") ? "Enter a valid email." : "");
</script>

<Field.Field data-invalid={!!error}>
  <Field.FieldLabel for="email">Email</Field.FieldLabel>
  <Input
    id="email"
    type="email"
    bind:value={email}
    aria-invalid={!!error}
    aria-describedby={error ? "email-error" : undefined}
  />
  {#if error}
    <Field.FieldError id="email-error">{error}</Field.FieldError>
  {/if}
</Field.Field>
```

`data-invalid` goes on `Field`. `aria-invalid` goes on the control. Both are needed.

### Required Fields

Indicate required fields. Don't rely on color or an asterisk alone:

```svelte
<Field.Field>
  <Field.FieldLabel for="name">
    Name <span class="text-destructive" aria-hidden="true">*</span>
    <span class="sr-only">(required)</span>
  </Field.FieldLabel>
  <Input id="name" required />
</Field.Field>
```

### Fieldset and Legend

Group related fields with `FieldSet` and `FieldLegend`, not a `div` with a heading:

```svelte
<Field.FieldSet>
  <Field.FieldLegend>Contact Information</Field.FieldLegend>
  <Field.FieldGroup>
    <!-- Field.Field entries -->
  </Field.FieldGroup>
</Field.FieldSet>
```

## Component-Specific Patterns

### Accordion

```svelte
<script lang="ts">
  import * as Accordion from "$lib/components/ui/accordion";
</script>

<Accordion.Root type="single">
  <Accordion.Item value="item-1">
    <!-- aria-expanded and aria-controls are applied by the primitive -->
    <Accordion.Trigger>Is it accessible?</Accordion.Trigger>
    <!-- Hidden when collapsed, announced when expanded -->
    <Accordion.Content>Yes. It follows the WAI-ARIA design pattern.</Accordion.Content>
  </Accordion.Item>
</Accordion.Root>
```

### Tabs

```svelte
<script lang="ts">
  import * as Tabs from "$lib/components/ui/tabs";
  let tab = $state("account");
</script>

<Tabs.Root bind:value={tab}>
  <Tabs.List>
    <!-- Arrow keys navigate, Space/Enter activates -->
    <Tabs.Trigger value="account">Account</Tabs.Trigger>
    <Tabs.Trigger value="password">Password</Tabs.Trigger>
  </Tabs.List>
  <!-- Hidden unless selected; aria-labelledby links to the trigger -->
  <Tabs.Content value="account">Account content</Tabs.Content>
  <Tabs.Content value="password">Password content</Tabs.Content>
</Tabs.Root>
```

### Select

```svelte
<script lang="ts">
  import * as Select from "$lib/components/ui/select";
  const themes = [
    { value: "light", label: "Light" },
    { value: "dark", label: "Dark" },
  ];
  let theme = $state("light");
</script>

<Select.Root type="single" items={themes} bind:value={theme}>
  <Select.Trigger aria-label="Choose theme">
    <Select.Value placeholder="Theme" />
  </Select.Trigger>
  <Select.Content>
    <Select.Group>
      {#each themes as t (t.value)}
        <Select.Item value={t.value} label={t.label}>{t.label}</Select.Item>
      {/each}
    </Select.Group>
  </Select.Content>
</Select.Root>
```

### Checkbox and Radio

```svelte
<script lang="ts">
  import { Checkbox } from "$lib/components/ui/checkbox";
  import { Label } from "$lib/components/ui/label";
  let accepted = $state(false);
</script>

<div class="flex items-center gap-2">
  <Checkbox id="terms" aria-describedby="terms-description" bind:checked={accepted} />
  <Label for="terms">Accept terms</Label>
</div>
<p id="terms-description" class="text-sm text-muted-foreground">
  You agree to our Terms of Service and Privacy Policy
</p>
```

### Alert

```svelte
<script lang="ts">
  import * as Alert from "$lib/components/ui/alert";
</script>

<Alert.Root variant="destructive" role="alert">
  <Alert.Title>Error</Alert.Title>
  <Alert.Description>Your session has expired</Alert.Description>
</Alert.Root>
```

## Color Contrast

Ensure sufficient contrast between text and background.

**WCAG Requirements:**
- **AA**: 4.5:1 for normal text, 3:1 for large text
- **AAA**: 7:1 for normal text, 4.5:1 for large text

**Use semantic tokens.** shadcn-svelte's tokens (`text-foreground`, `text-muted-foreground`, `bg-background`) are designed as contrast pairs. Raw palette values are not:

```svelte
<!-- Good: paired tokens -->
<p class="text-foreground">Text</p>
<p class="text-muted-foreground">Secondary text with accessible contrast</p>

<!-- Avoid: low contrast raw colors -->
<p class="text-neutral-400 dark:text-neutral-600">Hard to read</p>
```

Check any custom color you add to the theme (see `shadcn-theming.md`) against both light and dark backgrounds.

## Focus Indicators

Always provide visible focus indicators:

**Default focus ring:**
```svelte
<Button class="focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2">
  Button
</Button>
```

**Custom focus styles** (Tailwind v4 renamed the old `outline-none` behavior to `outline-hidden`):
```svelte
<a
  href="#"
  class="focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
>
  Link
</a>
```

**Don't remove focus styles:**
```svelte
<!-- Avoid -->
<button class="focus:outline-none">Bad</button>

<!-- Use focus-visible instead -->
<button class="focus-visible:ring-2">Good</button>
```

## Motion and Animation

Respect the reduced motion preference. In Svelte, check it in script with `prefersReducedMotion` from `svelte/motion` (see `ui-styling`'s animation guidance) or in CSS:

```css
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

In markup:
```svelte
<div class="transition-all motion-reduce:transition-none">
  Respects user preference
</div>
```

Transitions in Svelte (`transition:fly`, `in:`, `animate:flip`) run in JavaScript, and the CSS above doesn't stop them. Gate them with `prefersReducedMotion.current`:

```svelte
<script lang="ts">
  import { fly } from "svelte/transition";
  import { prefersReducedMotion } from "svelte/motion";
</script>

{#if open}
  <div transition:fly={{ y: prefersReducedMotion.current ? 0 : 12, duration: 200 }}>
    Panel
  </div>
{/if}
```

## Testing Checklist

- [ ] All interactive elements keyboard accessible
- [ ] Focus indicators visible
- [ ] Screen reader announces all content correctly
- [ ] Form errors announced and associated
- [ ] Color contrast meets WCAG AA
- [ ] Semantic HTML used
- [ ] ARIA labels provided for icon-only buttons
- [ ] Modal/dialog focus trap works
- [ ] Dropdown/select keyboard navigable
- [ ] Live regions announce updates
- [ ] Respects reduced motion preference (CSS and Svelte transitions)
- [ ] Works with browser zoom up to 200%
- [ ] Tab order logical
- [ ] Skip links provided for navigation

## Tools

**Testing tools:**
- Lighthouse accessibility audit
- axe DevTools browser extension
- NVDA/JAWS/VoiceOver screen readers
- Keyboard-only navigation testing
- Color contrast checkers (Contrast Ratio, WebAIM)

**Automated testing** (Playwright + axe):
```bash
npm install -D @axe-core/playwright
```

```ts
import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

test("home page has no detectable a11y violations", async ({ page }) => {
  await page.goto("/");
  const results = await new AxeBuilder({ page }).analyze();
  expect(results.violations).toEqual([]);
});
```
