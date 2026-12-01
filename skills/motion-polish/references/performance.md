# Animation Performance

Every frame must finish inside the refresh budget: **16.7ms** at 60Hz and **8ms** on 120Hz phones/laptops. Design for 8ms, and never conclude "smooth" from a fast desktop alone.

## Quick symptom lookup

| Symptom | Cause & fix |
| --- | --- |
| Animation stutters | Animate `transform`/`opacity`, not `width`/`height`/`top`/`margin`/`padding`. |
| Animated shadow is choppy | `box-shadow` repaints every frame; try `filter: drop-shadow()` (composited in Chrome; measure elsewhere). |
| Jank only during navigation or loading | Main thread is busy; move to CSS transitions/animations or WAAPI. |
| Motion `x`/`y`/`scale` drops frames | Upgrade to `motion` 14.2+, or animate the full `transform: "translateX(...)"` string. |
| Hand-rolled React animation drops frames | Stop calling `setState` per frame; write to `ref.current.style` or a `useMotionValue`. |
| Drag gets laggier as list grows | Stop updating an inherited CSS variable on a parent; set `transform` directly on the element. |
| Blur transition lags (especially Safari) | Keep animated `blur()` under `20px` (2–5px suffices for crossfades). |
| Long list scrolls slowly | Virtualize so only visible rows render. |
| Unintended properties animate | Replace `transition: all` with explicit property names. |
| Element shifts 1px when motion starts/ends | Add `will-change: transform` on that element (only after observing the shift). |

## What you animate (rendering pipeline tiers)

| Tier | Properties | Cost |
| --- | --- | --- |
| **Composite only** | `transform`, `opacity` | Cheapest — promoted to GPU layer, skips layout and paint. |
| **Paint + composite** | `box-shadow`, `border-radius`, `color`, `background-color` | Redraws every frame without reflow. |
| **Layout + paint + composite** | `width`, `height`, `padding`, `margin`, `top`, `left`, `border-width` | Most expensive — can reflow the entire page (100ms+ on complex DOM). |

Swap down a tier: `width`/`height`/`padding` → `scale()`; `top`/`left`/`margin` → `translate()` (percentages stay relative to self); `display`/`visibility` → `opacity` + `visibility: hidden` after exit; `box-shadow` → `filter: drop-shadow()` (measure across engines). Note: `scale()` scales children and preserves layout space — animating a sidebar's `margin-left` reflows the page beside it every frame, while `translateX()` does not.

## Where it runs (compositor vs main thread)

| Driver | Thread |
| --- | --- |
| JS `requestAnimationFrame` loops (GSAP, Motion layout animations) | Main thread — drops frames when JS is busy |
| WAAPI (`element.animate()`, Motion `animate()` / `motion/react` WAAPI props) | Can run off-main-thread on compositor |
| CSS transitions & keyframes on `transform`/`opacity` | Compositor — stays smooth during page load/hydration |

Reliably hardware-accelerated: `transform`, `opacity` (gaining support: `filter`, `clip-path`, `background-color`). Use CSS/WAAPI for predetermined motion or anything playing during navigation/fetching/hydration (e.g., active tab indicator during route loads); use `motion/react` for springs, shared layout, exits, and interruptible gestures.

### Motion hardware-acceleration caveat

- **`motion` 14.2+:** independent shorthands (`x`, `y`, `scale`, `rotate`) on HTML elements combine into one hardware-accelerated `transform` animation.
- **Before `motion` 14.2:** those shorthands run on the main thread via rAF; use `animate={{ transform: "translateX(100px)" }}` (or upgrade) when motion must stay smooth under load.
- **Always main-thread in every version:** `layout` / `layoutId`, `onUpdate`, `transformTemplate`, drag inertia, and per-frame motion values (`drag`, `useTransform`).
- **Correctness over best-effort acceleration:** keep percentage transforms like `translateY(100%)` for unknown-height elements even when a browser declines GPU promotion.

## Traps that look like composite-only

1. **React state per frame:** calling `setState` inside `requestAnimationFrame`, `pointermove`, `scroll`, or drag handlers re-renders every 16.7ms. Write `ref.current.style.transform = ...` or `motionValue.set(...)` instead.
2. **Inherited CSS variables:** setting `--swipe-amount` on a container recalculates styles for every descendant on every frame. Write `element.style.transform` directly on the moving element.
3. **Heavy `blur()`:** keep animated `filter: blur()` under `20px`.

## `will-change`

Browsers already promote elements animating `transform` or `opacity`, and each promoted layer consumes GPU memory. Never apply `will-change` preemptively, on `*`, or on huge containers. Add `will-change: transform` strictly on the animating element only after observing a 1px CPU→GPU hand-off shift, measured frame drops, or an expensive small filtered/blurred layer.

## 7-step jank diagnosis

Inventory animating elements (`driver`, `properties`, `plays during` — expanding `transition: all`), then check in order:
1. Non-`transform`/`opacity` properties (layout first, then paint like `box-shadow`/`border-radius`).
2. Busy main thread during playback (navigation, fetch, hydration) → move to CSS/WAAPI.
3. React state updates inside rAF, pointer, or scroll handlers.
4. Degradation with DOM size → inherited CSS variable or too many simultaneous nodes.
5. Animated CSS variables or `motion` `<14.2` shorthands under load.
6. Animated `blur()` > `20px`.
7. Remaining 1px shift or stutter → targeted `will-change: transform`.

Verify with DevTools Performance (dropped frames, long tasks) and Animations panel, ideally profiled on a mid-range phone over remote debugging (desktop CPU throttling does not model weak mobile GPUs or memory pressure). Always state what was verified from code vs needs a device recording.
