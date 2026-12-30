# shadcn-svelte Component Reference

Catalog of shadcn-svelte components with usage patterns and installation. Svelte 5 (runes, snippets, `{@render}`), Tailwind CSS v4, Bits UI primitives.

For the full rules (forms, composition, icons) see the `shadcn-svelte` skill. This file is the quick catalog.

## Installation

**Add specific components:**
```bash
npx shadcn-svelte@latest add button
npx shadcn-svelte@latest add button card dialog  # Multiple
npx shadcn-svelte@latest add --all               # All components
npx shadcn-svelte@latest add                     # No args: interactive picker
```

Components install to the `ui` alias from `components.json`, usually `$lib/components/ui/<name>/`. Each folder has an `index.ts` barrel plus `.svelte` files.

**Import rule:** multi-part components use a namespace import (`import * as Dialog from "$lib/components/ui/dialog"`, then `Dialog.Content`). Single-part components use named imports (`import { Button } from ...`).

## Form & Input Components

### Button
```svelte
<script lang="ts">
  import { Button } from "$lib/components/ui/button";
  import PlusIcon from "@lucide/svelte/icons/plus";
</script>

<Button variant="default">Default</Button>
<Button variant="destructive">Delete</Button>
<Button variant="outline" size="sm">Small Outline</Button>
<Button variant="ghost" size="icon" aria-label="Add"><PlusIcon /></Button>
<Button variant="link">Link Style</Button>
```

Variants: `default | destructive | outline | secondary | ghost | link`
Sizes: `default | sm | lg | icon`

Icons inside a button take `data-icon` for spacing, and no sizing classes:
```svelte
<Button><PlusIcon data-icon="inline-start" />New</Button>
```

Button has no `isLoading`. For a pending state, put a `Spinner` in it and set `disabled`.

### Input and Label
```svelte
<script lang="ts">
  import { Input } from "$lib/components/ui/input";
  import { Label } from "$lib/components/ui/label";
</script>

<div class="grid gap-2">
  <Label for="email">Email</Label>
  <Input id="email" type="email" placeholder="you@example.com" />
</div>
```

Prefer `Field` (below) over hand-rolled `grid gap-2` for anything in a form.

### Field (form layout)
`Field` is the form layout primitive. Use it instead of `div` + `space-y-*`.

```svelte
<script lang="ts">
  import * as Field from "$lib/components/ui/field";
  import { Input } from "$lib/components/ui/input";
  import { Button } from "$lib/components/ui/button";

  let username = $state("");
  let email = $state("");
  let emailError = $derived(
    email && !email.includes("@") ? "Enter a valid email." : ""
  );

  function onsubmit(e: SubmitEvent) {
    e.preventDefault();
    if (emailError || !username) return;
    // submit
  }
</script>

<form {onsubmit}>
  <Field.FieldGroup>
    <Field.Field>
      <Field.FieldLabel for="username">Username</Field.FieldLabel>
      <Input id="username" placeholder="shadcn" bind:value={username} />
    </Field.Field>

    <Field.Field data-invalid={!!emailError}>
      <Field.FieldLabel for="email">Email</Field.FieldLabel>
      <Input id="email" type="email" bind:value={email} aria-invalid={!!emailError} />
      {#if emailError}
        <Field.FieldError>{emailError}</Field.FieldError>
      {:else}
        <Field.FieldDescription>We will never share it.</Field.FieldDescription>
      {/if}
    </Field.Field>

    <Button type="submit">Submit</Button>
  </Field.FieldGroup>
</form>
```

Validation is plain `$derived`. A form library is optional. If you add one (for example `sveltekit-superforms` with a zod adapter), follow its current docs for the Svelte 5 adapter. Don't copy an adapter import from memory.

### Select
```svelte
<script lang="ts">
  import * as Select from "$lib/components/ui/select";

  const themes = [
    { value: "light", label: "Light" },
    { value: "dark", label: "Dark" },
    { value: "system", label: "System" },
  ];
  let theme = $state("system");
</script>

<Select.Root type="single" items={themes} bind:value={theme}>
  <Select.Trigger class="w-[180px]">
    <Select.Value placeholder="Theme" />
  </Select.Trigger>
  <Select.Content>
    <Select.Group>
      {#each themes as theme (theme.value)}
        <Select.Item value={theme.value} label={theme.label}>{theme.label}</Select.Item>
      {/each}
    </Select.Group>
  </Select.Content>
</Select.Root>
```

Items always sit inside `Select.Group`. Pass `items` and `label` so the trigger shows the label, not the raw value.

### Checkbox
```svelte
<script lang="ts">
  import { Checkbox } from "$lib/components/ui/checkbox";
  import { Label } from "$lib/components/ui/label";
  let accepted = $state(false);
</script>

<div class="flex items-center gap-2">
  <Checkbox id="terms" bind:checked={accepted} />
  <Label for="terms">Accept terms</Label>
</div>
```

For a group of checkboxes or radios, wrap them in `Field.FieldSet` with a `Field.FieldLegend`, not a `div` with a heading.

### Radio Group
```svelte
<script lang="ts">
  import { RadioGroup, RadioGroupItem } from "$lib/components/ui/radio-group";
  import { Label } from "$lib/components/ui/label";
  let plan = $state("starter");
</script>

<RadioGroup bind:value={plan}>
  <div class="flex items-center gap-2">
    <RadioGroupItem value="starter" id="starter" />
    <Label for="starter">Starter</Label>
  </div>
  <div class="flex items-center gap-2">
    <RadioGroupItem value="pro" id="pro" />
    <Label for="pro">Pro</Label>
  </div>
</RadioGroup>
```

### Textarea
```svelte
<script lang="ts">
  import { Textarea } from "$lib/components/ui/textarea";
</script>

<Textarea placeholder="Type your message here." />
```

### Switch
```svelte
<script lang="ts">
  import { Switch } from "$lib/components/ui/switch";
  import { Label } from "$lib/components/ui/label";
  let airplane = $state(false);
</script>

<div class="flex items-center gap-2">
  <Switch id="airplane-mode" bind:checked={airplane} />
  <Label for="airplane-mode">Airplane Mode</Label>
</div>
```

Use `Switch` for settings (takes effect now), `Checkbox` for forms (takes effect on submit).

### Toggle Group (2–7 options)
```svelte
<script lang="ts">
  import * as ToggleGroup from "$lib/components/ui/toggle-group";
  let view = $state("list");
</script>

<ToggleGroup.Root type="single" bind:value={view}>
  <ToggleGroup.Item value="list">List</ToggleGroup.Item>
  <ToggleGroup.Item value="grid">Grid</ToggleGroup.Item>
  <ToggleGroup.Item value="board">Board</ToggleGroup.Item>
</ToggleGroup.Root>
```

Option sets use `ToggleGroup`, not a loop of `Button`s with manual active state.

### Date Picker
Built from `Calendar` in a `Popover`. The calendar works with `@internationalized/date` values. Check the installed `calendar` and `date-picker` docs for the exact value type and the bind target before writing it. Shape:

```svelte
<Popover.Root bind:open>
  <Popover.Trigger>
    {#snippet child({ props })}
      <Button variant="outline" {...props}>
        <CalendarIcon data-icon="inline-start" />
        {value ? df.format(value.toDate(getLocalTimeZone())) : "Pick a date"}
      </Button>
    {/snippet}
  </Popover.Trigger>
  <Popover.Content class="w-auto p-0">
    <Calendar type="single" bind:value />
  </Popover.Content>
</Popover.Root>
```

## Layout & Navigation

### Card
```svelte
<script lang="ts">
  import * as Card from "$lib/components/ui/card";
  import { Button } from "$lib/components/ui/button";
</script>

<Card.Root>
  <Card.Header>
    <Card.Title>Card Title</Card.Title>
    <Card.Description>Card Description</Card.Description>
  </Card.Header>
  <Card.Content>
    <p>Card Content</p>
  </Card.Content>
  <Card.Footer>
    <Button>Action</Button>
  </Card.Footer>
</Card.Root>
```

Use the full composition: `Header`, `Title`, `Description`, `Content`, `Footer`. Don't dump everything into `Content`.

### Tabs
```svelte
<script lang="ts">
  import * as Tabs from "$lib/components/ui/tabs";
  let tab = $state("account");
</script>

<Tabs.Root bind:value={tab}>
  <Tabs.List>
    <Tabs.Trigger value="account">Account</Tabs.Trigger>
    <Tabs.Trigger value="password">Password</Tabs.Trigger>
  </Tabs.List>
  <Tabs.Content value="account">Account settings</Tabs.Content>
  <Tabs.Content value="password">Password settings</Tabs.Content>
</Tabs.Root>
```

`Tabs.Trigger` must sit inside `Tabs.List`.

### Accordion
```svelte
<script lang="ts">
  import * as Accordion from "$lib/components/ui/accordion";
</script>

<Accordion.Root type="single">
  <Accordion.Item value="item-1">
    <Accordion.Trigger>Is it accessible?</Accordion.Trigger>
    <Accordion.Content>Yes. It adheres to the WAI-ARIA design pattern.</Accordion.Content>
  </Accordion.Item>
  <Accordion.Item value="item-2">
    <Accordion.Trigger>Is it styled?</Accordion.Trigger>
    <Accordion.Content>Yes. Styles are Tailwind classes you can change.</Accordion.Content>
  </Accordion.Item>
</Accordion.Root>
```

### Navigation Menu
```svelte
<script lang="ts">
  import * as NavigationMenu from "$lib/components/ui/navigation-menu";
</script>

<NavigationMenu.Root>
  <NavigationMenu.List>
    <NavigationMenu.Item>
      <NavigationMenu.Trigger>Getting Started</NavigationMenu.Trigger>
      <NavigationMenu.Content>
        <NavigationMenu.Link href="/introduction">Introduction</NavigationMenu.Link>
        <NavigationMenu.Link href="/installation">Installation</NavigationMenu.Link>
      </NavigationMenu.Content>
    </NavigationMenu.Item>
  </NavigationMenu.List>
</NavigationMenu.Root>
```

Leave room for the content. Don't clip it with an `overflow-hidden` ancestor.

## Overlays & Dialogs

Overlays (Dialog, Sheet, Drawer, AlertDialog, Popover) handle their own stacking. Never add `z-50` or `z-[999]`. Dialog, Sheet and Drawer always need a `Title`, for accessibility. Use `class="sr-only"` to hide it visually.

### Dialog
```svelte
<script lang="ts">
  import * as Dialog from "$lib/components/ui/dialog";
  import { Button } from "$lib/components/ui/button";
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
      <Dialog.Title>Edit profile</Dialog.Title>
      <Dialog.Description>Changes apply after you save.</Dialog.Description>
    </Dialog.Header>
  </Dialog.Content>
</Dialog.Root>
```

Use `{#snippet child({ props })}` to put your own button on the trigger. Don't nest a `<button>` in a `<button>`.

### Drawer
```svelte
<script lang="ts">
  import * as Drawer from "$lib/components/ui/drawer";
  import { Button } from "$lib/components/ui/button";
</script>

<Drawer.Root>
  <Drawer.Trigger>Open</Drawer.Trigger>
  <Drawer.Content>
    <Drawer.Header>
      <Drawer.Title>Title</Drawer.Title>
      <Drawer.Description>Description</Drawer.Description>
    </Drawer.Header>
    <Drawer.Footer>
      <Button>Submit</Button>
      <Drawer.Close>Cancel</Drawer.Close>
    </Drawer.Footer>
  </Drawer.Content>
</Drawer.Root>
```

### Popover
```svelte
<script lang="ts">
  import * as Popover from "$lib/components/ui/popover";
</script>

<Popover.Root>
  <Popover.Trigger>Open</Popover.Trigger>
  <Popover.Content>Content here</Popover.Content>
</Popover.Root>
```

### Toast (svelte-sonner)
Toasts use `svelte-sonner`. Mount the `Toaster` once in the root layout, then call `toast()`:

```svelte
<!-- src/routes/+layout.svelte -->
<script lang="ts">
  import { Toaster } from "$lib/components/ui/sonner";
  let { children } = $props();
</script>

<Toaster />
{@render children()}
```

```svelte
<script lang="ts">
  import { toast } from "svelte-sonner";
  import { Button } from "$lib/components/ui/button";
</script>

<Button
  onclick={() =>
    toast("Scheduled: Catch up", {
      description: "Friday, February 10, 2023 at 5:57 PM",
    })}
>
  Show Toast
</Button>
```

### Command
```svelte
<script lang="ts">
  import * as Command from "$lib/components/ui/command";
</script>

<Command.Root>
  <Command.Input placeholder="Type a command or search..." />
  <Command.List>
    <Command.Empty>No results found.</Command.Empty>
    <Command.Group heading="Suggestions">
      <Command.Item>Calendar</Command.Item>
      <Command.Item>Search Emoji</Command.Item>
      <Command.Item>Calculator</Command.Item>
    </Command.Group>
  </Command.List>
</Command.Root>
```

Items always sit inside `Command.Group`.

### Alert Dialog
```svelte
<script lang="ts">
  import * as AlertDialog from "$lib/components/ui/alert-dialog";
  import { Button } from "$lib/components/ui/button";
</script>

<AlertDialog.Root>
  <AlertDialog.Trigger>
    {#snippet child({ props })}
      <Button variant="destructive" {...props}>Delete</Button>
    {/snippet}
  </AlertDialog.Trigger>
  <AlertDialog.Content>
    <AlertDialog.Header>
      <AlertDialog.Title>Absolutely sure?</AlertDialog.Title>
      <AlertDialog.Description>
        This permanently deletes your account and removes data from servers.
      </AlertDialog.Description>
    </AlertDialog.Header>
    <AlertDialog.Footer>
      <AlertDialog.Cancel>Cancel</AlertDialog.Cancel>
      <AlertDialog.Action>Continue</AlertDialog.Action>
    </AlertDialog.Footer>
  </AlertDialog.Content>
</AlertDialog.Root>
```

## Feedback & Status

### Alert
```svelte
<script lang="ts">
  import * as Alert from "$lib/components/ui/alert";
</script>

<Alert.Root>
  <Alert.Title>Heads up!</Alert.Title>
  <Alert.Description>You can add components using the CLI.</Alert.Description>
</Alert.Root>

<Alert.Root variant="destructive">
  <Alert.Title>Error</Alert.Title>
  <Alert.Description>Session expired. Please log in.</Alert.Description>
</Alert.Root>
```

### Progress
```svelte
<script lang="ts">
  import { Progress } from "$lib/components/ui/progress";
</script>

<Progress value={33} max={100} />
```

### Skeleton
```svelte
<script lang="ts">
  import { Skeleton } from "$lib/components/ui/skeleton";
</script>

<div class="flex items-center gap-4">
  <Skeleton class="size-12 rounded-full" />
  <div class="grid gap-2">
    <Skeleton class="h-4 w-64" />
    <Skeleton class="h-4 w-52" />
  </div>
</div>
```

Use `Skeleton` for loading placeholders. Don't write a custom `animate-pulse` div.

## Display Components

### Table
Tables are plain HTML composition in Svelte. Use `{#each}` with a keyed block:

```svelte
<script lang="ts">
  import * as Table from "$lib/components/ui/table";

  const invoices = [
    { id: "INV001", status: "Paid", amount: "$250.00" },
    { id: "INV002", status: "Pending", amount: "$150.00" },
  ];
</script>

<Table.Root>
  <Table.Caption>Recent invoices</Table.Caption>
  <Table.Header>
    <Table.Row>
      <Table.Head>Invoice</Table.Head>
      <Table.Head>Status</Table.Head>
      <Table.Head class="text-right">Amount</Table.Head>
    </Table.Row>
  </Table.Header>
  <Table.Body>
    {#each invoices as invoice (invoice.id)}
      <Table.Row>
        <Table.Cell>{invoice.id}</Table.Cell>
        <Table.Cell>{invoice.status}</Table.Cell>
        <Table.Cell class="text-right">{invoice.amount}</Table.Cell>
      </Table.Row>
    {/each}
  </Table.Body>
</Table.Root>
```

### Avatar
```svelte
<script lang="ts">
  import * as Avatar from "$lib/components/ui/avatar";
</script>

<Avatar.Root>
  <Avatar.Image src="https://github.com/shadcn.png" alt="@shadcn" />
  <Avatar.Fallback>CN</Avatar.Fallback>
</Avatar.Root>
```

`Avatar.Fallback` is required. It shows when the image fails to load.

### Badge
```svelte
<script lang="ts">
  import { Badge } from "$lib/components/ui/badge";
</script>

<Badge>Default</Badge>
<Badge variant="secondary">Secondary</Badge>
<Badge variant="destructive">Destructive</Badge>
<Badge variant="outline">Outline</Badge>
```

## Tailwind v4 notes for this file

- Utilities in these examples target Tailwind v4 (`size-*`, `gap-*`, `grid` without `space-y-*`). See `tailwind-utilities.md`.
- Components use semantic tokens (`bg-primary`, `text-muted-foreground`), defined in the global CSS. See `shadcn-theming.md`.
