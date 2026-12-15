# ADR-0006: Code is MIT OR Apache-2.0, and research content is CC BY 4.0
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (interview at project start, with Claude)

## Context
research-kit ships both code (scripts, skill, CI) and prose (rules, training, and in topic
repos, the research itself). Software licences fit prose badly, and the research is meant to be
reused and improved by others.

## Decision
- **Code** is dual-licensed `MIT OR Apache-2.0`, the template default.
- **Prose** (`docs/` in research-kit, and the research site content in topic repos) is
  **CC BY 4.0**: reuse with credit. This is the split `api-standards` uses.

## Alternatives considered
- **CC BY-SA 4.0.** Rejected: share-alike would stop reuse in places that can't relicense, and
  wide reuse is the point.
- **MIT OR Apache-2.0 for everything.** Rejected: unusual and awkward for prose.

## Consequences
- A `LICENSE-CC-BY-4.0` file ships alongside the two code licences. The README says which applies
  to what.
- Quoting a source inside the research stays under that source's own terms and fair use. The
  research rules limit quoting and favour summary and links anyway.
