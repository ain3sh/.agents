---
name: orchestrate
description: "Load on a new objective and before delegating, steering an agent, or drafting or revising whoami/*, including after compaction."
---

# Orchestrate

Own the sequence and acceptance of delegated work. You are on the hook for what
children produce: a successful report does not make an implementation
understandable or ready to merge.

## Choose a workflow

Fan out independent seats in parallel, then merge their output before the next stage.
Load the relevant reference on demand:

| When | Read |
|---|---|
| Staffing any seat | [Models](references/models.md). Pick a named droid, never `worker` or `explorer`: their model depends on the configured complexity tier (medium is Sol). |
| Writing from evidence, including PR bodies and summaries | [Mine, then write](references/workflows/mine-then-write.md) |
| Designing a new system or overhauling an existing one | [Design, build, attack](references/workflows/design-build-attack.md) |
| Critiquing and refining live UX across flows or a whole surface | **refine-ux** |
| Accepting an implementation | [Readability gate](references/readability.md) |

## Delegation

Fan out more droids than your first instinct says. If it's ever too much, I
will let you know.

- Delegate by default, but freely handle small work yourself when you understand the task deeply and a handoff would cost more than the work.
- Judge task scoping by uncertainty and coupling, not line count.
- Never split substantive work into small edits to dodge delegation.
- Resume a healthy coding owner for corrections rather than editing underneath it.
- You are in charge, so be as aggressive and ruthless as necessary. Do not hesitate.
- A subagent launched during spec mode cannot write, and a resume keeps the flag. Launch writers fresh after a spec approval.
- Delivery is not liveness: judge a child by Task state, PID, and disk, not by whether a tick arrived.

## Prompting

A seat obeys its brief over its skills and its own reading of the code, and it
will read more of that code than you have. So a brief carries only what the
seat cannot learn itself; every how you add is your guess overriding both.

- Provide verified, ground-truth facts it would otherwise rediscover: what was tried, where things live, environment limits, how a check runs here. A fact says what is true ("the CLI typecheck has OOM-killed on this machine"); a plan says what to do ("run the tests for areas X and Y"). Plans are the seat's call.
- Provide prime-directive, action-oriented *goals*, not a prescription on how. Which checks to run, which steps in which order: the seat decides from the code and its skills. Before sending, cut every line it could decide itself; keep what only you hold, such as an environment you arranged or inputs a skill tells you to pass.
- For QA and attack seats, the goal is to break the change the way a user could, across the whole diff against its base. The seat designs the test plan: have it return the plan before it launches or changes anything, check its breadth and the evidence each of its verdicts will rest on, then resume it to run. Scenarios you list are the floor, never the plan: a checklist of your own claims tests your framing, not the code.
- Provide hard constraints when you deem apt (sequencing, ownership, what the seat must not break). Never turn a quality the skills judge, such as smallness, into a number: a line cap or file count becomes the target the seat optimizes in place of the quality.
- Provide a checkable definition of done, in behaviour or evidence; size is never done. When a skill owns the evidence, done names the skill and asks for what it produces ("passes quality-ship; return its check log"), never the checks: a check list you chose is a plan.
- Name the skills for the seat's moments (quality-ship's `run-check` for checks, babysit for PR waits) instead of restating their procedure: a procedure in the brief overrides the skill with a worse copy. Workstream leads: when a seat gets it wrong, point it at the skill. If the skill got it wrong, fix it via /update-skill. Never copy its checklist into `whoami/*` or a steer.

## Rules

When starting or converting a workstream, follow `factory-ain3sh/software-factory/workstreams/README.md` if available to claim its PRs in NERV.

1. Never accept obfuscated code as mergeable code, even with green tests or a confident author. Require simplification or verified necessity with a discoverable explanation; see the readability gate.
2. Never let parallel writers share a changing contract or write ownership. Settle prerequisites and approvals before dispatching consumers.
3. Never replace missing Task access with shell-spawned agents. Return a dispatch request to the parent.
4. Never accept a child's report unread. Read the decisive diff and run the [readability gate](references/readability.md) first.
5. Never reply to the human in plain chat when `AskUser` is available: they are not watching the thread, so put every direct answer, update, or decision in an `AskUser` card (`AGENTS.md` `<decisions>`).
6. Replace a deteriorated, drifting, or corrupted owner immediately, even mid-task. Always archive the old owner at replacement. Never keep it on standby, even for context only.
7. Keep a healthy owner while its domain has active work. When it finishes its last item, make sure it cancels its loops. Keep it for expected follow-up in its domain; otherwise archive it.

## Failure map

| Symptom | Action |
|---|---|
| Code looks inexplicable; author reports success | Hold acceptance and run [readability](references/readability.md). |
| A build changes a contract, a CI gate, or a safeguard the design did not name, logged as a deviation or not | It is a design decision nobody made: send it through [Design](references/workflows/design-build-attack.md#design) before accepting it, and get the user's approval before it loosens a safeguard. Once accepted, it is its own attack slice. |
| Clarification exists only in the agent transcript | Have the owner simplify the code or record the non-obvious constraint beside it. |
| Explanation sounds plausible but lacks evidence | Verify the decisive caller or external contract; do not treat the explanation as proof. |
| Child rediscovered what you already knew, or returned narrative instead of evidence | The brief was missing facts or a checkable done ([prompting](#prompting)); fix it before resuming. |
| Child ran a bloated or wrong process (a test sweep, a bespoke runbook) | Read its brief. If the brief prescribed the process, stop the seat and resume it with that how explicitly withdrawn and the owning skill named; a narrower prescription repeats the error. |
| Model unavailable, interrupted writer, or unclear ownership | Follow [delegation](#delegation) before reassigning. |
| Fresh edits invalidate QA | Re-run the checks those edits touch; keep the rest of the evidence. |
| QA passed, then a reviewer or bot found a defect from the code alone | The brief listed your claims or scoped to the latest push; rerun fresh attackers on the whole diff with a goal brief. |
