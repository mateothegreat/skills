---
name: sveltekit3
description: SvelteKit 3 rules for cloning. Covers project setup with vite.config.ts, the #lib alias, navigation and state via $app/state, server API changes, routes and rendering, and checks.
---

# SvelteKit 3 rules for cloning

Source: SvelteKit 3 migration notes (`npx sv migrate sveltekit-3`). Latest published: `@sveltejs/kit` 3.7.0. Requires Node 22.17+, TypeScript 6, Svelte 5.57.1+, Vite 8.0.12+, `@sveltejs/vite-plugin-svelte` 7.

## Project setup

- Configuration lives in `vite.config.ts`, not `svelte.config.js`:

```ts
import { sveltekit } from "@sveltejs/kit/vite";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [tailwindcss(), sveltekit()],
});
```

- `package.json` declares the internal alias:

```json
{
  "imports": {
    "#lib": "./src/lib/index.js",
    "#lib/*": "./src/lib/*"
  }
}
```

Import as `#lib/components/ui/button/index.js` (include the extension). `$lib` is no longer generated.

- `tsconfig.json` extends the generated config and declares its own file sets:

```json
{
  "extends": "$app/tsconfig",
  "include": ["src", "test", "*"],
  "exclude": ["src/service-worker"]
}
```

- Options removed: `files.lib`, `vitePlugin`, `preloadStrategy` (modulepreload is always used), `prerender.origin` → `paths.origin`, `csrf.checkOrigin` → `csrf.trustedOrigins`. Added: `output.linkHeaderPreload`, `csrf.trustedOrigins`, `paths.origin`, top-level `tracing`.

## Navigation and state

- `$app/stores` is removed. Use `$app/state`:

```svelte
<script lang="ts">
 import { page } from '$app/state';
</script>
<p>{page.url.pathname}</p>
```

- `page.url` is readonly; do not mutate `searchParams` in place. Build a new URL.
- `invalidateAll()` → `refreshAll()` (does not reset `page.state`). `pushState/replaceState` for shallow routing → `goto` with `shallow`.
- `goto` options: `invalidateAll` → `refreshAll`; `keepFocus`/`noScroll` → `reset: false`; `replaceState` → `replace`.
- `goto` rejects for URLs that do not resolve to a route. Use `window.location.href = url` for external links.
- `base`, `assets`, `resolveRoute` removed from `$app/paths`; use `resolve()` and `asset()`.
- `$service-worker` removed; use `$app/env`, `$app/manifest`, `$app/paths`.

## Server code

- `json()` and `text()` helpers are deprecated: use `Response.json(...)` and `new Response(text)`.
- `error(status, message)`: the second argument must be a string; extra properties go in a third argument.
- `App.Error` always has `status`.
- `handleError` receives all errors, including expected `error()` calls. Validation errors arrive with `kind: 'validation'`; `handleValidationError` is removed.
- `error`, `isHttpError`, `redirect`, `isRedirect` refer to public types; use `isHttpError`/`isRedirect` for checks.
- Type moves: `defineParams` → `@sveltejs/kit/params`; env types → `@sveltejs/kit/env`; hook types (`Handle`) → `@sveltejs/kit/hooks`; remote function types (`RemoteQuery`, `RemoteForm`, `RemoteCommand`) → `$app/server`.
- `getRequest`/`setResponse` in `@sveltejs/kit/node` are synchronous now.
- Cross-origin mutative requests without `Content-Type` are rejected as CSRF; add trusted origins to `csrf.trustedOrigins`.
- Cookies use `cookie` v2: names must be ASCII.
- Updates: `updated.current` fires more often; `version.pollInterval` defaults to one hour.

## Routes and rendering

Runes, props, and snippet rules for route files follow [svelte-common.md](svelte-common.md). In `+page.svelte` and `+layout.svelte`, receive `data` and `children` through `$props()`, and render children with `{@render children()}`.

- `export const prerender = true;` in `+page.ts` / `+layout.ts` for static pages.
- `export const ssr = false;` only for client-only pages.
- Browser-only code (observers, `matchMedia`, Lenis, View Transitions) runs in `onMount` or `$effect`. See [svelte-5.md](svelte-5.md) for attachments and [framer-and-motion.md](framer-and-motion.md) for motion code.

## Checks

- `npm run check` should run `svelte-kit sync`, then `svelte-check` (see the Svelte checks in [svelte-common.md](svelte-common.md)), then a production build.
- Verify routes with `npm run preview`, not only `npm run dev`; prerender errors surface at build time.
