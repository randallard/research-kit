"""Turning a fresh copy of the template into one research effort's repo. Pure: text in, text out.

The shell (`research-kit init-topic`) does the file work. Everything here is the content.
"""

import json
import re
from dataclasses import dataclass, replace
from datetime import date

from research_kit.core.text import clean_text

KINDS = ("evidence", "build")
FIRST_STEP = "Next: say exactly what the question means, and what it's for."


@dataclass(frozen=True)
class Topic:
    title: str  # short, for the site name: "Flexibility"
    question: str  # in the person's own words
    kind: str  # evidence | build (ADR-0012)
    site_url: str  # where GitHub Pages will serve it
    started: date
    repo_url: str = ""  # the topic's GitHub repo; derived from a github.io site_url when empty


class TopicError(ValueError):
    pass


def cleaned(t: Topic) -> Topic:
    """The topic with its free text cleaned (control characters and markup removed), so it is
    safe in YAML, Markdown and the terminal."""
    return replace(t, title=clean_text(t.title), question=clean_text(t.question))


def validate(t: Topic) -> None:
    if t.kind not in KINDS:
        raise TopicError(f"kind must be one of {KINDS}")
    if not t.title.strip() or not t.question.strip():
        raise TopicError("title and question can't be empty")
    if not re.match(r"^https://[^\s]+/$", t.site_url):
        raise TopicError("site URL must start with https:// and end with /")
    if t.repo_url and not re.match(r"^https://[^\s/]+/[^\s]+[^/\s]$", t.repo_url):
        raise TopicError("repo URL must start with https:// and not end with /")


def derive_repo_url(site_url: str) -> str:
    """The repo behind a GitHub Pages project site, https://<owner>.github.io/<repo>/, or ""
    when the site is elsewhere (a custom domain says nothing about the repo)."""
    m = re.match(r"^https://([A-Za-z0-9-]+)\.github\.io/([A-Za-z0-9._-]+)/$", site_url)
    return f"https://github.com/{m.group(1)}/{m.group(2)}" if m else ""


def repo_url(t: Topic) -> str:
    return t.repo_url or derive_repo_url(t.site_url)


def _yaml_string(s: str) -> str:
    """A double-quoted YAML scalar. JSON's string escaping is valid YAML."""
    return json.dumps(s.strip(), ensure_ascii=False)


def set_value(text: str, key: str, value: str) -> str:
    """Replace the value of the first line `<indent><key>: <value>`, keeping the indent and any
    trailing comment."""
    pattern = rf"^(\s*{re.escape(key)}: )(\"[^\"]*\"|[^#\n]*?)(\s+#.*)?$"
    new, count = re.subn(
        pattern, lambda m: f"{m.group(1)}{value}{m.group(3) or ''}", text, count=1, flags=re.M
    )
    if count != 1:
        raise TopicError(f"mkdocs.yml has no `{key}:` line")
    return new


def configure_mkdocs(text: str, t: Topic) -> str:
    """Set the topic's lines in mkdocs.yml, keeping every comment and every other line."""
    t = cleaned(t)
    validate(t)
    out = text
    for key, value in (
        ("site_name", _yaml_string("Research: " + t.title)),
        ("site_description", _yaml_string(t.question)),
        ("site_url", t.site_url),
        ("kind", t.kind),
        ("question", _yaml_string(t.question)),
        ("step", "define"),
        ("next", _yaml_string(FIRST_STEP)),
        ("last_reviewed", f'"{t.started.isoformat()}"'),
        ("stale", "false"),
        ("repo", _yaml_string(repo_url(t))),
    ):
        out = set_value(out, key, value)
    return out


def pages(t: Topic) -> dict[str, str]:
    """The blank research site: every required page, nothing invented. Paths are relative to
    the docs directory. The glossary and its tooltips are kept as they are: they define general
    research terms (DOI, GRADE, PEDro) that every topic uses."""
    t = cleaned(t)
    validate(t)
    d = t.started.isoformat()
    repo = repo_url(t)
    contribute = (
        f": [how to contribute]({repo}/blob/main/CONTRIBUTING.md) says what to include"
        if repo
        else ". CONTRIBUTING.md there says what to include"
    )
    blank = {
        "index.md": f"""# {t.question.strip()}

## Findings

None yet. Each one will link to the [source](sources/index.md) it rests on.

## About this research

Every source is checked before it's used: that it exists, whether it was withdrawn, and who
paid for it. Know a good one? [Suggest it](ahead.md#how-to-contribute).
""",
        "definition.md": f"""# What the question means

What this research means by its question, precisely. It changes as the research finds things
out, and each change says what caused it.

## What we mean

Not settled yet. The first step is working this out.

## Change history

| Date | Change | Because of |
|---|---|---|
| {d} | Question asked. | The starting point. |

## To re-check

Nothing yet.
""",
        "ahead.md": f"""# Still open

Everything, for now.

## How to contribute

Found something newer, or something we got wrong? Open an issue or a pull request on this
site's repository{contribute}. The site is reviewed every six months.

## Where this research is used

Nowhere yet.
""",
        "sources/index.md": """# Sources

Each source has its own page: a link, a summary in our own words, its rating, its retraction
status, who paid for it, and the date it was checked.

None yet.
""",
        "decisions/index.md": """# What to do

Each decision has its own page, with the evidence it rests on and how sure we are.

None yet.
""",
    }
    if t.kind == "build":
        blank["sector.md"] = """# Sector concerns

The legal, safety and privacy concerns of this kind of build, each with a source and a decided
response. Not yet researched.
"""
        blank["security.md"] = """# Security

The threats to what's being built, and the mitigation decided for each, with sources. Not yet
researched.
"""
    return blank


def ledger(t: Topic) -> str:
    """docs/PROGRESS.md for a topic repo: the research ledger the partner resumes from."""
    t = cleaned(t)
    validate(t)
    return f"""# Research ledger: {t.title}

_Started {t.started.isoformat()}. The research-partner skill reads this first and updates it
at the end of every session, with the person's agreement. It is the working state; the site
(`research/`) is the agreed result._

## Now

- **Question:** {t.question.strip()}
- **Kind:** {t.kind}
- **Way in:** not recorded yet (an intention, a claim met, curiosity, or something to build)
- **Step:** define
- **Waiting on:** the first session

## Definition, in progress

Nothing yet.

## Claims to check

Nothing yet.

## Candidate sources (found, not yet agreed)

Nothing yet.

## Misconceptions found

Nothing yet.

## Terms to add

Nothing yet.

## Skills and tasks proposed

Nothing yet.

---

## Session log

_Append-only, newest last._

- {t.started.isoformat()}: repo made from research-kit and set up with `research-kit init-topic`.
"""


def claude_md_head(t: Topic) -> str:
    """What a topic repo's CLAUDE.md says first, above research-kit's code conventions, so a new
    session knows this is research and starts the research partner."""
    t = cleaned(t)
    validate(t)
    return f"""# Research: {t.title}

**This repo is one research effort, made from research-kit.** For any research work, use the
`research-partner` skill (`.claude/skills/research-partner/SKILL.md`): it starts by reading
`RULES.md` and the ledger, `docs/PROGRESS.md`, and carries on from there. "Let's carry on" is
enough to resume.

The rest of this file is research-kit's conventions for the code in `src/`, which a research
session rarely needs.

---

"""


def readme(t: Topic) -> str:
    t = cleaned(t)
    validate(t)
    return f"""# Research: {t.title}

> {t.question.strip()}

A research site, made with [research-kit](https://github.com/randallard/research-kit). The
site is in `research/`, built to {t.site_url}.

- How this works, and how to carry on from another computer: research-kit's
  [walkthrough](https://github.com/randallard/research-kit/blob/main/docs/walkthrough.md).
- Where the research stands: [`docs/PROGRESS.md`](docs/PROGRESS.md).
- The rules it follows: [`RULES.md`](RULES.md).
- Preview it: `uv run zensical serve`. Check it: `uv run research-kit check`.
- Found something newer or wrong? See [`CONTRIBUTING.md`](CONTRIBUTING.md).
- Reviewed every six months: `uv run research-kit review status` says when.

Code is MIT OR Apache-2.0. The research content is CC BY 4.0.
"""


# research-kit's own story, which a topic repo doesn't inherit. Its ADRs stay: they explain the
# rules and the code the topic repo still runs.
REMOVE = ("docs/walkthrough.md",)
REMOVE_GLOBS = ("docs/journal/2*.md",)
