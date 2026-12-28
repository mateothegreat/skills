---
name: svelte-modal-manager
description: Guidance on integrating a modal manager into a Svelte project.
---

# Implementation Guide: `@mateothegreat/svelte5-modal-manager`

## 0. Meta

| Field      | Value                                                                                                                                                              |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Repo       | `github.com/mateothegreat/svelte5-modal-manager` (`package.json:L13-16`), analyzed at local path                                                                   |
| Commit     | `3db2da8`, git tag `0.8.4`. `package.json:L3` says `0.8.3`; `origin/main` is 2 release-bot commits ahead (version bump and changelog only). npm `latest` = `0.8.4` |
| Date       | 2026-12-19                                                                                                                                                         |
| Languages  | TypeScript, Svelte                                                                                                                                                 |
| Framework  | Svelte 5, peer `^5.0.0` (`package.json:L47-49`); analyzed against installed 5.56.10                                                                                |
| Tooling    | `@sveltejs/package` 2.5.8, vitest 4.1.11, svelte-check 4.7.6, TypeScript 5.9.3, Node 24 in CI (`.github/workflows/publish.yaml:L36`)                               |
| License    | None declared: no `LICENSE` file, no `license` field in `package.json`                                                                                             |
| Confidence | High for runtime behavior: all of `src/lib` was read and key behaviors were executed. Medium for bundlers other than Vite + `@sveltejs/vite-plugin-svelte`         |

Evidence markers:

- `[P]`: confirmed by a throwaway runtime probe (Svelte 5.56.10, jsdom 30.0.1, vitest with `resolve.conditions: ["browser"]`). The probe files were deleted afterward.
- `[T]`: confirmed by svelte-check against `dist/*.d.ts` with `strict: true`.

There is no root `README.md`. "README" below means `docs/readme.md`.

## 1. Purpose & Mental Model

- The library opens Svelte 5 components as modals imperatively. It needs no host or provider component.
- The core abstraction is a module-level singleton `manager` that owns a reactive registry of `ModalInstance` objects (`src/lib/manager.ts:L17,L126`).
- `manager.open()` mounts an internal wrapper (`src/lib/modal.svelte`) into `document.body` with Svelte's `mount()`. The wrapper renders backdrop, dialog container, and your component (`src/lib/manager.ts:L42-48`).
- Your component receives `instance` plus your payload as props (`src/lib/modal.svelte:L129`).
- `close()` calls `unmount()` and removes the registry entry (`src/lib/manager.ts:L59-69`).

## 2. Install & Setup

```bash
npm install @mateothegreat/svelte5-modal-manager
```

Source: `docs/readme.md:L25-27`.

| Requirement     | Detail                                                                                                                                                                                                                                                                                                                                                                    | Evidence                                               |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------ |
| Peer dependency | `svelte >= 5 / sveltekit` >=3                                                                                                                                                                                                                                                                                                                                             | `package.json:L47-49`                                  |
| Bundler         | Must apply the `svelte` export condition and compile `.svelte` and `.svelte.js` files from `node_modules`. The package ships uncompiled (`dist/modal.svelte`; `dist/instance.svelte.js` contains `$state`). Vite 6.2.0 + `@sveltejs/vite-plugin-svelte` 7.3.0 resolves `.` to `dist/index.js` `[P]`. Vite without the plugin and plain Node ESM fail to resolve `.` `[P]` | `package.json:L6-12`                                   |
| Import path     | Package root only. No subpath resolves to a file `[P][T]`                                                                                                                                                                                                                                                                                                                 | `package.json:L6-12`                                   |
| Runtime         | Browser only. `open()` reads `document`                                                                                                                                                                                                                                                                                                                                   | `src/lib/manager.ts:L31,L43`                           |
| Host component  | None. Do not mount anything                                                                                                                                                                                                                                                                                                                                               | `src/lib/manager.ts:L42-48`                            |
| Styles          | No stylesheet ships. The default dialog class is a Tailwind utility string that uses `background` and `foreground` theme tokens. Supply `dialog.class` if you lack those                                                                                                                                                                                                  | `src/lib/modal.svelte:L58-61`, `demo/src/app.css:L3-7` |

Minimum bootstrap (from `docs/readme.md:L80-97,L129-148`; `[T]`):

```svelte
<!-- hello-modal.svelte -->
<script lang="ts">
  import type { ModalProps } from "@mateothegreat/svelte5-modal-manager";

  let { instance }: ModalProps = $props();
</script>

<h2 id="hello-title">Hello</h2>
<button onclick={() => instance.close()}>Close</button>
```

```svelte
<!-- app.svelte -->
<script lang="ts">
  import { manager } from "@mateothegreat/svelte5-modal-manager";
  import HelloModal from "./hello-modal.svelte";
</script>

<button
  onclick={() => manager.open({ component: HelloModal, blurrable: true })}
  >Open</button>
```

## 3. Architecture

### File map

| Path                                  | Responsibility                                                                                     |
| ------------------------------------- | -------------------------------------------------------------------------------------------------- |
| `src/lib/index.ts`                    | Public entry; the only export surface (`L1-6`)                                                     |
| `src/index.ts`                        | `export * from "./lib"`. Not part of the build output, because `svelte-package` packages `src/lib` |
| `src/lib/manager.ts`                  | `ModalManager` class and `manager` singleton: open, close, focus, reorder                          |
| `src/lib/instance.svelte.ts`          | `ModalInstance`: per-modal handle with `$state` fields `index`, `props`, `top`                     |
| `src/lib/config.ts`                   | `ModalConfig` class: option fields and id generation                                               |
| `src/lib/modal.svelte`                | Internal wrapper: backdrop, dialog container, blur and key handling                                |
| `src/lib/keybindings.ts`              | `Key`, `Modifier`, `KeyBinding`, `KeyBindingFn`, `EscapeKeyBinding`                                |
| `src/lib/props.ts`                    | `ModalProps<P>` type                                                                               |
| `src/lib/utilities.svelte.ts`         | `ReactiveMap`: a `Map` with a `$state` version signal                                              |
| `src/lib/*.test.ts`                   | Vitest unit tests (config, type-level, Escape binding). None mounts a component                    |
| `demo/`                               | Vite demo app. It aliases the package to `../src/lib` (`demo/vite.config.ts:L15-19`)               |
| `docs/readme.md`, `docs/changelog.md` | Docs; the changelog is generated by CI                                                             |
| `dist/`, `.svelte-kit/`               | Generated and gitignored (`.gitignore:L1-3`)                                                       |

### Data flow

```text
caller ── manager.open(config) ──► new ModalInstance(config)      instance.svelte.ts:L26-29
                                   ├─ instance.config = new ModalConfig(config)  (shallow copy, id generated)
                                   └─ instance.props  = config.props             ($state)
        manager.instances.set(id, instance)                       manager.ts:L40
        mount(Modal, { target: document.body, props: { instance } })  manager.ts:L42-48
        reorder(): index = 0..n-1, top = highest index            manager.ts:L111-123
                                   │
Modal wrapper ── <Body {...instance.props} {instance} /> ──► your component   modal.svelte:L129,L152
                                   │
instance.close() ─► manager.close(id) ─► unmount(overlay) ─► instances.delete(id) ─► reorder()
```

### Lifecycle

1. **Init:** importing the package constructs `manager` (`src/lib/manager.ts:L126`). It touches no DOM.
2. **Open:** the sequence in `open()` is duplicate-id check, instance creation, registration, mount, reorder (`src/lib/manager.ts:L30-53`).
3. **Listener attach:** the wrapper adds a `document` `keydown` listener in `onMount`, only when `keybindings` is non-empty at mount (`src/lib/modal.svelte:L41-44`). It is not active until Svelte flushes effects `[P]`.
4. **Close:** `unmount`, then registry delete, then reorder (`src/lib/manager.ts:L59-69`). `onDestroy` removes the `keydown` listener (`src/lib/modal.svelte:L46-51`).

### Key invariants

- One registry entry per open modal, keyed by `instance.config.id` (`src/lib/manager.ts:L40`).
- After any open or close, `index` values are `0..n-1` and exactly one instance (the highest index) has `top === true` (`src/lib/manager.ts:L111-123`) `[P]`.
- The `id` is also the DOM `id` of the wrapper's root element (`src/lib/modal.svelte:L104,L134`).
- The real `ModalInstance` always wins over a payload key named `instance` (`src/lib/modal.svelte:L129`) `[P]`.

### Rendered DOM contract

With a backdrop (`backdrop` undefined, `true`, or an object; `src/lib/modal.svelte:L101-131`) `[P]`:

```html
<div
  id="{id}"
  class="{backdrop.class} modal-backdrop"
  style="position:fixed; z-index:9999; top/right/bottom/left:0;
     background-color:rgba(0,0,0,0.5); backdrop-filter:blur(4px); transition:all 500ms;
     display:flex; justify-content:center; align-items:center"
  {...backdrop.attributes}
>
  <div
    aria-modal="true"
    role="dialog"
    class="{dialog.class} modal-content"
    {...dialog.attributes}
  >
    <YourComponent {...instance.props} {instance} />
  </div>
</div>
```

With `backdrop: false` (`src/lib/modal.svelte:L132-153`) `[P]`:

```html
<div
  id="{id}"
  aria-modal="true"
  role="dialog"
  class="{dialog.class} modal-content"
  {...dialog.attributes}
  style="position:fixed; z-index:9999; top/right/bottom/left:0; transition:all 500ms;
            display:flex; justify-content:center; align-items:center"
>
  <YourComponent {...instance.props} {instance} />
</div>
```

## 4. Public API Reference

| Tier                                     | Members                                                                                                                                                                                                                   |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Public** (exported and documented)     | `manager.open(config)`, `manager.close(id)`, `ModalConfig`, `ModalProps`, `ModalInstance` (`close()`, `config`, `props`), `Key`, `KeyBinding`                                                                             |
| **Semi-public** (exported, undocumented) | `EscapeKeyBinding`, `KeyBindingFn`, `ModalManager` type, `manager.focus`, `manager.instances`, `open(component)`, the second argument of `open`, `instance.focus()`, `instance.index`, `instance.top`, `instance.manager` |
| **Internal** (not exported)              | `Modifier`, `ReactiveMap`, `modal.svelte`, the `ModalConfig` and `ModalInstance` constructors, `instance.overlay`, `instance.element`                                                                                     |

Use the Public tier by default.

### `manager` — constant (singleton `ModalManager`)

Signature: `export const manager = new ModalManager();`
Source: `src/lib/manager.ts:L126`

#### `manager.open` — method

Signature: `open<P = unknown>(config: ModalConfig<P> | Component<any>, props?: P): ModalInstance<P>`

| Param    | Type                                                   | Required | Default | Meaning                                                                                          |
| -------- | ------------------------------------------------------ | -------- | ------- | ------------------------------------------------------------------------------------------------ |
| `config` | `ModalConfig<P>` object literal, or a Svelte component | yes      | —       | A component is wrapped as `new ModalConfig({ component })` (`L35`)                               |
| `props`  | `P`                                                    | no       | —       | **Do not use.** It is spread onto the internal wrapper, not onto your component (`L44-47`) `[P]` |

Returns: `ModalInstance<P>`, the handle for this modal.

Side effects:

- Registers the instance, mounts the wrapper into `document.body`, and makes the new modal `top` (`L39-50`).
- `P` is inferred from `config.props` when not given explicitly `[T]`.

Throws and edge cases:

- Throws `Error('modal with id (or an element with the same id) "<id>" already exists')` when the config has an `id` key and any DOM element has that id (`L31-33`) `[P]`.
- Throws `ReferenceError` without a DOM (`L31,L43`).
- The instance is registered before mount (`L40-42`). If mount throws, the entry stays in `instances` with `overlay` undefined `[P]`.
- A falsy `id` (`""`, `undefined`) is replaced by a random id (`src/lib/config.ts:L100`) `[P]`.

Source: `src/lib/manager.ts:L30-53`

#### `manager.close` — method

Signature: `close(id: string): void`

Side effects: `unmount(overlay)`, `instances.delete(id)`, reorder. The wrapper is gone from the DOM after flush `[P]`. `unmount` is called without `{ outro: true }` (`L60`).

Throws and edge cases:

- An unknown id or a second close throws in Svelte DEV builds: `TypeError: Cannot use 'in' operator to search for 'Symbol($state)' in undefined` `[P]`. It is thrown before the delete runs.
- `UNVERIFIED:` non-DEV builds appear to no-op, per `node_modules/svelte/src/internal/client/render.js:L317-334`. Running a production build would verify it.
- `L64-66` is dead code: `Object.values` of a `Map` is empty `[P]`.

Source: `src/lib/manager.ts:L59-69`

#### `manager.focus` — method (semi-public)

Signature: `focus(id: string)`

Side effects: sets the target's `top = true` and `index = n-1`, and shifts the others down (`L79-105`) `[P]`. It does not change DOM order or z-index `[P]`.

Throws: `Error("modal with id <id> not found")` (`L77`) `[P]`.

Source: `src/lib/manager.ts:L75-106`

#### `manager.instances` — property (semi-public)

Signature: `instances = new ReactiveMap<string, ModalInstance<any>>();`

- Reactive reads: `size`, `get`, `keys`, `values`, `entries`, `forEach`, and iteration (`src/lib/utilities.svelte.ts:L9-61`).
- `has` is not overridden, so it is not reactive (`src/lib/utilities.svelte.ts:L6-62`).
- Treat it as read-only.

Source: `src/lib/manager.ts:L17`

### `ModalManager` — type (class, exported type-only)

The class of `manager`. The entry point exports it with `export type` (`src/lib/index.ts:L5`), so consumers cannot construct another manager.
Source: `src/lib/manager.ts:L9-124`

### `ModalConfig` — type (class, exported type-only)

Pass an object literal. `new ModalConfig()` is unavailable from the entry point (`src/lib/index.ts:L1`).

```ts
// src/lib/config.ts:L8-66 (JSDoc and constructor omitted)
export class ModalConfig<P = unknown> {
  id?: string;
  backdrop?:
    | {
        class?: string;
        attributes?: Record<string, string>;
      }
    | boolean;
  dialog?: {
    class?: string;
    attributes?: Record<string, string>;
  };
  component: Component<any, any, any>;
  props?: P;
  blurrable?: boolean;
  keybindings?: KeyBinding<P>[];
```

| Field         | Required | Default                                                | Meaning                                                                                                                                                         |
| ------------- | -------- | ------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `component`   | yes      | —                                                      | Component rendered inside the dialog container                                                                                                                  |
| `id`          | no       | `Math.random().toString(36).substring(2, 15)` (`L100`) | Registry key and DOM id. Must be unique among modals and DOM ids                                                                                                |
| `props`       | no       | `undefined`                                            | Payload. Spread onto your component and stored at `instance.props` (`src/lib/modal.svelte:L129`; `src/lib/instance.svelte.ts:L28`)                              |
| `backdrop`    | no       | enabled                                                | `undefined` or `true` gives a backdrop with class `modal-backdrop`. `false` gives none. An object sets `class` and `attributes` (`src/lib/modal.svelte:L70-91`) |
| `dialog`      | no       | see below                                              | `class` and `attributes` for the dialog container                                                                                                               |
| `blurrable`   | no       | off                                                    | Close on `mousedown` directly on the backdrop, only when `instance.top` (`src/lib/modal.svelte:L14-20`) `[P]`                                                   |
| `keybindings` | no       | none                                                   | See `KeyBinding`                                                                                                                                                |

Defaults and edge cases:

- Without `dialog.class`, the class is `"text-foreground max-h-[90vh] w-[min(100vw-2rem,28rem)] overflow-y-auto rounded-xl border p-6 shadow-lg bg-background backdrop-blur"` (`src/lib/modal.svelte:L58-61`).
- `role="dialog"` and `aria-modal="true"` are always rendered. `dialog.attributes` is spread after them and can override them (`src/lib/modal.svelte:L124-128`).
- `instance.config` is a shallow copy. The wrapper writes defaults into the shared `dialog` object, so your `dialog` object gains `class` and `attributes` (`src/lib/modal.svelte:L54-68`) `[P]`.
- `backdrop.attributes.style` replaces the entire inline backdrop style, because the spread comes after `style` (`src/lib/modal.svelte:L105-121`) `[P]`.
- With `backdrop: false`, the inline style comes after the spread and cannot be overridden by attributes (`src/lib/modal.svelte:L139-151`).
- With `backdrop: false`, `blurrable` does nothing: that branch has no handler (`src/lib/modal.svelte:L133-153`) `[P]`.

Source: `src/lib/config.ts:L8-102`

### `ModalInstance` — type (class, exported type-only)

```ts
// src/lib/instance.svelte.ts:L4-44 (comments and constructor omitted)
export class ModalInstance<P = unknown> {
  manager: ModalManager;
  config: ModalConfig<P>;
  element?: HTMLElement;
  overlay?: any;
  index = $state(-1);
  props = $state<P | undefined>(undefined);
  top = $state(false);

  focus() {
    this.manager.focus(this.config.id);
  }
  close() {
    this.manager.close(this.config.id);
  }
}
```

| Member               | Meaning                                                                                                                                                                                                                                                                          |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `close()`            | Same as `manager.close(config.id)`, with the same double-close behavior                                                                                                                                                                                                          |
| `focus()`            | Same as `manager.focus(config.id)`                                                                                                                                                                                                                                               |
| `config`             | Copy of your config. `config.id` is always a string at runtime. `config.props` is your original payload object `[P]`                                                                                                                                                             |
| `props`              | `$state` copy of the payload. Plain objects are proxied. Mutating or reassigning it re-renders the modal, but the original object is not written `[P]`. Nested `$state` objects keep their identity and stay live `[P]`. It is `undefined` when `config.props` was omitted `[P]` |
| `index`, `top`       | Reactive stack position. Read-only for consumers                                                                                                                                                                                                                                 |
| `manager`            | The owning manager                                                                                                                                                                                                                                                               |
| `overlay`, `element` | Internal. `overlay` is the `mount()` handle. `element` is never assigned `[P]`                                                                                                                                                                                                   |

Type traps in the published `.d.ts` (`[T]`):

- `props` is typed `P`, not `P | undefined`. The repo builds with `strictNullChecks: false` (`tsconfig.json:L10`).
- `config.id` is typed `string | undefined`.
- `P` is `unknown` when neither the generic nor `props` is given.

Source: `src/lib/instance.svelte.ts:L4-45`

### `ModalProps` — type

```ts
// src/lib/props.ts:L91-104
export type ModalProps<P = unknown> = Omit<P, "instance"> & {
  instance: ModalInstance<P>;
  dialog?: {
    class?: string;
    attributes?: Record<string, string>;
  };
  backdrop?:
    | boolean
    | null
    | {
        class?: string;
        attributes?: Record<string, string>;
      };
};
```

Use it as the `$props()` type of a modal component. The wrapper passes only `{...instance.props}` and `instance` (`src/lib/modal.svelte:L129`). `dialog` and `backdrop` arrive only if your payload contains them; read those from `instance.config` instead.
Source: `src/lib/props.ts:L91-104`

### `Key` — enum

```ts
// src/lib/keybindings.ts:L31-39
export enum Key {
  Escape = "Escape",
  Enter = "Enter",
  Tab = "Tab",
  Shift = "Shift",
  Ctrl = "Ctrl",
  Alt = "Alt",
  Meta = "Meta",
}
```

- A binding matches when `e.key === binding.key` (`src/lib/modal.svelte:L25`).
- `Key.Ctrl` never matches a real event: the browser reports `"Control"` `[P]`.
- String literals are rejected by the type `[T]`.

Source: `src/lib/keybindings.ts:L31-39`

### `KeyBinding` — type

```ts
// src/lib/keybindings.ts:L6-21 (JSDoc omitted)
export type KeyBinding<P = unknown> = {
  key: Key;
  modifiers?: Modifier | Modifier[];
  fn: KeyBindingFn<P>;
};
```

Behavior (`src/lib/modal.svelte:L22-52`):

- One `document` `keydown` listener exists per modal whose `keybindings` is non-empty at mount.
- Handlers are not gated on `instance.top`. Every open modal with a matching binding fires `[P]`.
- The first matching binding in array order wins per modal; the handler then returns (`L33-36`).
- `modifiers` lists required modifiers. Extra pressed modifiers do not prevent a match `[P]`.
- `fn` is awaited (`L34`). It receives only the instance, not the event.
- `Modifier` is not exported (`src/lib/index.ts:L3`), and string literals are rejected `[T]`. `modifiers` is therefore unusable through the public API.

Source: `src/lib/keybindings.ts:L6-21`

### `KeyBindingFn` — type (semi-public)

Signature: `export type KeyBindingFn<P> = (instance: ModalInstance<P>) => void | Promise<void>;`
Source: `src/lib/keybindings.ts:L26`

### `EscapeKeyBinding` — constant (semi-public)

```ts
// src/lib/keybindings.ts:L78-81
export const EscapeKeyBinding = {
  key: Key.Escape,
  fn: <T>(inst: ModalInstance<T>) => inst.close(),
} satisfies KeyBinding;
```

- Assignable to any `KeyBinding<P>[]` (`src/lib/keybindings.test.ts:L46-52`).
- It is not gated on `top`. One Escape press closes every open modal that uses it `[P]`.

Source: `src/lib/keybindings.ts:L78-81`

## 5. Canonical Usage Patterns

### 1. Open and close

Goal: open a modal from a click, and close it from inside.
Code: the bootstrap in §2.
Result: a backdrop and dialog are appended to `document.body`. The Close button or a `mousedown` on the backdrop removes them.
Source: `docs/readme.md:L80-97,L260-277`; `[T]`.

### 2. Typed payload and callback

```ts
// rename.ts
import {
  manager,
  type ModalInstance,
} from "@mateothegreat/svelte5-modal-manager";
import RenameModal from "./rename-modal.svelte";

export type RenameProps = { name: string; onsave: (name: string) => void };

export const openRename = (
  name: string,
  onsave: (name: string) => void,
): ModalInstance<RenameProps> =>
  manager.open<RenameProps>({
    component: RenameModal,
    blurrable: true,
    props: { name, onsave },
  });
```

```svelte
<!-- rename-modal.svelte -->
<script lang="ts">
  import type { ModalProps } from "@mateothegreat/svelte5-modal-manager";
  import type { RenameProps } from "./rename";

  let { instance, name, onsave }: ModalProps<RenameProps> = $props();
</script>

<p>Rename "{name}" to "{name.toUpperCase()}"?</p>
<button
  onclick={() => {
    onsave(name.toUpperCase());
    instance.close();
  }}>Save</button>
<button onclick={() => instance.close()}>Cancel</button>
```

Result: `name` and `onsave` arrive as direct props. A wrong payload type fails type-checking `[T]`.
Source: composed from `docs/readme.md:L103-120` and `demo/src/lib/basicsettings.svelte.ts:L16-31`; `[T]`.

### 3. Live shared state

```ts
// counter.svelte.ts
import {
  manager,
  type ModalInstance,
} from "@mateothegreat/svelte5-modal-manager";
import CounterModal from "./counter-modal.svelte";

export type CounterProps = { state: { count: number } };

const shared = $state({ count: 0 });

export const increment = (): void => {
  shared.count += 1;
};

export const openCounter = (): ModalInstance<CounterProps> =>
  manager.open<CounterProps>({
    component: CounterModal,
    props: { state: shared },
  });
```

```svelte
<!-- counter-modal.svelte -->
<script lang="ts">
  import type { ModalProps } from "@mateothegreat/svelte5-modal-manager";
  import type { CounterProps } from "./counter.svelte";

  let { instance, state }: ModalProps<CounterProps> = $props();
</script>

<p>{state.count}</p>
<button onclick={() => (state.count += 1)}>+1</button>
<button onclick={() => instance.close()}>Close</button>
```

Result: the modal re-renders when `increment()` runs outside it, and the outside state sees the modal's writes `[P]`.
Source: `demo/src/lib/basicsettings.svelte.ts:L7-31`, `demo/src/lib/basic.svelte:L15-19`; `[T]`.

### 4. Escape closes only the top modal, with custom styling and labelling

```ts
// escape.ts
import {
  Key,
  manager,
  type KeyBinding,
} from "@mateothegreat/svelte5-modal-manager";
import HelloModal from "./hello-modal.svelte";

export const closeTopOnEscape: KeyBinding = {
  key: Key.Escape,
  fn: (instance) => {
    if (instance.top) instance.close();
  },
};

export const openHello = () =>
  manager.open({
    component: HelloModal,
    keybindings: [closeTopOnEscape],
    dialog: {
      class: "my-dialog",
      attributes: {
        role: "dialog",
        "aria-modal": "true",
        "aria-labelledby": "hello-title",
      },
    },
    backdrop: {
      class: "my-backdrop",
      attributes: { "data-testid": "hello-backdrop" },
    },
  });
```

Result: with stacked modals, each Escape press closes one modal. The dialog container has class `my-dialog modal-content`.
Source: composed from `demo/src/lib/escapable.ts:L26-62` and `docs/readme.md:L232-251`; `[T]`.

### 5. Promise-based confirm

```ts
// confirm.ts
import { Key, manager } from "@mateothegreat/svelte5-modal-manager";
import ConfirmModal from "./confirm-modal.svelte";

export type ConfirmProps = { message: string; done: (ok: boolean) => void };

export const confirm = (message: string): Promise<boolean> =>
  new Promise<boolean>((resolve) => {
    manager.open<ConfirmProps>({
      component: ConfirmModal,
      props: { message, done: resolve },
      keybindings: [
        {
          key: Key.Escape,
          fn: (instance) => {
            if (!instance.top) return;
            resolve(false);
            instance.close();
          },
        },
      ],
    });
  });
```

```svelte
<!-- confirm-modal.svelte -->
<script lang="ts">
  import type { ModalProps } from "@mateothegreat/svelte5-modal-manager";
  import type { ConfirmProps } from "./confirm";

  let { instance, message, done }: ModalProps<ConfirmProps> = $props();

  const finish = (ok: boolean) => {
    done(ok);
    instance.close();
  };
</script>

<p>{message}</p>
<button onclick={() => finish(false)}>Cancel</button>
<button onclick={() => finish(true)}>OK</button>
```

Result: `await confirm("Delete?")` resolves `true` or `false`. Leave `blurrable` unset: a blur close would leave the promise pending, because there is no close hook.
Source: composed; `[T]`.

### 6. Reactive registry view

```svelte
<script lang="ts">
  import { manager } from "@mateothegreat/svelte5-modal-manager";
</script>

<p>{manager.instances.size} open</p>
{#each manager.instances.values() as instance (instance.config.id)}
  <span>{instance.config.id}:{instance.index}:{instance.top}</span>
{/each}
```

Result: the list updates on every open, close, and focus.
Source: `demo/src/app.svelte:L93-117`; `[T]`.

## 6. Implementation Rules for Future Agents

**Rule 1 — Import only from the package root.**
**Why:** the exports map exposes only `"."`. The `"./"` entry is malformed (`package.json:L6-12`). Node fails with `ERR_PACKAGE_PATH_NOT_EXPORTED` and tsc with TS2307 `[P][T]`.
✅ `import { manager, Key } from "@mateothegreat/svelte5-modal-manager";`
❌ `import { Key } from "@mateothegreat/svelte5-modal-manager/keybindings";`

**Rule 2 — Call `manager.open()` only in the browser.**
**Why:** it reads `document.getElementById` and `document.body` (`src/lib/manager.ts:L31,L43`).
✅ `<button onclick={() => manager.open({ component: M })}>` or inside `onMount`
❌ `manager.open(...)` at the top level of a module or component script that runs during SSR

**Rule 3 — Do not add a host component, and do not render modal components yourself.**
**Why:** the manager mounts its own wrapper into `document.body` (`src/lib/manager.ts:L42-48`).

**Rule 4 — Pass the payload in `config.props`, never as the second argument.**
**Why:** the second argument goes to the internal wrapper. Your component gets nothing and `instance.props` stays `undefined` `[P]`. A key named `instance` there breaks the mount and leaves a stale registry entry `[P]`.
✅ `manager.open<P>({ component: M, props: { title: "x" } })`
❌ `manager.open<P>({ component: M }, { title: "x" })`

**Rule 5 — Type the payload once and reuse it.** Use `manager.open<P>()` with `ModalProps<P>`. Never name a payload key `instance`.
**Why:** `ModalProps` omits a payload `instance` key, and the real instance always wins (`src/lib/props.ts:L91-92`; `src/lib/modal.svelte:L129`).

**Rule 6 — For live data, pass `$state` objects declared in a `.svelte.ts` module, or write to `instance.props`.**
**Why:** a plain payload object is copied into a `$state` proxy. Writes to the original object after open do not re-render `[P]`.
✅ `props: { state: shared }` with `const shared = $state({...})`
❌ `const p = { title: "a" }; manager.open({ component: M, props: p }); p.title = "b";`

**Rule 7 — Close each modal exactly once. Guard external closes.**
**Why:** a second close or an unknown id throws in DEV builds `[P]`.
✅ `manager.instances.get(id)?.close();`
❌ `manager.close(id)` from two code paths, as in `demo/src/lib/components/close-confirmation.svelte:L32-34` combined with `demo/src/lib/escapable.ts:L53-56`

**Rule 8 — In strict TypeScript, close through the instance or your own id constant.**
**Why:** `instance.config.id` is typed `string | undefined` `[T]`.
✅ `instance.close()`
❌ `manager.close(instance.config.id)`

**Rule 9 — Give each open modal an id that is unique among DOM ids, or omit `id`.**
**Why:** the id becomes a DOM id, and a collision throws (`src/lib/manager.ts:L31-33`).

**Rule 10 — Gate key handlers on `instance.top`.**
**Why:** every open modal's listener fires. `EscapeKeyBinding` closes all stacked modals that use it `[P]`.
✅ `fn: (i) => { if (i.top) i.close(); }`
❌ `keybindings: [EscapeKeyBinding]` on modals that can stack

**Rule 11 — Use only `Key.Escape`, `Key.Enter`, `Key.Tab`, `Key.Shift`, `Key.Alt`, `Key.Meta`. Do not use `Key.Ctrl`, string literals, or `modifiers`.**
**Why:** `Key.Ctrl` never matches `[P]`. Literals are type errors, and `Modifier` is not exported `[T]`.

**Rule 12 — Supply `dialog.class` unless the app defines Tailwind `background` and `foreground` tokens.**
**Why:** the default class is a Tailwind utility string (`src/lib/modal.svelte:L58-61`). No CSS ships.
`UNVERIFIED:` whether a consumer's Tailwind build scans the class string inside `node_modules`. Building a consumer app and inspecting the CSS would verify it.

**Rule 13 — Style the backdrop with `backdrop.class`, and expect inline styles to win.**
**Why:** the position, `z-index: 9999`, background color, and blur are inline (`src/lib/modal.svelte:L105-118`). Overriding them needs `!important`, or `backdrop.attributes.style`, which replaces the whole inline style `[P]`.

**Rule 14 — Keep the backdrop when you need `blurrable` or a content-sized dialog.**
**Why:** with `backdrop: false`, blur-close is inert `[P]` and `dialog.class` lands on a full-viewport flex container (`src/lib/modal.svelte:L133-151`).

**Rule 15 — Implement focus management and labelling inside the modal component.**
**Why:** the wrapper sets only `role="dialog"` and `aria-modal="true"`. It has no focus trap, no focus return, and no default Escape handling (`src/lib/modal.svelte:L1-154`).
✅ (composed, not compiled)

```svelte
<script lang="ts">
  import type { ModalProps } from "@mateothegreat/svelte5-modal-manager";

  let { instance }: ModalProps = $props();
  let closeButton = $state<HTMLButtonElement>();

  $effect(() => {
    const previous = document.activeElement;
    closeButton?.focus();
    return () => {
      if (previous instanceof HTMLElement) previous.focus();
    };
  });
</script>

<button bind:this={closeButton} onclick={() => instance.close()}>Close</button>
```

❌ relying on the wrapper to move or restore focus

**Rule 16 — Do not use `focus()` to bring a modal visually forward.**
**Why:** it changes only `index` and `top`. DOM order and z-index stay the same `[P]`. After `focus()` on a non-last modal, blur-close stops working, because the visually top backdrop is not `top` (`src/lib/modal.svelte:L16`).

**Rule 17 — Do not read ancestor context inside modal components. Pass data through `props`.**
**Why:** each modal is a separate `mount()` root with no `context` option (`src/lib/manager.ts:L42-48`).

**Rule 18 — Read the registry with `size`, `get`, `values()`, or `entries()`, not `has()`, in reactive code. Never write to it.**
**Why:** `has` is not tracked (`src/lib/utilities.svelte.ts:L6-62`).

**Rule 19 — Write Svelte 5 runes code only.**
**Why:** the library uses `$props`, `$state`, and `onmousedown` (`src/lib/modal.svelte:L12,L103`; `src/lib/instance.svelte.ts:L18-24`). The demo's `on:click` (`demo/src/app.svelte:L84-85`) is a legacy idiom; do not copy it.
✅ `<button onclick={...}>`
❌ `<button on:click={...}>`, `export let instance`

**Rule 20 — Do not touch generated or CI-owned files, or internals.**

- Generated: `dist/`, `.svelte-kit/` (`.gitignore:L1-3`).
- CI-owned: `package.json#version` and `docs/changelog.md` (`.github/workflows/publish.yaml:L59-72`).
- Internals: `modal.svelte`, `ReactiveMap`, `Modifier`, `instance.overlay`, and writes to `instance.index`, `instance.top`, or `instance.manager`.

**Rule 21 — Add no runtime dependencies.**
**Why:** the package declares none (`package.json:L28-49`).

## 7. Extension Guide

Conventions:

- Modules that use runes are named `.svelte.ts`; others are plain `.ts` (`src/lib/instance.svelte.ts`, `src/lib/config.ts`).
- File names are lowercase.
- Formatting: double quotes, no trailing commas, `printWidth` 120, `bracketSameLine` (`.prettierrc:L2-5,L41`).
- Type-only exports use `export type` (`tsconfig.json:L7`; `src/lib/index.ts:L1-6`).

Checklist for adding a config option or behavior:

1. `src/lib/config.ts`: add an optional field with JSDoc. The constructor copies it through `Object.assign` (`L98-101`).
2. `src/lib/modal.svelte`: read it from `instance.config`. Pair every listener with a removal, following `L41-52`.
3. `src/lib/props.ts`: change only if the props your component receives change.
4. `src/lib/index.ts`: export new public names. For example, exporting `Modifier` makes `KeyBinding.modifiers` usable.
5. `docs/readme.md`: add a row to the `ModalConfig` table (`L37-45`) and a section.
6. Add a colocated test, `src/lib/<name>.test.ts`. Model mounting tests on the smoke test in §8, importing from `./manager`.
7. Run the commands in §8.
8. Push to `main`. CI tags, bumps the version, writes the changelog, and publishes when `src/**`, `tsconfig.json`, or `.github/**` change (`.github/workflows/publish.yaml:L4-10,L48-78`). Do not bump the version by hand.

Mounting tests need one config change. The repo's `vitest.config.ts:L4-10` resolves Svelte's server build, so `mount` throws `lifecycle_function_unavailable` `[P]`. Add:

```ts
// vitest.config.ts (composed; this form ran successfully in the probe)
import { svelte } from "@sveltejs/vite-plugin-svelte";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [svelte()],
  resolve: { conditions: ["browser"] },
  test: { globals: true, environment: "jsdom" },
});
```

Everything under `src/lib` ships in `dist`, including tests and fixtures: `dist/config.test.js` exists.

## 8. Testing & Verification

| Task      | Command          | Notes                                                                                                                                                                                                |
| --------- | ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Typecheck | `npm run check`  | `svelte-check --tsconfig ./tsconfig.json` (`package.json:L22`). Locally it reports 14 errors, all duplicate `@types/chai` identifiers in `node_modules`, and none in `src`                           |
| Tests     | `npx vitest run` | There is no `test` script (`package.json:L21-27`). Locally: 9 files, 48 tests pass. Vitest also collects the copies in `dist/` and `.svelte-kit/__package__/`; the source suite is 3 files, 16 tests |
| Build     | `npm run build`  | `rm -rf dist && svelte-package && cp package.json dist` (`package.json:L23`). Not run during this analysis                                                                                           |
| Demo      | `npm run dev`    | Runs `vite --port 5175` in `demo/` (`package.json:L24`; `demo/package.json:L7`)                                                                                                                      |
| Release   | CI only          | `npm run release` (`package.json:L26`). CI runs no test or check step (`.github/workflows/publish.yaml:L73-78`)                                                                                      |

Smoke test for a consumer app (composed; assertions match `[P]` observations; needs the `browser` condition from §7):

```ts
import { flushSync } from "svelte";
import { afterEach, expect, test } from "vitest";
import { manager } from "@mateothegreat/svelte5-modal-manager";
import HelloModal from "./hello-modal.svelte";

afterEach(() => {
  for (const id of [...manager.instances.keys()]) manager.close(id);
});

test("modal opens on top and closes", () => {
  const a = manager.open({ id: "a", component: HelloModal });
  const b = manager.open({ id: "b", component: HelloModal });
  flushSync();

  expect(document.getElementById("a")).not.toBeNull();
  expect([a.index, a.top, b.index, b.top]).toEqual([0, false, 1, true]);

  b.close();
  flushSync();

  expect(document.getElementById("b")).toBeNull();
  expect(a.top).toBe(true);
  expect(manager.instances.size).toBe(1);
});
```

Call `flushSync()` or `await tick()` before dispatching `keydown` in tests. The listener attaches in `onMount` `[P]`.

## 9. Gotchas & Anti-Patterns

| Area                 | Pitfall                                                                                                           | Evidence                                           |
| -------------------- | ----------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| SSR                  | `open()` throws without a DOM. `manager` is module-global, shared per process                                     | `src/lib/manager.ts:L31,L43,L126`                  |
| Double close         | Throws in DEV builds and leaves the entry registered                                                              | `[P]`; `src/lib/manager.ts:L60-62`                 |
| Failed mount         | The entry stays registered with no overlay; closing it then throws in DEV                                         | `[P]`; `src/lib/manager.ts:L40-48`                 |
| Stacked key handlers | All modals' bindings fire; they are not gated on `top`                                                            | `[P]`; `src/lib/modal.svelte:L22-44`               |
| Binding order        | The first match wins, and extra modifiers still match                                                             | `[P]`; `src/lib/modal.svelte:L24-36`               |
| Async key handlers   | `fn` is awaited with no try/catch; a rejection is unhandled                                                       | `src/lib/modal.svelte:L34`                         |
| `closed` callback    | Exists only on the internal wrapper. It fires only when `keybindings` is non-empty. There is no public close hook | `[P]`; `src/lib/modal.svelte:L41-52`               |
| Blur close           | Fires on `mousedown`, not `click`. Needs a backdrop and `top`                                                     | `[P]`; `src/lib/modal.svelte:L14-20,L103`          |
| Stacking             | Every modal uses `z-index: 9999`. `focus()` has no visual effect                                                  | `[P]`; `src/lib/modal.svelte:L107,L142`            |
| Transitions          | `unmount` is called without `{ outro: true }`                                                                     | `src/lib/manager.ts:L60`                           |
| Config mutation      | Your `dialog` object is mutated with defaults                                                                     | `[P]`; `src/lib/modal.svelte:L54-68`               |
| Types vs runtime     | `instance.props` is typed `P` but may be `undefined`. `config.id` is typed optional but is always set             | `[T][P]`; `tsconfig.json:L10`                      |
| Context              | Modal components cannot read app context                                                                          | `src/lib/manager.ts:L42-48`                        |
| Accessibility        | No focus trap, focus return, scroll lock, or default Escape                                                       | `src/lib/modal.svelte:L1-154`                      |
| Resolution           | `.` needs the `svelte` condition. There is no `default` or `import` condition                                     | `[P]`; `package.json:L6-12`                        |
| Random ids           | Generated ids are not collision-checked                                                                           | `src/lib/manager.ts:L31`; `src/lib/config.ts:L100` |

## 10. Discrepancies & Unknowns

Code wins in every case below.

| #   | Docs claim                                                                                                               | Code reality                                                                                                                         |
| --- | ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| 1   | A root README exists (implied by the npm package)                                                                        | Only `docs/readme.md` exists. Its "Usage" section is empty (`docs/readme.md:L29-30`)                                                 |
| 2   | `import { Key } from ".../keybindings"` (`docs/readme.md:L182`)                                                          | The subpath does not resolve. Import from the root. Other examples use `Key` without importing it (`docs/readme.md:L50-69,L129-148`) |
| 3   | "To enable the backdrop, set `backdrop: true`" (`docs/readme.md:L200-202`)                                               | The backdrop is on by default. Only `false` disables it (`src/lib/modal.svelte:L73-88`)                                              |
| 4   | `instance.props` is "the original object" (`docs/readme.md:L108`)                                                        | It is a `$state` proxy copy. The original is `instance.config.props` `[P]`                                                           |
| 5   | Blurrable closes on a "click event" (`docs/readme.md:L264-266`)                                                          | It closes on `mousedown`, on the backdrop only, for the top modal only                                                               |
| 6   | `open`'s second parameter passes props to the modal component (`src/lib/manager.ts:L28`; `src/lib/config.ts:L74-95`)     | It reaches only the internal wrapper `[P]`                                                                                           |
| 7   | Keys such as `'a'` are allowed (`src/lib/keybindings.ts:L8`); `keybindings` may be a record (`src/lib/config.ts:L63-64`) | Only the `Key` enum is accepted, in an array                                                                                         |
| 8   | `Key.Ctrl` exists                                                                                                        | It never matches; the browser reports `"Control"` `[P]`                                                                              |
| 9   | `modifiers` is supported                                                                                                 | `Modifier` is not exported (`src/lib/index.ts:L3`)                                                                                   |
| 10  | `ModalProps` has `dialog` and `backdrop` fields (`src/lib/props.ts:L93-103`)                                             | The wrapper never passes them (`src/lib/modal.svelte:L129`)                                                                          |
| 11  | "No extra markup" (`docs/readme.md:L5`)                                                                                  | One or two wrapper `div`s are rendered per modal (`src/lib/modal.svelte:L101-153`)                                                   |
| 12  | `package.json` version is `0.8.3`                                                                                        | The git tag at the same commit and npm `latest` are `0.8.4`                                                                          |
| 13  | `types` points at `./dist/index.js` (`package.json:L5,L8`)                                                               | tsc still finds `index.d.ts` `[T]`, but the field is wrong                                                                           |
| 14  | CI uses `cliff.toml` (`.github/workflows/publish.yaml:L42`)                                                              | The file is absent from the repo                                                                                                     |

Dead or unused code:

- `src/lib/manager.ts:L64-66`
- `ModalInstance.element` (`src/lib/instance.svelte.ts:L12`)
- `externalClickEvent` (`src/lib/modal.svelte:L9,L12`)
- `demo/src/lib/keybindings.ts` and `demo/src/lib/state.svelte.ts` (nothing in the demo imports them)

Unknowns:

- `UNVERIFIED:` behavior under SvelteKit SSR and hydration. Nothing was run there; the rule rests on the `document` reads. A SvelteKit app would verify it.
- `UNVERIFIED:` behavior on Svelte versions from 5.0.0 up to 5.56.10. Running the §8 smoke test against `svelte@5.0.0` would verify it.
- `UNVERIFIED:` real-browser stacking and layout. jsdom has no layout; a browser test would verify it.
- `UNVERIFIED:` the full content of the 2 `origin/main` commits. Only `--stat` was inspected (`package.json`, `package-lock.json`, `docs/changelog.md`).
- The working tree gained untracked files during analysis: `src/__guide__/`, `tsconfig.guide.json`, `vitest.guide.config.ts`, `neon.md`. This analysis did not create them, and they are excluded from this guide. Anything under `src/` would ship to npm (`package.json:L17-20`) and trigger CI on push.
