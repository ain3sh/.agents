---
name: linear-triage-cleanup
description: "Review a Linear triage backlog in parallel, check proposed closures, or audit a cleanup for skipped or protected issues."
---

# Linear triage cleanup

Divide the reading, not the authority to close issues. One coordinator owns
the scope, checks the evidence and makes any authorized changes.

## Act

For an audit of an existing review, start with its original snapshot and
findings. Don't fetch a new backlog or dispatch reviewers. State what the
supplied evidence cannot establish.

| Goal | Action |
|---|---|
| Set the boundary | Get the team, triage filter (such as unassigned, creator or age) and hands-off projects, assignees and labels from the user. Ask for missing inputs; accept an explicit “none” for exclusions. Default to review only. |
| Freeze the backlog | Use **linear-cli** to resolve the team's triage state and fetch every page matching the filter at a fixed cutoff. Save the matching IDs and the subset matching **any** exclusion. Keep the snapshot and review notes private, outside the repo. |
| Divide the work | `python3 scripts/coverage.py matches excluded --workers N` prints one JSON array per reviewer. Attach open PR references by issue ID and affected code. Use **orchestrate** to give each nonempty bucket to one read-only reviewer. |
| Check the returns | Collect one finding per ID with a recommendation, evidence and any uncertainty. Require `python3 scripts/coverage.py matches excluded --check reviewed` to pass before any Linear write. Resolve conflicting recommendations and duplicate chains across buckets. |

Commands run from this skill's directory. Use private file paths for `matches`,
`excluded` and `reviewed`, one stable Linear ID per line. Extract `reviewed`
from the actual findings **without deduplication**. Matching totals can hide a
missing issue behind a repeated one.

## What would justify closing this?

Read the report and discussion. Trace the reported path in current code,
check its git history and inspect related open PRs. Reproduce the behavior
when that would settle the question.

- **Keep open** if the bug remains or anything is uncertain. A failed repro,
  missing evidence, age or an unmerged fix does not disprove a report.
- **Invalid** needs positive evidence that the claimed behavior cannot occur
  under the reported conditions. Cite the code that rules it out.
- **Fixed or obsolete** needs a change on the affected version that fixes the
  reported case or removes the behavior. Cite the change and verify the result.
- **Duplicate** needs the same failure and scope, with a surviving issue to
  cite. Similar wording is not enough. Never close both sides.

## Before and after a write

Only act with explicit permission. Recheck scope, exclusions and evidence
against the live issue before each write. If someone changed the issue since
review, stop and reassess it. Never modify a protected issue, even indirectly
through a relation.

Use **voice** to leave a short factual Linear comment explaining the reason
and citing the file, commit, PR or surviving issue. Confirm it posted before
using the team's corresponding resolution. Verify the comment and final state
in Linear; report partial writes separately from confirmed closures.

Reconcile final outcomes with `--check` again. Compare the actual write targets
against the eligible IDs and report any out-of-scope writes. Summarize matches,
excluded, reviewed, kept open, proposed versus confirmed closures by reason,
and any skips or failures. Never claim completion with gaps or violations.

## Failure map

| Symptom | Action |
|---|---|
| Incomplete pages or unresolved protection fields | Stop before splitting. Resolve the missing data rather than assuming no exclusions. |
| Coverage mismatch | Recover missing findings and investigate repeated or unexpected IDs against the frozen snapshot. |
| Unclear write result | Read the issue and activity before retrying. Never post a second explanation for the same action. |
