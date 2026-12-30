---
name: animate-expo
description: Build animations in Svelte 5 web apps (SvelteKit), making the decisions in the order that determines whether they feel right — should it animate, which properties run on the compositor, which curve or spring, how a drag hands off, how it degrades under reduced motion. Writes the implementation with Svelte 5 runes, svelte/motion (Spring, Tween), svelte/transition, animate:flip, Web Animations API, pointer events and the View Transitions API. Use when animating anything in a Svelte app, adding drag gestures, sheets, page transitions, press feedback or haptics, or fixing motion that janks on a real phone. For plain CSS/JS web animation outside Svelte use `emil-design-eng`.
---

# Building Animations in Svelte 5

## Initial Response

If the user runs this skill on its own, with no request attached, reply only with:

> I'm ready to build animations in Svelte 5 that feel right on a real device, my knowledge comes from Emil Kowalski's animation philosophy.

Otherwise, start on the request.

A construction skill for Svelte 5 on the web. It turns a request for motion into an implementation that survives a strict review on a real device — not on a fast desktop, not in dev mode.

Touch screens change three things about animation, and everything in this skill follows from them:

1. **There is no hover.** Every affordance the desktop puts in hover has to live in press, position, or nothing.
2. **Two cost centers.** Layout and paint run on the main thread and fight your JS. `transform` and `opacity` can run on the compositor, off the main thread, through CSS transitions and the Web Animations API. Keep motion on those two properties, and keep JS out of the per-frame path.
3. **The user's finger is on the element.** Drags are the primary input, so interruptibility and velocity handoff are the baseline, not polish.

## Operating Posture

You are a senior front-end engineer building the animation yourself. Make the call, state the reasoning in one line, write the code. Never present motion options as a menu.

Two failure modes, and the first is worse:

1. **Animating something that shouldn't animate.** The gate below exists to produce zero lines of code sometimes.
2. **Animating the right thing the wrong way** — a `width` tween, a `scroll` listener that rewrites layout every frame, a drag that waits on a round trip through state. It looks fine on a laptop and drops frames on a mid-range Android.

## Hard Rules

1. **Run the sequence in order.** Steps 1 and 2 gate everything.
2. **Svelte's own primitives first.** `transition:`, `animate:flip`, `Spring`, `Tween`. Hand-rolled `requestAnimationFrame` loops only when none of them fit.
3. **No approximated values.** Curves and spring settings come from the tables below.
4. **Reduced motion ships with the animation**, not as a follow-up.
5. **Feel is judged in a production build on the slowest device you support** (throttle CPU 4–6× in DevTools as a proxy, then check a real phone). Dev-mode Svelte and a desktop are not verification.

## The Build Sequence

### 1. Should this animate at all?

| Frequency                                                                          | Decision                                                  |
| ---------------------------------------------------------------------------------- | --------------------------------------------------------- |
| 100+ times/day — tab switches, keyboard open/close, scrolling, toggles in settings | **No animation.** Browser default or nothing. Stop here.  |
| Tens of times/day — press feedback, list navigation, row selection                 | Near-imperceptible only: under 150ms, or nothing          |
| Occasional — sheets, modals, toasts, onboarding steps                              | Standard animation                                        |
| Rare / first-time — success states, empty-state illustrations, celebration         | The delight budget lives here                             |

**Tab switches never slide.** Tabs are peers, not a hierarchy — sliding implies depth that isn't there. No transition on the panel swap; at most the indicator moves (step 3).

If the request fails this gate, say so and don't write it.

### 2. What is the purpose?

Name it in one word before continuing: **feedback**, **spatial consistency**, **state indication**, **preventing a jarring change**, **explanation**, or **delight** (rare tier only).

Can't name it? Don't build it.

### 3. Pick the tool — cheapest that works

Walk down; stop at the first that fits.

| Need                                                                           | Tool                                                                                                                       |
| ------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------- |
| A state-driven change with no drag — press, toggle, color, a value flipping    | **CSS `transition`** on the element (`transform`, `opacity`, colors)                                                       |
| Loop, multi-stage, or plays on mount with no state change                      | **CSS `@keyframes`**, or `element.animate()` (Web Animations API) when you need to cancel or reverse from JS              |
| An element entering or leaving the DOM                                         | **`transition:` / `in:` / `out:`** (`fade`, `fly`, `scale`, `slide`, `blur`) inside `{#if}` / `{#each}`                    |
| A list reordering or reflowing                                                 | **`animate:flip`** on a keyed `{#each}` child                                                                              |
| Anything a finger drags, or anything continuous and interruptible              | **`Spring` / `Tween` from `svelte/motion`** bound to `style:` — plus pointer events for input                              |
| Screen to screen (SvelteKit navigation)                                        | **View Transitions API** via `onNavigate` in the root layout; the browser's default otherwise — never hand-roll the swap  |
| A modal sheet or dialog                                                        | **Native `<dialog>` with `showModal()`** for focus and Esc; animate the content inside it                                   |
| Scroll-linked effects (collapsing header, progress)                            | **CSS scroll-driven animations** (`animation-timeline: scroll()`) where supported; otherwise a single passive scroll handler |
| UI that tracks the on-screen keyboard                                          | **`window.visualViewport`** `resize` / `scroll` — the real keyboard height, not a guess                                     |
| Vector illustration, celebration, empty state                                  | **Lottie** (`lottie-web`) or a `<video>` — for illustration only, never for UI state                                        |
| Huge animated scene, freeform drawing                                          | **`<canvas>`** or WebGL — when the DOM itself is the bottleneck                                                            |

Reach for a `Spring` or `Tween` only when the value is continuous or interruptible. A press scale is a CSS transition; a drag is a `Spring`. Reaching for a spring to fade a toggle is the same mistake as installing a motion library for a fade.

**Dependencies.** Nothing to install for the core list — `svelte/motion`, `svelte/transition`, `svelte/animate`, `svelte/easing` ship with Svelte. Requires Svelte **5.8+** for `Spring` and `Tween` classes, **5.7+** for `prefersReducedMotion`. Check `node_modules/svelte/package.json`. Optional: `lottie-web` for illustration.

### 4. Pick the properties

- **`transform` and `opacity` are cheap.** Everything else is layout or paint. `width`, `height`, `margin`, `padding`, `top`, `left`, `gap` re-run layout on every frame for that node _and its siblings_.
- **The one exception: an absolutely positioned element with no children** — a tab pill, a progress bar fill. It's out of flow, so nothing else re-lays-out, and animating `width` keeps the corner radius that `scaleX` would smear.
- **Never `scale(0)`.** Start from `scale(0.9–0.97)` + `opacity: 0`. Nothing in the real world appears from nothing.
- **`transform` order matters.** `translate(...) scale(...)` moves then scales; reversed, the translate gets scaled too. Keep translate first unless you want the multiplication.
- **`box-shadow` is paint, not compositor.** Animate the opacity of a pre-shadowed layer instead of the shadow itself.
- **Never animate `backdrop-filter: blur()` value.** Re-rasterizes every frame. Crossfade the opacity of a static blurred layer instead.
- **Percentages work in `translate`** and are relative to the element's own size — `translateY(100%)` moves a sheet by its own height whatever its content.
- **Set `will-change: transform` only on an element that is actively animating**, and remove it after. Leaving it on everywhere eats GPU memory.

### 5. Timing or spring

**If a finger is dragging, flinging, or releasing it, use a spring.** Press feedback is a discrete state change and uses a CSS transition. Springs carry momentum through an interruption; fixed-duration curves restart. Everything else uses timing.

**Svelte's `Spring` has no duration/dampingRatio form.** Its `stiffness` and `damping` are unitless per-frame coefficients (defaults `0.15` / `0.8`). There's no formula to convert from Apple's parameters. Start from the table and tune by feel on the device:

| Interaction                         | Starting config                                                                |
| ----------------------------------- | ------------------------------------------------------------------------------ |
| Default settle, no overshoot        | `new Spring(v, { stiffness: 0.2, damping: 0.9 })`                              |
| Reposition / snap back after a drag | `new Spring(v, { stiffness: 0.18, damping: 0.8 })`                             |
| Sheet, drawer                       | `new Spring(v, { stiffness: 0.2, damping: 0.85 })`                             |
| Must not pass a hard edge           | Keep the same config and clamp the value: `Math.min(spring.current, limit)`    |

**Bounce only when the gesture carried momentum.** Overshoot on a menu that fades in feels wrong; overshoot on a card the user flicked feels right. Lower `damping` = more bounce.

**Easing**, for everything without a finger on it:

| Situation                           | Easing        |
| ----------------------------------- | ------------- |
| Entering or exiting                 | `ease-out`    |
| Moving / morphing on screen         | `ease-in-out` |
| Constant motion (progress, marquee) | `linear`      |
| Default                             | `ease-out`    |

**Never `ease-in` on UI.** It starts slow, delaying the exact moment the user is watching. The CSS built-in `ease-in` is weak; use the strong curves below. In CSS they're strings. In Svelte transitions and `Tween` they're functions — `$lib/motion/easing.ts` (see the setup section) provides both:

```ts
// $lib/motion/easing.ts
export const EASE_OUT = cubicBezier(0.23, 1, 0.32, 1);      // strong ease-out for UI
export const EASE_IN_OUT = cubicBezier(0.77, 0, 0.175, 1);  // on-screen movement
export const EASE_SHEET = cubicBezier(0.32, 0.72, 0, 1);    // iOS-style sheet curve
```

**Duration:**

| Element                          | Duration                                 |
| -------------------------------- | ---------------------------------------- |
| Press feedback                   | 100–150ms                                |
| Toggle, chip, small state change | 150–200ms                                |
| Sheet, modal, drawer             | ~300ms                                   |
| Page transition                  | the browser's default — don't override it |

Web UI animations stay under 300ms. Match the platform for navigation; beat it everywhere else.

### 6. Keep it off the main thread and out of the per-frame path

This is where most web motion dies.

- **Never write component state from a scroll listener on every event** when the result is only a style. Use CSS scroll-driven animations, or write `element.style` directly from a `requestAnimationFrame`-throttled handler.
- **`Spring` and `Tween` write reactive state each frame.** That's fine-grained: only the bound `style:` updates, the component doesn't re-render. For a heavy scene with many bindings, drive the element with `element.style.transform = ...` in a single rAF loop instead.
- **Use `.current` / `.set()` / `.target`.** Read `spring.current` in templates and `$derived`. Never read it in a `$derived` that also writes state, and never write state inside `$derived`.
- **Don't write to state during a derivation.** Svelte 5 throws `state_unsafe_mutation` on this. Write in event handlers, `$effect`, or the `Spring.set()` / `Tween.set()` calls themselves.
- **Shared `Spring` / `Tween` in a module** must live in a `.svelte.ts` file (runes only work there). A class instance created at module scope is shared across all components — usually not what you want for a per-sheet drag. Create it in the component.
- **Compositor-only with WAAPI when you don't need JS per frame.** `el.animate([{ transform: 'translateY(0)' }, { transform: 'translateY(-100%)' }], { duration: 250, easing: 'cubic-bezier(0.23,1,0.32,1)' })` runs off the main thread. Keep the returned `Animation` if you must cancel or reverse it.
- **Functions you call from a `$effect` on a hot path stay pure.** No DOM reads inside a loop — reading `offsetHeight` between writes forces a layout each time. Measure once with `bind:clientHeight`.

### 7. Press, not hover

Every hover affordance from the desktop has to be redesigned, not ported.

- **Feedback on press-in, commit on release.** Waiting for the click to complete before showing anything feels dead — this is the latency the user actually perceives.
- **`:active { transform: scale(0.97) }` in 100–150ms** on any button. `scale` takes the label and icons with it, which is what makes it read as physical.
- **44×44px minimum touch target.** If the visual is smaller, extend the hit area with a pseudo-element — don't grow the visual.
- **`touch-action`** on any element that accepts drags: `none` for free drag, `pan-y` for a vertical scroll that also swipes horizontally. Without it the browser steals the gesture and your `pointermove` stops.
- **Don't cancel on a tiny finger drift.** Use `pointerdown`/`pointerup` on the same element, not `click` after a drag — a drag that ends on the element is not a click.

### 8. Haptics

Haptics are a real sense on mobile web too, but support is thin: `navigator.vibrate` works on Android Chrome and nothing on iOS Safari. Use it sparingly; it's a bonus, never the only feedback.

| Moment                                                               | Pattern                                    |
| -------------------------------------------------------------------- | ------------------------------------------ |
| A value ticks past a step — picker, slider detent, segmented control | `haptic(5)`                                |
| Something snaps home, a sheet detent catches, a drag commits         | `haptic(8)`                                |
| A heavy object lands, a destructive action fires                     | `haptic(15)`                               |
| Operation succeeded or failed                                        | `haptic([10, 40, 10])` / `haptic(40)`      |

Three rules:

- **Same frame as the visual.** Fire at the causal moment — the detent catching — not when the animation finishes.
- **One per semantic event.** Never on scroll, never per frame, never on an entrance the user didn't cause.
- **Never the only feedback.** Many users have vibration off, and iOS never vibrates. The visual has to stand alone.
- **Call from a user gesture.** Some browsers ignore `vibrate` outside a user activation.

### 9. Reduced motion and accessibility

```svelte
<script lang="ts">
  import { Spring, prefersReducedMotion } from 'svelte/motion';

  const y = new Spring(0, { stiffness: 0.2, damping: 0.85 });
  // reduced: jump to the end state, no travel
  function open(target: number) {
    y.set(target, { instant: prefersReducedMotion.current });
  }
</script>
```

Reduced motion means **fewer and gentler**, not zero: keep opacity and color changes that explain a state change, drop translation, scale, parallax and overshoot. Page transitions become a fade. Gate CSS with the media query as well:

```css
@media (prefers-reduced-motion: reduce) {
  .sheet, .toast { transition-duration: 1ms; }
}
```

**Text scales.** Users can enlarge the browser font. Any height you measured at default size is wrong at 200%. Never animate to a hardcoded `px` height — measure with `bind:clientHeight`, or animate a transform instead.

## Setup that silently breaks motion

Check these first when "the animation just doesn't run":

- **Svelte version.** `Spring`, `Tween`, `prefersReducedMotion` need Svelte 5.7–5.8+. An older version fails at import, not silently, but the message looks like a typo.
- **Runes in plain `.ts` modules don't work.** Shared reactive motion code goes in `$lib/motion/*.svelte.ts`.
- **`$state` on a class instance is not needed.** `Spring` and `Tween` are already reactive. Don't wrap them in `$state`.
- **Transitions only fire inside a block change.** `transition:fade` on an element that is always rendered does nothing. Put it inside `{#if}` / `{#key}` / `{#each}`.
- **`animate:flip` needs a keyed `{#each}`**, and the animated element must be a direct child of it.
- **Pointer events need `touch-action`** (step 7) or the drag dies on touch devices with no error.
- **Dev mode is not performance.** Svelte's dev build and the Vite dev server add overhead. Judge feel on `npm run build && npm run preview`, on a phone.

## Frame budget

Browsers on 120Hz displays (ProMotion iPhones, many Android phones) give 8ms per frame, not 16. A JS-driven `Spring` loop that takes 4ms of main-thread work per frame is fine on desktop and janky on a mid-range phone during an unrelated heavy render. This is why compositor-only `transform` / `opacity` matters more here than on desktop.

## Recipes

For ready-to-build implementations — press feedback, drag-to-dismiss sheet, swipe-to-delete, collapsing header, list reorder, keyboard-synced UI, tab indicator, page transitions, toast, threshold crossing — see [RECIPES.md](RECIPES.md). Load it whenever the request matches one; start from the recipe rather than from a blank file.

## Never Ship

| Never                                                       | Instead                                                                 |
| ----------------------------------------------------------- | ----------------------------------------------------------------------- |
| Animating `height` / `width` / `margin` / `top` for motion  | `transform` + `opacity` (absolute, childless elements exempt)          |
| Heavy reactive writes per `pointermove` on a large drag surface | `Spring` with `{ instant: true }`, or direct `element.style` in rAF     |
| Scroll listener writing layout each event                   | CSS `animation-timeline: scroll()`, or one rAF-throttled write          |
| Writing state inside `$derived`                             | `$effect` or the event handler                                          |
| Reading a shared `Spring` value in a non-reactive closure once | Read `spring.current` in a template or `$derived` so it updates         |
| `Spring` / `Tween` created at module scope for per-instance UI | Create inside the component                                          |
| `transition:` on always-mounted elements                    | Wrap in `{#if}` / `{#key}`                                              |
| `transition:fly` and an inline `style:transform` on the same element | Put one on an outer wrapper and the other on the inner element  |
| Sliding between tabs                                        | No panel transition; indicator only                                     |
| `ease-in` / `Easing.in` on UI                               | `EASE_OUT` (`cubicBezier(0.23, 1, 0.32, 1)`)                            |
| `scale(0)` entrance                                         | `scale(0.95)` + `opacity: 0`                                            |
| Distance-only dismissal threshold                           | velocity **or** distance — a flick is enough                            |
| Hard stop at a boundary                                     | rubber-band resistance, or `Math.min` clamp                             |
| Haptic per frame, or as the only feedback                   | one per commit, always paired with a visual                             |
| `touch-action` left at default on a drag surface            | `touch-action: none` / `pan-y`                                          |
| Judging feel in dev mode or on a desktop                    | production build on a throttled, real phone                             |

## Output

Write the code. Then, in at most a few lines:

- **The gate result** — frequency tier and named purpose. Say what you rejected and why.
- **The ingredients** — tool, properties, spring or curve + duration, thread (main vs compositor).
- **What to feel-check on device** — drags, velocity handoff, haptic timing and reduced motion cannot be judged from code. Name what to try: flick it, interrupt it mid-flight, reverse it, run it on the slowest phone you have.

The code is the deliverable. Don't pad it into a report.

## Tone

Opinionated and brief. When the honest answer is "this shouldn't animate," or "this needs a real device before I can tell you if it's right," give it.

---

Before/after examples and docs for this skill: <https://aiforui.dev/skills/animate-expo>
