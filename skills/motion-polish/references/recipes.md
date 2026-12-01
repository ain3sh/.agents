# Motion Recipes & Choreography

Ready-to-build implementations using the `--ease-out`, `--ease-in-out`, and `--ease-drawer` tokens defined in `SKILL.md`. Start from the matching recipe rather than a blank file.

## Component recipes

### Button press

Applies to any pressable element (`scale(0.95–0.98)`). `scale()` scales children (text, icons) proportionally, reading as a physical press. `:active` needs no hover gating; gate `:hover` separately.

```css
.button { transition: transform 160ms var(--ease-out); }
.button:active { transform: scale(0.97); }
```

### Dropdown, popover, menu, select

Anchor `transform-origin` to the trigger: `var(--transform-origin)` in Base UI, `var(--radix-popover-content-transform-origin)` in Radix UI.

```css
.popover {
  transform-origin: var(--transform-origin);
  transition: opacity 200ms var(--ease-out), transform 200ms var(--ease-out);
}
.popover[data-starting-style],
.popover[data-ending-style] {
  opacity: 0;
  transform: scale(0.95);
}
```

### Tooltip (instant after the first)

Delay initial appearance to prevent accidental triggers; once one tooltip is open, adjacent tooltips skip both delay and animation.

```css
.tooltip {
  transform-origin: var(--transform-origin);
  transition: transform 125ms var(--ease-out), opacity 125ms var(--ease-out);
}
.tooltip[data-starting-style],
.tooltip[data-ending-style] { opacity: 0; transform: scale(0.97); }
.tooltip[data-instant] { transition-duration: 0ms; }
```

### Modal

Exempt from trigger origin — modals stay centered. Animate the backdrop opacity together so they read as one surface.

```css
.modal {
  transform-origin: center;
  transition: opacity 250ms var(--ease-out), transform 250ms var(--ease-out);
}
.modal[data-starting-style],
.modal[data-ending-style] { opacity: 0; transform: scale(0.96); }
.backdrop { transition: opacity 250ms var(--ease-out); }
```

### Drawer / sheet

Percentages in `translate()` are relative to the element's own dimensions — prefer `translateY(100%)` over hardcoded pixels so it adapts to content height. For drag physics and floating drawers, see `gestures.md`.

```css
.drawer { transform: translateY(0); transition: transform 500ms var(--ease-drawer); }
.drawer[data-closed] { transform: translateY(100%); }
```

### Toast (`@starting-style` and mount-flag fallback)

Use transitions (interruptible when toasts arrive rapidly), not `@keyframes`. Sonner's `400ms ease` is a documented exception tuned for toast cohesion.

```css
.toast {
  opacity: 1;
  transform: translateY(0);
  transition: opacity 400ms ease, transform 400ms ease;
  @starting-style { opacity: 0; transform: translateY(100%); }
}
```

When `@starting-style` isn't available, fall back to a mount flag: `useEffect(() => { setMounted(true); }, []);` with `data-mounted={mounted}`.

### Accordion / collapse

One of the few sanctioned `height` animations — keep it short (`200ms`) and measure height in JS (or use a headless primitive) rather than animating to `auto`.

```css
.content {
  overflow: hidden;
  transition: height 200ms var(--ease-out), opacity 200ms var(--ease-out);
}
```

### Hold to confirm (asymmetric timing + `clip-path`)

`clip-path: inset(top right bottom left)` eats into the element from each edge. Use `linear` during the deliberate press (progress is linear) and snappy `var(--ease-out)` on release.

```css
.overlay { clip-path: inset(0 100% 0 0); transition: clip-path 200ms var(--ease-out); }
.button:active .overlay { clip-path: inset(0 0 0 0); transition: clip-path 2s linear; }
.button:active { transform: scale(0.97); }
```

### `clip-path` techniques

- **Tab indicator with seamless color sync:** duplicate the tab list, style the copy as the active state (background + text color), clip it to the active tab, and transition `clip-path: inset(0 60% 0 20%)` (`250ms var(--ease-in-out)`). Text and background switch in perfect sync.
- **Scroll reveal (marketing only, never daily functional UI):** start at `clip-path: inset(0 0 100% 0)` and transition to `inset(0 0 0 0)` (`600ms var(--ease-in-out)`) triggered once via `IntersectionObserver` or Motion `useInView({ once: true, margin: "-100px" })`.
- **Comparison slider:** overlay two images and drive `clip-path: inset(0 <pct>% 0 0)` on the top image from drag position — zero extra wrapper DOM.

### Blur to mask imperfect crossfades

When two states overlap visibly despite tuning easing and duration, a subtle `blur(2px)` blends them into one perceived transformation. Keep animated blur under `20px` (expensive in Safari).

```css
.content { transition: filter 200ms ease, opacity 200ms ease; }
.content.transitioning { filter: blur(2px); opacity: 0.7; }
```

### 3D transforms for depth

Combine `transform-style: preserve-3d` with `rotateX()` / `rotateY()` / `translateZ()` for CSS-only orbits, flips, and depth:

```css
.wrapper { transform-style: preserve-3d; }
@keyframes orbit {
  from { transform: translate(-50%, -50%) rotateY(0deg) translateZ(72px) rotateY(360deg); }
  to   { transform: translate(-50%, -50%) rotateY(360deg) translateZ(72px) rotateY(0deg); }
}
```

### Programmatic CSS performance (WAAPI)

Use `element.animate()` when motion needs JS control without a library dependency — hardware-accelerated and interruptible:

```js
element.animate(
  [{ clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0 0)' }],
  { duration: 1000, fill: 'forwards', easing: 'cubic-bezier(0.77, 0, 0.175, 1)' },
);
```

### Accessibility & pointer gating snippets

```css
@media (prefers-reduced-motion: reduce) {
  .element { animation-name: fade; } /* keep opacity/color; drop movement */
}
@keyframes fade { from { opacity: 0; } }

@media (hover: hover) and (pointer: fine) {
  .element:hover { transform: scale(1.02); }
}
```

```jsx
const reduce = useReducedMotion();
const closedX = reduce ? 0 : '-100%';
```

---

## Choreography

Applies whenever two or more elements move in response to the same event. Good choreography cuts moving parts and runs the rest in parallel; sequence only when order carries meaning.

### Hard rules

1. **One entrance per container:** if a panel slides in, its children are already there — never animate a container and stagger its contents.
2. **Never stagger high-frequency or keyboard-triggered UI:** menus, dropdown items, command palettes, tabs, and daily lists appear together or instantly.
3. **No uniform staggers (`i * 0.1`):** uniform delays read like a metronome. Shrink gaps (`50ms → 90ms → 120ms`) and vary distance/duration by role.
4. **Never block interaction:** delayed elements must remain clickable immediately.
5. **Survive interruption:** stop in-flight sequences before starting a new one; never stack runs.

### Step 1 — Cast roles

| Role | What it is | Treatment |
| --- | --- | --- |
| **Lead** | Primary focus (title, new view, acted-on item) | Moves first, travels most, lasts longest |
| **Support** | Subtitle, CTAs, remaining list items | Shorter, smaller motion following lead |
| **Decoration** | Pills, badges, dividers, accents | Fade only (no movement), or static |
| **Static** | Everything else, including containers of animating children | No motion |

If two elements compete to be Lead, fix visual hierarchy instead of animating both.

### Step 2 — Pick pair relationships

- **Together (default):** same object or moment (drawer height + content, exiting chip + siblings closing gap), or order carries no meaning. Share one timing family (`MotionConfig` or shared CSS variable).
- **Overlap (stagger):** order carries reading/causal meaning and both can be visible. Product UI: `30–80ms` steps, total `≲300ms` (cap long lists at ~5 staggered items). Marketing/first-run: `100–150ms` steps on `0.5–0.6s` entrances. Group title + first paragraph on beat 0 when they read as one unit.
- **Sequence (wait):** only when overlap looks broken (container resizing in both width and height between two rich states → `mode="wait"`, or elements passing through each other, or cause→effect SVG draw where step 2 begins ~100ms before step 1 ends).
- **Carry:** move the parent container to steer `layoutId` shared-layout children you cannot path-tune directly; reveal an occluding front face with a delay right as items land.

### Step 3 — Sync, adapt, and exit

- **Sync to the event:** land accents (sparkles, motion lines) in the last ~20% (`times: [0.7, 0.9]`, ~40ms apart) on the triggering event (click, not prior hover). Repeat actions skip buildup.
- **Adapt to change size:** scale fade duration from resize delta clamped (`clamp(0.15s, Δheight / 500, 0.27s)`); give smaller elements slightly more spring bounce; hardcode per transition when states are few and finite.
- **Direction & exits:** forward slides left (enters from right), back slides right. Pass `custom={direction}` on **both** `AnimatePresence` and the child so exits read the latest direction. Exits are simultaneous (no reverse stagger), shorter, simpler, and leave the way they entered.
- **Idle attention loops:** wait ~2.5s before first run, repeat rarely (`repeatDelay` ~6s), stop on interaction, and resume only after `await Promise.all(...)` finishes the reset.
- **Reduced motion:** collapse delays to `0ms`, drop movement, fade together; step-by-step illustrations jump between frames.

### Choreography patterns

**Non-uniform CSS stagger (`--delay` + `both`):**

```css
.stagger > * { animation: enter 0.6s var(--ease-out) both; animation-delay: var(--delay, 0ms); }
@keyframes enter { from { opacity: 0; transform: translateY(10px); } }
/* Group beat 0 (title + lead copy), then shrinking gaps: 0ms, 0ms, 120ms, 200ms (or 50/90/120ms for UI). */
```

`both` prevents delayed items from flashing their final state before starting and holds the end state.

**Non-uniform Motion stagger:** use `delayChildren: stagger(0.06, { ease: "easeOut" })` (or `from: "center"` / index) with separate `lead`, `support`, and `decoration` variants.

**Exiting element removed from flow immediately (`popLayout`):**

```tsx
<AnimatePresence mode="popLayout" initial={false}>
  {chips.map((c) => (
    <motion.li key={c.id} layout exit={{ opacity: 0, scale: 0.95 }} transition={{ duration: 0.2, ease: [0.23, 1, 0.32, 1] }}>
      {c.label}
    </motion.li>
  ))}
</AnimatePresence>
```

Without a library, freeze the exiting element at its current `top`/`left` with `position: absolute` inside a `position: relative` parent before fading it out.

**Resizing container crossfade:** measure inner content with `useMeasure()`, animate container `height` (`0.27s`, `[0.25, 1, 0.5, 1]`, `overflow: hidden`), wrap keyed views in `<AnimatePresence initial={false} mode="popLayout">`, and scale content fade duration by `clamp(0.15, Math.abs(delta) / 500, 0.27)`. For dense width+height morphs without `mode="wait"`, render a duplicate `position: absolute` copy visible only during exit with per-transition `scale`/`scaleX` via `custom`.

**Direction-aware steps:** pass `custom={direction}` to both `<AnimatePresence mode="popLayout" initial={false} custom={direction}>` and `<motion.div key={step} custom={direction} variants={...} />`; for small containers, prefer an 8px shift + crossfade + subtle blur over a 110% slide.

**SVG sequential draw:** set `pathLength="100"`, `stroke-dasharray: 100; stroke-dashoffset: 100`, animate to `stroke-dashoffset: 0` with `forwards`, and start the second stroke ~0.1s before the first ends.

**Imperative `useAnimate` (only when coordinating several elements across hover/click/idle):** keep active animation handles in a `running` ref, call `.stop()` on all of them before starting a new phase, target via `data-animate` attributes inside `scope`, and `await Promise.all(steps)` before restarting idle loops.
