# ADR-0024: No Rust core
- Status: Accepted
- Date: 2026-12-16
- Deciders: Ryan

## Context
[ADR-1035](1035-python-logic-beyond-provable-lite-moves-to-a-rust-core.md) asks whether any Python logic
needs a proven guarantee, which would move it into a Rust crate. The logic here merges results, removes
duplicates by DOI, reads retraction flags and picks links. Property tests cover it (ADR-1034), and it
grades nothing.

## Decision
No Rust core. Everything stays in Python at provable-lite.

## Consequences
- **Promotion condition:** as in [ADR-0001](0001-the-search-scripts-are-python-run-with-uv.md). If the
  scripts grow logic that ranks or grades evidence, revisit this.
