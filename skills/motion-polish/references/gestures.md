# Gestures & Fluid Manipulation

While the pointer is down, the UI *is* the finger (1:1 tracking, zero easing or spring). The moment it lifts, physics takes over (velocity-seeded spring or CSS sheet transition). Mixing these two phases is the #1 cause of gestures that feel wrong.

## Build vs library

Hand-rolling a drawer/sheet means momentum drag, drag-linked overlay opacity, velocity dismissal, focus trapping, and Escape handling. Default to **Base UI Drawer** (`@base-ui/react/drawer`) — or keep Vaul / the project's existing drawer primitive if already installed. Build custom gestures only for bespoke interactions (swipe cards, comparison sliders, custom drags).

## Track phase (pointer down)

- **1:1 tracking:** drive position with `useMotionValue` or direct `element.style.transform`. Never apply a spring or CSS transition while dragging (trails the finger like syrup).
- **No inherited CSS variables or React `setState` per move:** write `transform` directly on the dragged element or via `useMotionValue` (see `performance.md`).
- **Pointer capture:** call `setPointerCapture(e.pointerId)` on drag start so tracking survives leaving the element's bounds.
- **Multi-touch guard:** `if (isDragging) return;` on new pointer-down events so a second finger cannot snap the element to a new origin.
- **Hysteresis (~10px):** on tap, highlight on pointer-down and commit on pointer-up with ~10px cancel slack; on drag/swipe, require ~10px movement before locking axis. Detect candidate gestures in parallel and cancel losers once intent clears (avoid end-only events like `swipeleft`). Avoid double-tap disambiguation unless double-tap truly exists.
- **Rubber-banding past boundaries:** resist progressively instead of a hard wall (`dragElastic={0.2}` in Motion, or Apple's formula):

```js
function rubberband(overshoot, dimension, constant = 0.55) {
  return (overshoot * dimension * constant) / (dimension + constant * Math.abs(overshoot));
}
```

## Release phase (pointer up)

- **Velocity handoff:** seed the settling spring with the pointer's release velocity so there is no seam between drag and animation. Motion accepts raw `px/s` via `velocity`; APIs expecting relative velocity normalize by remaining distance: `gestureVelocity / (target - current)`.
- **Momentum projection (Apple *Designing Fluid Interfaces*):** pick the snap target from where the gesture is *going*, not where the finger lifted (use exponential decay, not `v² / 2a`):

```js
// decelerationRate: 0.998 normal scroll feel, 0.99 snappier
function project(initialVelocity /* px/s */, decelerationRate = 0.998) {
  return (initialVelocity / 1000) * decelerationRate / (1 - decelerationRate);
}

const target = nearestSnapPoint(currentPosition + project(releaseVelocity));
animateSpringTo(target, { velocity: releaseVelocity });
```

- **Dismiss on distance OR velocity:** passing ~40–50% of travel dismisses, and a quick flick dismisses regardless of distance (`Math.abs(swipeAmount) >= SWIPE_THRESHOLD || velocity > 0.11` in px/ms, or `info.velocity.y > 500` in Motion px/s).
- **Bounce belongs only to force:** slight bounce (`0.1–0.3`, higher on smaller elements) feels physical on drag release; closing the same element via a button press gets **zero** bounce.
- **Fast snap-back:** if a drag doesn't cross the threshold, spring back briskly so the UI never argues in slow motion.
- **Interruptibility:** never use CSS `@keyframes` on anything a gesture can touch. Springs and transitions let the user catch a closing sheet mid-flight and reverse smoothly.

## Linked values & Motion drag props

Derive backdrop opacity or background scale from the single drag motion value so they never drift apart on interruption:

```tsx
const y = useMotionValue(0);
const overlayOpacity = useTransform(y, [0, drawerHeight], [1, 0]);

<motion.div
  drag="y"
  style={{ y }}
  dragConstraints={{ top: 0 }}
  dragElastic={0.2}
  dragMomentum={false} // disabled because onDragEnd hands off to an explicit velocity-seeded spring
  onDragEnd={(_, info) => {
    if (info.offset.y > threshold || info.velocity.y > 500) dismiss();
    else animate(y, 0, { type: "spring", duration: 0.5, bounce: 0.2, velocity: info.velocity.y });
  }}
/>
```

Keep `dragMomentum` enabled for flung free-floating cards; disable it for simple repositions or when `onDragEnd` owns the spring.

## CSS sheets & drawers

- **Full-width edge-attached sheet:** `500ms var(--ease-drawer)` (`cubic-bezier(0.32, 0.72, 0, 1)`). Its steep start keeps 500ms snappy with a spring-like settle.
- **Small floating drawer (not edge-attached):** override to `~200ms cubic-bezier(0.165, 0.84, 0.44, 1)` for both popup and backdrop, and keep inner height/content animations in the same timing family.
- **Disable transition while dragging:** `.DrawerPopup[data-swiping] { transition: none; }`.
- **Exclude interactive children from drag:** `data-base-ui-swipe-ignore` (or `"x"` for horizontally scrollable rows inside vertical drawers); `data-vaul-no-drag` in Vaul.

## Spatial consistency & holds

- **Exit along the entrance axis:** a bottom-entering toast or sheet dismisses downward. Reversing the entrance axis makes the gesture discoverable without instructions.
- **Hint toward the destination:** intermediate frames should telegraph direction (e.g., growing toward the finger / snap target).
- **Hold gestures are asymmetric:** slow `linear` during the hold (honest progress), snappy `var(--ease-out)` on cancel/release (see `recipes.md#hold-to-confirm`).

## Touch & reduced-motion checklist

- **Real hardware test:** hit dev server over local IP; desktop trackpads hide touch delay and 60Hz monitors hide opacity roughness visible at 120Hz.
- **Hit targets `>= 44×44px`:** expand visually small controls with an invisible `::before` hit area rather than bloating layout.
- **`touch-action` on the drag axis:** e.g. `touch-action: pan-x` on vertical drags (or `none` for 2D drags) so browser scrolling never fights the gesture.
- **Reduced motion:** keep 1:1 tracking (user-driven direct manipulation stays); drop momentum flings, bounce, and surrounding decorative motion, settling on release with a short opacity/position transition.
- **Tuning tip:** a "weird" spring is usually fixed by increasing `damping`; stuttering during drag is a performance bug (`performance.md`).
