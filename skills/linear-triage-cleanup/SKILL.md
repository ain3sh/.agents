---
name: linear-triage-cleanup
description: "Use when cleaning up or auditing Linear triage. Confirm exclusions before splitting work and recheck them between comment and closure."
---

# Linear triage cleanup

Prove the decision for the whole ticket, then verify what Linear actually changed.

## Act

| Goal | Command from this skill's directory |
|---|---|
| Give each read-only reviewer one JSON array | `python3 scripts/coverage.py matches excluded --workers N` |
| Require one finding per eligible ID before writing | `python3 scripts/coverage.py matches excluded --check reviewed` |

Use private file paths outside the repo, one stable issue ID per line.
`excluded` is the protected subset of `matches`. Never deduplicate findings.

## Detect

Require the user's team, triage filter and hands-off projects, assignees and
labels (or explicit “none”). **If any boundary is missing, return only the
scope question.** Don't even draft reviewer assignments until scope is clear.

For an audit, reconcile the original snapshot and findings without dispatch.
For a new review, freeze all matching pages at one cutoff. Exclude any
protected match; stop on unknown protection.

## Rules

Review only unless the user authorizes the specific action. Report counts
and disputed cases separately from proposed writes.

Check the reported path against current code, git history and open PRs.
Keep PR notes private.

- **Close** only if every case in the description and discussion is disproved,
  fixed, removed or covered by a surviving issue.
  A pending fix, failed reproduction or low impact proves none of these.
  An unassigned match still in Triage is not a survivor.
- **Reopen** an unsupported closure to Triage if the case is unresolved.
  Say what remains unknown. Missing disproof is not confirmation.
- **Route** confirmed defects to Todo with the owning project and priority
  justified by impact. Leave them unassigned. A destination alone does not
  confirm an unassessed report, including a security report. Leave uncertain
  cases in Triage; a project-only move needs its own authorization.

### Authorized writes

1. Recheck live scope, ownership and discussion. Capture fields and links at
   risk: a project move can clear a milestone; marking a duplicate can move
   links onto its survivor. Skip changes that would touch protected issues
   indirectly or lose data without approval.
2. Comment with the reason and evidence (file, commit, PR or survivor).
   Don't claim resolution yet. **Read the issue and thread again between
   writes.** Confirm the comment and reapply scope and exclusions before
   sending only the authorized change.
3. Verify the resulting state, preserved fields and affected relations.
   Reconcile by ID against the snapshot, including protected targets. Report
   exclusions, open cases, closures by reason, reopens, moves, partial writes
   and gaps or violations. Keep comment IDs, before/after values and times.

## Failure map

| Signal | Action |
|---|---|
| Ownership, scope or discussion changed | Skip the issue. Never undo a posted comment on a now-protected ticket. |
| Write failed, result unclear or unapproved field changed | Stop the batch. Check activity before any retry. Report the actual change separately from verified successes. |
