---
name: harness-optimization
description: "Use when droids repeat a mistake despite guidance, skip a skill, or get steered wrong by a hook or tool: trace it to the first control-plane failure."
---

# Harness Optimization

Treat the agent harness as a control plane: a model choice is locally rational
until the loaded policy, available affordances, and runtime semantics prove
otherwise. Correct failed decisions while preserving working behavior;
remove representable failure states in execution protocols. This is not
micro-tuning latency or token usage.

First question: **did the agent disobey, or did the harness make the bad choice
locally correct?**

## Act

| Goal | Action |
|---|---|
| Preserve the incident | Stop retries. Save the transcript, exact tool input/output, hook decisions, full logs, cancellation state, and process IDs. |
| Establish the intended contract | State one invariant covering observation, ownership, completion, and failure reporting. |
| Trace the control plane | Walk instruction → model choice → hook rewrite/decision → executor → child process → output surface → operator response. |
| Classify the first break | Name it as policy-induced behavior, enforcement gap, runtime drift, executor mismatch, observability distortion, split ownership, or recovery-loop amplification. |
| Fix the owning layer | Preserve the working default; choose the narrowest sufficient correction in `references/procedure.md` → **Choose the fix by hierarchy**. |
| Prove the fix | Replay the incident and the behavior to preserve; exercise the applicable lifecycle matrix in `references/procedure.md`. |

## Detect

Load this skill when any of these are true:

- an agent repeats a workflow mistake after being corrected
- a skill exists for the moment but agents do not load it unprompted
- a skill says one thing while hooks or tools permit or suggest another
- backgrounding, polling, filtering, retries, compaction, or cancellation
  changes the apparent result
- a hook blocks an action but emits an unusable or self-contradictory retry
- the visible failure is downstream of process, cache, registration, or output
  ownership
- the proposed fix is growing regex branches, shell parsing, reminders, or
  exception tables

Use **root-cause-analysis** for the first unintended effect, **step-through**
for temporal state, and **single-canon** when replacing the broken contract.
Do not use this skill for ordinary application bugs, isolated user error, or
generic model latency/cost tuning.

## Rules

1. Never blame the model before comparing its exact choice with every loaded
   instruction, hook affordance, and executor behavior.
2. Never fix the final error first. Find the earliest point where the harness
   made the bad path valid, attractive, invisible, or hard to recover from.
3. Never split lifecycle ownership. One primitive owns setup, execution,
   observation, persistence, cancellation, cleanup, and exit status.
4. Never teach shell choreography when an argv protocol or typed tool can
   remove the states entirely.
5. Never repair arbitrary commands with case-based parsing. Accept one tiny
   grammar; reject known violations and fail open on uncertainty.
6. Never call an interrupted run a test failure, or a stored log complete
   evidence unless live observation and process termination are also proven.
7. Never accept prose or unit-only proof. Replay agent decisions for policy
   fixes; exercise the registered hook and real executor for execution fixes.

## Failure map

| Symptom | First question | Correct direction |
|---|---|---|
| Agent repeats a forbidden command | Did policy examples still recommend or normalize it? | Fix policy and affordance before adding punishment. |
| Hook blocks but retries stay wrong | Is the hook reconstructing arbitrary shell? | Emit one canonical grammar, not a rewritten command. |
| Agent sleeps or polls logs | Who owns foreground completion and observation? | One attached runner owns both live output and persistence. |
| Cancellation creates false failures | Did cancellation reach the whole child process group? | Forward, escalate, reap, and classify as interrupted. |
| Cache sentinel exists but runtime is broken | Does the sentinel prove every required artifact? | Make creation transactional and validate the completeness invariant. |
| Interactive works but automation dies | Do hook semantics differ by execution mode? | Test and document each mode explicitly. |
| Source is fixed but behavior is unchanged | Is the active runtime registration/config still stale? | Verify live wiring and delete the competing owner. |
| Fix accumulates special cases | Is the accepted language wider than required? | Shrink to one protocol and delete competing mechanisms. |
| Fix passes its tests, yet the incident's session would still fail | Do the fix's gates (flags, modes, displays, session kinds) admit the incident's actual configuration? | Read that session's live flag and mode state; gate on the broken invariant itself, not a proxy for it. |

## References

- Load on demand; do not reabsorb into this file:
  `references/procedure.md` — evidence packet, actor-state trace, fix hierarchy,
  lifecycle verification matrix, stop conditions, and report schema.
