# Motion Standards, Springs & Review Protocol

Deep reference for spring tuning, perceived speed, component craft, strict PR reviews, and animation debugging.

## Springs

Springs simulate physics rather than fixed durations, so they preserve velocity when interrupted mid-flight. Reach for them on: momentum drags, interruptible gestures, "alive" UI (Dynamic Island-style morphs), and decorative mouse-tracking.

```js
// Apple-style (recommended — easier to tune)
{ type: "spring", duration: 0.5, bounce: 0.2 }

// Traditional physics (fine-grained control)
{ type: "spring", mass: 1, stiffness: 100, damping: 10 }
```

- Keep `bounce` subtle (`0.1–0.3`); default to zero bounce in utilitarian UI and reserve bounce for drag release or playful moments.
- **Decorative mouse tracking:** interpolate with `useSpring` + `useTransform` from `motion/react` rather than tying rotation/position directly to cursor coordinates (direct mapping feels rigid). Only for decorative surfaces — never on functional charts or data.

```tsx
import { useSpring, useTransform } from "motion/react";

// mouseX is a MotionValue updated on pointermove
const rotation = useTransform(mouseX, (x) => x * 0.1);
const springRotation = useSpring(rotation, { stiffness: 100, damping: 10 });
```

## Perceived performance & craft

Unseen details compound: taste is trained by reverse-engineering why strong interfaces feel effortless, and beauty is product leverage.

- **Perceived speed:** a faster spinner makes identical wait times feel shorter; a 180ms select feels snappier than 400ms; skipping delay and animation on adjacent tooltips (`data-instant`) speeds up an entire toolbar; `ease-out` feels faster than `ease-in` at the same duration because movement starts immediately.
- **Cohesion:** match motion personality to the product and component (crisp/fast for dashboards, bouncier for playful consumer apps; Sonner uses `400ms ease` so timing, look, and stacking read as one voice).
- **Opacity + height pairing:** when list items enter/exit while a container resizes, there is no universal formula — tune opacity fade against height change visually and re-check with fresh eyes the next day.
- **Component craft (Sonner principles):** zero-ceremony DX (drop `<Toaster />` once, call `toast()` anywhere); excellent defaults over option bloat; memorable naming; invisible edge-case handling (pause timers when tab hides, pseudo-element hover bridges between stacked toasts, pointer capture on drag); transitions over keyframes for dynamic UI; interactive docs.
- **Translucent materials & depth (Apple):** use `backdrop-filter: blur(20px) saturate(180%)` + subtle light top edge (`border-top: 1px solid rgba(255,255,255,0.4)`) so floating bars/sheets show hierarchy without opaque strips. Never stack light translucency on light translucency. Pair blocking modals with a dimming scrim; keep non-blocking parallel panels scrim-free. Fade scroll edges with a mask/blur gradient instead of hard 1px dividers where content scrolls under floating chrome. For glass surfaces, animate blur + scale together.
- **Optical typography (Apple):** tighten `letter-spacing` on large display type (`-0.02em`) and loosen slightly on small labels; scale `line-height` inversely with size (`1.05` display vs `1.5` body); set `font-optical-sizing: auto`; build hierarchy with weight + size + leading together; size spacing in `rem`/`em` so browser zoom / Dynamic Type scales cleanly.

## Strict review protocol

In addition to the Rules in `SKILL.md`, flag on sight: pure-fade entrances with no initial transform (outside reduced motion), weak built-in CSS easing on deliberate animations (Sonner toast `ease` excepted), UI durations `>300ms` without a documented exception, pre-14.2 Motion shorthands or layout animations playing while the page is busy, parent CSS variables driving child transforms, and all-at-once entrances where a non-uniform 30–80ms stagger belongs.

### Remedial preference hierarchy (prefer earlier moves)

1. **Delete the animation** (high-frequency, keyboard-triggered, or no clear purpose).
2. **Reduce it** (shorter duration, smaller travel/scale, fewer properties).
3. **Fix easing** (`ease-in` → `var(--ease-out)` or strong custom curve).
4. **Fix origin & physicality** (trigger `transform-origin`, `scale(0.95)` + opacity).
5. **Make it interruptible** (keyframes → transitions or springs).
6. **Move to GPU / off main thread** (layout → `transform`/`opacity`; WAAPI/CSS; `motion` 14.2+ or full `transform` string).
7. **Asymmetric timing** (slow deliberate action, snappy response).
8. **Polish** (`blur(2px)` crossfade mask, non-uniform stagger, `@starting-style`, springs).
9. **Accessibility & cohesion** (`prefers-reduced-motion`, pointer/hover gating, personality match).

### Output format & verdict

1. **Findings table (required):** single markdown table (`| Before | After | Why |`), one row per issue, exact values and `file:line`. Never emit `Before:` / `After:` line lists.
2. **Commentary by impact tier (omit empty tiers):**
   1. Feel-breaking regressions (sluggish easing, comes-from-nowhere, high-frequency/keyboard motion)
   2. Missed simplifications (animations to delete or shrink)
   3. Performance (non-GPU properties, dropped-frame risks, recalc storms)
   4. Interruptibility & timing (keyframes on dynamic UI, symmetric hold timing)
   5. Origin, physicality & cohesion (wrong origin, mismatched mood, jarring crossfades)
   6. Accessibility (reduced motion, pointer/hover gating)
3. **Explicit decision:**
   - **Block** on any feel-breaking regression, keyboard/100+-day animation, `scale(0)`/`ease-in` on UI, or non-GPU animation with an easy GPU fix.
   - **Approve** when no feel-breaking regressions remain, unneeded motion is removed, curves/durations sit within budget, interruptibility is sound, and reduced motion + hover gating ship.

## Debugging and review

- **Slow-motion testing:** temporarily multiply duration by `2–5×` or slow playback in the DevTools Animations panel to spot overlapping state seams, abrupt starts/stops, wrong `transform-origin`, or unsynced properties.
- **Frame-by-frame inspection:** step frame by frame in Chrome DevTools Animations panel to catch choreography and multi-property sync glitches invisible at 1×.
- **Real devices:** connect a phone via USB or visit the dev server over local IP and use Safari Web Inspector / Chrome remote debugging — simulators and desktop browsers hide real touch feel and 120Hz jank.
- **Fresh-eyes pass:** review animations again the next day; timing flaws invisible while building jump out immediately.
