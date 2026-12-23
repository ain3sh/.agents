# Components: visual system, progressive disclosure, inventory

Every selector below is defined in `template.html`; read it for any pattern
you are unsure of. Tokens come from the Factory brand guide's Tungsten ramp, so
use the existing custom properties and never invent intermediate greys.

## Visual system

- **Dark only.** Black canvas, white headlines and values, warm Tungsten greys
  for body (`--body`), metadata (`--meta`), and surfaces (`--surface`,
  `--surface2`). Print switches to paper colours automatically, wraps wide
  tables to the page instead of clipping them, and keeps blocks (figures,
  `.bars`, `.metrics`, cards, table rows) whole and headings with their content.
- **One accent, `#FF5A00`**, for section labels, the primary bar, meter, or
  table row, a timeline's current entry, a rival's letter, and the active nav
  dot. Fills are flat; comparison bars are hollow or grey. Ordinals
  (`ol.numbered`, `ol.steps`) only order things, so they stay `--meta`.
- **Flat surfaces.** Depth comes from surface contrast, 1px borders, spacing,
  and type. No shadows, glass, glows, gradients, or corner brackets; the only
  blur is the sticky top bar's backdrop.
- **Brand texture, once.** The hero's faint grid and halftone rotor, and the
  footer's small rotor, are the decoration budget. Do not add more.
- **Every mark answers a reader's question**: where am I, what state is this,
  what matters most. Before keeping a dot, badge, ordinal, separator, hover
  effect, or animation, name its question; with none, cut it.
  - Status is words or a verdict pill on a result (`.pill`: `Met`, `Missed`,
    its dot part of the pill), never a free-standing dot beside a label, and
    never pulses: nothing is running while a page is read.
  - An ordinal appears only where something cites it: `D3` in the decisions
    table, a rival's `A` keyed to its table row, a report's `§3`. Findings
    and section labels carry none.
  - Separators are `·`. A `//` is code-comment costume.
  - Hover marks only what is clickable: colour, plus the finding card's arrow
    nudging 3px toward where it goes. Nothing lifts or scales.
- **Mono for what is not prose.** Geist Mono for labels, metadata, axes,
  numerics, and code; Geist for headings, the lede, and prose. No italics
  (`em` renders upright).
- **Geometry.** 4px radius everywhere; pills only for real status tags.

If the repo defines a different canon, adapt the tokens to it rather than
inventing a theme because the artifact is standalone.

## Type scale

| Role | Treatment |
|---|---|
| `body` | Geist 400, 16.5px / 1.62, tracking −0.01em |
| `h1` | Geist 400, 72px / 1.0, tracking −0.035em, white; `.subtitle` at 0.34em in `--soft2` |
| `.lede` | Geist 400, 19px / 1.55, `--soft2`, ≤680px |
| `.slabel` | Geist Mono 12px uppercase, accent: `Context` (report mode keeps the source's own `03 / Heading`) |
| `h2` | Geist 400, 40px, tracking −0.03em |
| `h3` | Geist 400, 21px; inside a finding 22px |
| `.mval` | Geist 400, 52px, white, tabular numbers, never wraps; `clamp(30px, 9vw, 40px)` at ≤900px |
| Mono labels | 11–12px uppercase, tracking 0.05em; `font-feature-settings: "zero"` on code |

11px is the floor for any text a reader must read, phones included (inline
`code` never shrinks below it); only SVG chart text and decoration go smaller.

Hierarchy comes from scale, never from orange or bold weight. Headings,
captions, and decision titles use `text-wrap: balance`; paragraphs use
`pretty`.

## Progressive disclosure

The reference look exists to answer one complaint: evidence-ordered docs prove
a claim they never state, so skimmers leave with numbers and no thesis ("outline
the key product callouts in addition to the numbers"). Order the page so each
layer is optional for the reader who already has enough:

1. **Headline + lead visual** (`.headline` + first diagram or interactive):
   the answer as one plain-English bold sentence, the evidence, and the caveat
   in `.hnote`, paired with a concrete before/after or mechanism visual when
   seeing it beats reading it.
2. **Proof metrics** (`.metrics`, optional): 3–4 numbers placed *beside* the
   claim or methodology that defines their units and baseline — omit from the
   hero unless a returning audience already knows the system and shares the
   baseline. Values stay white; `.meter .fill` with `--w` shows a share of a
   whole.
3. **Findings** (`.findings > a.finding`): 2–4 claim cards (`.findings.three`
   for three across), each linking to the table, chart, or section that proves
   it. Per card:
   - `h3`: the line a reader repeats in Slack, ≤10 words ("Usually you pick
     two." / "Feasible today. Not yet a product.").
   - `p`: one sentence with the verbatim number and its frame.
   - optional `.rows`: up to three `.r` rows of `.k` label and `.v` value; for
     deltas use `<span class="was">` and `<span class="to">`, which renders
     `before → after` so the change is the visual event. When `.v` holds
     several values, lead with a `.r.rh` header row naming them, and give the
     header and every value row `.v.tri` with one `<span>` per column so the
     columns line up (`<span class="v tri"><span>cross</span><span>qa</span><span>omrs</span></span>`). For
     non-metrics, the rows can be an option set (warn / block / redact).
   - `.flink`: the evidence name and arrow.
4. **The story**: the sections, dated where time matters (`.timeline`,
   `.entries`). A timeline turn with repeated structure (habit, cause, fix,
   measured) renders as `.rows > .r > .k/.v` inside `.tb`, the same rows as a
   finding, not as a paragraph; `.tw` takes `<b>E30 · E31</b>09-24 → 26`, the
   block id above the date. Only the `li.now` arrow is orange.
5. **The full record** (`.chapters > details.chap`): everything else, one
   collapsed chapter each. `build-md.js --front` puts a whole source report
   here verbatim, behind a `.tiles` chapter index
   ([report mode](report-mode.md#two-builds)).

Rules for the findings layer:

- **One card is the honest limit** (`.finding.limit`): its number and arrow go
  neutral so it never reads as another win.
- **Don't repeat a metric's value as a finding claim.** Two adjacent blocks
  saying `26×` read as one beat stuttering; demote the repeat into the card's
  sentence.
- **No paragraphs in cards.** A card that needs one belongs in a section.
- **Keep the hedges** the body is careful about: measurement frames, hardware,
  scope. A summary layer that flattens caveats loses the careful reader.

## Quantitative proof

- **Tables**: wrap in `.table-wrap`; right-align numeric columns with `.num`;
  mark row-key cells (ids like `PR-B`, `E38`) `td.key` so they never wrap;
  mark the shipped or recommended row `tr.pri` (accent edge, raised surface);
  counts as `<span class="den">(n/N)</span>`; verdicts as `.pill.ok|miss|run|idle`.
  Add `table.stack` to any table with long prose cells or four or more columns:
  on phones each row becomes a card titled by its first cell, with every other
  cell labelled by its column head (`build-md.js` adds it to tables with 4+
  columns or a cell over 60 characters).
- **Bar chart** (`figure.chart` with inline SVG): grey bars, the primary bar
  `class="bar pri"` in flat accent, white value label only on the primary. The
  template comment gives the y-scale formula.
- **Comparison bars** (`.bars`, `--cols` measures): controls hollow, `.bar-row.pri`
  filled. Use when several arms are compared on 1–3 measures.
- Load **show-me** for the comparison design itself, including scale and
  measurement-frame discipline
  ([quantitative comparison](../../show-me/references/representations.md#quantitative-comparison)).
  Never paste a foreign raster chart when the data can be drawn in-theme.

## Motion

Choose visuals and interactivity **by the question, at the lightest tier that
makes the answer click** — never add an interactive widget or isometric machine
for vanity when a clean static diagram or table already does the job.

| Tier | Use when | Form |
|---|---|---|
| 1. Diagram (`show-me` + optional `walk`/`playhead`) | Topology, ownership, call order, state transitions, recorded timelines | Static SVG or `figure[data-motion="walk"\|"playhead"]`; default for focused architecture changes |
| 2. Interactive explainer (`[data-interactive]`) | Poking a toggle, step, input, or data point teaches a rule, before/after delta, or trade-off faster than reading prose | Vanilla JS widget built on the template's Tungsten tokens: before/after playback, policy/permission simulator, phase stepper, interactive SVG chart with hover/CI details |
| 3. Isometric machine (`animate-process`) | A physical machine metaphor genuinely illuminates a mechanical process | Optional `.iso` fragment; never mandatory boilerplate |

Place each visual where its question arises — under the headline when it proves
the thesis, inside Proposal or Evidence when it explains a subsystem or eval.

Ambient motion stays minimal; reduced motion drops animation and print shows a
readable settled state:

| Motion / interaction | Its job | Shape |
|---|---|---|
| Hero entrance | Orders the first read: kind, title, claim | Once on load: fade and 12px rise, `.9s` ease-out, staggered; settled by ~1.2s |
| Meter fill | Shows the share the number states | Grows to `--w` once |
| Rotor | Brand mark arrives with the page | Turns 45° once on load (`1.4s` ease-out); no press-to-spin |
| Link feedback | Confirms where a click goes or landed | Finding arrow nudges on hover (pointer devices only); jumped-to `h3` flashes accent once |
| Diagram motion | Traces a mechanism in execution order | `figure[data-motion="walk"\|"playhead"]`; runs only while on screen |
| Interactive widget (`[data-interactive]`) | Lets the reader test inputs, compare before/after, step phases, or inspect chart points | Responds directly to click/keyboard/hover; uses `--surface`, `--border`, `--accent` tokens; defaults to a meaningful initial state so static/reduced-motion/print readers still see the key takeaway |

Built-in diagram motion (template's last script):

- `figure[data-motion="walk"]`: a token travels every `[marker-end]` arrow in
  document order and lights it; give arrows the order the story happens in.
- `figure[data-motion="playhead"]`: a line sweeps viewBox x from `data-x0` to
  `data-x1` (`data-y0`/`data-y1` its extent). Circles with
  `data-pulse="label"` ring as it passes. An optional `.mo-read` shows the
  clock (`data-clock="x,secondsOfDay,pxPerSecond"`) and the label of the
  `data-spans='[[x0,x1,"label"]]'` entry under it, else `data-rest`.

**Banned ambient flourish:** text that types itself (delays the claim), blocks
hidden until scrolled to (find-in-page and fast scrolls land on blanks), idle
pulses or decorative loops outside an on-screen diagram, hover lift/scale, or
motion on static numbers and tables a reader is reading.

Captures run with reduced motion, so diagram motion and interactive states need
their own check ([verify](verify.md#which-sweep)).

## Inventory

| Selector | Purpose | When |
|---|---|---|
| `header.top` + `nav a` | Sticky bar: logo, scroll-spy links (single-scroll) or `[data-view]` tab links (multi-view hub); scrolling strip on phones | Always; ~8 links linear, 2–4 tabs multi-view |
| `[data-view="slug"]` (`data-aliases`) | Hash-routed view panel for multi-audience hubs; inactive panels get `hidden`, all views expand in `@media print` | Multi-view hub only (never for 1-audience docs) |
| `header.hero` | Grid + halftone rotor backdrop | Once |
| `.eyebrow`, `.lhead` (`.sep`) | Mono metadata in words: `kind · area · date`, `Decision needed · review by date` | Hero eyebrow once; `.lhead` in blocks |
| `h1` (+ `.subtitle`) | Title (+ literal subject) | Once |
| `.lede` | The claim in ≤25 plain words | Once, under the title |
| `.linkline` | Mono row of ticket/PR links | Once, optional |
| `.chat .chat-b[data-prompt]` | Copies a "read this page in Droid" prompt | Conjure-hosted pages only |
| `.metrics > .metric` (`.three`) | Three or four proof numbers; `.three` stays one three-column band on phones | Beside the claim/methodology that defines them; in hero *only* when returning readers already share baseline and units |
| `.headline` (`.lhead`, `.hnote`) | Bottom line; also the proposal's mental model | First block of `main`; once in Proposal |
| `.entries` (`li.now`) | Key column + title + body rows | Updates, motivating tickets, open items |
| `.findings > a.finding` (`.limit`) | Claim cards linked to evidence | Evidence, memo fronts |
| `.two-col > .panel` (`.limit`) | Side-by-side lists | Goals / non-goals, pros / cons |
| `.timeline > li` (`.now`, `.tw b`, `.rows > .r`) | Dated arc; block id over date; structured turns | Rollout, retros |
| `.stages > .stage` (`.on`) + `.pill` | Phases with status | Rollout |
| `.table-wrap table` (`tr.pri`, `.num`, `.den`, `td.key`, `table.stack`; `td .dim.mono` secondary line) | Tables, disposition tables; a `.dim.mono` span in a key cell drops to a small line under it; in a `table.stack` card, a cell that opens with a `.pill` sits under the card title as its tag, any short note on the same line (the script marks it `td.pill-cell`), and a cell that opens with its own `<strong>` name drops its column label and runs full width (`td.named-cell`) | Any comparison of N options |
| `.g-down` `.g-flat` `.g-up` `.g-na` | Effect glyphs `↓ = ↑ ·` (only `↓` is orange) | Changes-and-impact tables; `build-md.js` adds them |
| `figure.chart` | In-theme SVG bar chart | Quantitative comparison |
| `.bars` (`.bar-row.pri`) | Horizontal comparison rows | Arms × measures |
| `figure.diagram` (`svg` or `img`) | Container for a show-me view or a raster figure | Where the question arises |
| `[data-interactive]` | Reader-driven interactive widget (before/after stepper, policy simulator, phase stepper, hoverable chart) on template tokens | Where poking teaches a rule or comparison faster than prose; counts as a visual break in `prose.js` |
| `.iso > .iso-figure` | Interactive isometric machine figure, built by **animate-process** and pasted as a fragment | Optional: when a physical machine metaphor genuinely clarifies a mechanical process; never inside `figure.diagram` |
| `figure.demo` | Video poster card | Optional, after the headline |
| `table.stack.decisions` (`tr id="dN"`) | All decisions: # · Decision · Why · Costs | Decisions section, always |
| `.findings.three.alts > .finding#alt-x` | Rival card of `.rows`: Loses on / Adds / We keep | Alternatives, under the comparison table |
| `table.terms` | Two-column glossary: term · one line | The Context primer |
| `figure[data-motion]` | `walk` or `playhead` motion on an in-theme SVG | Sequences and recorded timelines |
| `article.decision` | D-card: Decision / Rationale / Alternatives rejected / Consequence | At most two contested decisions, below the decisions table |
| `pre.code` (`.k` `.s` `.t` `.fn` `.comment` `.hl`) + `.code-caption` | Code with one highlighted line | Source and labelling rules belong to show-me |
| `blockquote.quote` (`p` + `cite`) | A person's words, verbatim, with name and time | A steer that set a constraint the design honours, or in a retro a reaction that turned the story; never chat approval offered as rationale |
| `.callout` (`.limit`) | Note or warning | Sparingly; each one devalues the rest |
| `.note` (`.src`) | Small aside; `.src` adds a left rule and a "Source note" label | `.src`: the source's own caveat in a report chapter; never write the label text |
| `ol.numbered` (`.q`, `.a`) | Numbered questions | Open questions, by leverage |
| `ol.steps`, `ul.bullets` | Plain lists | Body prose; `ol.steps` carries the Proposal's how-it-works walk |
| `.nw` | Keeps a short run on one line (`white-space: nowrap`) | A value and its unit, an id, or a range that must not break, such as `−30.7%` or `E34–E38`; never a whole phrase |
| `.report-bar` (`.report-toggle`) + `.tiles > a.tile` (`.tile-n` > `.tile-s` + `.tile-h`, `.tile-t`, `.tile-m`) | Full report header with Expand all, and its chapter index | Report mode, built by `build-md.js --front` |
| `.chapters > details.chap` (`summary`: `.chn`, `.cht`, `.chm`; `.chb` body) | Collapsed chapters at page width; an empty `.chn` draws a neutral dot; with a claim title, `.chn` also carries the source heading | End of `main`; the full record (rewritten bodies via `--log-dir`) |
| `.report-about` (`.report-src`) | Small provenance note under the index, ending in a "Source of record" link | Report mode: source text before its first section; the link with `--source-url` |
| `header.hero .preamble` | Small provenance prose under the hero | Report mode: source text before its first section |
| `footer.doc` (`.frotor`) | Provenance | Once |
