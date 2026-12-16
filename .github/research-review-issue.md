This research is six months past its last review. This doesn't block anything, but readers now
see a banner saying the site may be out of date, and inviting them to contribute.

**Run it:** start the research partner in Claude Code and say you're doing the six-month review,
or work this list by hand.

- [ ] **New evidence:** search again for the question. Anything stronger or newer than what the
      findings rest on? (`uv run research-kit search "…" --from-year <last review's year>`)
- [ ] **Retractions and corrections:** `uv run research-kit check --online` checks every DOI
      against Crossref.
- [ ] **Links:** CI's weekly build runs lychee; fix anything it reports.
- [ ] **Findings and decisions:** does each still follow from its sources? If one changes, say
      what changed and why, on its page.
- [ ] **Definition:** still what we mean? Add a row to its change history if not.
- [ ] **Contributions:** any open issues or pull requests with new sources?

**Close it** by running `uv run research-kit review done`, which sets `last_reviewed` to today,
and committing `mkdocs.yml` with the review's changes. This issue closes itself at the next
weekly check, and the banner comes down with the next build. A review that finds nothing new
still counts: say so in the commit message.
