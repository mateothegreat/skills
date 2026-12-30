# Animations and motion (Framer, scroll, and SvelteKit)

Use for any animation beyond a simple hover transition. Framer is the publishing tool; reproduce its rendered design and behavior in SvelteKit 3 with Svelte 5. Do not copy Framer's runtime.

## 1. Inspect the motion

### Framer structure

Framer can render duplicate desktop/mobile variants and hide one with breakpoint classes. Read **visible** layout and computed styles at each viewport instead of copying every node. `data-framer-name` identifies sections; generated classes are not component architecture.

Wait for hydration and entrance animations, then scroll through content below the fold. Capture initial and revealed positions when movement matters. Full-page screenshots alone can leave offscreen reveal content invisible.

### Find the driver of each change

| Driver                     | Evidence to collect                                                     | Svelte implementation                                       |
| -------------------------- | ----------------------------------------------------------------------- | ----------------------------------------------------------- |
| Time (loop)                | cycle length, pause, direction, looping media                           | CSS `@keyframes`, `<video autoplay loop muted playsinline>` |
| Time (one-shot on load)    | delay, duration, easing                                                 | CSS animation, `in:` transition on mount                    |
| Scroll reveal (enter)      | entry boundary, start/end offsets, whether it replays on reverse scroll | `IntersectionObserver` attachment + CSS class               |
| Scroll-linked (continuous) | progress range, layer speeds, parallax distance                         | CSS `animation-timeline: view()` or a progress store        |
| Pinned / sticky scene      | scroll distance held, release point, progress curve                     | tall wrapper + `position: sticky` + progress store          |
| Click / hover / focus      | alternate content, transition, dismissal                                | Svelte state + `transition:` or Tailwind `transition`       |
| Route change               | leaving and entering animation, shared elements                         | `onNavigate` + View Transitions API                         |
| Smooth scroll              | wheel multiplier, lerp/duration, easing                                 | Lenis, initialized once in `+layout.svelte`                 |
| Pointer / canvas / shader  | response to pointer, renderer identity                                  | matched renderer, or a still with the gap disclosed         |

Observe both directions (scroll down and back up) and both mobile and desktop. Scroll before clicking so pinned scenes are not mistaken for tabs.

### Measure, don't guess

Read declared values instead of estimating from one frame:

- **Computed timing:** `getComputedStyle(el)` for `transition-duration`, `transition-timing-function`, `transition-delay`, `animation-*`, `transform`, `opacity`.
- **Running animations:** `document.getAnimations()` lists Web Animations with `effect.getTiming()` and `effect.getKeyframes()`. Use it to read CSS and JS-driven animations on the page.
- **Frame sampling:** record `getBoundingClientRect()` and computed `transform`/`opacity` at fixed scroll offsets (for example every 5% of a pinned range) to build the curve. Screenshots at 3 points are not enough for a curve.
- **Framer-specific:** Framer often exposes the entrance animation as inline `style` (`opacity`, `transform`) plus a `data-framer-*` attribute. Read the settled values and the start values from the first frame.
- **Lenis:** `html.lenis` / `lenis-smooth` classes and `window.lenis` expose its state. Read `lenis.options` when available.

Keep a motion table for each animated element: driver, property, start, end, duration, easing, delay, and reverse behavior.

## 2. Map the motion to Svelte

### Easing and springs

- Convert a cubic-bezier from the source to `cubic-bezier(x1, y1, x2, y2)` in CSS, or to a Svelte `easing` function (`cubicOut`, `quintOut`, etc. from `svelte/easing`) when the transition is a Svelte directive. Use custom easing only when the measured curve matches.
- Framer's spring-like motions map to `Spring` from `svelte/motion` (`stiffness`, `damping`) or to the `motion` package's `spring()`. The fit is approximate. Record the fitted values and the source behavior you matched.
- Durations below 150 ms and above 1200 ms usually signal a misread. Re-measure.

### Scroll reveal (enter, and optionally reverse)

Use a reusable Svelte attachment or action. Prefer `IntersectionObserver` over scroll listeners.

```ts
// src/lib/motion/reveal.ts
export interface RevealOptions {
  threshold?: number;
  rootMargin?: string;
  once?: boolean;
}

export function reveal(node: HTMLElement, options: RevealOptions = {}) {
  const {
    threshold = 0.2,
    rootMargin = "0px 0px -10% 0px",
    once = true,
  } = options;
  node.dataset.reveal = "pending";
  const io = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          node.dataset.reveal = "in";
          if (once) io.unobserve(node);
        } else if (!once) {
          node.dataset.reveal = "pending";
        }
      }
    },
    { threshold, rootMargin },
  );
  io.observe(node);
  return {
    destroy() {
      io.disconnect();
    },
  };
}
```

```svelte
<script lang="ts">
 import { reveal } from '#lib/motion/reveal.js';
</script>

<h2 use:reveal={{ once: false }} class="reveal">Heading</h2>

<style>
 .reveal {
  opacity: 0;
  transform: translateY(24px);
  transition: opacity 600ms cubic-bezier(0.2, 0.7, 0.2, 1), transform 600ms cubic-bezier(0.2, 0.7, 0.2, 1);
 }
 .reveal[data-reveal='in'] {
  opacity: 1;
  transform: none;
 }
 @media (prefers-reduced-motion: reduce) {
  .reveal { opacity: 1; transform: none; transition: none; }
 }
</style>
```

Avoid hiding content with CSS before JavaScript runs. Gate the hidden initial state on a `js` class on `<html>` that a `+layout.svelte` script sets, so prerendered and no-JS visitors see the content. Otherwise, content can stay invisible after a failed hydration.

Use `use:reveal={{ once: false }}` for actions, or `{@attach (node) => reveal(node, { once: false })}` when the project uses Svelte attachments (`{@attach}`).

### Svelte directives for enter and leave

Use directives for component mount/unmount and conditional UI. Do not use them for scroll-linked motion.

```svelte
<script lang="ts">
 import { fade, fly } from 'svelte/transition';
 import { flip } from 'svelte/animate';
 let { open, items } = $props();
</script>

{#if open}
 <div in:fly={{ y: 16, duration: 300 }} out:fade={{ duration: 150 }}>Panel</div>
{/if}

{#each items as item (item.id)}
 <li animate:flip={{ duration: 250 }}>{item.label}</li>
{/each}
```

- Use `transition:` for both directions, `in:`/`out:` when the directions differ.
- Add `|local` (`transition:fade|local`) so nested blocks don't animate on the parent's toggle.
- `animate:flip` only works inside keyed `{#each}` blocks.

### Continuous scroll progress (pins and parallax)

Two options, pick by browser target:

**1. CSS scroll-driven animations (preferred when supported):**

```css
.parallax {
  animation: drift linear both;
  animation-timeline: view();
  animation-range: entry 0% exit 100%;
}
@keyframes drift {
  from {
    transform: translateY(-80px);
  }
  to {
    transform: translateY(80px);
  }
}
@supports not (animation-timeline: view()) {
  .parallax {
    transform: translateY(0);
  } /* static fallback */
}
```

**2. Svelte progress store (fallback or when the curve needs JS):**

```ts
// src/lib/motion/scroll-progress.svelte.ts
export function scrollProgress(target: { current: HTMLElement | undefined }) {
  let value = $state(0);
  $effect(() => {
    const el = target.current;
    if (!el) return;
    let frame = 0;
    const update = () => {
      frame = 0;
      const rect = el.getBoundingClientRect();
      const total = el.offsetHeight - window.innerHeight;
      value = total > 0 ? Math.min(1, Math.max(0, -rect.top / total)) : 0;
    };
    const onScroll = () => {
      if (!frame) frame = requestAnimationFrame(update);
    };
    update();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    return () => {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
      if (frame) cancelAnimationFrame(frame);
    };
  });
  return {
    get value() {
      return value;
    },
  };
}
```

Use the progress value in a style binding (`style:transform={`translateY(${p.value \* -80}px)`}`) or set a CSS variable (`style:--p={p.value}`). Keep the work in `requestAnimationFrame`; do not write state on every scroll event.

### Pinned (sticky) scenes

The scroll distance comes from the wrapper height, not from `position: sticky` alone.

```svelte
<section bind:this={wrapper} style:height="{scrollLength}vh" class="relative">
 <div class="sticky top-0 h-screen overflow-hidden">
  <!-- scene that reads p.value -->
 </div>
</section>
```

- `scrollLength` is measured from the source (scroll distance in viewport heights the scene holds for).
- Verify the release point: the scene should unstick at the same scroll offset as the source, and scroll back up must replay the same states.
- On mobile, the source may use a different length or no pin. Record the breakpoint.

### Smooth scroll (Lenis)

Framer's smooth scroll is Lenis. Install `lenis` and initialize once in `+layout.svelte`:

```svelte
<script lang="ts">
 import { onMount } from 'svelte';
 import Lenis from 'lenis';
 import 'lenis/dist/lenis.css';

 onMount(() => {
  const lenis = new Lenis({
   lerp: 0.1,            // copy the source value
   wheelMultiplier: 1,
   smoothWheel: true
  });
  let frame = 0;
  const raf = (time: number) => {
   lenis.raf(time);
   frame = requestAnimationFrame(raf);
  };
  frame = requestAnimationFrame(raf);
  return () => {
   cancelAnimationFrame(frame);
   lenis.destroy();
  };
 });
</script>
```

- Copy the exact option values from the source's `window.lenis` or `lenis.options` when readable. Do not guess.
- Lenis must not run during SSR. Keep the setup in `onMount`.
- `lenis.scrollTo(target)` replaces custom anchor scrolling.

### Route transitions (SvelteKit)

Use View Transitions through `onNavigate` in `src/routes/+layout.svelte`. It runs on the client only.

```svelte
<script lang="ts">
 import { onNavigate } from '$app/navigation';

 onNavigate((navigation) => {
  if (!document.startViewTransition) return;
  return new Promise((resolve) => {
   document.startViewTransition(async () => {
    resolve();
    await navigation.complete;
   });
  });
 });
</script>
```

- Name shared elements with `view-transition-name` in CSS to morph them across routes.
- Only add this when the source actually transitions between pages. Full-page loads are not a route transition.
- Use `{#key page.url.pathname}` inside a layout only for simple enter/leave on the content region.

### Hover, focus, and state

- Use Tailwind `transition-[...]`, `duration-*`, and `ease-*` utilities for simple state transitions.
- Use Svelte `{#if}` and `transition:` for elements that mount/unmount on click.
- Keep the exact durations and easing from the measurement table; do not default to Tailwind's `duration-150`.

## 3. Reduced motion and performance

- Add `motion-safe:` / `motion-reduce:` Tailwind variants or a `prefers-reduced-motion` media query for every non-essential animation. Record what you disabled in the page brief.
- Read the preference once in a module store, not per component:

```ts
// src/lib/motion/reduced.svelte.ts
const mq =
  typeof matchMedia === "undefined"
    ? undefined
    : matchMedia("(prefers-reduced-motion: reduce)");
export const reducedMotion = $state({ value: mq?.matches ?? false });
mq?.addEventListener("change", (e) => (reducedMotion.value = e.matches));
```

- Animate only `transform` and `opacity` where possible. Animating `top`, `left`, `width`, or `height` causes layout work.
- Use `will-change` only on elements that actually animate and remove it afterward.
- Disconnect observers, cancel `requestAnimationFrame`, and destroy Lenis in the cleanup function. Test by navigating away and back.
- Prefer one shared observer over one per element when a page has many reveals.
- Videos used as motion: use the source's file, `playsinline muted`, and `preload="metadata"` unless it is above the fold.

## 4. Verify the motion

Compare motion, not just the final frame.

- **Start, active, and settled states:** capture each at matching scroll offsets and viewport sizes.
- **Reverse:** scroll back up and confirm the same states replay (or stay settled when the source does).
- **Timing:** sample `getComputedStyle` or `document.getAnimations()` during the transition and compare durations and easing against the measurement table.
- **Interaction:** test controls during motion; navigate away and back to detect stuck states.
- **Layout:** confirm motion does not widen the document (`document.documentElement.scrollWidth <= innerWidth`) or hide content permanently.
- **Errors:** check the console for failed `IntersectionObserver`, Lenis, or `startViewTransition` calls.
- **Missing shader or canvas:** name any unimplemented behavior rather than presenting a still as proof.

## Pitfalls

- Framer's `data-framer-*` attributes are not component architecture. Rebuild the semantic component.
- Do not run `IntersectionObserver`, `matchMedia`, or Lenis at module top level; SvelteKit renders on the server. Put browser APIs in `onMount` or `$effect`.
- Do not hide reveal content with CSS unless a `js` class is set first.
- Do not use Svelte `transition:` for scroll-linked motion; it runs once per toggle.
- `animate:flip` needs keyed `{#each}` blocks.
- `view-transition-name` must be unique on the page at any moment; duplicates skip the transition.
- Lenis and native scroll behaviors (`scroll-behavior: smooth`) fight each other. Remove the CSS property when Lenis is active.
