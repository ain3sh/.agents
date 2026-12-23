# Structure: modes, facts, fill order, and content passes

## Frame before HTML

Pick the mode first, sized to the reader's need — never build a multi-page hub
for a focused change (e.g., an architecture change across a couple PRs stays one
clean linear scroll), and never force the RFC scaffold onto a memo or a report.

| Mode | When | Spine |
|---|---|---|
| RFC / proposal *(default for focused design changes)* | One engineering audience reviewing a proposal or PR architecture | headline → lead visual → context (primer first) → goals / non-goals → proposal (how it works) → alternatives → decisions → evidence → rollout → open questions |
| Technical memo / internal sell | Pitching a shipped capability or direction with evidence | headline + concrete before/after visual → findings → demand → structural constraint → evidence (methodology before numbers) → shipped artifact → limits → deployment |
| Sync prep | Settling one decision in a meeting | decision needed → evidence → options → recommendation → unresolved questions |
| Report / retrospective | Rendering an existing markdown retro or measurement report | the markdown source's own order via `build-md.js`; curate a front with `--front` ([report mode](report-mode.md)) |
| Multi-view hub *(opt-in, multi-audience only)* | Distinct reader intents (e.g., zero-context Overview, Architecture deep dive, Evals methodology, multi-track Roadmap) where one linear scroll forces every reader through someone else's sections | 2–4 hash-routed `[data-view]` panels sharing `header.top nav`, each self-contained for its intent (all views expand automatically in `@media print`). Never split a focused 1-audience doc into tabs for vanity |

Name five things before writing:

- **The single structural claim**: one sentence, ≤25 words. It becomes the
  `.lede` and the bold sentence of the `.headline`.
- **The 3–8 proof points or decisions**: decision-table rows in RFC mode; findings,
  comparisons, or deployment implications in memo mode.
- **The rival designs**: the status quo plus each credible alternative, and
  the goal each loses on. They become the Alternatives section and the
  `card-lost` grid.
- **The non-goals or current limits**: short, and one of them becomes the
  `.limit` finding.
- **Which questions earn a visual (and at which tier)**: pick the lightest tier
  that makes each mechanism or comparison obvious — a **show-me** diagram
  (`walk`/`playhead`), a reader-driven `[data-interactive]` widget (before/after
  stepper, simulator, hoverable chart), or an optional **animate-process**
  isometric machine (commission early *only* when a physical machine metaphor
  genuinely illuminates the mechanism).

**Title, lede, and nav must tell the story in order.** Read the `<h1>`, the
lede, and the top-bar nav labels in sequence: they must form one spine a
stranger can follow (principle → mechanism → measurement → merge → product →
proof bar → open questions). If they read as a topic pile, restructure sections
before polishing prose, or the review comes back "doesn't tell a coherent,
linear story."

## Source-of-truth pass

For every constant, file path, signature, enum, and limit you will cite, run
`rg` and write the verified fact to a scratchpad. Two failures this catches:

- **Invented limits.** One doc cited `LOOP_MIN_INTERVAL_MS`; it did not exist.
  The real guard was `intervalMs < MINUTE_MS` inline.
- **Caps with several terms.** "Jitter capped at 10%" was really "10% of
  period, capped at 15min."

When the PR description disagrees with the code, the code wins and you flag the
discrepancy. In report mode the source document is the truth for its own
numbers: copy them, and flag (do not fix) any that contradict each other.

## Fill the template top-down

`cp ~/.agents/skills/design-doc/references/template.html <dir>/<slug>.html`
and render it once with `screenshot.js --sample` to confirm it loads before
filling. Delete every block that is genuinely empty for this change; never pad,
and never leave TODO markers.

1. **`<title>` and top-bar nav**: one `<a href="#id">` per section (or per
   `[data-view]` tab in Multi-view hub mode), short labels (one or two words).
   Keep linear nav to about eight links and multi-view hubs to 2–4 intent tabs.
2. **Hero**: eyebrow (`kind · area · updated date`), `h1`, `.lede` (the claim
   for a zero-context reader), `.linkline` (only links that earn the slot:
   tracker ticket, PRs). A conceptual title ("Where judgment sits") wins the
   argument but fails search and Slack recall: keep it and add
   `<span class="subtitle">` with the literal subject, then make sure the lede
   does not repeat the subtitle. **Omit hero `.metrics` by default**: an
   above-the-fold KPI strip before the reader knows what the system does reads
   as an opaque vanity billboard. Place `.metrics` beside the claim or
   methodology that defines them, and use them in the hero *only* when a
   returning audience already shares the system, baseline, and units (e.g., a
   recurring perf retro). Add the `.chat` button only on a conjure-hosted page.
3. **`.headline`**: the bottom line. Bold sentence = the answer in plain words;
   then the evidence with verbatim numbers and what it costs; `.hnote` = the
   caveat a careful reader raises first. Status and the review-by date go in its
   `.lhead`, in words.
   Follow with the **lead visual** when a concrete before/after, diagram, or
   interactive widget proves the thesis faster than prose ([components](components.md#motion));
   place additional visuals wherever their question arises rather than forcing
   everything into one Fig 1 slot.
4. **Optional `.entries#updates`** on a living doc: newest first, `li.now`
   marks the latest.
5. **Context**: reader primer first, as a terms table (`table.terms`: term ·
   one line), then what breaks today; every motivating
   ticket as an `.entries` row (`ID` in the key column, symptom as the title,
   2–3 sentences of failure and mechanism); then why now.
6. **Goals**: `.two-col` with a `.panel` of goals and a `.panel.limit` of
   non-goals.
7. **Proposal**: a `.headline` stating the mental model (≤25 words, one or two
   components in `code`), the precise view (sequence or state, with
   `data-motion="walk"`) when 3+ actors or states are involved, the decision
   logic as a table or code, and the disposition table when an old system is
   displaced. Then **how it works**: one concrete input traced through the
   shipped design end to end, as `ol.steps` numbered to match the walk
   figure's arrows, each step naming the component (`code`) that acts and the
   state it leaves behind. Present tense, the order things happen at runtime,
   never the order they were built. Prose only for what no view or table can
   carry.
8. **Alternatives**: a `.lead` naming the question every design must answer
   and each rival's answer; one comparison table (`table.stack`, one row per
   whole design, the status quo first when one exists, the chosen design last
   as `tr.pri`, the goals as columns); then one compact card per rival
   (`.findings.three.alts > .finding#alt-x`, rows: Loses on / Adds / We keep),
   never paragraphs. State each rival as its
   strongest version; "loses on" needs a number or a structural cost against a
   stated goal, linked to its Evidence row when one measured it. Skip only
   when no credible rival exists, and say so in the proposal.
9. **Decisions**: one `table.stack.decisions` (# · Decision · Why · Costs),
   each cell ≤ ~20 words, `tr id="dN"` for links. No intro paragraph. Promote
   at most two decisions a reviewer will contest to a full `article.decision`
   with all four `dt` slots. A whole-design rival already has an alternatives
   card: link it, do not re-list its costs. Tradeoffs live in the Costs
   column and the alternatives table; there is no separate tradeoffs section.
10. **Evidence**: methodology before numbers, then head to head. Open by
    stating in plain words what "good" means, what was measured, and what the
    baseline is so a stranger can read every chart and table without a decoder
    ring. Every finding, table row, and bar compares the shipped design
    (`tr.pri`, `.bar-row.pri`) with the status quo or a rival on the same
    measure and frame. `.findings` (each links to the table or chart that
    proves it) sit above the tables, charts, and bars. Tests passing, bugs
    caught, and review sign-off are PR history, not evidence. See
    [components](components.md#progressive-disclosure).
11. **Rollout**: `.stages` with status pills, a `.timeline` (flag posture,
    telemetry, the exact rollback), code with the changed line highlighted.
12. **Open questions**: `ol.numbered`, ordered by how much each answer would
    change the design, highest first.
13. **Optional `.chapters > details.chap`**: raw tables, data, and
    measurement notes a reviewer may want but should not scroll past, one
    collapsed chapter each. Never a dev log or review rounds.
14. **`footer.doc`**: provenance only (PR · ticket · HEAD sha · source file ·
    build date). No colophon, reviewer roster, or typographic credits; they read
    as flourish and get cut in review.

Optional `figure.demo` for a demo video sits after the headline; follow
[show-me's asset embedding](../../show-me/references/surfaces.md#reusing-and-embedding-assets)
for source access and playback.

Memo mode keeps the same components and loop but swaps the goals/decision-card
spine for its own; remove unused template sections. Report mode: hand-write
only the hero fragment, the optional `--front`, and the footer.

## Zero-context rules

Review-tested: violating these draws "hard to read, context implicit and out of
order."

- **The lede is 1–2 sentences a new reader understands**: the user-visible
  problem, then the fix, in plain words. No vocabulary that only makes sense
  after the proposal ("separate liveness from commit" reads as meaningless), and
  never open on a non-goal ("the visual shape is unchanged"), which buries the
  why.
- **Context opens with a primer**: define the system being changed, its
  load-bearing primitives, and the terms the doc leans on ("monotonic",
  "idempotent") as they apply here. Goals must read cleanly using only words the
  primer introduced.
- **Pass the Stranger Test across every label, chart, and table.** Imagine a
  smart engineer from another pod landing on the page cold. Every heading,
  hero card, metric label, chart axis, legend, and table column must make sense
  with zero insider shorthand. Keep opaque internal experiment, arm, case,
  suite, gate, or abbreviated column codes out of every visible string —
  headings, prose, captions, `<summary>` titles, metric cards, table cells, and
  chart labels. Write what each item actually is in plain English, put any raw
  code key strictly inside the collapsed body of a `<details class="chap">`
  appendix (never in its `<summary>`), and grep the finished HTML for the
  source's raw codes before finishing.
- **Explain before measuring.** Never open a page or an Evals section with raw
  scorecards or a 4-card hero KPI strip before explaining what the system does,
  why it matters, and what "good" means for the benchmark.
- **Write to the reader's task, never your brief.** No string says how the page
  was made or what its author was asked: tooling, "verified live", "no mocks",
  "per the request", the brief's own phrases turned into headings. Name things
  as the reader knows them, not by a field or enum, unless the doc is about
  that field.
- **Spell out every motivating ticket in the page.** A bare tracker link is not
  context; the reader must never open Linear to follow the argument.
- **Order is how a stranger builds context**: problem → primer → mechanism of
  failure → concrete failures → goals → proposal.
- **Revising after review is a controlled change**: touch only the sections the
  feedback targets.

## The final design, not the PR's history

A design doc argues the design as it ships: how it works, how it compares with
the alternatives, what it costs, and what it does not cover. The PR's history
belongs in the PR body: bugs found while building it, review rounds, which tool
or test caught what, commit shas as plot, and a "Validation" list of test
counts.

- **A rejected design is an alternative to compare, not an earlier revision to
  narrate.** "A per-minute sweep scans every minute" argues; "an earlier
  revision used a sweep, deleted before merge" reports.
- **Keep a dev-time measurement only as evidence for a decision**, stated as
  the mechanism and its counterfactual: "without the re-arm, the loop did not
  fire; each probe gap was the pause plus one interval." Never "the first live
  test caught a bug, fixed in `7f6890e`."
- **Describe the design in the present tense, as it runs.** Past tense about
  the code ("we added a guard", "was changed to") is history; rewrite it as
  what the guard does and the case it covers.
- **Commit shas appear once**, in `footer.doc`, as provenance for cited code.
- **Grep before sharing**, then rewrite or cut every hit that narrates rather
  than argues:
  `rg -n -i 'caught|found by|found live|bug|fixed in|revision|before merge|round table|reversed|initially|originally|turned out' <doc>.html`

## Prose budget

A reader learns a mechanism faster by watching it than by reading it. Running
prose is what remains after figures, tables, and cards carry the rest.

- **Run `prose.js` after every fill and every content pass.** The budget is per
  run, not per doc: a run is the text (paragraphs, list items, `dd`, callouts)
  between two visuals (figure, table, card, metric, code, `[data-interactive]`
  widget, collapsed chapter); headings do not end one. Cap 150 words, about
  three short paragraphs; it also lists paragraphs over 45 words to split. In a
  multi-view hub, `prose.js` checks each `[data-view]` independently.
- **Tables before paragraphs**: decisions as one table, rivals as row cards,
  the primer as a terms table, failure modes as a table. A sentence that only
  restates a table row is cut.
- **A correction replaces the sentence it corrects.** A fact pass or review
  round that appends caveat paragraphs grows the page every round; re-run
  `prose.js` after it, and a longer run is a failure.
- **A delegation brief carries the run cap and visual tier.** A brief that
  dictates a ten-section spine and nine decision cards without a cap gets a
  research paper back. Name the mode (single-scroll vs. multi-view only when
  multi-audience), the prose cap, table-first components, and which questions
  earn a `show-me` diagram, `[data-interactive]` widget, or optional
  **animate-process** figure.

## Disposition table

When the proposal displaces an existing system, add a table with one row per
function the old system performs: the function, its fate with the verdict bolded
first (**Kept at full rigor** / **Kept as input, transformed on output** /
**Retired** / **Subsumed by X** / **Kept unchanged**), and a Where column
pointing at the owning section or decision. The people who built the old system
read the doc looking for exactly this table; without it the review comes back
"unclear what the hell happens to X."

## Inserting a block has knock-on edits

A new summary layer makes its neighbours redundant. Sweep these before
re-publishing, or the page says everything twice:

- **The lede.** Once a block carries the artifact spec, the lede should lead
  with the capability. Two adjacent blocks opening on the same fact is the most
  common duplication.
- **The section that first made the point.** A closing ask that restates the
  headline should read as follow-through, not first mention.
- **Nav links**: a new or renamed section needs its `nav a` and `id`.
- **Old vocabulary after a rename.** `rg` the whole page for the old word; it
  hides in YAML samples, table rows, callouts, and open questions.

## Content passes

Run after the layout is clean. In report mode these apply only to text you
wrote; problems in the source go back to its author as flags.

- **Pass 1, structural cuts.** If a fact appears in the headline and in a
  decision, keep the canonical home and link to it ("full list: D7"). The page
  gets shorter. Cut template furniture: section meta-intros ("Eight decisions
  carry this PR…", "Each row is independently checkable."), navigational
  sentences ("§4 breaks the diff into…"; the nav is the map), and audience
  lead-ins ("A primer for readers outside the SDK effort."). Never put the same
  enumeration in Goals and Decisions; pick one home and point to it.
- **Pass 1.5, legibility.** No viewport may be an unbroken wall of text. Split
  by the seam, never by uniform bulletizing (which flattens an argument into a
  listicle): enumeration seam → bold-led bullets; contrast seam → split at the
  but/whereas pivot; coda → isolate the one-sentence conclusion.
- **Pass 2, polish.** Read aloud. Replace coinages ("due-times" → "a task that
  came due three times"), kill "actually", strip "we can", tighten
  cross-references. Edits remove or replace text; they rarely add.
- **Pass 2.5, voice.** Load **voice** for a quick independent sweep for slop,
  false agency, and filler. Keep it surgical.
- **Pass 3, visual explanations.** Catch structural, behavioral, or
  quantitative questions still buried in prose and replace them using the
  lightest visual tier that makes the answer obvious ([components](components.md#motion)):
  **show-me** diagram or chart for topology/order/numbers, a `[data-interactive]`
  widget when toggling, stepping, or simulating teaches the rule directly, or an
  **animate-process** fragment only when a physical machine metaphor adds real
  clarity. Place each visual where its question arises and cut the prose it
  replaces, keeping rationale and caveats.

## Traps

- ⚠️ **Decision cards that mint product surface.** New verbs, flags, config
  axes, parallel stores, and named presets reliably draw "this is ugly"; one
  session took three review rounds, each a level deeper (CLI flags → a dual
  dossier store → presets over existing settings). Audit each card for the
  smallest vocabulary that still composes into the feature set: composition of
  existing primitives before any new surface. When the design adds no surface,
  say so; "the primitive already ships" is the strongest selling line.
- ⚠️ **Answering "make it punchier" by trimming sentences.** Shorter paragraphs
  are still paragraphs. Change the structure: claim, scannable rows, one caveat
  ([progressive disclosure](components.md#progressive-disclosure)).
  Restructuring cut one doc's body copy ~60% and its callout height from 393px
  to ~280px; word-level trimming would not have.

## Citing code

`<code>name</code>` for functions and components inline. Each file path gets
one explicit anchor at the point of citation: "(see
`apps/cli/src/services/scheduled-tasks/loopSchedule.ts:42`)". Reviewers `rg`
from names; they do not click.
