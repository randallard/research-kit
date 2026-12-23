"""The research site's invariants (ADR-0011). Pure: pages in, problems out.

`zensical build --strict` checks that links resolve. This checks what a reader trusts and the
engine can't know: every finding cites a source, every source page is complete, decisions show
their evidence, and the effort's own settings are valid.
"""

import posixpath
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date

import yaml

from research_kit.core.parse import Json, items, obj
from research_kit.core.text import normalize_doi

EFFORT_KINDS = frozenset({"evidence", "build"})
# ADR-0012: what counts as a source differs by kind of effort.
SOURCE_KINDS: Mapping[str, frozenset[str]] = {
    "evidence": frozenset({"peer-reviewed", "preprint", "guideline", "reference", "media"}),
    "build": frozenset(
        {"peer-reviewed", "standard", "regulation", "official-docs", "vendor", "community", "media"}
    ),
}
# ADR-0025: the steps a reader sees, in order, then "answered".
STEPS = ("define", "research", "verify", "decide", "answered")
RETRACTION_STATES = frozenset({"none found", "retracted", "expression of concern", "corrected"})
DECISION_STATES = frozenset({"decided", "open", "superseded"})
SOURCE_FIELDS = (
    "link",
    "kind",
    "design",
    "rating",
    "retraction",
    "checked",
    "funding",
    "conflicts",
)
REQUIRED_PAGES = (
    "index.md",
    "definition.md",
    "ahead.md",
    "glossary.md",
    "sources/index.md",
    "decisions/index.md",
)
BUILD_PAGES = ("sector.md", "security.md")  # ADR-0012, ADR-0014

_LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
_FRONT = re.compile(r"\A---\n(.*?)\n---\n?", re.DOTALL)


@dataclass(frozen=True)
class Page:
    path: str  # relative to the docs directory, with forward slashes
    meta: Mapping[str, Json]
    body: str


@dataclass(frozen=True)
class Problem:
    path: str
    message: str

    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


def split_front_matter(text: str) -> tuple[Mapping[str, Json], str]:
    """The page's YAML front matter and its body. Malformed front matter reads as empty."""
    m = _FRONT.match(text)
    if not m:
        return {}, text
    try:
        loaded: Json = yaml.safe_load(m.group(1))
    except yaml.YAMLError:
        return {"__invalid__": True}, text[m.end() :]
    return obj(loaded), text[m.end() :]


def as_date(x: Json) -> date | None:
    if isinstance(x, date):
        return x
    if isinstance(x, str):
        try:
            return date.fromisoformat(x.strip())
        except ValueError:
            return None
    return None


def _value(x: Json) -> str | None:
    """A front matter value as text, or None if missing or empty."""
    if isinstance(x, bool) or x is None:
        return None
    if isinstance(x, (str, int, float, date)):
        s = str(x).strip()
        return s or None
    return None


def links(page: Page) -> list[str]:
    """Every local page a page links to, resolved to a docs-relative path, anchors dropped."""
    found: list[str] = []
    for target in _LINK.findall(page.body):
        if "://" in target or target.startswith(("#", "mailto:")):
            continue
        path = target.split("#", 1)[0]
        if not path.endswith(".md"):
            continue
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(page.path), path))
        found.append(resolved)
    return found


def is_source_page(path: str) -> bool:
    return path.startswith("sources/") and path != "sources/index.md"


def is_decision_page(path: str) -> bool:
    return path.startswith("decisions/") and path != "decisions/index.md"


def cites_a_source(text_page: Page) -> bool:
    return any(is_source_page(p) for p in links(text_page))


def _is_list(x: Json) -> bool:
    return isinstance(x, list)


def research_settings(config: Mapping[str, Json]) -> Mapping[str, Json]:
    return obj(obj(config.get("extra")).get("research"))


def check_settings(config: Mapping[str, Json], today: date) -> list[Problem]:
    where = "mkdocs.yml (extra.research)"
    r = research_settings(config)
    problems: list[Problem] = []
    if not r:
        return [Problem(where, "missing: the effort's settings")]
    if r.get("kind") not in EFFORT_KINDS:
        problems.append(Problem(where, f"kind must be one of {sorted(EFFORT_KINDS)}"))
    if not _value(r.get("question")):
        problems.append(Problem(where, "question is empty"))
    step = r.get("step")
    if step not in STEPS:
        problems.append(Problem(where, f"step must be one of {list(STEPS)}"))
    elif step != "answered" and not _value(r.get("next")):
        problems.append(Problem(where, "next is empty: say what's being worked on now"))
    reviewed = as_date(r.get("last_reviewed"))
    if reviewed is None:
        problems.append(Problem(where, "last_reviewed must be a date, YYYY-MM-DD"))
    elif reviewed > today:
        problems.append(Problem(where, "last_reviewed is in the future"))
    if not isinstance(r.get("review_banner"), bool):
        problems.append(Problem(where, "review_banner must be true or false"))
    if not isinstance(r.get("stale"), bool):
        problems.append(Problem(where, "stale must be true or false (CI sets it; ADR-0021)"))
    if r.get("notice") is not None and not isinstance(r.get("notice"), str):
        problems.append(Problem(where, "notice must be text, or empty"))
    repo = r.get("repo")
    if repo is not None and repo != "" and not str(repo).startswith("https://"):
        problems.append(Problem(where, "repo must be an https URL, or empty"))
    for key in ("related", "used_for"):
        value = r.get(key)
        if value is not None and not _is_list(value):
            problems.append(Problem(where, f"{key} must be a list"))
        for entry in items(value):
            e = obj(entry)
            url = _value(e.get("url")) or ""
            if not _value(e.get("title")) or not url.startswith("https://"):
                problems.append(Problem(where, f"each {key} entry needs a title and an https url"))
    return problems


def check_source(page: Page, effort_kind: str, today: date) -> list[Problem]:
    s = obj(page.meta.get("source"))
    if not s:
        return [Problem(page.path, "a source page needs `source:` front matter")]
    problems = [
        Problem(page.path, f"source.{f} is missing or empty")
        for f in SOURCE_FIELDS
        if not _value(s.get(f))
    ]
    link = _value(s.get("link"))
    if link and not link.startswith("https://"):
        problems.append(Problem(page.path, "source.link must be an https URL"))
    doi = _value(s.get("doi"))
    if doi and normalize_doi(doi) is None:
        problems.append(Problem(page.path, f"source.doi is not a DOI: {doi}"))
    kind = _value(s.get("kind"))
    allowed = SOURCE_KINDS.get(effort_kind, frozenset())
    if kind and kind not in allowed:
        problems.append(
            Problem(
                page.path,
                f"source.kind {kind!r} isn't one of {sorted(allowed)} for a {effort_kind} effort",
            )
        )
    retraction = _value(s.get("retraction"))
    if retraction and retraction not in RETRACTION_STATES:
        problems.append(
            Problem(page.path, f"source.retraction must be one of {sorted(RETRACTION_STATES)}")
        )
    checked_raw = s.get("checked")
    checked = as_date(checked_raw)
    if _value(checked_raw) and checked is None:
        problems.append(Problem(page.path, "source.checked must be a date, YYYY-MM-DD"))
    elif checked is not None and checked > today:
        problems.append(Problem(page.path, "source.checked is in the future"))
    return problems


def section_lines(page: Page, heading: str) -> list[str] | None:
    """The lines under a `## heading`, up to the next one, or None when the page hasn't got it."""
    lines = page.body.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == f"## {heading}")
    except StopIteration:
        return None
    section: list[str] = []
    for line in lines[start + 1 :]:
        if line.startswith("## "):
            break
        section.append(line)
    return section


def list_items(section: Sequence[str]) -> list[list[str]]:
    """The section's list items, each with the lines that continue it."""
    findings: list[list[str]] = []
    for line in section:
        if line.startswith(("- ", "* ")) or re.match(r"^\d+\. ", line):
            findings.append([line])
        elif findings and line.startswith("  "):
            findings[-1].append(line)
    return findings


def check_answer(index: Page, step: Json) -> list[Problem]:
    """The first page never says two things at once (ADR-0025): a short answer, resting on at
    least one finding, once it's answered, and none before."""
    answer = section_lines(index, "Short answer")
    if step != "answered":
        if answer is None:
            return []
        return [Problem(index.path, f"has a Short answer, but step is {step!r}, not 'answered'")]
    if answer is None or not any(line.strip() and "<" not in line for line in answer):
        return [Problem(index.path, "step is 'answered', but there's no Short answer")]
    if not list_items(section_lines(index, "Findings") or []):
        return [Problem(index.path, "step is 'answered', but there are no findings")]
    return []


def check_findings(index: Page) -> list[Problem]:
    """Every item in the summary's Findings list cites a source page."""
    section = section_lines(index, "Findings")
    if section is None:
        return [Problem(index.path, "no `## Findings` section")]
    problems: list[Problem] = []
    for item in list_items(section):
        finding = Page(index.path, {}, "\n".join(item))
        if not cites_a_source(finding):
            first = item[0].strip()[:60]
            problems.append(Problem(index.path, f"finding cites no source page: {first!r}"))
    return problems


def check_decision(page: Page) -> list[Problem]:
    problems: list[Problem] = []
    status = _value(obj(page.meta.get("decision")).get("status"))
    if status not in DECISION_STATES:
        problems.append(
            Problem(page.path, f"decision.status must be one of {sorted(DECISION_STATES)}")
        )
    if not cites_a_source(page):
        problems.append(Problem(page.path, "a decision must link at least one source page"))
    return problems


def check_site(config: Mapping[str, Json], pages: Sequence[Page], today: date) -> list[Problem]:
    """Every invariant, over the whole site."""
    problems = check_settings(config, today)
    effort_kind = _value(research_settings(config).get("kind")) or ""
    paths = {p.path for p in pages}
    required = REQUIRED_PAGES + (BUILD_PAGES if effort_kind == "build" else ())
    problems += [
        Problem(path, "required page is missing") for path in required if path not in paths
    ]

    cited_by: dict[str, set[str]] = {}
    for page in pages:
        if page.meta.get("__invalid__"):
            problems.append(Problem(page.path, "front matter is not valid YAML"))
        for target in links(page):
            cited_by.setdefault(target, set()).add(page.path)
        if is_source_page(page.path):
            problems += check_source(page, effort_kind, today)
        elif is_decision_page(page.path):
            problems += check_decision(page)
        elif page.path == "index.md":
            problems += check_findings(page)
            problems += check_answer(page, research_settings(config).get("step"))

    for page in pages:
        # The sources list and the page itself don't count as citing it.
        citers = cited_by.get(page.path, set()) - {page.path, "sources/index.md"}
        if is_source_page(page.path) and not citers:
            problems.append(Problem(page.path, "no page cites this source"))
    return sorted(problems, key=lambda p: (p.path, p.message))


def source_dois(pages: Sequence[Page]) -> list[tuple[str, str, str]]:
    """(page path, DOI, the retraction state the page claims) for every source with a DOI."""
    out: list[tuple[str, str, str]] = []
    for page in pages:
        if not is_source_page(page.path):
            continue
        s = obj(page.meta.get("source"))
        doi_raw = _value(s.get("doi"))
        doi = normalize_doi(doi_raw) if doi_raw else None
        if doi:
            out.append((page.path, doi, _value(s.get("retraction")) or ""))
    return out


def research_json(config: Mapping[str, Json], pages: Sequence[Page]) -> dict[str, Json]:
    """The machine-readable summary cycle-in reads. Generated from the pages, so it can't drift
    from them. Its shape is provisional until worked out with cycle-in."""
    r = research_settings(config)
    reviewed = as_date(r.get("last_reviewed"))
    sources: list[Json] = []
    decisions: list[Json] = []
    for page in sorted(pages, key=lambda p: p.path):
        if is_source_page(page.path):
            s = obj(page.meta.get("source"))
            entry: dict[str, Json] = {"page": page.path, "title": _value(page.meta.get("title"))}
            for key in ("link", "doi", "kind", "design", "rating", "retraction", "checked"):
                entry[key] = _value(s.get(key))
            sources.append(entry)
        elif is_decision_page(page.path):
            d = obj(page.meta.get("decision"))
            heading = next(
                (ln[2:].strip() for ln in page.body.splitlines() if ln.startswith("# ")), None
            )
            decisions.append(
                {
                    "page": page.path,
                    "title": heading,
                    "status": _value(d.get("status")),
                    "date": _value(d.get("date")),
                }
            )
    return {
        "schema": "research-kit/research.json/0",
        "site": _value(config.get("site_url")),
        "title": _value(config.get("site_name")),
        "kind": _value(r.get("kind")),
        "question": _value(r.get("question")),
        "step": _value(r.get("step")),
        "last_reviewed": reviewed.isoformat() if reviewed else None,
        "related": [dict(obj(e)) for e in items(r.get("related"))],
        "used_for": [dict(obj(e)) for e in items(r.get("used_for"))],
        "sources": sources,
        "decisions": decisions,
    }
