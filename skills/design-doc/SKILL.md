---
name: design-doc
description: "Author a single-file HTML design doc, memo, or rendered report in Factory's dark visual system, plus Slack cards and a hero thumbnail; Playwright-verified, published as a secret-gist draft or a conjure site."
---

A design doc here is one self-contained, dark HTML page (Geist via Google Fonts, inline styles, vanilla JS) that reads like the Factory product: plain-English bottom line first, claims linked to evidence, and the full record one click away. Complexity is strictly need-driven: default to a focused single-scroll page (RFC, memo, sync prep, report), and reach for a multi-view hub (`[data-view]` hash-routed tabs) only when distinct audiences need separate entry points.

Shape: sticky top bar (scroll-spy anchors, or `[data-view]` tabs when multi-audience) → hero (eyebrow, title, plain-English lede; no default KPI strip) → **headline** (answer + caveat) → lead visual matched to the question → **findings** linked to evidence → sections with visuals where questions arise → collapsed **full record** → provenance footer. Prints to A4 on paper colours (expanding all views and chapters). Load **show-me** for diagrams/charts and **animate-process** only when a physical machine metaphor earns it; this skill owns the argument, scaffold, interactivity, verification, and publishing.

## Act

`R=~/.agents/skills/design-doc/references`

| Goal | Command |
|---|---|
| Start an RFC / memo / sync-prep doc | `cp $R/template.html <dir>/<slug>.html`, then fill top-down ([structure](references/structure.md)) |
| Render an existing markdown report | `node $R/build-md.js <src.md> <out.html> --eyebrow="T-1 · Retro · 2026-01-01" [--title="<claim>"] --hero=hero.html [--front=front.html]` ([report mode](references/report-mode.md)) |
| Full visual sweep (every segment / view) | `node $R/screenshot.js <abs.html> [out-dir]` → `scroll-*.png` (+ console/overflow checks) |
| One capture per component | `node $R/screenshot.js <abs.html> [out-dir] --sample` → `sample-NN-<component>.png` |
| Print / pagination check | add `--print` → `doc.pdf` |
| Prose budget | `node $R/prose.js <abs.html> [--run=150]` → longest runs of text between visuals, long paragraphs; exit 1 when a run passes the cap |
| Probe a layout bug | `node $R/inspect.js <abs.html> "<selector>"` |
| Hero thumbnail for a shared link | `node $R/thumbnail.js <abs.html> [out.png] [ratio] [--hero=<sel>]` |
| Slack cards (1600×900) | copy `$R/cards.html`, fill, `node $R/render-cards.js cards.html [out-dir]` ([share images](references/share-images.md)) |
| Draft link for a few reviewers | `gh gist create <file> --desc "<title>"` → gistpreview URL ([publishing](references/publishing.md)) |
| Publish for the org | `conjure deploy <dir-with-index.html> --site <slug> --json` ([publishing](references/publishing.md#conjure)) |

Flow, in order: **frame** the mode (single-scroll by default; multi-view only when multi-audience), claim, rivals, proof points, limits, and which questions earn a visual → **verify every fact** with `rg` → **fill** the template (or build) → **sweep** and fix layout → **content passes** → **re-sweep** (height drops, `prose.js` passes) → share images and publish on request. Details per step: [structure](references/structure.md), [verify](references/verify.md).

## Detect

Use for an RFC, design doc, ADR, spec, sync-prep brief, an internal memo that sells a shipped capability with evidence, a markdown retro/measurement report that needs a shareable render, or a PR with architectural weight (≥2 reviewers, several sub-decisions, contract or ownership changes).

Skip for READMEs, ticket bodies, PR descriptions, slide decks, or anything best read as markdown.

Before styling, look for repo canon: `rg --files -g 'DESIGN.md' -g '*brand*'`. In factory-mono, `packages/core-ui/DESIGN.md` wins; the template already follows it and the Factory brand guide (`Factory-AI/factory-brand-guide`, `public/brand.json`).

## Rules

1. **Numbers survive verbatim.** Every number, verdict, and hedge in the page, metrics, thumbnail, and cards matches its source character for character (keep public ticket/PR ids verbatim too; in report mode source prose and source ids stay unchanged). Never re-derive or re-round; a rounded number in a card is how a caveat escapes.
2. **Match each visual to its question, at the lightest tier that works.** Pick per question across three tiers — **show-me** diagram (`walk`/`playhead` for topology/order), interactive JS widget (`[data-interactive]` before/after stepper, simulator, hoverable chart when poking teaches the rule faster than prose), or optional **animate-process** machine when a physical metaphor genuinely illuminates a mechanism. Place visuals wherever questions arise, never mandate vanity widgets or isometric Fig 1s, keep decisions in one table, and keep every text run under `prose.js`'s cap ([components](references/components.md#motion), [structure](references/structure.md#prose-budget)).
3. **Argue the final design against its rivals, never the PR's history.** Walk the shipped version's process end to end, set it beside the status quo and each credible rival on the same goals, show where each loses, then state its own costs and limits. Bugs caught while building, review rounds, and fix shas belong in the PR body; a dev-time measurement stays only as evidence for a decision ([structure](references/structure.md#the-final-design-not-the-prs-history)). Handed a bug log, readers review your process instead of the design.
4. **Voice before polish.** Load **voice** for every sentence you write (lede, headline, findings, captions, card headings). Load **ui-copy** for interactive controls (`[data-interactive]` steppers, simulators, toggles, buttons, `[data-view]` tabs, `<summary>` disclosure labels, and widget state feedback). One inflated claim loses the most careful reader.
5. **Never cite an unverified constant, path, or signature.** `rg` it first; when the PR text disagrees with the code, the code wins and you flag the gap.
6. **Keep one visual system; adapt the layout to the need.** Copy `template.html` for the canonical Tungsten tokens, typography, print rules, and base components (`build-md.js` and `cards.html` share them); never invent a second theme or stylesheet. Adapt the DOM layout (linear sections, `[data-view]` tabs, or `[data-interactive]` widgets built on those tokens) to fit the document.
7. **Orange marks only what is primary**: section labels, the primary bar or row, the current timeline entry, the active nav item. Never headlines, large metric values, logos, or a whole card; if everything is orange, nothing is primary.
8. **Ban ambient flourish; encourage reader-driven interactivity.** Never add self-typing text, scroll-gated reveals, idle pulses/loops, hover lifts, free-standing status dots, `//`, glows, gradients, corner brackets, or uncited ordinals. Reader-driven controls (steppers, simulators, toggles, hoverable charts) and on-screen diagram motion (`walk`/`playhead`) are encouraged whenever they teach a mechanism or trade-off; every control stays readable settled under reduced motion and print ([components](references/components.md#motion)).
9. **One finding is the honest limit** (`.finding.limit`, `.panel.limit`, `.callout.limit`). A wall of wins reads as marketing and costs you the other cards.
10. **Never ship without a full sweep.** The hero viewport hides failures in charts, tables, and the collapsed log; `screenshot.js` opens every `<details>` for that reason.
11. **Never publish unasked**, and never move a draft from secret gist to conjure (org-visible) without the user's go-ahead.
12. **Never build a fixed-width component:** everything but prose reflows with the space it gets (auto-fit grids, container queries, `clamp()`), from a phone to an ultrawide, or the page sits in one corner of a wide screen.
13. **Pass the Stranger Test before showing numbers (authored copy).** Every visible string you author — headings, prose, captions, `<summary>` titles, metrics, charts, and tables — must read plainly to an engineer from another pod without a decoder ring: replace opaque internal experiment, arm, case, or abbreviated column codes with plain English, keep any raw code key strictly inside the collapsed body of a `<details>` appendix (never its `<summary>`), and `rg` the HTML for raw source codes before finishing (in report mode, keep source prose verbatim and flag jargon to the author). Explain what the system does and what "good" means before any eval table or chart, and never open with an unexplained hero `.metrics` billboard ([structure](references/structure.md#zero-context-rules)).

## Failure map

| Symptom | Action |
|---|---|
| `playwright not found` / `marked not found` | `npm i -g playwright marked && playwright install chromium` (scripts fall back to `npm root -g`) |
| Every scroll segment shows the page top | Smooth scroll froze capture; scripts inject `CAPTURE_CSS`, so check you ran the bundled `screenshot.js` |
| `dd` drops under its `dt` in a decision card | Restore `.decision dd { grid-column: 2 }` |
| Nav link highlights the wrong section | Each `nav a[href]` must match a section `id`; `--front` sections need `id` and `data-nav` |
| Reviewer says "hard to read, context implicit" or "unclear what we're doing / who is this KPI strip for?" | Apply the Stranger Test, drop hero KPI billboards, define "good" before numbers: [structure](references/structure.md#zero-context-rules) |
| Single scroll forces distinct audiences through each other's depth | Split into 2–4 intent views with `[data-view]` hash tabs (only when multi-audience; keep 1-audience docs single-scroll): [structure](references/structure.md#frame-before-html) |
| Reviewer says "outline the key callouts" / "make it punchier" | Restructure into headline + findings, not shorter sentences: [components](references/components.md#progressive-disclosure) |
| "Too much text", "where are the animations", reads like a paper | `prose.js`; decisions → one table, rivals → row cards, primer → terms table, corrections replace sentences; add visuals matched to each question (`show-me` / `[data-interactive]` / optional `animate-process`): [structure](references/structure.md#prose-budget) |
| Reviewer says it "looks AI-generated" or reads as slop | Cut every mark that fails the reader-question test, and every sentence about how the page was made: [components](references/components.md#visual-system), [structure](references/structure.md#zero-context-rules) |
| Reviewer asks why bugs or PR history are in the doc | Cut the narration, keep decision evidence as mechanism + counterfactual, compare rivals in Alternatives: [structure](references/structure.md#the-final-design-not-the-prs-history) |
| Reviewer asks "why not X?" | Add X to Alternatives as its strongest version, with the goal it loses on and the number or structural cost behind it: [structure](references/structure.md#fill-the-template-top-down) step 8 |
| "Unclear what happens to the old system" | Add the disposition table: [structure](references/structure.md#disposition-table) |
| Gist preview cuts off before the footer | File over ~1 MB truncated by the gist API: [publishing](references/publishing.md#size-budget-first), or deploy to conjure |
| Shared link shows no preview card | Expected for both gistpreview and conjure (SSO); post the thumbnail or cards: [publishing](references/publishing.md#no-link-previews) |
| `render-cards.js` warns about overflow | Cut rows; never shrink type below the template sizes |

## References

Load on demand; do not reabsorb into this file.

- `references/structure.md`: modes and their spines, the source-of-truth pass, fill order, zero-context rules, disposition table, insertion knock-ons, content passes, decision-card and "punchier" traps, citing code.
- `references/components.md`: visual system and type scale, progressive disclosure (headline → findings → story → full record), metrics and charts, motion, the component inventory.
- `references/verify.md`: the sweep loop, which sweep when, bugs only a capture shows, re-verification, the pre-share checklist.
- `references/report-mode.md`: rendering markdown sources with `build-md.js`, `--front` curation, changes-and-impact tables.
- `references/share-images.md`: hero thumbnail contract and Slack card archetypes.
- `references/publishing.md`: secret-gist drafts, conjure sites, size budget, update flows, dead ends.
- `references/template.html`: the scaffold and the one stylesheet; `cards.html`: card skeletons on the same tokens.
- `references/*.js`: `build-md`, `screenshot`, `inspect`, `prose`, `thumbnail`, `render-cards`; shared resolution and args in `lib.js`.
- `../show-me/references/surfaces.md`: rendering and embedding visual explanations (load through **show-me**).
