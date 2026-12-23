# research-kit

> **New and still being verified.** research-kit and its first research site are being tried
> end to end right now, so expect rough edges. [Issues and pull requests are welcome](CONTRIBUTING.md).

Tools for doing research well and publishing it as a public website that is useful and easy to
read. Each research effort gets its own site.

> **Status: early.** The architecture is decided ([`docs/adr/`](docs/adr/README.md)), the rules
> are written ([`RULES.md`](RULES.md)), the search scripts work, the site skeleton builds, and the
> research-partner skill has its first version. No research has been run through it yet. See [`docs/PROGRESS.md`](docs/PROGRESS.md).

## What it will hold

- **The research partner**, a Claude Code skill. It works a question through with you, back
  and forth.
  - **Ways in:**
    - an intention ("I think I should get more flexible");
    - a claim you met ("I saw this video, is X true?");
    - plain curiosity ("I wonder about Y");
  - something to build ("I want to build an automated drone to survey my property").

  An **evidence** effort asks what is true. A **build** effort also records implementation
  decisions and its sector's legal, safety, privacy and security concerns. Defining the effort
  and researching it go back and forth: findings update the definition.
  - **The steps:**
    - define what's really meant;
    - research it, peer-reviewed sources first;
    - verify the claims and correct misconceptions;
    - collect the terms to remember;
    - record decisions with their evidence;
    - turn them into skills and tasks.

  Nothing lands without your agreement. The point is that you learn it.
- **The research rules.** Peer-reviewed evidence first, and every claim shows its evidence:
  study design, certainty, retraction status. Articles and videos are claims to check, not
  evidence. Sources are summarised and linked, never copied.
- **Search scripts** (Python, run with `uv`). They query OpenAlex, PubMed and Crossref for
  papers, study designs, retractions and open-access copies. Semantic Scholar is planned.
- **A site skeleton** (Zensical, from an `mkdocs.yml`; [ADR-0020](docs/adr/0020-sites-are-built-with-zensical-from-an-mkdocs-compatible-config.md)) with:
  - a first page with the question, then the answer or how far the research has got;
  - glossary hover tooltips;
  - a page per source;
  - decisions;
  - a "still open" page;
  - a `research.json` of findings, which cycle-in reads;
  - a six-month review: once a site is stale, an issue opens with the checklist and a banner
    invites readers to contribute ([ADR-0021](docs/adr/0021-the-review-banner-shows-only-once-a-site-is-six-months-stale.md));
  - [`CONTRIBUTING.md`](CONTRIBUTING.md) and a pull request template.

## Starting a research effort

research-kit is a template repository:

```bash
gh repo create research-<topic> --template randallard/research-kit
```

Then open Claude Code in it and say what you want to find out. The
[walkthrough](docs/walkthrough.md) goes through it from there. Your keys and
contact email can wait for the first search. They're set once per computer and never in a repo: see
the [walkthrough](docs/walkthrough.md#4-get-your-keys) and [ADR-0010](docs/adr/0010-the-contact-email-for-scholarly-apis-is-a-local-uncommitted-setting.md).

## The search scripts

```bash
uv run research-kit search "static stretching hamstring flexibility" --limit 10
uv run research-kit paper 10.1136/bjsports-2018-099878     # verify one DOI, gather what's known
uv run research-kit pedro "trial title"                    # PEDro has no API: how to look it up
```

Add `--json` to `search` or `paper` for output a script or the skill can read.

- **`search`** asks OpenAlex and PubMed, merges the same paper found in both, and ranks by study
  design and then citations. Retracted papers stay in the list, flagged, at the end.
- **`paper`** checks that the DOI exists in Crossref (an unverifiable reference is not a source,
  [ADR-0014](docs/adr/0014-fetched-content-is-untrusted-data-and-every-effort-is-secured-end-to-end.md)).
  It reports retraction, correction and concern notices from Retraction Watch and OpenAlex, the
  funders, and an open-access copy.
- Study designs are **tags the indexes assigned**, not grades of how well a study was done.

An index that fails or rate-limits is skipped with a message, and the others still answer.
Without `OPENALEX_API_KEY`, OpenAlex shares a small daily budget with everyone on your network.
Get your keys once and store them in `~/.config/research-kit/env`, as the
[walkthrough](docs/walkthrough.md#4-get-your-keys) shows. `uv run research-kit config` checks
them without printing them.

## The site

`uv run zensical serve` previews it. `uv run research-kit check` checks what a reader trusts:
every finding cites a source, every source page is complete, and every decision shows its
evidence. `--online` also checks each DOI against Crossref. `uv run research-kit export` writes
`research.json`. CI runs all of these, plus the strict build, and builds again every week.

`uv run research-kit review status` says when the six-month review is due, and
`uv run research-kit review done` records one.

Developing: `uv sync`, then `uv run pytest`, `uv run ruff check`, `uv run basedpyright`. Tests
replay recorded responses and never call the live APIs.

## Contributing

Found newer evidence, a mistake, or a broken link? See [`CONTRIBUTING.md`](CONTRIBUTING.md): an
issue is enough, and pull requests are welcome.

## Licence

- **Code** (scripts, skill, CI) is dual-licensed under [MIT](LICENSE-MIT) or
  [Apache-2.0](LICENSE-APACHE), at your option.
- **Prose** (`docs/`, and the research content of sites made from this template) is
  [CC BY 4.0](LICENSE-CC-BY-4.0).

See [ADR-0006](docs/adr/0006-code-is-mit-or-apache-and-research-content-is-cc-by-4.md).

Scaffolded from `cr-ci-cd-rust-typescript-template`. Its inherited standards are the `1NNN`
ADRs.
