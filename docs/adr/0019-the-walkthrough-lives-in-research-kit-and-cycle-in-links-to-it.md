# ADR-0019: The walkthrough lives in research-kit, and cycle-in's quick start links to it
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (with Claude)

## Context
Ryan asked where the walkthrough or quick start for doing research should live: here, or in
cycle-in. Both have a claim:
- **research-kit** owns the tools and rules, and its review banner (worklist step 6) sends
  visitors to "the research tools and training". Those visitors may never use cycle-in.
- **cycle-in** already has quick starts: short guided "What next?" flows such as O13, "Publish
  your first post". An effort in cycle-in is where research gets started and where its findings
  come back as tasks.

## Decision
- **The walkthrough lives in research-kit**, as pages in its docs, later published as its own
  Pages site. It covers starting a topic repo from the template, setting the contact email,
  running the partner, and contributing. It is versioned with the tools it describes, so it
  can't fall out of step with them.
- **cycle-in gets a thin quick start**, "Research this effort". It explains the idea in a few
  lines, links to the walkthrough, and records the effort's research-site link. It never
  repeats the walkthrough's steps.

## Alternatives considered
- **The walkthrough in cycle-in.** Rejected: people who arrive from a research site's banner
  would land in an app they don't use, and the steps would drift from the tools.
- **No cycle-in quick start.** Rejected: the effort page is where Ryan decides to research
  something, and it should make the next step obvious.

## Consequences
- Worklist: the walkthrough is written once there is something to walk through (after steps
  3–5), and "a way to do good research..." as a first project could become its content.
- cycle-in's quick start is its own story there, written when it replaces R2.
