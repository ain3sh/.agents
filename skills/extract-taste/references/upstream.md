# Upstream

Vendored from [ibelick/skills `skills/extract-taste`](https://github.com/ibelick/skills/tree/aa3806d9817883d1c9d7a0a31d14d22d2da06571/skills/extract-taste) at `aa3806d9817883d1c9d7a0a31d14d22d2da06571`, MIT (see `LICENSE`, © 2026 Julien Thibeaut).

`measure.mjs`, `canvas/index.html`, and `canvas/canvas.js` are byte-identical to that commit. `SKILL.md` and `references/` carry upstream's guidance reshaped to this repo's skill layout, with these changes:

- The pointer to upstream's `create-canvas` skill, which is not vendored, became the controls list in [canvas#canvas-controls](canvas.md#canvas-controls).
- Showing the canvas gained the headless path (`M shot … --full`), since Factory computers often have no display.
- Detect hands off to **frontend-design** and **motion-polish**.

To sync: diff upstream's `skills/extract-taste/` from the commit above to its head, copy the three code files over, carry guidance changes into `SKILL.md` and `references/`, and move the commit here.
