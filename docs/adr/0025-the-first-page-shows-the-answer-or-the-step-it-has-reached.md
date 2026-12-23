# ADR-0025: The first page shows the answer, or the step the research has reached
- Status: Accepted
- Date: 2026-12-23
- Deciders: Ryan Khetlyr (with Claude)

## Context
A site is public from its first day, long before it has an answer. The first page was a set of
headings (the question, short answer, findings, decisions), and on an unfinished site each said
"not yet". A visitor couldn't tell whether the research was moving or abandoned, and on a
finished one the answer came third.

## Decision
- **The question is the page's title.** Under it comes the short answer, with how sure we are, or
  *No answer yet* with four steps and the current one marked: say what the question means, find the
  best evidence, check each source, decide what to do.
- **The step is one setting,** `extra.research.step`, with a plain sentence in `next`. The template
  draws it, so no page repeats it.
- **The build keeps it honest** (ADR-0011): `research-kit check` fails if a page has a short answer
  before `step` is `answered`, or is `answered` with no short answer or no findings.
- `research.json` carries `step`.

## Alternatives considered
- **Write the steps in the page's Markdown.** Rejected: they'd be edited by hand every session, and
  could disagree with the ledger.
- **Work the step out from the pages** (no sources means still defining). Rejected: research goes
  back to defining after sources exist (ADR-0013).
- **Keep the site private until there's an answer.** Rejected: GitHub Pages on a free account needs
  a public repo, and working in the open invites better sources.

## Consequences
- The research partner sets `step` and `next` as the work moves, and at the end of each session.
- Topic repos made before this need the two settings and the new page order when they take the kit
  update.
