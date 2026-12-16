# 2026-12-15 (4): the site skeleton, on Zensical

Worklist step 4, first part. After `612ad5b` came back green (the OSV fix worked), Ryan said
commit and move forward, and to hold off on going public.

## The engine changed under ADR-0004

The plan said MkDocs Material. Checked before building: Material is in maintenance mode (fixes
until 2027-05-05), and MkDocs itself has been unmaintained since 2024. Ryan chose Zensical, the
same team's successor (ADR-0020). The config stays an `mkdocs.yml` that Material can also read,
so falling back is a one-line CI change.

Zensical surprises, found by building:
- **A YAML date in `extra` crashes the build** ("failed to extract field Project.extra"). So
  `last_reviewed` is quoted in `mkdocs.yml`. Dates in page front matter are fine.
- The template override (MiniJinja) reads `config.extra` and `page.meta` without trouble. The
  review banner (in the `announce` block) and the source facts box both render.
- The glossary pattern works as documented: `abbr` plus `pymdownx.snippets` `auto_append`. The
  abbreviations file lives in `snippets/`, outside the docs directory, so it isn't published as
  a page of its own.

## What the skeleton is

`mkdocs.yml` plus `research/`:
- the summary, with Findings;
- `definition.md`, with its change history and "to re-check" list (ADR-0013);
- `sources/`, with one real example source;
- `decisions/`, with one example decision;
- `ahead.md`;
- the glossary.

The effort's own settings sit under `extra.research`: `kind`, `question`, `last_reviewed`,
`review_banner`, `related` and `used_for`.

The example source is real: the BJSM systematic review already used as a test fixture. Its
summary says only what its title and design establish. A fake source would teach the wrong
thing.

## The checks (ADR-0011)

`research-kit check` runs over `core/site.py`, which is pure. It checks that:
- the required pages exist, and build efforts also have `sector.md` and `security.md`;
- every Findings item links a source page;
- source front matter is complete, and its values are valid for the effort's kind (ADR-0012);
- every decision has a status and links its evidence;
- no source page goes uncited;
- the settings are well formed.

`--online` checks every DOI against Crossref, and fails when Crossref reports a retraction the
page doesn't. `research-kit export` writes `research.json` from the pages, so it can't drift.
Its shape is marked provisional (`research-kit/research.json/0`) until it's worked out with
cycle-in.

There was one bug, which a test caught on the first run: the uncited-source check subtracted
the page's own path from the cited set, so no source could ever count as cited. It now tracks
who cites each page.

## Not yet

- **lychee** (external links) and **axe** (ADR-0007) aren't in CI yet. They are the rest of step 4.
- **A topic repo made from the template inherits research-kit's own `docs/`**: its ADRs,
  journal and PROGRESS. Something has to strip or relabel them when a topic repo starts. That's
  probably the skill's first step (step 5). It's noted as an open question.

## Finishing step 4: lychee and axe

- **axe found real failures on its first run.** The theme's active-navigation link is 3.75:1 on
  its highlight (#526cfe on #eef0ff), under AA's 4.5:1, on every page. The fix is in
  `research/stylesheets/a11y.css`. The first attempt didn't apply: the theme's own selector is
  more specific. The fix now repeats the theme's selector with the scheme added.
- **The site had no dark mode,** so a "dark" run tested the light theme twice. `mkdocs.yml` now
  has a palette that follows the reader's system setting. The dark run was confirmed to render
  `slate`, and both schemes pass.
- **axe-core runs through Playwright for Python**, the same bar as cycle-in's e2e job
  (`scripts/axe_check.py`, in its own `a11y` dependency group so everyday syncs skip it).
  axe-core isn't a Python package. CI fetches its npm tarball at 4.14.1 and checks its sha256,
  as it does for gitleaks. Locally the script takes `--chromium /usr/bin/chromium`. It has to
  run outside Claude's sandbox, which blocks Chromium's sockets.
- **lychee 0.24.2** checks the external links in the site's Markdown, fetched as a pinned,
  checksum-verified binary. DOI links are excluded in `lychee.toml`: `check --online` already
  verifies them against Crossref, and publishers often refuse automated clients.
- The site job's timeout is now 20 minutes, to leave room for the Chromium install.
