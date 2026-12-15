# ADR-0016: Sources are summarised in our own words and linked, never reproduced
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (with Claude)

## Context
kiss-ai named the tension in 2026-07: a summary good enough that nobody visits the source
starves the accountable sources it depends on. Reproducing text also raises copyright problems,
and the sites are public and CC BY (ADR-0006), which we can only grant for our own words.

## Decision
- Every source is **summarised in our own words**: what it studied or specifies, what it found,
  and how far that reaches.
- It is **linked** prominently: the DOI or official URL, plus an open-access copy where a lawful
  one exists (through Unpaywall).
- Quotation is rare and short: under about 15 words, in quotation marks, attributed, and only
  when the exact wording matters.
- Figures, tables and long passages are never copied. Describe them, and link to them.

## Consequences
- Readers who need depth go to the source, which is the intent.
- The build check (ADR-0011) can flag long quoted passages on source pages.
