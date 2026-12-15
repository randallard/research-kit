# ADR-0007: Built research pages get an axe accessibility check in CI
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (interview at project start, with Claude)

## Context
ADR-1012 offers accessibility lint at every project start and strongly suggests it for anything
public. Research sites are public by design. There's no JSX here, so jsx-a11y doesn't apply. The
check has to run on the built HTML.

## Decision
CI builds the site and runs **axe** against the generated pages. Violations fail the build.

The TS `any` registry, the other ADR-1012 extra, does not apply to Python. pyright strict
(ADR-0002) covers that concern.

## Consequences
- One more CI job, which needs a headless browser.
- Material for MkDocs is mostly accessible already. Problems are most likely in custom pieces:
  the review banner, colour choices, and tables.
