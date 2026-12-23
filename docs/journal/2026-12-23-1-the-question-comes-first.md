# 2026-12-23 (1): the question comes first

Ryan asked for a design review of the research site flow. Looked at live, on a phone and wide, and
at the walkthrough as someone new.

**The site.** The first page showed its headings before anything else: the question was body text,
the answer came third, and on research-flexibility each heading said "not yet". Nothing said whether
the research was moving. Now the question is the headline, and under it is the answer with how sure
we are, or *No answer yet* and four steps with the current one marked (ADR-0025). The menu uses the
same plain words as the pages: *What to do*, *What the question means*, *Still open*, *Terms*. A
source's page starts with its title, then the facts in plain words. The facts used to come above the
title. A retracted, corrected or doubted paper says so first, each in its own words.

**The start.** The walkthrough opened with three projects and three API keys. It now opens with four
things to install, then *say what you want to find out*. Keys come at the first search. It also says
that a new repo is public from the start, the ledger included, and how to begin privately.

**What went wrong on the way.** The template asked `page.is_homepage`, which Material sets and
Zensical doesn't. MiniJinja reads a missing value as false, so the whole steps panel was gone, and
the strict build, `check`, the types, 66 tests and axe all passed. Only a picture showed it.
`tests/test_built_site.py` now builds the site and looks for what a visitor should see. The template
compares `page.canonical_url` with `site_url`, which both builders set.

**For topic repos made before this:** they need `step` and `next` in `mkdocs.yml`, the new
`overrides/main.html`, `stylesheets/site.css`, the code and the skill, and their first page
rewritten.
