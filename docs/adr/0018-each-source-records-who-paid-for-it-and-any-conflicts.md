# ADR-0018: Each source records who paid for it and any declared conflicts
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (with Claude)

## Context
Kiss-ai's accountability checks ask whether a named person stands behind a source, whether the
money behind it is disclosed, and whether there is firsthand evidence. Funding shapes research
even when it is honest: industry-funded trials, vendor documentation and affiliate reviews all
carry incentives that a reader deserves to see.

## Decision
Every source page records:
- **who wrote it** (a named author or body, or "unattributed");
- **who paid for it**, as declared in the funding statement, or "not stated";
- **any conflicts** the source declares;
- **firsthand evidence:** whether the author actually did or used the thing.

"Not stated" is recorded as such and weighs against the source. It is not treated as clean.

## Consequences
- The build check (ADR-0011) requires the fields, so a source can't be published without the
  question having been asked.
- Vendor documentation in build efforts is still a strong source for how its product works, and
  is marked as the vendor's.
