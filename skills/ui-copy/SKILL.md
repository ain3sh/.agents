---
name: ui-copy
description: "Write, implement, or review product UI copy (buttons, dialogs, forms, settings, commands, empty states, errors, permissions, feedback). Not marketing or prose."
---

# UI Copy

Help someone predict what happens next. A shorter version that changes the answer fails.

## Act

| Goal | Do |
| --- | --- |
| Build or edit UI copy in code | Inspect the handler, state changes, and existing strings first (never a screenshot alone); write controls first, run the cover-the-body test, keep relevant decision-changing facts below, and edit in place preserving behavior, explicit accessible-name attributes, required wording, confirmations, localization keys, placeholders, and plurals. Check long values, empty fields, and singular/plural counts. |
| Deliver copy alone | Return one version in screen order, in the requested format, without commentary or empty slots; run the silent fact check below before returning. |
| Review UI copy | Explain which text can go and what the retained words prevent someone from misunderstanding; keep optional redesign separate. |

### Controls first, then cover the body

- Start with the user's task, surrounding controls, and actual behavior in code. If a missing fact would change the decision, ask one focused question or flag the gap outside the UI.
- Name the immediate action and its target. Replace vague confirmations with the verb that distinguishes choices: separate requesting from joining, opening a picker from executing a command, and closing from declining. Follow the product's terms, capitalization, shortcuts, and platform conventions.
- Cover the body: read only the title, current values, and controls, and ask what someone could still misunderstand. Restore only those facts. Cut instructions that narrate controls, repeated questions, and generic reassurance. Omit a whole text slot when it adds nothing. Leave good copy unchanged.

### Keep decision-changing facts

Apply only the checks relevant to this screen:

- **Scope:** name the affected object, account, or count. In a table, distinguish selected rows, the page, all matches, and the workspace; if the action includes more than the selection, state the actual scope. For exports, keep file format, unexpected fields, recipient, delivery method, and expiry.
- **Access:** separate role, seat cost, and sign-in status. State who gains which rights, what stays restricted, and when sharing starts. Split rules by trigger when powers change; combine time periods when the rule stays the same. Keep the qualifying noun when shortening would broaden access.
- **Commitment:** for cancellations, check when access ends, whether renewal stops, what is refunded, and what is still due, stating each known outcome with applicable dates and amounts. Distinguish removing, moving to trash, and permanent loss. Say who can recover what and until when. Keep surprises visible before commitment.
- **State:** distinguish first use, no matches, loading, and failure, and offer the available next step. For errors, name what failed, what survived if known, and how to recover. Match feedback to pending, sent, or delivered. Keep a real undo window explicit.

### Silent fact check

Before returning, compare the result with source facts: every actor, restriction, amount, time, and recovery path. Restore any missing consequence at the point of choice, then remove duplicate statements of the same fact.

## Detect

Use when writing, implementing, or reviewing text in a desktop, web, mobile, or terminal product interface: buttons, dialogs, forms, settings, commands, empty states, errors, permissions, and feedback.

Not this skill: human prose, docs, replies, and PR/review writing belong to **voice**; visual direction belongs to **frontend-design**; motion craft belongs to **motion-polish**; diagnosing an interaction that feels off belongs to **unassume**; worst-case data/layout stress testing belongs to **`/break-ui`**.

## Rules

1. **Never infer behavior from a screenshot or guess a policy, deadline, or guarantee:** read the handler, state changes, and existing strings, or ask one focused question / flag the gap outside the UI.
2. **Never shorten a string at the cost of changing what happens next:** keep the qualifying noun, scope, date, amount, or recovery path at the point of choice.
3. **Never invent a retry, timer, undo window, or control the code does not have:** match every state and status message strictly to real behavior.
4. **Never break behavior, required wording, confirmations, localization keys, placeholders, plurals, or explicit accessible-name attributes** (update an `aria-label` only when it mirrors a control you renamed).
5. **Never rewrite copy that already works** or bundle an unasked redesign into a copy review.

## Failure map

| Symptom | Action |
| --- | --- |
| Vague action ("OK", "Submit", "Save changes", "Export") | Inspect the handler and name action + target (e.g. "Export all 280 customers"); separate request/join, picker/execute, close/decline. |
| Body repeats the title or narrates the controls | Cover the body, restore only what prevents a wrong decision from title + values + controls, and omit empty slots. |
| Cancel, delete, or share dialog hides a surprise | Run Commitment / Access checks: end date, renewal, refund, balance due, trash vs permanent loss, recovery window, who gains what and when. |
| Generic error or status ("Something went wrong", "Processed") | Name what failed, what survived, and the real next step; distinguish pending, sent, delivered, and real undo window. |
| Source lacks a fact that changes the user's choice | Do not guess; ask one focused question or flag the gap outside the UI. |

<!-- Derived from rileycx/better-microcopy @1b2845f (0BSD, Copyright (c) 2026 Riley Hennigh) -->
