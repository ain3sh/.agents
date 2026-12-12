---
name: linear-triage-cleanup
description: "Use when cleaning up or auditing Linear triage. Confirm exclusions before splitting work and recheck them between comment and closure."
---

# Linear triage cleanup

A comment and a resolution are separate writes. **Read the issue again
between them.** Someone can take ownership or protect it while you work.

## Divide the review

Require the user's team, triage filter and hands-off projects, assignees and
labels (or explicit “none”). **If any boundary is missing, return only the
scope question.** Even a draft assignment can be forwarded as-is.

For an audit, reconcile the original snapshot and findings without dispatch.
For a new review, freeze all matching pages at one cutoff. Exclude any
protected match; stop on unknown protection. Note related open PRs privately.

From this skill's directory, use private files outside the repo with one
stable issue ID per line. `excluded` is the protected subset of `matches`.

| Goal | Command |
|---|---|
| Assign one JSON array to each read-only reviewer | `python3 scripts/coverage.py matches excluded --workers N` |
| Check the IDs from the findings, without deduplicating them | `python3 scripts/coverage.py matches excluded --check reviewed` |

Require one finding per eligible ID before writing. Check the reported path
against current code, git history and open PRs. Only propose closure for a
disproved claim, a verified fix or removal, or a duplicate with a surviving
issue. Leave unfixed and uncertain cases untouched, including pending fixes.

## Review only unless explicitly authorized to close

1. Recheck live scope and exclusions, including indirect changes through
   relations. Comment with the reason and a file, commit, PR or surviving
   issue as evidence. Don't claim closure yet.
2. Fetch the live issue after the comment posts. Confirm the comment and
   reapply the filter and exclusions before resolving. If eligibility changed,
   stop there. Don't undo a comment on a now-protected issue.
3. Verify the final state; check activity before retrying an unclear write.
   Reconcile outcomes by ID against the snapshot and audit writes for
   protected targets. Report exclusions, open issues, verified closures by
   reason, partial writes and any gaps or violations.
