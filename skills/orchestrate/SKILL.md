---
name: orchestrate
description: "Load once user-given objective received, and for refreshers before subagent delegations."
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

- Provide verified, ground-truth context/facts, useful commands, etc., that you don't want it to rediscover.
- Provide prime-directive, action-oriented *goals*, not a prescription on how.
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
  never done.
- Name the skills for the seat's moments (quality-ship's `run-check` for
  checks, babysit for PR waits) instead of restating their procedure: a
  procedure in the brief overrides the skill with a worse copy.

## Rules

1. Never accept obfuscated code as mergeable code, even with green tests or a
   confident author. Require simplification or verified necessity with a
   discoverable explanation; see the readability gate.
2. Never let parallel writers share a changing contract or write ownership.
   Settle prerequisites and approvals before dispatching consumers.
3. Never replace missing Task access with shell-spawned agents. Return a
   dispatch request to the parent.
4. Never accept a child's report unread. Read the decisive diff and run the
   [readability gate](references/readability.md) first.

## Failure map

| Symptom | Action |
|---|---|
| Code looks inexplicable; author reports success | Hold acceptance and run [readability](references/readability.md). |
| A build changes a contract, a CI gate, or a safeguard the design did not name, logged as a deviation or not | It is a design decision nobody made: send it through [Design](references/coordination.md#design-build-attack) before accepting it, and get the user's approval before it loosens a safeguard. Once accepted, it is its own attack slice. |
| Clarification exists only in the agent transcript | Have the owner simplify the code or record the non-obvious constraint beside it. |
| Explanation sounds plausible but lacks evidence | Verify the decisive caller or external contract; do not treat the explanation as proof. |
| Child rediscovered what you already knew, or returned narrative instead of evidence | The brief was missing facts or a checkable done ([prompting](#prompting)); fix it before resuming. |
| Model unavailable, interrupted writer, or unclear ownership | Follow [coordination](references/coordination.md) before reassigning. |
| Fresh edits invalidate QA | Re-run the checks those edits touch; keep the rest of the evidence. |
| QA passed, then a reviewer or bot found a defect from the code alone | The brief listed your claims or scoped to the latest push; rerun fresh attackers on the whole diff with a goal brief. |

## References

- [references/coordination.md](references/coordination.md): delegation and
  the fan-out workflows (mine then write; design, build, attack).
- [references/readability.md](references/readability.md): comprehend, clarify,
  simplify or justify, and re-check before accepting an implementation.
