# Design, build, attack

**For:** net-new systems, or overhauls of systems and architectures.

## Design

1. **Ground:** ground yourself in the problem and derive the crux of what we
   want to achieve (crux lens steps 1–2,
   `~/.agents/skills/review-pr/references/lenses/crux.md`).
2. **Round table:** freeform Opuses, Fables, and Astras each solve the crux
   from first principles (that lens's steps 3–5: pure solution, then layers
   of reality). Sols do not sit at the table; they mine the evidence the
   designers work from.
3. **Cross-critique:** send every proposal to every other designer for an
   independent critique.
4. **Mine:** an Astra breaks down the proposals and critiques.
5. **Elucidate:** a fresh Opus and a fresh Fable each derive an independent,
   clean proposal from all of the above.
6. **Attack:** the round-table designers critique both proposals.
7. **Converge:** derive the final, golden proposal yourself, unless the attack
   found glaring issues in either; then go back to Mine. Fix findings by
   cutting (AGENTS.md, "When findings arrive"); a finding only a new mechanism
   can answer goes back to Mine as a constraint.
8. **Finalize:** a fresh Fable judges the write-up (completeness, clarity), not
   the architecture; apply its feedback.

## Build

1. **Build:** fan out builders extensively.
2. **Attack:** fan out attackers, incrementally or at the end: Sols by
   default, an Astra for a very extensive or complex surface. Split the
   surface into independent slices, one seat each, so breadth costs wall time
   once; two seats on one slice is waste.
3. **Fix:** reuse builders for minor issues; start fresh ones for extensive
   issues. When a round's fixes would add more mechanism than they remove,
   stop fixing and send that part back through Design with the findings as
   constraints.
4. **Review:** attackers confirm their issues are fixed, then review-pr
   subagents (Astras and Opuses) review. Loop with Fix until clean. Each
   round attacks the whole diff against the base with fresh attack seats,
   staffed as in step 2: a resumed seat keeps its old scope, and a review of
   the latest push cannot see what a fix moved under callers it left alone.
5. **Finish:** report what was done, how, and the deliverables, with a
   show-me view; add a design-doc for very complex campaigns.
