# ADR-0008: No Rust/WASM core
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (interview at project start, with Claude)

## Context
ADR-1015 moves UI logic that needs more than provable-lite into a Rust core compiled to WASM.
research-kit has no interactive UI logic: the sites are static pages, and the logic lives in
the scripts.

## Decision
No WASM core.

## Consequences
- **Promotion condition:** if a research site grows client-side logic worth proving, such as
  interactive evidence filtering or grading, revisit under ADR-1015.
