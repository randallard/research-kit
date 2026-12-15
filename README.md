# research-kit

Tools for doing research well and publishing it as a public website that is useful and easy to
read. Each research effort gets its own site.

> **Status: scaffolding.** The architecture is decided ([`docs/adr/`](docs/adr/README.md)). The
> skill, rules, scripts and site skeleton are not built yet. See
> [`docs/PROGRESS.md`](docs/PROGRESS.md).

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
- **Search scripts** (Python, run with `uv`). They query OpenAlex, Semantic Scholar, PubMed,
  Crossref and Unpaywall for papers, retractions and open-access copies.
- **A site skeleton** (MkDocs Material) with:
  - an index that summarises everything;
  - glossary hover tooltips;
  - a page per source;
  - decisions;
  - a "looking ahead" page;
  - a `research.json` of findings, which cycle-in reads;
  - a six-month review reminder, and an optional "last reviewed" banner inviting visitors to
    contribute.

## Starting a research effort

research-kit is a template repository:

```bash
gh repo create research-<topic> --template randallard/research-kit
```

Set your contact email for the scholarly APIs locally, never in the repo. See
[`.env.example`](.env.example) and [ADR-0010](docs/adr/0010-the-contact-email-for-scholarly-apis-is-a-local-uncommitted-setting.md).

## Licence

- **Code** (scripts, skill, CI) is dual-licensed under [MIT](LICENSE-MIT) or
  [Apache-2.0](LICENSE-APACHE), at your option.
- **Prose** (`docs/`, and the research content of sites made from this template) is
  [CC BY 4.0](LICENSE-CC-BY-4.0).

See [ADR-0006](docs/adr/0006-code-is-mit-or-apache-and-research-content-is-cc-by-4.md).

Scaffolded from `cr-ci-cd-rust-typescript-template`. Its inherited standards are the `1NNN`
ADRs.
