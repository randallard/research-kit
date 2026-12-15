# ADR-0009: No HTTP API of our own; third-party scholarly APIs are consumed only
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (interview at project start, with Claude)

## Context
ADR-1019 lints any HTTP API a project defines against vendored api-standards rules. research-kit
calls other people's APIs: OpenAlex, Semantic Scholar, PubMed E-utilities, Crossref and
Unpaywall. It serves none.

## Decision
No `openapi.yaml`, so CI's `api-lint` job skips itself. The script's shell keeps each
third-party API behind one small client module, tested against recorded responses (ADR-0002).

## Consequences
- **Promotion condition:** if research-kit ever serves an API (for example `research.json` grown
  into a queryable service), start the contract under ADR-1019 first.
