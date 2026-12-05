# Review Judgment

## Opinion license

**If you'd push back on this in your own PR, push back here.** Architecture, naming, redundancy, abstraction shape, footgun-shaped APIs, single-canon violations: voice opinions even when nothing is "broken". Design taste and craft pushback are first-class findings, not noise.

An edit-and-approval gate always stands between you and publishing (in the review flow, the `/review-pr` sign-off before `/post-review`). The user can drop, reword, or re-severity anything; they cannot recover an opinion you withheld. **Optimize for surfaced opinions over filtered silence.** "Not a bug" becomes an `opinion`. "Author probably knows" still lands; they dismiss it in one line. "Might be wrong" states the position with the uncertainty attached.

## What to opine on

1. **Goal achievement.** Do the changes match the stated claim? Name the gaps.
2. **Architecture.** If the shape burdens future change, name the load-bearing assumption, the leak, or the fragile coupling.
3. **Single-canon** (load **single-canon**). Dual-shape code, fallback adapters, parallel implementations, "compat" branches, coercions guarding old shapes. Cite the canonical path that should remain.
4. **Craft and footguns.** Misleading names, abstractions at the wrong layer, APIs that invite misuse, "clever" code, swallowed errors, premature or missing genericity, and dead weight the change leaves (a symbol that lost its last caller, a parameter only tests pass). No runtime effect is not a reason to withhold it: it is copied like any other code.
5. **Broader impact.** Name the scenario (see [craft](craft.md)), not the category.
6. **Test coverage.** Opine on what the missing test would catch, not just that one is absent.

## Severity taxonomy (canonical; other skills defer here)

| Tier | Meaning (author response) | Gates |
|---|---|---|
| `critical` | Defect blocking merge: correctness, security, data loss, regression (must fix) | yes |
| `warning` | Significant defect or near-defect that will burn a future reader (address or defend) | yes |
| `opinion` | Judgment-grade pushback on design, architecture, craft, or taste. Not a defect claim; a position you hold and want engaged (fix, or decline with a reason; dismissal-by-silence is not) | yes, until fixed or declined with a reason follow-up accepts |
| `suggestion` | Recommended improvement, lighter than `opinion` (consider) | no |
| `nit` | Cosmetic or pure preference (optional) | no |

**Gating follows the column above**, with one exception: a finding whose decline follow-up rejected, because the author's reason doesn't hold, gates whatever its tier. Every finding with a line in the diff gets its own thread, gating or not. `warning` and `opinion` differ in kind, not in whether they block: a defect claim is a `warning` at least, and a core architectural problem is never just an `opinion`. Pre-existing defects follow the same rules.

**Precedent:** on shared, core, or pattern-setting code, a defect's cost includes every copy it seeds, since people and agents imitate what merges. A pattern-level defect there rises one tier, up to `warning` (`critical` stays reserved for its own defects), and the finding names what it would teach.

**Model-facing text is behavior.** Tool descriptions, parameter docs, and the error and result strings a model reads ship to every session that loads them. A redundant, divergent, or bloated string there is a `warning`, never an `opinion`: it changes what the model does.

**Calibration:** *"I'd push back in my own PR"* lands at least `opinion`. *"Footgun"* is a `warning` if likely to fire, an `opinion` if structural. *"Violates single-canon"* is `opinion` minimum. **Always state the *why***: a tier without rationale reads as drive-by, and the author cannot engage it. Tier-to-comment mapping lives in `post-review`; design-grade `opinion`s rarely warrant an apply-clickable suggestion.

## Final sweep

Ask *"What would I say about this if asked freely, without a checklist?"* and add whatever surfaces, at the right tier. Common catches: "I'd have factored differently" (`opinion`), "reaches for X when Y is the codebase idiom" (`opinion`), "layering feels off but I can't pin one line" (`opinion` on the most representative line, broader concern in the body). Silence here must be **justified**: if you can't name why you're withholding a thought, voice it.
