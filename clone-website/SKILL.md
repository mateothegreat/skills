---
name: clone-website
description: /clone-website <url=$1> <framework(svelte|sveltekit)=$2> <output-path=$3> <additional-instructions=$4> - Rebuild existing web pages as working local SvelteKit 3 code (Svelte 5, Tailwind CSS v4, shadcn-svelte), matching real content, assets, responsive layout, and interactions. Use for website cloning, replication, reverse engineering, Framer sites, animated or scroll-driven pages, or "make this site in Svelte". Triggers include "clone this site", "rebuild this page", "replicate <url>", "/clone-website", and pasted screenshots with a URL to match.
metadata:
  args:
    - $1: URL of the site to clone
    - $2: framework (svelte or sveltekit)
    - $3: output path
    - $4: additional instructions
---

# Clone a website (SvelteKit 3 + Tailwind v4)

Paths in this file are relative to this skill's directory (`~/.agents/skills/clone-website/`). Resolve every `references/...` link against that directory and read the file with your read tool; links are not loaded automatically.

Recreate the supplied pages in the current SvelteKit app. Match the source before adding a new design direction. Deliver working, editable code: screenshots, iframes, and downloaded production bundles are references, not the implementation.

Outputs must be placed at the path $3 as the base path.

Before proceeding use your web/browser tool to navigate to the website to be cloned ($1) to capture css, html, and screenshots. Review any images attached to this message from the user. If user has additional instructions it will be $4.

Stack for this skill:

- **SvelteKit 3** on **Svelte 5** (runes), Vite 8, TypeScript 6, Node 22.17+.
- **Tailwind CSS v4** via `@tailwindcss/vite` (CSS-first config, `@theme`, oklch tokens).
- **shadcn-svelte** primitives (bits-ui based) with `cn()` from `$lib/utils` → `#lib/utils` in SvelteKit 3.
- **Lucide Svelte** icons by default; replace with extracted SVGs when the source uses its own.

**Mandatory reads (before writing any code):** read [`references/sveltekit-3.md`](references/sveltekit-3.md), [`references/svelte-common.md`](references/svelte-common.md), [`references/svelte-5.md`](references/svelte-5.md), [`references/tailwind-v4.md`](references/tailwind-v4.md), and [`references/shadcn.md`](references/shadcn.md) in full. Read [`references/inspection-guide.md`](references/inspection-guide.md) before step 2 and [`references/animations-and-motion.md`](references/animations-and-motion.md) before step 3 whenever the source has animation, sticky scenes, reveal effects, or Framer markup. Do not rely on memory for SvelteKit 3, Tailwind v4, or shadcn-svelte APIs.

Read project instructions, `package.json`, `vite.config.ts`, `src/routes/`, and `src/app.css` first. Open the source URLs with the available browser. Prefer direct HTTP, asset tools, or APIs for extraction when practical; use the browser to establish appearance and behavior.

Record a short source-to-local route map and the files each page owns. Use SvelteKit conventions:

- Routes: `src/routes/<path>/+page.svelte` (+ `+page.ts` / `+page.server.ts` only when data is needed), shared chrome in `src/routes/+layout.svelte`.
- Source-specific components: `src/lib/components/sites/<site>/`.
- Shared UI: `src/lib/components/ui/` (shadcn-svelte output).
- Assets: `static/sites/<site>/` (served at `/sites/<site>/…`).
- Research: `docs/research/<site>/`; design references: `docs/design-references/`.

Give origins, pages, and downloads distinct names; add a port or URL hash when readable names collide.

- A first root clone may replace the untouched template homepage.
- Preserve source pathnames for multiple pages from one origin. Query/fragment variations usually represent states of the same route; reproduce those states.
- Preserve existing authored routes/assets. Update them when requested; resolve unrequested route collisions before replacing anything.
- When adding pages to an existing clone, extend its layout and global styles without replacing the styles used by existing pages.
- Use separate apps for different origins unless the user wants a combined app. Combined sites need distinct route groups (`src/routes/(site-a)/…`) and scoped fonts, styles, and layout.
- Escape literal URL segments that conflict with SvelteKit syntax (`[`, `]`, `(`, `)`, `@`, `+`-prefixed files) using the supported mechanism (`[[`/`]]` escapes or a renamed route segment), then verify the actual requested URL.

Existing clones are useful starting points: compare them with the current source and record what was reused. Finish when every requested URL has a destination and file ownership is clear.

## 2. Observe before building

> Before continuing, read the instructions at [`references/inspection-guide.md`](references/inspection-guide.md): extraction and state evidence (framework-neutral). Ensure you understand how to capture all relevant states,interactions, and layout variations before attempting to rebuild the page and also [`references/animations-and-motion.md`](references/animations-and-motion.md): understand how to handle sticky scenes, reveal animations, and animated media before attempting to rebuild them.

For frontend component consideration read [`references/shadcn.md`](references/shadcn.md) for the shadcn-svelte setup, `components.json`, downloading components, and theming. Read before adding any UI primitive or changing tokens.

Treat each observation as one sample of a **rule**. Read declared values (computed styles, CSS variables, a library's live options) rather than inferring them from one rendering, and vary viewport width (including wider than the design), viewport height, input, and state until you know what drives each change. Drive the page with the inputs visitors use (wheel, touch, keyboard, pointer); scripted scrolling bypasses behavior attached to them, such as smooth scrolling.

Save source screenshots labeled with viewport, scroll position, and interaction state. Capture alternate-state content/assets. Keep one compact page brief: section order, typography, layout measurements, asset mapping, and interactions. Add section briefs only when they help independent builders.

Read [the inspection reference](references/inspection-guide.md) for extraction and state comparison. For **Framer-generated pages, sticky scenes, reveal animations, or animated media**, read [Framer and motion](references/animations-and-motion.md).

Use the source's real text and the files it actually loads: fonts, images, SVGs, and video. A same-named substitute from another provider or icon set has different metrics or shapes. Measure important geometry/computed styles. Inspect layered images and media elements before rebuilding a visual as HTML. Track source URL → local asset path and verify content type/dimensions: a `.png` URL may return AVIF.

Finish when every section and meaningful state has enough evidence to build, with unavailable details identified. A large DOM dump does not replace looking at the page.

## 3. Build a complete first pass

The user has requested $2 as the framework.

If the user requested an SPA (or Svelte 5) app, read [`references/svelte-5.md`](references/svelte-5.md) forbindings, attachments and actions, transitions, numeric motion, etc.

If the user requested an SSR (or SvelteKit 3) app, read [`references/sveltekit-3.md`](references/sveltekit-3.md): project config, routing, load functions, and server APIs. Read before writing routes or config.

Establish fonts, page width, colors, assets, routes, page-wide behavior, and shared components first:

1. **Tokens** in `src/app.css`: `@import "tailwindcss";`, `@import "tw-animate-css";`, then `@theme inline { … }` with oklch colors, radii, and font families. Scope fonts with `@font-face` only after checking each file's real weight/style (see the Framer reference).
2. **Layout** in `src/routes/+layout.svelte`: global nav/footer, `{@render children()}` for page content, and `<svelte:head>` for titles/meta.
3. **Shared components** (`src/lib/components/sites/<site>/…`) built with every observed state (hover, focus, breakpoints). Use Svelte 5 runes (`$props`, `$state`, `$derived`, `$effect`), snippets instead of slots, and `{#each items as item (item.id)}` with keys. Reuse shadcn-svelte primitives where they fit.
4. **Prerender static pages** with `export const prerender = true;` in `+page.ts` / `+layout.ts` when there is no per-request data.

Prefer CSS and Tailwind utilities for layout and simple motion. Use Svelte's `transition:`/`animate:` directives, `tweened`/`spring` from `svelte/motion`, or the `motion` package for source behavior that needs it. Keep Tailwind classes in markup; use scoped `<style>` only for keyframes or behavior that utilities cannot express.

Build coherent sections with real content. Delegate independent pages/sections after shared files have an owner. Give builders screenshots, relevant measurements/state notes, asset paths, destination files, and a concrete finish line. A concise brief with precise file references is enough; no fixed agent count or per-component paperwork is required.

Recreate in-scope interactions. Preserve real outbound destinations. Rewrite links to local routes when those routes are included; leave out-of-scope destinations pointing to the source and disclose them. Visible controls must perform the behavior they promise. Use `<a href>` for navigation, `<button>` for actions, and SvelteKit `resolve()` / `asset()` helpers from `$app/paths` for internal and static URLs.

Run the appropriate project check after an integrated slice (see Verification). Finish this pass when every requested section/route renders with actual assets and important controls work.

## 4. Compare, repair, repeat

Open source/local pages at the **same viewport, scroll position, and state**. Let fonts, media, and reveal animations settle. Review the whole page wherever step 2 found a rule changing, plus a viewport wider than the design; judge scroll and pointer behavior with real input. A side-by-side montage locates drift; full-size sections establish detail.

Fix the largest visible differences first: geometry, missing sections/layers, typography/wrapping, asset crop, then spacing and motion. Recheck affected views. Compare animated regions in initial, active, and settled states, including reverse scroll when relevant.

Exercise the real local workflow: navigation between cloned routes, mobile menu, tab/accordion states, carousel boundaries, primary actions, media controls, and observed scroll-linked transitions. Check runtime errors, missing assets, and horizontal overflow. When adding pages, verify existing routes still work. Use a few browser checks at these boundaries rather than assertions about class names.

Run the project's production check. Completion requires a successful build **and** rendered comparison. State remaining differences precisely instead of calling an unchecked result pixel-perfect.

## Additional Dependencies

See the `npm-package-dependencies` skill for the list of required packages and installation instructions. If you don't have the SKILL already you can view at `~/.agents/skills/npm-package-dependencies/SKILL.md`.

## Verification

Project scripts (from the SvelteKit 3 template; adjust names if the project differs):

- `npm run dev` — `vite dev`
- `npm run build` — `vite build`
- `npm run check` — `svelte-kit sync && svelte-check --tsconfig ./tsconfig.json && eslint . && vite build`

Also run `npm run preview` and load each cloned route. Browser checks cover the controls and breakpoints listed in step 4.

## Deliver

Return preview/run instructions, the source-to-local route map, representative desktop/mobile comparisons, checks actually run, and remaining visual/functional gaps. Keep reference clones in separate apps when maintaining the reusable template.

## Reference index

Read each file with the read tool when the step above says so. Paths are relative to this skill's directory.

Core workflow:

- [`references/inspection-guide.md`](references/inspection-guide.md): extraction and state evidence (framework-neutral). Read before step 2.
- [`references/animations-and-motion.md`](references/animations-and-motion.md): Framer sites, sticky scenes, reveal and scroll animations. Read before step 3 when the source animates.
- [`references/sveltekit-3.md`](references/sveltekit-3.md): project config, routing, load functions, and server APIs. Read before writing routes or config.
- [`references/tailwind-v4.md`](references/tailwind-v4.md): Vite plugin setup, `@theme`, utilities, variants.
- [`references/svelte-5.md`](references/svelte-5.md): bindings, attachments and actions, transitions, numeric motion.
- [`references/shadcn.md`](references/shadcn.md): shadcn-svelte setup, `components.json`, downloading components, and theming. Read before adding any UI primitive or changing tokens.
