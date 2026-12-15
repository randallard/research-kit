# ADR-0012: Two kinds of research effort, evidence and build, each with its own source standards
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (with Claude)

## Context
The first efforts named were about what is true: "should I get more flexible", "is this video
right". For those, peer-reviewed research is the strongest source. Ryan named a different kind:
*"i want to build an automated drone to survey my property"*. That needs research *and
implementation decisions*. Its best sources are mostly not peer-reviewed papers:
- regulations (the FAA's rules for small drones, Remote ID, airspace);
- standards and official documentation (flight-controller projects such as PX4 and ArduPilot,
  and protocol specs such as MAVLink);
- manufacturers' datasheets;
- security advisories.

It also carries **sector concerns**: legal, safety, privacy and security rules for its domain.
A single "peer-reviewed first" rule would rank these wrongly.

## Decision
Every effort declares its **kind** in `mkdocs.yml`. The kind sets which sources count as strong.

- **Evidence efforts** (what is true, what works). Source tiers, strongest first:
  1. systematic reviews;
  2. trials;
  3. observational studies;
  4. expert bodies' guidance;
  5. everything else.

  Each source shows its study design, any GRADE or PEDro rating, and its retraction status.
  Articles and videos are claims to check.
- **Build efforts** (how to make something). Source tiers, strongest first:
  1. law and regulation in force;
  2. published standards and specifications;
  3. official project and vendor documentation;
  4. peer-reviewed engineering work;
  5. maintained community knowledge (forums and wikis, dated and attributed);
  6. everything else.

  A build effort also has:
  - **a sector page:** its legal, safety, privacy and security concerns, each with a source;
  - **implementation decisions:** one decision per page, citing its sources (an ADR format inside
    the site);
  - **a security page** (ADR-0014).

A build effort's site covers the research on equipment, setup and development, and the
decisions made from it. It never contains the running thing: the application, its code and its
output live in their own repo, which the site can link to (ADR-0004).

Both kinds use the same skeleton, the same loop (ADR-0013), and the same build checks
(ADR-0011). The checks read the tiers from the kind.

## Alternatives considered
- **One ranking for all efforts.** Rejected for the reason above.
- **A separate template for build efforts.** Rejected: two templates drift apart. One template
  with a declared kind keeps the loop and checks shared.

## Consequences
- The research rules (worklist step 2) are written per kind, sharing one core.
- A third kind may come later. Adding one is a new ADR plus a new tier list, not a fork.
