# ADR-0013: Defining the effort and researching it revise each other
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (with Claude)

## Context
The partner's loop was first written as a line: define, research, verify, learn terms, decide,
build. Ryan: *"we want to be able to go back and forth between steps defining the effort and
researching then updating the definition with research findings for any type of research"*.

Research often changes the question. "Get more flexible" may turn out to mean three different
goals, and "survey my property" may turn out to need a licence that changes the whole plan.

## Decision
**The definition is a living page, and every revision of it cites what caused it.**
- `definition.md` holds the current definition: the question, what's in and out of scope, and
  what "done" looks like.
- Any step can send work back to the definition. A change to it is recorded with the finding or
  source that prompted it ("narrowed after S7 showed ..."). Git keeps the earlier versions, and
  the page keeps a short "how this definition changed" list.
- Decisions and tasks that rested on a changed definition are marked **to re-check**, rather
  than kept silently. The topic's ledger lists them until they are re-confirmed or withdrawn.
- This applies to every kind of effort (ADR-0012).

## Consequences
- The skill tracks where the effort is in the loop, not just how far along it is. The ledger
  records the current step and any open re-checks.
- A reader can see why the question is what it is, which is part of the site being honest.
