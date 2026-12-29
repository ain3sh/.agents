---
name: motion-polish
description: "Use for the craft pass on UI motion and interaction: easing, duration, springs, gestures, micro-interactions, and reduced motion. Pairs with frontend-design."
---

# Motion Polish

Craft pass for UI motion and interaction: decide whether an element should animate at all, pick the cheapest tool and physical values, or review a motion diff to an explicit **Approve** or **Block** verdict.

## Act

| Goal | Do |
| --- | --- |
| Build or tune a single animation | Run the decision gate below in order; load [recipes](references/recipes.md) for component implementations (`@starting-style`, `clip-path`, blur crossfade, WAAPI). |
| Coordinate multiple moving elements | Load [recipes#choreography](references/recipes.md#choreography): cast Lead / Support / Decoration / Static, pick Together / Overlap / Sequence / Carry, use non-uniform staggers and `popLayout` exits. |
| Build or fix a drag, swipe, sheet, or hold | Load [gestures](references/gestures.md): 1:1 Track phase, velocity-seeded Release spring, momentum projection, rubber-banding, touch checklist. |
| Fix jank, stutter, or 1px start/end shift | Load [performance](references/performance.md): 120Hz 8ms budget, composite vs paint/layout tiers, off-main-thread CSS/WAAPI, React state trap, `will-change`. |
| Review a motion diff or PR | Default to flagging against Rules below and [standards](references/standards.md); emit one `| Before | After | Why |` table (with `file:line`), tier remaining notes, and close with **Block** or **Approve**. |

### Decision gate (run in order)

1. **Should it animate?** Match frequency — producing zero lines of code is a win when it fails this gate:
   - `100+/day` or keyboard-initiated (shortcuts, command palettes, focus jumps, core nav): **no animation, ever.**
   - `Tens/day` (hover, list navigation): remove or near-imperceptible.
   - `Occasional` (modals, drawers, toasts): standard animation.
   - `Rare / first-time` (onboarding, celebrations): delight budget lives here.
2. **Name one purpose:** feedback, spatial consistency, state indication, preventing a jarring change, explanation (marketing/onboarding only), or delight (rare only). Never animate functional data the user is reading or acting on.
3. **Pick the cheapest tool that works:** CSS transition → CSS `@starting-style` → CSS animation → WAAPI (`element.animate()`) → `motion/react` (springs, layout, exits, gestures).
4. **Pick properties, curve, and budget** (extend existing codebase tokens before adding new ones):
   - Properties: `transform` and `opacity` by default (`clip-path` and measured-height accordions are the documented exceptions).
   - Easing: entering/exiting → `ease-out`; moving/morphing on screen → `ease-in-out`; hover/color → `ease`; constant progress/marquee → `linear`; default → `ease-out`. Built-in CSS easings are too weak — use strong curves (extra curves from easing.dev or easings.co, never hand-rolled):
     `--ease-out: cubic-bezier(0.23, 1, 0.32, 1);` · `--ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);` · `--ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);`
   - Duration: button press `100–160ms`; tooltips/small popovers `125–200ms`; dropdowns/selects `150–250ms`; modals/drawers `200–500ms`. **UI cap is `<300ms`**; modals, drawers, sheets, and Sonner-style toasts (`400ms ease`) are the documented exceptions. Use a spring instead for momentum drags, interruptible gestures, and "alive" elements ([standards#springs](references/standards.md#springs)).

## Detect

Use when adding, tuning, diagnosing, or reviewing UI motion, transitions, springs, gestures, or interaction craft.

Not this skill: compositional direction (typography, color, layout, visual POV) belongs to **frontend-design**; when a settled motion rule does not fit the case or the complaint is not about motion, use **unassume**; worst-case data/layout stress testing is **`/break-ui`**; UI wording and control labels belong to **ui-copy**.

## Rules

1. **Never animate keyboard-initiated or 100+/day actions:** latency on the highest-frequency path makes the whole app feel slow.
2. **Never ship `transition: all` or animate layout properties (`width`, `height`, `margin`, `padding`, `top`, `left`):** triggers layout/paint and animates unintended properties (`clip-path` and measured-height accordions excepted).
3. **Never animate from `scale(0)` or use `ease-in` on UI:** `scale(0)` appears from nothing (use `scale(0.9–0.97)` + `opacity: 0`); `ease-in` delays the initial frames the user watches most.
4. **Never leave `transform-origin: center` on trigger-anchored popovers, dropdowns, or tooltips:** scale from the trigger (`var(--transform-origin)` in Base UI, `var(--radix-popover-content-transform-origin)` in Radix); modals are exempt and stay centered.
5. **Never use CSS `@keyframes` on rapidly-triggered or gesture-driven UI (toasts, toggles, drags):** keyframes restart from zero on interruption; use CSS transitions or springs.
6. **Never ship motion without `prefers-reduced-motion` and hover pointer gating:** keep gentler opacity/color transitions while dropping transform movement and stagger delays; wrap `:hover` motion in `@media (hover: hover) and (pointer: fine)` so touch never sticks.
7. **Never use symmetric timing on deliberate holds or uniform staggers (`i * 0.1`):** slow the deliberate press (`2s linear`), snap the system release (`200ms var(--ease-out)`); vary stagger gaps (`50/90/120ms`) and never animate a container and stagger its children together.
8. **Never write motion review findings as Before/After lists:** output one markdown table (`| Before | After | Why |`) citing `file:line`, then an explicit **Block** or **Approve** decision — Block on any feel-breaking regression, keyboard/100+-day animation, `scale(0)`/`ease-in`, or easy-fix non-GPU animation.

## Failure map

| Symptom | Action |
| --- | --- |
| Dropdown or popover feels sluggish | Replace `ease-in` or built-in easing with `var(--ease-out)` and cut to 150–250ms ([recipes](references/recipes.md)). |
| Popover appears out of thin air | Anchor `transform-origin` to the trigger and start from `scale(0.95); opacity: 0` ([recipes](references/recipes.md)). |
| Crossfade visibly shows two overlapping objects | Mask seam with `filter: blur(2px)` (stay `<20px`) ([recipes](references/recipes.md#blur-to-mask-imperfect-crossfades)). |
| Group entrance reads like a queue or exits pause | One entrance per container, non-uniform stagger, `AnimatePresence mode="popLayout"` ([recipes#choreography](references/recipes.md#choreography)). |
| Drag trails finger, jumps on release, or ignores flicks | 1:1 `useMotionValue` in Track phase; velocity-seeded spring + momentum projection in Release ([gestures](references/gestures.md)). |
| Jank under page load, in React, or as list grows | Move off main thread (CSS/WAAPI), stop animating React state or inherited CSS variables, check `motion` 14.2+ ([performance](references/performance.md)). |
| Hover sticks on phone or element shifts 1px on start/end | Gate `:hover` with `(hover: hover) and (pointer: fine)`; add `will-change: transform` only once shift is observed ([performance](references/performance.md#will-change)). |
| Motion looks fine in code but feels wrong | Scrub at 2–5× slow motion, step frame by frame in DevTools Animations panel, test gestures on real hardware, re-check next day ([standards](references/standards.md#debugging-and-review)). |

## References

Load on demand; do not reabsorb into this file.

- [references/recipes.md](references/recipes.md): component implementations (press, popover, instant-adjacent tooltip, modal, drawer, toast/`@starting-style`, accordion, hold-to-confirm, `clip-path` tabs/scroll/comparison, 3D transforms, blur crossfade, WAAPI, accessibility snippets) and multi-element choreography.
- [references/gestures.md](references/gestures.md): Track-vs-Release split, velocity handoff, Apple momentum projection and rubber-banding math, Motion drag props, linked `useTransform` values, iOS sheet curve (500ms edge vs 200ms floating), pointer capture, multi-touch guard, touch checklist.
- [references/performance.md](references/performance.md): 60/120Hz frame budget (16.7ms / 8ms), composite/paint/layout tiers, CSS/WAAPI vs main-thread drivers, `motion` 14.2+ shorthand caveat, React state-per-frame trap, inherited CSS variable recalc storm, blur cost, `will-change`, 7-step diagnosis.
- [references/standards.md](references/standards.md): springs (`duration`/`bounce`, physics, decorative `useSpring` + `useTransform`), perceived performance, cohesion and component craft (Sonner principles, opacity+height balance, translucent materials, optical typography), review remedial hierarchy, Block/Approve tiers, debugging.

<!-- Derived from emilkowalski/skills @cdc447a (MIT, Copyright (c) 2026 Emil Kowalski) -->
