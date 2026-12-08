---
name: api-design
description: "Use when designing or auditing an API, module boundary, or code structure, or deciding which module a fix belongs in: judge it from real call sites through six lenses."
---

# API Design

A design is good when every real use case reads cleanly as a call site and each fact, decision, and secret has one owner. Six lenses judge it; a bad design lights up under several at once, and that convergence is the signal.

## Act

| Goal | Action |
|---|---|
| Design an API or boundary | Write the real call sites with real data before any type or implementation. List every use case, failures and timeouts included, and split each into *what* (the pure rule), *who* (product, role), *when/where* (timing, concurrency, storage), and *how* (mechanism): the seams sit where those come apart. Change one thing at a time until every use case reads cleanly. |
| Place a fix or feature | Find the module that owns the fact or decision (lenses 1 and 6) and change it there, so every caller gets the fix. A gap you cannot fix at the owner now gets named and filed against the owner, not patched in the caller that noticed it. |
| Audit existing code | Pin a SHA, then fan out read-only workers (**orchestrate**) by lens, by module, or both. Let them overlap: convergence on one spot ranks it. Each worker tries to disprove each finding first (a guard, test, or comment that makes it intentional) and reports at most six. One strong pass drops false positives and groups the survivors into small refactors. Done when every finding cites file:line at the pinned SHA and survived disproof. |

## Lenses

| Lens | Test | Smell |
|---|---|---|
| 1. Single source of truth | If the inputs change later, should this value change too? Yes: derive it. No: it is a historical fact (the price on a past receipt), so store it. A private, rebuildable cache is fine. | A second copy free to disagree; one surface recomputing what another module stores. |
| 2. Functional core, imperative shell | Can the decision run without a database, clock, or network? | A rule braided with I/O, so only an integration test reaches it. |
| 3. Illegal states unrepresentable | Does every value of the type mean a legal state? Is a messy value (ID, email, card number) parsed once at the boundary into a branded type? | Optional and boolean soup; the same raw string re-validated in every function. |
| 4. Declarative replace | One owner holds the full state: set the whole value. Several concurrent writers: send idempotent deltas or events keyed by id. | Ordered insert and remove calls that a retry doubles or a crash half-applies. |
| 5. Orthogonality | Does each independent axis get one named argument? | A sibling function per combination, a positional boolean tail, two concerns braided into one flag. |
| 6. Encapsulation | Change the module's secret (storage, wire format, key layout, TTL, retry policy) and count the outside callers that must change. Each is a leak. | Callers that know the key layout; a module that hides nothing (a fake seam: delete it and call through). |

On a schema or contract's own vocabulary, lenses 1 and 3 are **single-canon**'s grammar audit: load it there.

## Rules

- Never shape an API from its types or implementation first: a shape no real call site was written against fits its author, not its callers.
- Never patch an owner's gap in one consumer (a freshness check, a fallback, a recomputation): that consumer now disagrees with every other surface that reads the owner. Fix the owner and move every reader onto it, even when their return shapes change.
- Never add a convenience wrapper or "reads like English" sugar beside the regular call shape: it is a second word for the same job.
- Leave trivial glue alone: the lenses judge where a decision, state, or secret lives, not every function.

## References

Load on demand; do not reabsorb into this file:

- `references/lenses.md`: a before-and-after TypeScript example for each lens.
