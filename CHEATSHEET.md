## Reference Skills (auto-loaded)

- **`linear-cli`** — linear-cli commands, agent output flags, chaining patterns
- **`slack-cli`** — slck commands, bot/user token guidance, search flags, Slack formatting/delivery, and the shared **voice** gate before sending or editing
- **`twitter-cli`** — bounded Twitter/X reads and user-approved account actions through the local `twitter` CLI; YAML default, JSON available with `--format json`
- **`dsx`** — session search/analytics plus durable `dsx papercut add|list|review`
- **`disk-cleanup`** — bounded dry-run/apply cleanup with explicit `/tmp` and home protection, Factory session/dsx exclusions, bulk regenerable reclaim, and data-only Btrfs recovery; one deletion owner and verified stopping criteria
- **`harness-optimization`** — reliability optimization for repeated agent/tool failures: trace policy → model → hooks → executor → process → evidence, then fix the owning rule or protocol while preserving working defaults; self-loads on repeated droid mistakes or skills that don't fire
- **`worktree-setup`** — source-selectable dependency mirrors (`repair|verify|setup --from <worktree>`); never install in a shared worktree
- **`design-doc`** — Factory-themed single-file RFCs, memos, reports, and opt-in multi-view hubs (`[data-view]`, single-scroll default) in the dark conjure look (plain-English headline → 3-tier visuals matched to the question: **show-me** diagrams, `[data-interactive]` widgets, or optional **animate-process** → alternatives → methodology-first evidence → collapsed full record, `build-md.js --front`); passes the Stranger Test (no opaque hero KPI billboards or visible internal codes); argues the shipped design, never PR history; `prose.js` caps text runs; Playwright sweeps + overflow/error checks + print PDF, thumbnails/Slack cards, gist/conjure publishing on request
- **`vscode-workspace`** — on-demand headless VSCode instances for the `vscode:*` MCP tools (live LSP diagnostics/symbols/renames); zero-touch: auto-ensure hook spawns/canonicalizes/warms (workspace_path defaults to cwd), refcounted retirement at SessionEnd, idle reaper at SessionStart; manual: `vscode-ws ensure|retire|reap|list`

## Workflow Skills

Slash workflows live in `skills/<name>/SKILL.md`; there is no `commands/`
directory. `user-invocable` defaults to `true`, and every workflow below also
allows model invocation except `/explain-diff` and `/break-ui`, which are
human-only (`disable-model-invocation: true`).

| Command | Replaces | Usage |
|---|---|---|
| `/show-me` | canonical visual explanations: reader question → verified relation/code → destination render; terminal text, one polished, dark-themed captured image per view on GitHub and Slack (only verbatim source stays text), HTML/SVG, selectable code companions, themes and embedding; composed by PR/design workflows without taking over publishing | `/show-me`, `/show-me auth retry as sequence`, `/show-me checkout tree as html` |
| `/dimensional-drawing` | Apple-style dimensional spec sheet of a UI component (paddings, gaps, radii, layers, viewport placement; variables, never invented values), optionally animated to MP4 with the headless Playwright + ffmpeg renderer | `/dimensional-drawing the Card in src/components/Card.tsx` |
| `/stageshow` | faux product UI in React (stills, bento grids, scripted cursor demos) from gold examples and a small kit, filmed into contact sheets with `scripts/film.mjs --gate`; run it from a `/tmp` copy, never in place | `/stageshow a looping hero: someone assigns an issue` |
| `/animate-process` | interactive isometric SVG figure that explains a process as a working machine (curated Anatomy kit, Factory theme): parts list → geometry → audit + line-end checks → 4× close-ups; optional WebGL and A4 sheets; embeds into design-doc pages | `/animate-process how a cache key skips redraws` |
| `/build-course` | a course, reading site or hands-on workshop from a topic, paper, post, codebase or notes: start from a question the learner can already attempt, earn each abstraction, let a forgotten prerequisite be recovered in place, test on a changed case; an open-ended course ships as a dark, phone-friendly reader | `/build-course a short course from note.md` |
| `/open-pr` | ticket + branch + prove + lint + ship mega-prompt (handles fresh + mid-fix); "full send" / "land it" grants every proof method and the merge, then hands to `/babysit` and reports PR, merge commit, proof, and each decision made | `/open-pr FAC-456`, `full send FAC-456` |
| `/quality-ship` | scoped checks with live/logged evidence; host-exclusive heavy checks and serial child fan-out; commit/push only when authorized | `/quality-ship` |
| `/review-pr` | first-pass: bounded, source-first Astra architecture gate → whole-PR Fable structural sweep alongside hands-on acceptance with Astra where isolation permits; audits bodies against **pr-description**, admits evidence at the exercised boundary, and preserves unverified scope; its approval gate recommends `REQUEST_CHANGES` when findings gate and another approval already lets the PR merge; `deeper` is a paired confirm-or-kill wave; `follow-up` reviews source/body/evidence deltas from `./.agents/review.md`, then runs the `deeper` wave over what stays open; `ground-up` (first-pass recommends it on complex PRs) designs a reference solution blind to the PR through prior-art research and independent designs, then runs first-pass and `deeper` against it and reports the delta; the `crux` modifier has any review's architecture gate build its shape from first principles (pure solution, then sourced layers of reality, via `references/lenses/crux.md`); `/post-review` publishes approved findings; its `references/lenses/structure.md` (code-judo hunt + structural tripwires) is also read by `/retrospect`, `/implement`, and **orchestrate** | `/review-pr 123`, `deeper`, `re-review`, `ground-up`, `crux` |
| `/babysit` | watch CI/conflicts, address every review, keep the body excellent, merge on approval; cluster owner ticks read marks; standalone sessions use one background `pr-watch` per PR, or per workflow run URL for a run with no PR (`--check` on resume); `--once` verifies the head before merge | `/babysit 123 124` |
| `/address-review` | answer on the pushed head, resolve what stands, and land confirmed fixes | `/address-review 123` |
| `/linear-triage-cleanup` | audit a filtered Linear backlog and verify authorized closures, reopens and routing | `/linear-triage-cleanup team APP, unassigned, no project exclusions, exclude label hold, review only` |
| `/post-review` | publish the full approved review: reread the whole ledger, preserve every final finding's substance and severity (gating follows tier), give every anchored finding its own thread (pre-existing defects included), open the verdict with an `@author` ruling, then `## Architecture` and one section per gating area with continuously numbered asks, views only where they carry the ruling (uploaded images), and name every blocker, and on follow-ups reply on prior threads and set each one's resolved state to its re-judged outcome; only explicit subset selection narrows the default | `/post-review 123` |
| `/explain-diff` | standalone HTML walkthrough with diagrams + interactive quiz | `/explain-diff 123` |
| `/zoom-out` | broader module and caller context in the project's vocabulary; self-loaded before changing, reviewing, or diagnosing unmapped code (`/implement`, `/review-pr`, root-cause-analysis) | `/zoom-out` |
| `/code-design` | judge APIs and module boundaries from real calls, place fixes at the owner, and make that owner easy to find from directory and file names; audits pin a SHA and test findings against both lenses | `/code-design packages/sessions` |
| `/performant-code` | reproduce a slow flow, attribute its tail and compare competing fixes at real volumes | `/performant-code speed up the importer` |
| `/implement` | spec-first exploration + planning, with the approach built by review-pr's crux lens (pure solution, then layers of reality); waits for approval before coding | `/implement FAC-789` or `/implement "<description>"` |
| `/retrospect` | stranger-review your own diff for entropy (dead weight / junk / perf / drift / scope) | `/retrospect` |
| `/refine-ux` | Team UX critique and refinement: Astras explore live flows, Opuses refine from shared **unassume** findings, fresh Astras compare both versions. | `/refine-ux finding and switching projects` |
| `/unassume` | taste as a loop for a UI that feels off or an open "make it better": use the running product (clean path plus slips) → count seven costs → name the assumption behind the top row → build the smallest version without it → the recount on both versions decides → the case is written back; visual direction stays with **frontend-design**, motion values with **motion-polish**, UI wording with **ui-copy** | `/unassume the model picker` |
| `/break-ui` | worst-case data stress test for a UI component or screen: map rendered fields and schema limits → realistic worst-case/empty/one/huge fixtures behind a dev-only toggle → inspect across widths, 200% zoom, dark mode, and RTL → report Broken/Ugly/Fragile fixes before editing | `/break-ui the member row in team settings` |
| `/update-skill` | create or refine a skill: load harness-optimization (+ RCA/zoom-out/single-canon/patch-coherence as needed) → reflect → read the whole skill if it exists → draft → cut the diff → replay beside a control when a decision changes | `/update-skill linear-cli` |
| `/split-pr` | split long branch into stacked or independent PRs via cherry-pick | `/split-pr feat/big-branch` |

## Git Workflow Skills

| Skill | Owns |
|---|---|
| **`sync-target`** | Sync one active PR branch without changing its review shape; proceed on clear authorization, preserve/restore blocking local work, inspect stack impact, rule and carry out SYNC/REWORK/CLOSE when the base moved, absorbed, or collided with the PR, and merge ordinary branches or replay rewritten/split branches safely. |
| **`stack-cli`** | Squash-safe stack lifecycle: preview propagation, judge whether descendants need freshness now, apply root/descendant repair and retargeting, merge bottom-up, or undo mutations. |
| **`git-advanced`** | Rebase, cherry-pick, commit surgery, reflog recovery, and other history-editing primitives. |

## Background Atoms (composed by workflow skills)

| Atom | Owns | Composed by |
|---|---|---|
| **ticket-branch** | Ticket resolve/create, direct parent/child context, branch checkout | `/open-pr`, `/split-pr` |
| **quality-ship** | Quality checks (foreground live + logged evidence), commit, push. Not PR creation. | `/open-pr`, `/split-pr`, `/address-review` |
| **pr-description** | Diff analysis, `type(scope): <verb> <change> [so <payoff>]` titles, first-screen skim gate, PR structure/publication, computed diff composition, live visual evidence (post-open; the demo video sits in **What**); **Architecture** consumes show-me's uploaded images rather than selecting/rendering diagrams itself | `/open-pr`, `/split-pr`, `/review-pr` (read-only body criteria), any PR open or title/body update (global AGENTS trigger) |
| **pr-context** | Fetch PR metadata + diff + conversation + linked ticket | `/review-pr`, `/address-review` |
| **voice** | Lean router to craft, external replies, review judgment, and anti-slop references. Audience-aware prose across apps; cut ceremony while preserving reasoning, evidence, scope, caveats, and action. Owns load-bearing warmth/humility and the canonical review severity taxonomy. | `/review-pr`, `/post-review`, `/address-review`, pr-description, linear-cli, slack-cli, external messages/replies |
| **ui-copy** | Handler-grounded product UI text (buttons, dialogs, forms, settings, commands, empty states, errors, permissions, feedback): controls first, cover-the-body test, and decision-changing facts (scope, access, commitment, state) while preserving a11y names, i18n keys, and plurals. | frontend-design, design-doc, stageshow, opentui, create-ios-apps, plannotator-visual-explainer, `/implement`, `/review-pr`, unassume, motion-polish, `/break-ui`, voice (scope handoff) |
| **orchestrate** | Delegate by default and fan out wide: per-model strengths (opus/astra/fable/ds-flash), prompting rules, mine-then-write and design-build-attack workflows; findings are fixed by cutting, and fixes that add mechanism send the design back. Readability gate: inspect the diff, clarify with its author or reject avoidable complexity; obfuscated code is not mergeable. | every session once it has an objective |

## Droids (model-pinned)

Definitions live in `~/.agents/droids/<name>.md` (canonical); `~/.factory/droids`
is a symlink to that directory, so the runtime discovers them with no copy step.
Each pins a Factory model id at `reasoningEffort: high` and omits
`tools`/`mcpServers`: the definitions restrict nothing, though runtime policy
may still withhold tools (children currently lack Task). Factory-generated mission
droids land in the same directory and are gitignored. Staffing policy is the
**orchestrate** atom ([Models](skills/orchestrate/references/models.md)).

| Droid | Model | Prefer for |
|---|---|---|
| `glm` | `glm-5.3-flash` | bounded implementation, evidence gathering, writing |
| `ds-flash` | `deepseek-v4.1-flash-1214` | fast, cheap bounded implementation and evidence gathering |
| `sol` | `gpt-6.2-sol` | mining, investigation; not design |
| `fable` | `claude-fable-5.1` | approach design, coupled or taste-sensitive code, UI, structural review |
| `astra` | `gpt-6.3-astra` | diagnosis, QA, computer use; small local fixes within assigned scope |
| `opus` | `claude-opus-5-5-fast` | clean code, UI/UX, writing; not data gathering |

## Installed Tooling

| Tool | Install | Wired into |
|---|---|---|
| `rtk` | `curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh \| sh` | `hooks/pre_tool_use/rtk_rewrite.py` — transparent `Execute` rewriter. Per-surface toggles in `configs/droid.toml`. |
| check runner + guard | built-in (`scripts/run-check`, `hooks/pre_tool_use/check_guard.py`) | One no-shell grammar: `run-check <label> [--cwd ...] [--env ...] [--exclusive] -- <argv...>`. The Python runner applies the nearest `.nvmrc` through NVM, forwards cancellation signals, and keeps 50 logs. `--exclusive` queues heavy checks across sessions/worktrees; serialize child task/worker fan-out too. The guard denies recognized raw validators and composition around the canonical runner. Toggle/`tools` vocabulary in `configs/droid.toml`. |
| wait guard | built-in (`hooks/pre_tool_use/wait_guard.py`) | Denies polling GitHub, foreground or fireAndForget: `sleep`/`watch` poll loops around `gh pr`/`gh run`/`gh api` PR or CI queries, and `gh run watch` / `gh pr checks --watch`. The deny hands back babysit's `pr-watch <pr>` or `pr-watch <run-url>` as a fireAndForget job. Toggle in `configs/droid.toml` (`[hooks.pre_tool_use.waits]`); shares `hooks/utils/shell.py` with the check guard. |
| `slop-scan` | `npm install -g slop-scan` | `/retrospect`, `/review-pr`, `quality-ship` |
| `react-doctor` | `npm install -g react-doctor` (Node >=22) | `quality-ship` (React branch), `react-doctor` skill |
| `vulture` | `uv tool install vulture` | `quality-ship` (Python branch) |
| `arxiv2md` | `uv tool install arxiv2md` | Ad-hoc: pipe arXiv papers into context |
| `tirith` | [release tarball](https://github.com/sheeki03/tirith/releases/latest) | Shell hook only (activated in `~/.zshrc`); not wired into droids |
| `witr` | `go install github.com/pranshuparmar/witr/cmd/witr@latest` | Standalone "why is this running?" tracer |
| `nlsh` | `go install github.com/abakermi/nlsh@latest` | Wrapper + inlined config in `~/.zshrc` (materializes `~/.nlshrc` on call); uses OpenRouter via `OPENROUTER_API_KEY` |
| `excalirender` | At `~/.local/bin/`; if missing: `curl -fsSL https://raw.githubusercontent.com/JonRC/excalirender/main/install.sh \| PREFIX=$HOME/.local sh` | Renders `.excalidraw` → PNG/SVG/PDF. `excalidraw` owns commands; **show-me** selects the destination format and embedding. |
| `gh-attach` | At `~/.local/bin/` | Uploads images/clips to GitHub's CDN for authorized PR publication. `pr-description` owns upload and placement (artifacts.md, visual-evidence.md). |
| `paperclip` MCP | HTTP MCP + `paperclip login` | Biomedical lit (`~/.factory/mcp.json`) |
| `paper-search` MCP | `npx -y paper-search-mcp-nodejs` | 14 academic platforms (`~/.factory/mcp.json`) |

## Session Environment

`hooks/session_start/env_vars.py` persists environment settings from
`[hooks.session_start.environment]` in `configs/droid.toml`. Use
`path_prepend` or `path_append` for ordered, deduplicated PATH additions:

```toml
[hooks.session_start.environment]
path_prepend = ["~/.local/bin"]
```

Set `export_session_id = true` in the same section to persist the session id as
`DROID_SESSION_ID` (used by `vscode-workspace` for per-session cleanup).
