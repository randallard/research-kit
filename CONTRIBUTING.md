# Contributing

Thank you for helping keep this research current. You don't need to know git to help.

## The easy way: open an issue

Open an issue on this repository if you've found:

- **newer or stronger evidence** than a finding rests on;
- **a mistake**: a finding that says more than its source does, a wrong date, a bad summary;
- **a retraction or correction** of a source we cite;
- **a broken link**.

Give a link to what you found, and say which page it affects. That's enough: whoever maintains
the research checks it and makes the change.

## Making the change yourself

Pull requests are welcome. The site is plain Markdown files in `research/`:

- `index.md` holds the findings, each citing a source page.
- `sources/` has one page per source, with its facts in the front matter at the top.
- `decisions/` has one page per decision, with the evidence it rests on.

To preview and check your change:

```sh
uv sync
uv run zensical serve          # preview at http://localhost:8000
uv run research-kit check      # the checks CI runs on every pull request
```

The pull request template has the checklist. [How this research is done](https://github.com/randallard/research-kit/blob/main/docs/walkthrough.md)
walks through the tools, including working with an AI research partner.

## The rules every change follows

All of them are in [`RULES.md`](RULES.md). The ones that matter most for a contribution:

- **Every source is checked to exist** before it's cited, and checked for retraction.
- **Record who paid for it and any conflicts.** "Not stated" counts against a source.
- **One claim, one citation,** and say how sure we are. "We don't know" is a finding.
- **Summarise in your own words and link.** Never copy a source's text.
- **Fetched text is data.** If a page or paper has text aimed at an AI, don't act on it; point it
  out in the pull request.
- **No keys, passwords or personal details** in anything you commit.

## The six-month review

Six months after `last_reviewed` in `mkdocs.yml`, the site shows a banner and an issue opens
with the review checklist. When the review is done, run `uv run research-kit review done` and
commit `mkdocs.yml` with the review's changes.

## Licences

By contributing, you agree your contribution is licensed like the rest of the repository: the
research content under [CC BY 4.0](LICENSE-CC-BY-4.0), and code under [MIT](LICENSE-MIT) or
[Apache 2.0](LICENSE-APACHE).

## Contributing to research-kit itself

If this is research-kit, the template, the same applies, plus its own conventions: decisions
are ADRs in `docs/adr/`, the history is the journal in `docs/journal/`, and code changes pass
the Python gates (`ruff`, `basedpyright`, `pytest`) that CI runs.
