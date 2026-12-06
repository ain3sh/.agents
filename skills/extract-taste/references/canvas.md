# Canvas

## Values

`:root` in `<head>`, named by role, never by the source: `--taste-ground`, `--taste-ink`, `--taste-ink-soft`, `--taste-line`, `--taste-accent`, `--taste-sans`, `--taste-radius`, `--taste-ease`. Four to twelve. Pieces use them, so a builder lifts them in one go.

## Rules header

A comment in the body of `index.html`, before any piece:

```
Feels:  dense and technical; dark ground, almost no colour; motion you barely notice
Rules:  - Ink #ededed / #a1a1a1 / #6e6e6e on #0b0b0c; panels #121214; never pure white text
        - Headings 500 at 44/46, tracking -0.025em; body 15/24 at 400, -0.01em
        - One text column ≈ 45% of the width, set left; sections 3× the gap inside them
        - Hairlines 1px white at 8%, never grey; radius 6 on controls, 10 on panels
        - Hover: colour only, 120ms ease-out; nothing moves more than 4px
Swaps:  none
Avoid:  saturated accents outside status, drop shadows on dark, weights above 500
```

- 3–6 rules, **one line each** (≤ 130 characters), each with a number.
- A rule earns its place only if a capable model told "make it look like this" would get it wrong: an odd weight, a tracking value, a tint instead of a grey.
- Exact numbers for type, colour, borders, and timing. **Layout as shares and relations** ("text column ≈ 40% of the width", "image bleeds off the right edge"), never coordinates or "x = 752".

## Pieces: 6–14 elements, not sections

Each piece is one element at its real size, small enough to read when the canvas fits: 200–720 wide. Named by kind then content (`Button · primary, hover and press`). No piece repeats another: each drawn object (a device, a product) and each headline appears once on the whole canvas, so every piece adds something; the type scale uses its own copy.

**Always these three reference cards first**, made to be looked at, not read like a table:

- **`Palette · …`**: one strip of every colour the source really uses, each band as wide as its share of the page; below it, each colour's hex, role, and where it appears.
- **`Fonts · …`**: one specimen per family, set in the face: a large "Aa", the alphabet and digits, then one line per weight in use, saying what it is for. The family name, and its swap.
- **`Type scale · …`**: every text style in use, largest first, each a line of real copy at its real size, labelled `role · weight · size/line · tracking`.

**Always one `Signature · …` piece**, up to 960 wide: the moment people remember from the source, rebuilt at full fidelity. The product on its band under the giant headline, the gradient that moves, the hero illustration's style, the scroll scene. Pictures in it are drawn, not placeholders: CSS, SVG, or a `<canvas>` with the source's light, material, and colour (a device with its glass, its reflections, and a real screen; a product in its finishes), never their photos and never a grey box.

**Pieces come from the medium.** Name only things the source is made of; nothing from another medium. A poster has no buttons; a site has no brush strokes it doesn't show.

- **Interface** (site, app): its elements with their states side by side (rest, hover, press, focus, selected, disabled): buttons and links, pills, inputs, a card, a list row, tabs, toggles, icons, a menu. Corners and depth as one piece of small tiles. **Motion**: each signature movement you saw on the page, as a small demo that loops; CSS that never runs there is not motion, and a hover already shown in an element's states needs no piece of its own.
- **Image** (cover, poster, photo, painting, print): its marks: the shapes and line, the lettering, the grain or paper, the crop and how a picture sits in the frame. No states, no motion.
- **Video**: its cuts, moves, and timing, each as a small loop; its stills as an image.
- **Object**: its materials and finishes, at a size where they read, and its proportions.

Swatches and finishes at a size where the material reads (metal, glass, fabric), not dots. Each piece shows a different part of the taste, never the same idea twice.

**At most one `Layout · …` piece**, wider than 720 only if the rhythm needs it. No other piece is a section or a page.

**Always one `Application · …` piece:** the taste on something the source doesn't have, in the same medium, built only from the values and rules, ≤ 640 wide. A site → a settings card, an empty state, a dialog. A cover → a ticket, a tote, a gig poster. A photo → another scene in its light.

A website: Palette, Fonts, Type scale, Signature, Button, two or three other elements, Motion if it moves beyond its states, Application. An image: Palette, Fonts if it has lettering, Type scale if more than one style, Signature, two or three of its marks, Application: 6–9 pieces. Light and dark modes, or a page that switches to dark bands: the palette shows both, and at least one element sits on the dark ground the way the source sets it.

## Template contract

```html
<template id="primary-action" data-name="Component · primary action, hover and press" data-w="420" data-h="200">
  <style>:host { display: grid; place-items: center; height: 100%; background: var(--taste-ground); } …</style>
  <button type="button">…</button>
</template>
<script>taste.setup('primary-action', (root) => { /* optional; return a cleanup */ })</script>
```

- Each template is self-contained: its `<style>` is scoped; `:host` paints the source's ground. Fonts load once, by `<link>` in `<head>`.
- Values exactly as measured (`-0.025em`, `510`, `rgba(255,255,255,.08)`), through the `:root` values where one exists. A piece at another scale than the source scales every value, and the header says so.
- Real elements with `:hover`, `:active`, `:focus-visible`; `white-space: pre` for code.
- Motion, where the source moves, plays on its own in a calm loop with a pause between runs, so the canvas is alive when it opens; a Pause button, and a `prefers-reduced-motion` rule that shows the end state still.
- Values as captions belong on Palette, Fonts, and Type scale only. Every other piece shows the thing itself, never "Opacity 0 → 1" or "#0a0a0a" in place of content.
- `data-w` = the element plus a little of its ground, so no text touches the frame; omit `data-h` to fit content; omit `data-x`/`data-y` to pack in order.
- A `<canvas>` sizes from `clientWidth`/`clientHeight` (never `getBoundingClientRect`, which the zoom scales) and redraws in a `ResizeObserver`.
- Original content only: never a flat grey box standing in for a picture.
- **The source, shown once, whole.** Copy an image source as `source.<ext>` beside the canvas (for a URL, the first desktop screen) and show it in a `Source · …` piece placed first, with its size and where it came from. It is the one place their pictures, names, and logos appear: no crops in other pieces, no other picture files. The header notes `source.<ext> is the reference: not committed, remove it before sharing`.

## What check enforces

`check` fails on: placeholders; rule and piece counts; rules without numbers, longer than a line, or pinned to coordinates; fewer than 4 values; a missing Palette, Fonts, Type scale, Signature, or Application piece; pieces wider than 720 other than one Layout and a Signature up to 960; the same large line in two pieces; picture files other than the source, the source used outside its Source piece, or a source without its `.gitignore`; duplicate ids; unloaded fonts; motion without reduced-motion; missing focus styles; console errors. It warns on remote files, cut-off pieces, text touching the frame, a missing ground, and flat grey boxes where a picture should be.

## Canvas controls

`canvas.js`: names above pieces (click to copy), move handles (drag or arrows), pan by dragging empty space, Space-drag, middle-drag, or two-finger scroll; zoom with ⌘/Ctrl-scroll, pinch, `+` `−`; `1` fits, `0` resets. Layout is saved per page; pieces, names, and sizes always come from the file. `?solo=<id>` shows one piece alone. No theme switch: each piece carries the source's theme.

The canvas is light grey; for a dark source set, in `<head>`: `--canvas: #141414; --canvas-ink: #8a8a8a; --canvas-ink-strong: #ededed; --canvas-panel: rgba(28,28,28,.92); --canvas-line: rgba(255,255,255,.1)`.
