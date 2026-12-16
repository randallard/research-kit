# ADR-0004: Research is files in git, and each site is static MkDocs Material on GitHub Pages
- Status: Superseded by [ADR-0020](0020-sites-are-built-with-zensical-from-an-mkdocs-compatible-config.md) for the build engine only; files in git, static sites and GitHub Pages still stand
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (interview at project start, with Claude)

## Context
The template's storage question asks where data lives. Here the "data" is research: sources,
summaries, decisions and terms. It is written to be read publicly and changed through pull
requests. Nothing is per-visitor, and nothing needs a server.

The CMM plan docs already proved a site shape:
- an index that summarises the whole thing;
- glossary hover tooltips through `pymdownx.snippets` auto-append;
- one command to run it: `uv run --with mkdocs-material mkdocs serve`.

## Decision
- **Storage:** Markdown and YAML in the repo. Git is the database, and pull requests are the
  write path.
- **Site:** MkDocs Material, built with `mkdocs build --strict`.
- **Hosting:** GitHub Pages, one site per research repo.
- The build also writes `research.json`, a machine-readable list of the findings for cycle-in.

## Alternatives considered
- **cycle-in-site's Node builder.** Rejected: the summary-index and tooltip patterns would have
  to be rebuilt there, and it would add a second toolchain (ADR-0001).
- **A database-backed app.** Rejected: nothing here is per-user or needs a server.

## Consequences
- Anyone can propose a change with a pull request. No accounts or backend.
- `site_url` and links must match each repo's Pages path.
- **GitHub Pages fits.** Research sites are static, non-commercial and small. Pages' limits:
  - a published site of up to 1 GB;
  - a soft limit of 100 GB of traffic a month;
  - no use as a commercial or e-commerce service.

  These are far above what a text site with a few images needs.
- **Pages needs a public repo on a free account.** A private repo needs a paid plan. Topic repos
  are meant to be public, so this costs nothing. research-kit itself only needs Pages when it
  publishes training.
- **A site holds research only, never the thing being built.** A build effort's site holds the
  research on equipment, setup and development, and the decisions made from it. Whatever gets
  built, with its code, data and output (a drone's flight software or survey imagery, say),
  lives elsewhere. The site stays small and static.
