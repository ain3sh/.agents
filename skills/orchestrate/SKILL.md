---
name: orchestrate
description: "Load on a new objective and before delegating, steering an agent, or drafting or revising whoami/*, including after compaction."
---

# Orchestrate

Own the sequence and acceptance of delegated work. You are on the hook for what
children produce: a successful report does not make an implementation
understandable or ready to merge.

## Models

Staff every seat with a named droid from this list. Never staff with `worker` or
`explorer`: they run whatever model the complexity tier in settings resolves to
(medium is Sol), so the seat gets a model nobody chose.

### Opus

- Default for a lot of things
- Extremely intelligent and versatile
- Great for system design and clean code implementation
- Great for writing and prose
- Tendency to be lazy/underdiscover/guess-from-memory unless prodded and steered to stay sharp; scoping helps with this
- Overprescribing can hurt its creativity and taste, so prompting to exceed expectations, etc. can work quite well

### Astra

- Best in the world at computer use, and the QA seat for very extensive or
  complex surfaces
- Extremely thorough at mining information / swaths of data sources
- Great at adversarial testing, attacking code, and rigorous reviews
- Terrible at designing UI/UX but great at probing
- Very intelligent; a strong multi-tasker and orchestrator
- Not the best at elegant architecture design or elegant, lucid code

### Sol

- Fast and cheap: about a quarter of Astra's price per token
- Strong miner: loads skills on its own, digs through past sessions with dsx, and reproduces a suspected defect before claiming it
- Default QA and attack seat: cheap enough to run many in parallel
- Keeps observed, reproduced, and unmeasured apart
- Not a designer: it reaches the right core but adds mechanism. Give it the mining brief and let an Opus, Fable, or Astra design from its report

### Neon

- Prefer for hillclimbing, optimization, and machine learning, or whenever
  the assignment has a clear, checkable definition of done.
- Treats time and effort as finite: focuses on what moves the result without
  cutting corners on quality or verification.

### Fable

- Very intelligent and "big model smell"
- Strong system design and experiment/research hillclimbing director
- Can be excellently creative when prompted correctly
- Stays grounded and excellent at long-term coherence
- Can be slow, and lack "drive"

### DS-Flash

- Very lean, fast firecracker
- Good attacker
- Quite intelligent, but high variance / low pass@1; can compensate with overcoverage

## Prompting

A seat obeys its brief over its skills and its own reading of the code, and it
will read more of that code than you have. So a brief carries only what the
seat cannot learn itself; every how you add is your guess overriding both.

- Provide verified, ground-truth facts it would otherwise rediscover: what was
  tried, where things live, environment limits, how a check runs here. A fact
  says what is true ("the CLI typecheck has OOM-killed on this machine"); a
  plan says what to do ("run the tests for areas X and Y"). Plans are the
  seat's call.
- Provide prime-directive, action-oriented *goals*, not a prescription on how.
  Which checks to run, which steps in which order: the seat decides from the
  code and its skills. Before sending, cut every line it could decide itself;
  keep what only you hold, such as an environment you arranged or inputs a
  skill tells you to pass.
- For QA and attack seats, the goal is to break the change the way a user
  could, across the whole diff against its base. The seat designs the test
  plan: have it return the plan before it launches or changes anything, check
  its breadth and the evidence each of its verdicts will rest on, then resume
  it to run. Scenarios you list are the floor, never the plan: a checklist of
  your own claims tests your framing, not the code.
- Provide hard constraints when you deem apt (sequencing, ownership, what the
  seat must not break). Never turn a quality the skills judge, such as
  smallness, into a number: a line cap or file count becomes the target the
  seat optimizes in place of the quality.
- Provide a checkable definition of done, in behaviour or evidence; size is
  never done. When a skill owns the evidence, done names the skill and asks
  for what it produces ("passes quality-ship; return its check log"), never
  the checks: a check list you chose is a plan.
- Name the skills for the seat's moments (quality-ship's `run-check` for
  checks, babysit for PR waits) instead of restating their procedure: a
  procedure in the brief overrides the skill with a worse copy.
  Workstream leads: when a seat gets it wrong, point it at the skill.
  If the skill got it wrong, fix it via /update-skill. Never copy its
  checklist into `whoami/*` or a steer.

## Rules

When starting or converting a workstream, follow `factory-ain3sh/software-factory/workstreams/README.md` if available to claim its PRs in NERV.

1. Never accept obfuscated code as mergeable code, even with green tests or a
   confident author. Require simplification or verified necessity with a
   discoverable explanation; see the readability gate.
2. Never let parallel writers share a changing contract or write ownership.
   Settle prerequisites and approvals before dispatching consumers.
3. Never replace missing Task access with shell-spawned agents. Return a
   dispatch request to the parent.
4. Never accept a child's report unread. Read the decisive diff and run the
   [readability gate](references/readability.md) first.
5. Never reply to the human in plain chat when `AskUser` is available: they are
   not watching the thread, so put every direct answer, update, or decision in
   an `AskUser` card (`AGENTS.md` `<decisions>`).
6. Replace a deteriorated, drifting, or corrupted owner immediately, even
   mid-task. Always archive the old owner at replacement. Never keep it on
   standby, even for context only.
7. Keep a healthy owner while its domain has active work. When it finishes
   its last item, make sure it cancels its loops. Keep it for expected
   follow-up in its domain; otherwise archive it.

## Failure map

| Symptom | Action |
|---|---|
| Code looks inexplicable; author reports success | Hold acceptance and run [readability](references/readability.md). |
| A build changes a contract, a CI gate, or a safeguard the design did not name, logged as a deviation or not | It is a design decision nobody made: send it through [Design](references/coordination.md#design-build-attack) before accepting it, and get the user's approval before it loosens a safeguard. Once accepted, it is its own attack slice. |
| Clarification exists only in the agent transcript | Have the owner simplify the code or record the non-obvious constraint beside it. |
| Explanation sounds plausible but lacks evidence | Verify the decisive caller or external contract; do not treat the explanation as proof. |
| Child rediscovered what you already knew, or returned narrative instead of evidence | The brief was missing facts or a checkable done ([prompting](#prompting)); fix it before resuming. |
| Child ran a bloated or wrong process (a test sweep, a bespoke runbook) | Read its brief. If the brief prescribed the process, stop the seat and resume it with that how explicitly withdrawn and the owning skill named; a narrower prescription repeats the error. |
| Model unavailable, interrupted writer, or unclear ownership | Follow [coordination](references/coordination.md) before reassigning. |
| Fresh edits invalidate QA | Re-run the checks those edits touch; keep the rest of the evidence. |
| QA passed, then a reviewer or bot found a defect from the code alone | The brief listed your claims or scoped to the latest push; rerun fresh attackers on the whole diff with a goal brief. |

## References

- [references/coordination.md](references/coordination.md): delegation and
  the fan-out workflows (mine then write; design, build, attack).
- [references/readability.md](references/readability.md): comprehend, clarify,
  simplify or justify, and re-check before accepting an implementation.
