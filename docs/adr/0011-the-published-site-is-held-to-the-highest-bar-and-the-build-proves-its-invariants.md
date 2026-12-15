# ADR-0011: The published site is held to the highest bar, and the build checks its invariants
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (with Claude)

## Context
ADR-0001 departs from the template's TypeScript-or-Rust choice, and ADR-0002 claims provable-lite
in Python. Ryan asked for the reasoning in writing: is Python provable in the same ways, or is
this kind of project not critical enough to need it? His answer to his own question: *"the end
result that's public facing is really what we want to be super reliable — i guess the tools
used to build that site need to be reliable as well as efficient."*

**How Python compares, rung by rung** (the ladder is ADR-1002's):

| Rung | Rust | TypeScript | Python |
|---|---|---|---|
| 1. Memory safety | the compiler, with `forbid(unsafe_code)` | the runtime (garbage collected) | the runtime (garbage collected). **Same as TS.** |
| 2. Illegal states unrepresentable | a sound type system | strict `tsc`. Unsound, but strong in practice | pyright strict. Unsound and gradual, and checked before run, not at runtime. **Roughly equal to TS.** Neither is Rust. |
| 3. Property tests | proptest | fast-check | **Hypothesis**, the most mature property-testing library outside Haskell. **At least equal.** |
| 4. Proofs | Kani (bounded), Verus | none in practice (ADR-1015 moves such logic to Rust) | none in practice. CrossHair checks contracts by symbolic execution: useful, but not proof. **Same as TS.** |

So Python at provable-lite stands where TypeScript does. Neither reaches Rust's rungs 2 and 4.
The template accepts that trade for TypeScript UIs (ADR-1011), and it holds the same way here.

**What actually has to be reliable** is the published site. A reader trusts it. If a citation
is wrong, a retracted paper is shown as sound, or a claim has no source, the site misleads,
however good the code that built it. The scripts are tools that run under a person's review
(the interview rule): their mistakes are visible and correctable before anything is published.
The site's mistakes reach strangers.

## Decision
**The highest bar applies to the published output, and the build enforces it.** CI fails the
build unless the site's invariants hold:
- `mkdocs build --strict`: no broken internal links, nav or references;
- every claim on the site carries a citation, and every citation resolves to a source page;
- every source page has its required fields: a link, a summary, its evidence rating or source
  tier (ADR-0012), its retraction status, and the date it was checked;
- every DOI resolves, and no source is flagged retracted unless the page says so;
- `research.json` validates against its schema;
- external links are checked (lychee), and accessibility is checked (axe, ADR-0007).

The scripts stay at provable-lite (ADR-0002). Their pure core, which does the merging,
de-duplication and retraction logic, gets property tests, because its output feeds those
source pages.

## Alternatives considered
- **Rust for the scripts, to reach the higher rungs.** Rejected: the higher rungs would protect
  the tools, while the risk lives in the content. A proof about merge logic says nothing about
  whether a summary is faithful to its paper.
- **No checks on the output: trust the review.** Rejected: people miss a missing citation or a
  dead DOI, and machines don't.

## Consequences
- The content checker is real code. It lives in the pure core and is property-tested like the
  rest.
- A source page or claim can't be published half-done. That's the point, but it makes drafts
  stricter to write. Drafts live outside the built `docs/` tree until they pass.
- No proofs anywhere. Faithful summaries remain the reviewer's job, under the interview rule.
- **Promotion condition:** if a site starts computing evidence (scores or grades that readers
  act on) rather than reporting it, that computation needs more than provable-lite. Revisit with
  ADR-1015's Rust core in mind.
