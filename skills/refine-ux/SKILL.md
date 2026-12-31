---
name: refine-ux
description: "Orchestrate a team UX critique and refinement pass across live user flows."
---

# Refine UX

Load **orchestrate** and **unassume**. Split the exploration by user goal,
then regroup by the friction people actually hit.
For Linux GUI work, give each Astra its own **cua-box** desktop.

1. **Explore.** Send Astras in parallel into isolated sessions of the running
   product via **droid-control**. Give each a goal, not a route. Get
   **unassume** traces and recordings for clean runs and slips, including
   typos or wrong keys. Cover the hardest available data and viewport sizes.
2. **Coalesce.** Merge duplicate findings in one **unassume** cost table.
   Keep the conditions that exposed each cost. Stop here for critique only.
3. **Refine.** Give the top cost and its evidence to one Opus to design and
   build the **unassume** change. Split Opuses only across independent flows
   with disjoint edits and separate recounts. Route wording to
   **ui-copy**, web visuals to **frontend-design**, motion to **motion-polish**.
   Use **break-ui** stress fixtures when the user has invoked it.
4. **Recount.** Send fresh Astras through the same goals, slips and conditions
   on both versions. Take their evidence through **unassume**'s comparison
   and write-back.
