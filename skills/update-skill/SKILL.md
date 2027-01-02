---
name: update-skill
description: "Use before creating or editing a skill, or when a session reveals dead ends or successful approaches worth capturing in one."
argument-hint: "<skill-name> [context about what was learned]"
---

# Update Skill

Goal: an agent with no prior context acts correctly after reading the fewest tokens. Keep the edit as small as the steer: a one-line steer gets a one-line change.

## 0. Load

Load before drafting any edit. **harness-optimization** always: the layer at fault may not be this skill. Then each that applies, unless already active:

| Moment | Load |
|---|---|
| Cause of the misbehavior not yet named | **root-cause-analysis** |
| Skill or its neighbors not yet mapped | **zoom-out** |
| Edit touches a command, flag, config key, or rule other files rely on | **single-canon** |
| Candidate edits or layers compete (this skill, another skill, AGENTS.md, a hook) | **patch-coherence** |

## 1. Reflect

From the session (or `$ARGUMENTS`), list what worked, what failed and why, what the skill lacked, and non-obvious insights.

## 2. Read whole

Read every file of the skill (`SKILL.md`, `references/**`, `scripts/**`, `templates/**`) before editing; a partial view leaves stale copies elsewhere. Verify behavior claims against the current scripts and tools, not memory or old prose.

## 3. Update

- Fix wrong or stale instructions; delete misleading ones.
- Write to the agent as **orchestrate**'s Prompting section briefs one: the facts and commands it should not rediscover, the goal instead of the how, a hard constraint where a miss is costly, a checkable done. Keep an ordered procedure only where the order is the point.
- Answer a misread with the goal it missed. A case table or a step list added per incident grows with every incident and removes the judgment that would have handled the next one.
- Name a dead end only if an agent would otherwise take it.
- Every sentence must change what an agent does.

## 4. Structure

`SKILL.md` is a lean, action-first entrypoint, in order:

1. One framing sentence: the mental model.
2. **Act**: goal → command table, commands before explanations.
3. **Detect**: when the skill applies, as a runnable check.
4. **Rules**: few, each violation-shaped ("never X: consequence").
5. **Failure map**: symptom → action; each row resolves in one command or one reference hop.
6. **References**: `references/<file>.md` pointers with one-line scopes, prefixed "load on demand; do not reabsorb into this file".

Move internals, env-var tables, rationale, and edge-case walkthroughs to `references/*.md`. Split when `SKILL.md` mixes action with explanation or passes ~80 lines; a skill that fits lean in one file stays one file.

Invariants:

- **Zero content dropped** on a restructure: diff old against new; every fragment has exactly one new home.
- **Frontmatter `description` is the trigger**: byte-identical unless the trigger changed. It loads into every session, so name the triggering moments verb-first, in few words.
- **One owner per fact**: state it once, point to it elsewhere.
- **Keep personal skills repo-agnostic**: teach the method, never hardcode a repo's tools, skills or workflows. Discover them through its `AGENTS.md` and skill catalog.

## 5. Cut before committing

1. Read the result as a fresh agent: could you succeed with only this? Fix gaps, ambiguity, and drift from step 4's shape.
2. Read the diff. Delete every added line that doesn't change what an agent does; shorten the rest. Repeat until nothing is left to remove.

## 6. Replay

A reread shows the text is clear, not that an agent acts on it. Replay whenever the edit changes a decision (a rule, a step, a ranking, the trigger) before pushing or opening a PR.

| Goal | Command |
|---|---|
| Replay the skill's held-out scenarios on the old revision and on your edit | `~/.agents/scripts/skill-replay run <skill>`; `AGENTS.md` replays the same way |
| Add the scenario this session surfaced | Draft it outside the bank as `skill-replay --help` describes, then `skill-replay admit <dir>` |

- Never open `tests/skills/replay/`: its scenarios are held out, and a skill written against its graders passes them without getting better. The runner reports each run's verdict, its observed action, and the guide lines it found unclear; those lines are the next edit.
- Every edit that changes a decision needs a scenario it moves: an existing one where the edit beats the control, or a new one `skill-replay admit` admits. Cut a line whose runs show the control already acting the same (step 5): it changed nothing, however true it reads. When a scenario needs a stub or runner primitive (a fake CLI in `<fixture>/bin` on `PATH`, or a `skill-replay` extension), build it and admit the scenario; never ship an edit unproven.
- Draft a scenario from where an agent actually acted wrong, and grade the outcome any correct path reaches, never a phrase, a file, or the fix this incident needed. `admit` refuses one the old revision passes, since it measures the model, and one the edit fails.

Done when the scenario this edit moves is admitted and committed, and `run` reports no regression for the skill — only then push or open a PR. A gap the runs leave, such as a case no scenario tells apart, is the next scenario to draft, not a line in the report.
