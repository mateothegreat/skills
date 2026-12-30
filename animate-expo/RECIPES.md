# Svelte 5 Animation Recipes

Ready-to-build implementations for the cases that come up most in a Svelte app. Start from the recipe, then adapt.

---

## Setup the recipes assume

Nothing to install for the core. `svelte/motion`, `svelte/transition`, `svelte/animate` and `svelte/easing` ship with Svelte 5.8+. Check `node_modules/svelte/package.json`.

Shared modules every recipe imports. Put them in `$lib/motion/`:

```ts
// $lib/motion/easing.ts — strong curves; CSS equivalents are the same numbers
export function cubicBezier(x1: number, y1: number, x2: number, y2: number) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sampleX = (t: number) => ((ax * t + bx) * t + cx) * t;
  const sampleY = (t: number) => ((ay * t + by) * t + cy) * t;
  return (x: number) => {
    if (x <= 0) return 0;
    if (x >= 1) return 1;
    // bisection on t so that sampleX(t) === x, then read y
    let lo = 0, hi = 1, t = x;
    for (let i = 0; i < 30; i++) {
      const v = sampleX(t);
      if (Math.abs(v - x) < 1e-6) break;
      if (x > v) lo = t; else hi = t;
      t = (lo + hi) / 2;
    }
    return sampleY(t);
  };
}

export const EASE_OUT = cubicBezier(0.23, 1, 0.32, 1);      // strong ease-out for UI
export const EASE_IN_OUT = cubicBezier(0.77, 0, 0.175, 1);  // on-screen movement
export const EASE_SHEET = cubicBezier(0.32, 0.72, 0, 1);    // iOS sheet curve
```

```ts
// $lib/motion/physics.ts
// Momentum projection: where a flick would come to rest. v in px/s.
// Apple's exponential-decay form — not v²/2a from physics class.
export function project(velocity: number, decelerationRate = 0.998) {
  return ((velocity / 1000) * decelerationRate) / (1 - decelerationRate);
}

// The further past the edge, the less the element follows.
export function rubberband(overshoot: number, dimension: number, constant = 0.55) {
  return (overshoot * dimension * constant) / (dimension + constant * Math.abs(overshoot));
}
```

```ts
// $lib/motion/haptic.ts — Android Chrome only. iOS Safari has no vibrate. Never the only feedback.
export function haptic(pattern: number | number[] = 8) {
  if (typeof navigator !== 'undefined' && 'vibrate' in navigator) navigator.vibrate(pattern);
}
```

Three conventions, explained once here instead of in every recipe:

- **Read springs with `.current`, write with `.set()`, `.set(v, { instant: true })` to jump.** `Spring` and `Tween` are reactive classes. Never wrap them in `$state`.
- **Touch input uses pointer events** (`onpointerdown`, `onpointermove`, `onpointerup`) with `setPointerCapture`, not mouse + touch pairs.
- **Interactive elements that can be dragged get `touch-action`** — `none` for free drag, `pan-y` for vertical scroll that also swipes horizontally.

---

## Press feedback

Every button in the app. Passes the frequency gate only because it's near-imperceptible: 120ms and a 3% scale, inside the 100–150ms press budget. No script at all — a CSS transition is the whole implementation.

```svelte
<button class="press" onclick={onpress}>
  {@render children()}
</button>

<style>
  .press {
    transition: transform 120ms cubic-bezier(0.23, 1, 0.32, 1),
                opacity 120ms cubic-bezier(0.23, 1, 0.32, 1);
    touch-action: manipulation;        /* no double-tap zoom delay */
    position: relative;
  }
  .press:active { transform: scale(0.97); }
  /* 44px minimum without growing the visual */
  .press::after {
    content: '';
    position: absolute;
    inset: -8px;                        /* extends the hit area, not the visual */
  }
  @media (prefers-reduced-motion: reduce) {
    .press:active { transform: none; opacity: 0.8; }
  }
</style>
```

Why `:active` and not a `pointerdown` handler with state: the browser already tracks press state, and `:active` releases on pointer cancel (scroll, drag away) for free. A state variable would need to clean that up by hand.

The `::after` extension of the hit area only applies when the visual is smaller than 44px, like a bare icon. On a full-size button it steals taps from neighbors. Remove it there.

---

## Bottom sheet you can drag to dismiss

Before writing this: if the sheet is its own route, a SvelteKit page with the View Transitions API (see **Page transitions**) is simpler. Build this only when the sheet lives inside an existing screen.

```svelte
<!-- Sheet.svelte -->
<script lang="ts">
  import { Spring, prefersReducedMotion } from 'svelte/motion';
  import { fade } from 'svelte/transition';
  import { untrack } from 'svelte';
  import { project, rubberband } from '$lib/motion/physics';
  import { haptic } from '$lib/motion/haptic';

  let { open = $bindable(false), onclose, children } = $props();

  let height = $state(0);                                   // measured with bind:clientHeight, never hardcoded
  const y = new Spring(0, { stiffness: 0.2, damping: 0.85 });

  let dragging = false;
  let grabOffset = 0;
  let lastY = 0;
  let lastT = 0;
  let velocity = 0;                                          // px/s

  // Entrance: start off-screen, settle to 0. Untracked so the set calls don't subscribe the effect.
  $effect(() => {
    if (!open || height === 0) return;
    untrack(() => {
      y.set(height, { instant: true });
      y.set(0, { instant: prefersReducedMotion.current });
    });
  });

  function down(e: PointerEvent) {
    dragging = true;
    (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
    grabOffset = e.clientY - y.current;     // grab mid-spring continues from where the eye sees it, not from 0
    lastY = e.clientY;
    lastT = e.timeStamp;
    velocity = 0;
  }

  function move(e: PointerEvent) {
    if (!dragging) return;
    const dt = e.timeStamp - lastT;
    if (dt > 0) velocity = ((e.clientY - lastY) / dt) * 1000;
    lastY = e.clientY;
    lastT = e.timeStamp;

    const next = e.clientY - grabOffset;
    // downward is free; upward past the top resists
    y.set(next >= 0 ? next : rubberband(next, height), { instant: true });
  }

  function up() {
    if (!dragging) return;
    dragging = false;
    const projected = y.current + project(velocity);

    if (projected > height * 0.4) {
      // Dismiss. Spring.set resolves when the spring catches up to the target.
      y.set(height).then(() => {
        open = false;
        onclose?.();
      });
    } else {
      y.set(0);
      haptic(8);                                             // it snapped home — same moment as the visual
    }
  }

  // Clamp visually so an overshooting spring can't flash a gap below the screen.
  const shown = $derived(Math.min(y.current, height));
</script>

{#if open}
  <div class="backdrop" transition:fade={{ duration: 200 }} onclick={() => (open = false)} role="presentation"></div>
  <div class="sheet-track">
    <div
      class="sheet"
      role="dialog"
      aria-modal="true"
      bind:clientHeight={height}
      style:transform="translateY({shown}px)"
      onpointerdown={down}
      onpointermove={move}
      onpointerup={up}
      onpointercancel={up}
    >
      {@render children()}
    </div>
  </div>
{/if}

<style>
  .backdrop {
    position: fixed; inset: 0;
    background: rgb(0 0 0 / 0.4);
  }
  .sheet-track { position: fixed; inset: auto 0 0 0; }
  .sheet {
    touch-action: pan-y;                  /* vertical drag is ours; horizontal scrolls inside pass through */
    background: var(--surface);
    border-radius: 16px 16px 0 0;
    padding-bottom: env(safe-area-inset-bottom);
  }
</style>
```

The sheet itself keeps full opacity. The backdrop fades with `transition:fade`. If you want the backdrop to follow the drag, derive its opacity from `y.current` the same way as `shown`:

```ts
const backdropOpacity = $derived(height ? 1 - Math.min(y.current, height) / height : 1);
// style:opacity={backdropOpacity * 0.4}  on the backdrop, and drop the transition:fade
```

The four details that separate this from a bad drag:

- **`grabOffset` captures the current value.** Without it, grabbing a sheet mid-animation teleports it.
- **Velocity decides, not distance.** `project()` means a quick flick dismisses even a few pixels down. Requiring 40% travel feels heavy.
- **The spring has no initial velocity argument.** Svelte's `Spring` doesn't take a `velocity` the way Reanimated does, so the release hands over position only, not momentum. For fling feel, call `y.set(target, { preserveMomentum: ms })` with the duration you want the current trajectory to keep, then tune. This is the one place the web is weaker than the native version: say so in the review.
- **Clamp with `Math.min`, not `overshootClamping`.** Svelte's `Spring` has no clamp option. The visual clamp in `shown` does the same job.

On dismissal, the `{#if open}` block unmounts when `open` flips. `transition:fade` on the backdrop runs out; the sheet itself vanishes immediately — acceptable because it already slid off-screen. Add a `transition:fly` on the outer `sheet-track` only if you need a separate outro, and then remove the inline transform from the element that flies.

Focus and Esc: this recipe doesn't trap focus. For a modal sheet, use `<dialog>` with `showModal()` or add a focus trap. Animation doesn't replace accessibility.

---

## Swipe to delete a row

Before writing this: check for an existing component first. Swipe-to-reveal action rows exist in most headless UI kits. Build your own only when the interaction is different in kind: swipe-to-commit with momentum projection, like this one.

```svelte
<script lang="ts">
  import { Spring } from 'svelte/motion';
  import { project } from '$lib/motion/physics';
  import { haptic } from '$lib/motion/haptic';

  let { id, onDelete, children } = $props();
  const WIDTH = 320;          // measured with bind:clientWidth in practice
  const SWIPE_THRESHOLD = 96;

  const x = new Spring(0, { stiffness: 0.25, damping: 0.9 });
  let dragging = false;
  let grabOffset = 0;
  let lastX = 0, lastT = 0, velocity = 0;

  function down(e: PointerEvent) {
    dragging = true;
    (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
    grabOffset = e.clientX - x.current;       // continue from where the row is
    lastX = e.clientX; lastT = e.timeStamp; velocity = 0;
  }

  function move(e: PointerEvent) {
    if (!dragging) return;
    const dt = e.timeStamp - lastT;
    if (dt > 0) velocity = ((e.clientX - lastX) / dt) * 1000;
    lastX = e.clientX; lastT = e.timeStamp;
    x.set(Math.min(0, e.clientX - grabOffset), { instant: true });   // only leftward
  }

  function up() {
    if (!dragging) return;
    dragging = false;
    const projected = x.current + project(velocity);
    if (projected < -SWIPE_THRESHOLD) {
      x.set(-WIDTH).then(() => onDelete(id));
    } else {
      x.set(0);
    }
  }
</script>

<div class="row" onpointerdown={down} onpointermove={move} onpointerup={up} onpointercancel={up}>
  <div style:transform="translateX({x.current}px)">
    {@render children()}
  </div>
</div>

<style>
  .row { touch-action: pan-y; overflow: hidden; }
</style>
```

**A card that can leave either way** needs the direction checked too. With `Math.abs(projected)`, a hard flick back to cancel projects past the opposite threshold and dismisses it on the other side. Dismiss only toward the side it's already on, and let a flick back win over distance:

```ts
const side = Math.sign(x.current);
const flickedBack = Math.sign(velocity) === -side && Math.abs(velocity) > 300;
const dismiss = !flickedBack && side * (x.current + project(velocity)) > SWIPE_THRESHOLD;
```

**Closing the gap** the deleted row left is the list's job. Use `animate:flip` on the keyed `{#each}`:

```svelte
{#each items as item (item.id)}
  <div animate:flip={{ duration: 200, easing: cubicOut }}>
    <SwipeRow id={item.id} onDelete={remove}>
      {item.label}
    </SwipeRow>
  </div>
{/each}
```

`touch-action: pan-y` is the web-specific part. Without it, the browser takes a horizontal swipe for its own back-gesture or horizontal scroll, and `pointermove` stops firing mid-drag.

---

## Collapsing header on scroll

Use CSS scroll-driven animations. No script runs per scroll event at all.

```svelte
<header class="header">
  <h1 class="title">Inbox</h1>
</header>
<main class="content">…</main>

<style>
  .header {
    position: sticky;
    top: 0;
    height: 64px;                        /* fixed height — never animate it */
    overflow: hidden;
  }
  .title {
    animation: collapse linear both;
    animation-timeline: scroll(root block);
    animation-range: 0px 60px;           /* scroll distance over which it collapses */
  }
  @keyframes collapse {
    to { opacity: 0; transform: translateY(-12px); }
  }
  @media (prefers-reduced-motion: reduce) {
    .title { animation: none; }
  }
</style>
```

**Never animate the header's `height` to collapse it.** That runs a layout pass on the header and everything below it on every scroll frame — the one animation guaranteed to stutter because it competes with the scroll itself. Keep the container's height fixed and translate the content inside it, clipped with `overflow: hidden`.

**Browser support.** `animation-timeline: scroll()` is supported in Chromium and recent Safari. Firefox support varies by version. For the fallback, a single passive scroll listener writing one CSS variable inside `requestAnimationFrame` is acceptable; don't write component state per scroll event.

```ts
// Fallback only
let raf = 0;
function onScroll() {
  if (raf) return;
  raf = requestAnimationFrame(() => {
    raf = 0;
    document.documentElement.style.setProperty('--scroll', String(Math.min(window.scrollY, 60)));
  });
}
// Then:  .title { opacity: calc(1 - var(--scroll) / 60); transform: translateY(calc(var(--scroll) / -5px)); }
```

Clamping with `Math.min` in the fallback is not optional: without it, scrolling past 60 keeps driving the title past its container.

---

## List reorder and entrances

Reorder with `animate:flip`. It's FLIP-based and uses `transform`, so it doesn't re-lay-out the list.

```svelte
<script lang="ts">
  import { flip } from 'svelte/animate';
  import { fly } from 'svelte/transition';
  import { EASE_OUT } from '$lib/motion/easing';

  let { items } = $props();
</script>

{#each items as item (item.id)}
  <li animate:flip={{ duration: 200, easing: EASE_OUT }} in:fly={{ y: 8, duration: 250, easing: EASE_OUT }}>
    {item.label}
  </li>
{/each}
```

Stagger 30–80ms per item. Svelte has no built-in per-index delay on `in:` in a keyed loop, so add it explicitly:

```svelte
{#each items as item, i (item.id)}
  <li in:fly={{ y: 8, duration: 250, delay: Math.min(i, 8) * 40, easing: EASE_OUT }}>
    {item.label}
  </li>
{/each}
```

Cap the delay (`Math.min(i, 8)`). A 200-item list where item 199 waits 8 seconds to appear is broken.

**Don't put `in:` on rows of a virtualized list.** Svelte's virtualizers recycle rows, so the entrance re-fires every time a row scrolls back into view — the list flickers while the user scrolls. Animate the container once on mount, or use `animate:flip` for reflow only.

Entrance animations are for content the user asked for and is waiting on. A list they scroll past all day should already be there.

---

## Keyboard-synced UI

Web has no keyboard-position API like the native one. `window.visualViewport` shrinks when the on-screen keyboard opens, and that's the closest real signal.

```svelte
<script lang="ts">
  import { onMount } from 'svelte';

  let keyboard = $state(0);                 // px the keyboard covers

  onMount(() => {
    const vv = window.visualViewport;
    if (!vv) return;
    const update = () => {
      keyboard = Math.max(0, window.innerHeight - vv.height - vv.offsetTop);
    };
    vv.addEventListener('resize', update);
    vv.addEventListener('scroll', update);
    update();
    return () => {
      vv.removeEventListener('resize', update);
      vv.removeEventListener('scroll', update);
    };
  });
</script>

<footer style:transform="translateY(-{keyboard}px)">
  <input type="text" />
</footer>
```

Never build this from a `focus`/`blur` listener plus a timed tween. The keyboard animates on its own system curve, the viewport changes arrive as they happen, and any duration you pick will visibly lag or lead it. Drive the UI from the viewport's real height, frame by frame.

Note: `visualViewport` resize events can be coarse on some Android browsers. Don't promise pixel-perfect tracking; keep the footer as a plain transform and test on a real phone.

---

## Tab / segmented indicator

Measure once, then animate transforms.

```svelte
<script lang="ts">
  import { Tween } from 'svelte/motion';
  import { EASE_IN_OUT } from '$lib/motion/easing';

  let { tabs, active = $bindable(0) } = $props();
  let buttons: HTMLElement[] = [];
  let layouts = $state<{ x: number; width: number }[]>([]);  // measured with bind:clientWidth + offsetLeft, not per frame

  const x = new Tween(0, { duration: 250, easing: EASE_IN_OUT });
  const w = new Tween(0, { duration: 250, easing: EASE_IN_OUT });

  $effect(() => {
    const l = layouts[active];
    if (!l) return;
    x.set(l.x);
    w.set(l.width);
  });
</script>

<div class="tabs" style="position: relative">
  <span class="pill" style:transform="translateX({x.current}px)" style:width="{w.current}px"></span>
  {#each tabs as tab, i}
    <button bind:this={buttons[i]} onclick={() => (active = i)}>{tab}</button>
  {/each}
</div>

<style>
  .pill {
    position: absolute; top: 4px; bottom: 4px; left: 0;
    border-radius: 999px;
    background: var(--accent);
    pointer-events: none;
  }
</style>
```

Fill `layouts` in an `onMount` / `$effect` from `buttons[i].offsetLeft` and `offsetWidth`, once per resize, not per frame.

This is the sanctioned `width` animation: the pill is absolutely positioned with no children, so nothing else re-lays-out, and its corner radius survives — `scaleX` would smear the corners into ovals.

`ease-in-out`, because the pill is moving across the screen rather than entering or leaving it. Fire `haptic(5)` on the press, not when the pill lands.

---

## Page transitions (SvelteKit)

Use the View Transitions API. It runs the browser's own cross-fade or your named transition, with no JS per frame, and it keeps back/forward behavior correct.

```svelte
<!-- src/routes/+layout.svelte -->
<script lang="ts">
  import { onNavigate } from '$app/navigation';
  import { prefersReducedMotion } from 'svelte/motion';

  let { children } = $props();

  onNavigate((navigation) => {
    if (!document.startViewTransition || prefersReducedMotion.current) return;
    return new Promise((resolve) => {
      document.startViewTransition(async () => {
        resolve();
        await navigation.complete;
      });
    });
  });
</script>

{@render children()}
```

```css
/* Default is a short fade. Tune per element via view-transition-name. */
::view-transition-old(root),
::view-transition-new(root) {
  animation-duration: 250ms;
  animation-timing-function: cubic-bezier(0.23, 1, 0.32, 1);
}
```

**Never rebuild a page transition in JS** with a `{#key}` and a manual fly. The browser's version runs off the main thread, stays in sync with the URL, and handles interruption correctly.

**Tab-like navigation** (switching between peer routes) should get `view-transition-name` on the root only, or no transition at all. Sliding between tabs implies depth that isn't there.

**Deeper hierarchy** can get a directional slide via a class on `document.documentElement` set in `onNavigate` — `navigation.from` vs `navigation.to` decides direction. Keep it under 300ms.

---

## Toast

```svelte
<script lang="ts">
  import { fly } from 'svelte/transition';
  import { EASE_OUT } from '$lib/motion/easing';

  let { visible } = $props();
</script>

{#if visible}
  <div
    class="toast"
    in:fly={{ y: 16, duration: 300, easing: EASE_OUT }}
    out:fly={{ y: 16, duration: 250, easing: EASE_OUT }}
  >
    Saved
  </div>
{/if}

<style>
  .toast {
    position: fixed;
    left: 16px; right: 16px;
    bottom: calc(16px + env(safe-area-inset-bottom));   /* safe area, always */
  }
</style>
```

- **The 300ms cap holds here too.** A toast is uninvited; it should be quicker and quieter than motion the user asked for.
- **It exits the way it entered.** Entering from the bottom and leaving sideways reads as two unrelated elements.
- **Exit ~20% faster than entry.** The user has finished reading; the arrival deserves the time, the departure doesn't.
- **Safe area insets, always.** A toast at `bottom: 16px` sits under the home indicator on iPhones.

If toasts stack and the list reflows, use `animate:flip` on the keyed `{#each}` of toasts and tune the opacity against the reflow by eye.

---

## Firing something once at a threshold

When a crossing point matters — a detent, a snap, a pull-to-refresh arming — don't poll it per event and don't call `haptic` per move. Derive the boolean, then react to its change.

```svelte
<script lang="ts">
  import { Spring } from 'svelte/motion';
  import { haptic } from '$lib/motion/haptic';

  const REFRESH_THRESHOLD = 80;
  const pull = new Spring(0, { stiffness: 0.3, damping: 0.9 });
  const armed = $derived(pull.current > REFRESH_THRESHOLD);

  let wasArmed = false;
  $effect(() => {
    if (armed !== wasArmed) {
      wasArmed = armed;
      haptic(8);            // fires twice per pull, not per move
    }
  });
</script>
```

`$derived` computes the boolean; `$effect` runs only when it flips. That's the pattern for every "do something when the value reaches X".

Mind the `$effect`: it reads `armed`, so it re-runs whenever `armed` changes — which is exactly what you want. It doesn't read `pull` directly, so it doesn't rerun per frame.
