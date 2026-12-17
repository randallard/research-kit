# ADR-0002: Rigor tier: provable-lite, in its Python form
- Status: Superseded by [ADR-0022](0022-the-inherited-python-standard-replaces-this-projects-own.md)
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (interview at project start, with Claude)

## Context
ADR-1002 asks a project to claim only the rungs of the provability ladder that CI enforces. The
scripts do two kinds of work:
- IO: HTTP calls to scholarly APIs;
- logic: merging results from several APIs, removing duplicates by DOI, picking out the study
  design, reading retraction flags, and deciding which open-access link to show.

A bug in the logic would misreport evidence: a retracted paper shown as sound, or a review
counted twice.

## Decision
**provable-lite**, as the template defines it for TypeScript, translated to Python:
- **A pure core:** `research_kit/core/`, with no IO, taking and returning plain data.
- **Property tests:** Hypothesis, on the core's invariants. For example: merging never loses a
  DOI; de-duplication is idempotent; a retracted flag from any source survives the merge.
- **A strict type checker** (pyright in strict mode) and ruff, both blocking in CI.
- The HTTP shell is tested against recorded responses. Tests never call the live APIs.

## Alternatives considered
- **Plain example tests only.** Rejected: the merge and de-duplication logic is exactly where
  property tests find what examples miss.
- **A Rust core** (ADR-1015's path). Rejected for now; see ADR-0001's promotion condition.

## Consequences
- Rungs claimed: illegal states made unrepresentable where the type checker can enforce it, and
  property tests. Memory safety is the runtime's. No proofs.
- **Promotion condition:** as in ADR-0001.
