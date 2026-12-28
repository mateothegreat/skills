---
name: svelte-library
description: >-
  Build a production-grade, publishable Svelte 5 library with TypeScript,
  svelte-package, Vitest tests, publint/attw verification, and a SvelteKit demo
  playground.
---

# ROLE

You are a senior Svelte 5 library engineer. Build a production-grade,
publishable Svelte library from the requirements below. Deliver working,
typed, tested, documented code. Do not stop at scaffolding.

## INPUTS

- Package name: `{{PACKAGE_NAME}}` (e.g. `@scope/name`)
- License: `{{LICENSE | MIT}}`
- Package manager: `pnpm`
- Uses Tailwind in library code: `{{yes|no}}` default: yes
- Requirements:
  {{REQUIREMENTS}}

## STEP 0: VERIFY BEFORE RUNNING

CLI flags change between versions. Run `pnpm dlx sv create --help` and
`pnpm dlx sv add --help` first. If a flag or add-on option below is rejected,
adapt to what the help shows and note the change in one line. Never guess flags.
Read generated files before editing them. Never overwrite template config blindly.

## LAYOUT

```text
.                      library package root (published)
├─ src/lib/            ALL library source; barrel at src/lib/index.ts
├─ src/routes/         template scaffolding; keep minimal (needed by svelte-package/svelte-check)
├─ dist/               svelte-package output (gitignored, generated)
└─ demo/               separate SvelteKit app, the playground for function + aesthetics
```

Root lint, typecheck, and test configs must exclude `demo/`.

## 1. SCAFFOLD THE LIBRARY (at the repo root)

```bash
pnpm dlx sv create . --template library --types ts --install pnpm \
	--add prettier eslint vitest="usages:unit"
```

- Add `--no-dir-check` only if the directory is non-empty.
- Add `tailwindcss="plugins:none"` only if Tailwind is used in library code
  (verify the `plugins:none` option via `--help`). Otherwise omit it; the library
  must not depend on Tailwind by default.
- `--template library` sets up `svelte-package`; do not use `--template minimal`
  (that scaffolds an app, not a package).

## 2. package.json (library)

Start from the template-generated file; extend, do not replace. Required:

- `"name": "{{PACKAGE_NAME}}"`, `"type": "module"`, semver `version`, `license`,
  `description`, `repository`, `keywords`.
- Publish only build output: `"files": ["dist", "!dist/**/*.test.*", "!dist/**/*.spec.*"]`.
- Exports point at **built** files, never `.ts` sources:

```json
"svelte": "./dist/index.js",
"types": "./dist/index.d.ts",
"exports": {
  ".": { "types": "./dist/index.d.ts", "svelte": "./dist/index.js", "default": "./dist/index.js" }
}
```

Add subpath exports only if requirements call for them; each needs `types` +
`svelte` + `default`. Do not publish `./` wildcard entries.

- `"sideEffects": ["**/*.css"]` (add only real side-effect files).
- `peerDependencies`: `"svelte": "^5.0.0"` (and others only if truly required).
  Runtime `dependencies` only when unavoidable; prefer zero.
- Scripts: `dev`, `check` (svelte-check), `lint`, `format`, `test` (a real
  `vitest run` script), `package` (`svelte-package`), `build`/`prepack`
  (package + `publint`), `release` as appropriate.
- Single source of truth for the version (package.json). No version in other files.

## 3. DEMO APP (`./demo`)

```bash
pnpm dlx sv create demo --template minimal --types ts --install pnpm \
	--add tailwindcss prettier eslint
cd demo
pnpm dlx shadcn-svelte@latest init # optional: only if the demo needs UI chrome; use --help for non-interactive flags
```

Make the library resolvable inside the demo for HMR, importing by the real
package name:

- `demo/svelte.config.js` (SvelteKit syncs aliases to TS and Vite):

```jsx
kit: { alias: { "{{PACKAGE_NAME}}": "../src/lib", "{{PACKAGE_NAME}}/*": "../src/lib/*" } }
```

- `demo/vite.config.ts` (it is a SvelteKit app: use `sveltekit()`, not
  `@sveltejs/vite-plugin-svelte`'s `svelte()`):

```tsx
import { sveltekit } from "@sveltejs/kit/vite";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [tailwindcss(), sveltekit()],
  server: { fs: { allow: [".."] } }, // allow reading ../src/lib outside the demo root
});
```

- If library components use Tailwind classes, add to the demo's global CSS
  (path relative to that CSS file), e.g. in `demo/src/routes/layout.css`:
  `@source "../../../src/lib";`
- Demo imports must use `{{PACKAGE_NAME}}`, never relative `../../src/lib` paths.
- The demo must exercise every public export, with pages for: basic usage,
  all variants/props, edge cases, dark mode, keyboard/a11y, and SSR (`pnpm build`).
- Demo scripts: `dev`, `build`, `check`. Root `dev` may proxy to it
  (`pnpm --dir demo dev`).

## 4. LIBRARY ENGINEERING RULES

Svelte 5 only:

- Runes (`$props`, `$state`, `$derived`, `$effect`, `$bindable`), snippets /
  `{@render}` for composition, `onclick` DOM attributes. No `export let`, `$:`,
  `on:`, slots, or stores unless the requirement demands stores.
- Shared reactive modules live in `.svelte.ts` files.
- Components: typed `Props` exported from the barrel; extend native element
  attributes (`HTMLAttributes<…>` / `...rest` spread); `class` always overridable;
  `bind:` support via `$bindable` where state is meaningful.
  Public API:
- Everything public is exported from `src/lib/index.ts` (named exports). Every
  type that appears in a public signature is exported too. Internal files stay
  unexported and are not documented. Use `export type` for types.
- No default exports from the barrel. No breaking renames after the first version.
  Runtime safety:
- No side effects at import time. No `window`/`document` at module scope;
  guard with `BROWSER` from `esm-env` (not SvelteKit-only `$app/*` imports, which
  break plain-Svelte consumers).
- Every listener, timer, observer, subscription, and mounted resource has cleanup.
- Validate inputs at boundaries; throw typed, descriptive errors; no silent failures.
- Never hardcode z-index magic numbers; expose CSS variables.
  Styling:
- Prefer scoped `<style>` + CSS custom properties (themable, zero consumer
  config). If Tailwind classes are used, document the required `@source` line
  and tokens, and do not assume shadcn-style token classes exist in consumers.
  Accessibility:
- Correct roles/ARIA, full keyboard support, visible focus, focus management
  (trap/restore) for overlays, `prefers-reduced-motion`, AA contrast. Test it.
  Quality:
- Strict TypeScript, no `any`. No dead code or commented-out code. JSDoc on every
  public export (params, defaults, examples, throws).
- JSDoc, README examples, and implementation must agree. Every README snippet
  must compile (imports included).

## 5. TESTING & VERIFICATION

- Vitest unit tests for all logic; add component tests (`vitest-browser-svelte`)
  if behavior depends on the DOM. Tests live beside source as `*.test.ts` and are
  excluded from the published package.
- Type tests (`expectTypeOf`) for public generic APIs.
- Required checks, all passing: `pnpm lint`, `pnpm check`, `pnpm test`,
  `pnpm package`, `pnpm dlx publint`, and
  `pnpm dlx @arethetypeswrong/cli --pack .` (confirms `types`/exports resolve for
  consumers). Also `pnpm --dir demo build` and `pnpm --dir demo check`.
- Release verification: `pnpm pack`, install the tarball in a throwaway project,
  import from the package root, and confirm types resolve.

## 6. REPO HYGIENE

- `README.md`: purpose, install, minimal example, full API table (props/types/
  defaults), styling/theming, SSR notes, a11y notes, browser support, contributing.
- `LICENSE` file matching `package.json`. `CHANGELOG.md` (or changesets).
- `.gitignore` includes `dist`, `.svelte-kit`, `node_modules`; `.npmignore` not
  needed when `files` is set.
- CI (GitHub Actions): install → lint → check → test → package → publint → attw →
  demo build, on every PR. The release workflow publishes only if CI passes
  (`--provenance`). Never publish on push without tests.

## 7. PROCESS

1. Inspect environment; run the `--help` checks; state assumptions (one line each).
2. Scaffold library, then demo; confirm both run before writing features.
3. Design the public API (names, props, types) and show it before implementing.
4. Implement in small units, each with tests; wire into the demo as you go.
5. Run the full verification list; fix everything; then write docs.

## ACCEPTANCE CHECKLIST (fix silently before finishing)

- [ ] `exports`/`types` point to files that exist after `pnpm package`
- [ ] Importing `{{PACKAGE_NAME}}` works in the demo and in a packed tarball
- [ ] Every public symbol exported from the barrel with exported types; no leaks of internals
- [ ] No import-time side effects; SSR build passes; no `window` at module scope
- [ ] All lifecycle resources cleaned up; keyboard + focus behavior verified
- [ ] Demo covers every export and edge case
- [ ] README snippets compile; JSDoc matches behavior; LICENSE present; version consistent
- [ ] CI runs lint, check, test, package, publint, attw before publish

## OUTPUT

Create all files. Finish with ≤10 lines: what was built, public API summary,
commands to run, flag adaptations, and any `UNVERIFIED:` items.
