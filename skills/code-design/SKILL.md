---
name: code-design
description: "Use when creating or arranging code files, directories, modules or packages, designing or auditing APIs or boundaries, or changing a shared fact, rule or status, even if only one module is named."
---

# Code Design

A design is good when every real use case reads cleanly as a call site and each fact, decision, and secret has one owner. Two lenses judge it.

## Act

| Goal | Action |
|---|---|
| Design an API or boundary | Write the real call sites with real data before any type or implementation. List every use case, failures and timeouts included, and split each into *what* (the pure rule), *who* (product, role), *when/where* (timing, concurrency, storage), and *how* (mechanism): the seams sit where those come apart. Change one thing at a time until every use case reads cleanly. |
| Place a fix or feature | Find the module that owns the fact or decision (lenses 1 and 2) and change it there, so every caller gets the fix. A gap you cannot fix at the owner now gets named and filed against the owner, not patched in the caller that noticed it. |
| Lay out code | Start with a change a maintainer will make. Can they point to its owner from the tree alone? |
| Audit existing code | Pin a SHA, then fan out read-only workers (**orchestrate**) by lens, by module, or both. Let them overlap: convergence on one spot ranks it. Each worker tries to disprove each finding first (a guard, test, or comment that makes it intentional) and reports at most six. One strong pass drops false positives and groups the survivors into small refactors. Done when every finding cites file:line at the pinned SHA and survived disproof. |

## Lenses

| Lens | Test | Smell |
|---|---|---|
| 1. Single source of truth | If the inputs change later, should this value change too? Yes: derive it. No: it is a historical fact (the price on a past receipt), so store it. A private, rebuildable cache is fine. | A second copy free to disagree; one surface recomputing what another module stores. |
| 2. Encapsulation | Change the module's secret (storage, wire format, key layout, TTL, retry policy) and count the outside callers that must change. Each is a leak. | Callers that know the key layout; a module that hides nothing (a fake seam: delete it and call through). |

On a schema or contract's own vocabulary, illegal states included, lens 1 is **single-canon**'s grammar audit: load it there.

### 1. Single source of truth

```ts
// Before: total is a second copy of items, free to disagree
type Cart = { items: Item[]; total: number }

// After: derived on demand; the receipt freezes what was actually charged
type Cart = { items: Item[] }
const total = (cart: Cart) => cart.items.reduce((sum, i) => sum + i.price * i.qty, 0)
type Receipt = { items: Item[]; paid: number }
```

### 2. Encapsulation

```ts
// Before: every caller knows the store, the key layout, the encoding and the TTL
await redis.set(`session:${user.id}`, JSON.stringify(session), "EX", 3600)

// After: all four can change inside one module
await sessions.save(user.id, session)

// Fake seam: hides nothing, so delete it and call the client
const getUser = (id: string) => userClient.getUser(id)
```

## Directories and filenames

For a new project, subsystem or layout refactor, name directories for the things people work on. Start shallow. Add a level when it narrows the search, not to mirror a stack of layers.

Give each concept a recognizable filename. Colocate what changes together: a tool's private schema, defaults and behavior belong with the tool, not scattered across `schemas/`, `constants/` and `implementations/`. Split out a concept when it has a name and a reason to change of its own. If `utils` or `managers` could hold the next unrelated feature just as easily, the name hasn't told anyone where to look.

For a surgical edit, follow local conventions and change the existing owner. Don't reorganize its neighbors. A messy parent tree needn't dictate the inside of a new subsystem.

## Rules

- Never shape an API from its types or implementation first: a shape no real call site was written against fits its author, not its callers.
- Never patch an owner's gap in one consumer (a freshness check, a fallback, a recomputation): that consumer now disagrees with every other surface that reads the owner. Fix the owner and move every reader onto it, even when their return shapes change.
- Never add a convenience wrapper or "reads like English" sugar beside the regular call shape: it is a second word for the same job.
- Leave trivial glue alone: the lenses judge where a decision, state, or secret lives, not every function.
