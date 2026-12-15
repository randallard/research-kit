# ADR-0017: Uncertainty is stated plainly: weak, mixed and missing evidence are findings
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (with Claude)

## Context
The easiest way to mislead with real citations is to report a weak or mixed body of evidence in
a confident voice. "Best of" spam does it on purpose. Honest summaries do it by accident, by
leaving out the hedges. Kiss-ai's thesis is transparency, and that includes transparency about
how much is known.

## Decision
- Every finding states **how sure we are**, in plain words tied to the evidence: for evidence
  efforts, the GRADE-style certainty or the study designs behind it; for build efforts, the
  source tier (ADR-0012).
- **Mixed** evidence is shown as mixed, with the sources on each side.
- **"We don't know"** is a valid finding and is published as one, with what research would
  settle it on the looking-ahead page.
- A finding is never stated more strongly than its strongest source supports.

## Consequences
- Some pages will be less satisfying to read. That's the honest cost.
- The looking-ahead page fills naturally from the "we don't know" findings.
