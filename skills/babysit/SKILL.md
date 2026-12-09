---
name: babysit
description: "Drive owned PRs to merge: watch CI and conflicts, address every review, keep the body excellent, and merge the moment it is approved."
argument-hint: "[PR-number-or-URL ...]"
---

# Babysit

Own each target PR until it merges. Get it into approval shape, then get the
approval merged as soon as it lands. Invoking `/babysit` authorizes the routine
moves: fix, push, reply, resolve, sync, and merge. Bring the user only real
product or design decisions.

Targets: the PRs passed in, otherwise the current branch's PR.

Load skills: **pr-context**, **address-review**, **pr-description**,
**sync-target**, **quality-ship**, **voice**.

## Watch

Never `sleep`+poll, run a cron loop, or use `gh run watch` or
`gh pr checks --watch`, which poll GitHub every few seconds, in the background too.

```bash
~/.agents/skills/babysit/scripts/pr-watch <pr> [--repo owner/name] [--once]
~/.agents/skills/babysit/scripts/pr-watch https://github.com/<owner>/<name>/actions/runs/<run-id> [--once]
```

The run URL form waits on a workflow run that has no PR.

Output is event lines, then one verdict: `READY`, `MERGED` or, for a run, `PASSED` (exit 0),
`ACTION`, `REVIEW_STOP` or `CLOSED` (1), `ERROR` (2), and from `--once` only, `WAIT` (3). The
script's docstring defines every event and the `READY` gate.

One wake source per PR:

- **Cluster:** on each owner tick, batch-read assigned PR marks; run `--once` on actionable changes. No cockpit wake or second watcher.
- **Standalone:** run one background `pr-watch` per owned PR or awaited run (`fireAndForget`); rearm after acting. On resume, `--check` and restart only dead watches for PRs and runs you still need.

Run the full command above unpiped so its exit code reaches you.

## Act

| Event or verdict | Move |
|---|---|
| `check-failed` | Read the failing job's log, load **root-cause-analysis**, fix through **quality-ship**, push. An `(optional)` failure the PR did not cause is a flake: rerun it (`gh run rerun <run-id> --failed`). When the only red is an `(optional)` check that also fails on the base branch or across many PRs, note it in the body and merge on the `--once` `READY`. `--once` lists optional failures beside any verdict: settle each here before you merge. |
| `conflict`, `behind` | **sync-target** without asking, including whatever disposition it rules. Stacked: **stack-cli**, merge bottom-up. |
| `comment`, `review`, `thread`, `unresolved`, `unanswered`, `risk-assessment` | **address-review**. This invocation confirms its `Fix`, `Respond`, and `Ack` rows; `Decline` rows and open product calls go to the user. Only your next top-level comment or review answers top-level feedback, a bot's status notice included: rearming without one holds `READY`. |
| `pending-review` | Run **address-review**'s [pending-review check](../address-review/references/workflow.md#posting-replies) before touching the shared account's drafts. Re-run `pr-watch <pr> --once`. |
| `body-stale` | Refresh the description with **pr-description** and re-stamp it at the current head. |
| `expected` | Nothing will start the named checks on its own. Find what starts them in the repo's CI docs (its AGENTS.md) and do it; re-requesting the approver is never the fix (Rule 1). |
| `REVIEW_STOP` | A fix that cannot change behavior (dead code, formatting, types, lint, docs) ships now. A behavior-changing fix waits for **review-pr** ground-up, run now, which then fixes every real finding at its root (Rule 5). The stop delays fixes and never drops one: a real finding is never declined or ticketed to get past it. |
| `READY` | Run `pr-watch <pr> --once`. On `READY`, merge with the repo's allowed method (`gh repo view --json squashMergeAllowed,mergeCommitAllowed,rebaseMergeAllowed`) pinned to the sha that verdict line ends with (`gh pr merge <pr> --<method> --match-head-commit <sha>`), confirm `MERGED`, stop. On `ACTION`, handle its lines instead; on `WAIT`, follow its row. |
| `WAIT` | Resume the Watch path above. |
| `blocked` | Check, in order: rulesets, required reviewers, merge queue, then `pr-context` for anything GitHub reports that the watcher does not model. |
| `MERGED`, `CLOSED`, `PASSED` | Stop and report. |
| `ERROR` | Fix the input it names, or wait out GitHub, then run pr-watch again. |

## Rules

1. A new commit does **not** dismiss prior reviews. Read `reviewDecision` and
   `latestReviews`; never infer review state from a push, and never re-request
   an approver.
2. Never merge on a stale `READY`: the `--once` run immediately before the
   merge is the gate.
3. Never sync a PR the watcher has not flagged `conflict` or `behind`, even
   when base commits touch its files. A sync restarts CI and puts a PR that
   could merge now behind another run; GitHub flags `behind` whenever the
   base requires a current branch.
4. Never devolve the PR's sleek excellence to clear a comment: no
   suppressions, no patch at the tagged line when the cause lives elsewhere,
   no body that narrates review rounds.
5. Repeated review rounds that keep finding issues, risk re-scores included,
   are a red flag. Stop patching where feedback happens to be tagged: load
   **zoom-out**, find the root cause (**root-cause-analysis**,
   **patch-coherence**), and fix it at its layer, which can mean deleting the
   mechanism the findings keep landing in.
6. Report only state changes: what moved, what you did, what waits on the user.
