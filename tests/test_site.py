"""The site's invariants (ADR-0011): the checker, the export, and the skeleton itself."""

import io
import json
from collections.abc import Mapping
from datetime import date
from pathlib import Path

from hypothesis import given
from hypothesis import strategies as st

from research_kit.cli import main
from research_kit.config import Settings
from research_kit.core.parse import Json
from research_kit.core.site import Page, check_site, research_json, split_front_matter
from research_kit.site_files import load_config, load_pages

from .conftest import ReplayTransport

ROOT = Path(__file__).parent.parent
TODAY = date(2026, 12, 15)

RESEARCH: dict[str, Json] = {
    "kind": "evidence",
    "question": "Does it work?",
    "step": "answered",
    "next": "",
    "last_reviewed": "2026-12-01",
    "review_banner": True,
    "stale": False,
}
CONFIG: Mapping[str, Json] = {"site_name": "Research: test", "extra": {"research": RESEARCH}}
SOURCE: dict[str, Json] = {
    "link": "https://doi.org/10.1000/a",
    "doi": "10.1000/a",
    "kind": "peer-reviewed",
    "design": "randomised controlled trial",
    "rating": "PEDro 7/10",
    "retraction": "none found",
    "checked": date(2026, 12, 1),
    "funding": "not stated",
    "conflicts": "none declared",
}
SOURCE_META: Mapping[str, Json] = {"title": "A paper", "source": SOURCE}


def site(
    *,
    findings: str = "- It works ([A](sources/a.md)).",
    source_meta: Mapping[str, Json] = SOURCE_META,
    extra_pages: tuple[Page, ...] = (),
    config: Mapping[str, Json] = CONFIG,
) -> list[str]:
    pages = [
        Page(
            "index.md",
            {},
            f"# T\n\n## Short answer\n\nYes.\n\n## Findings\n\n{findings}\n\n## Decisions\n",
        ),
        Page("definition.md", {}, "# D"),
        Page("ahead.md", {}, "# A"),
        Page("glossary.md", {}, "# G"),
        Page("sources/index.md", {}, "- [A](a.md)"),
        Page("sources/a.md", source_meta, "# A paper"),
        Page("decisions/index.md", {}, "# Decisions"),
        *extra_pages,
    ]
    return [str(p) for p in check_site(config, pages, TODAY)]


def test_a_complete_site_passes() -> None:
    assert site() == []


def test_this_repos_site_passes() -> None:
    """research-kit's example, or a topic repo's own research: either must pass, today."""
    config = load_config(ROOT)
    assert [str(p) for p in check_site(config, load_pages(ROOT, config), date.today())] == []


def test_a_finding_without_a_source_fails() -> None:
    problems = site(findings="- It works ([A](sources/a.md)).\n- It is cheap, trust me.")
    assert problems == ["index.md: finding cites no source page: '- It is cheap, trust me.'"]


def test_a_finding_continued_on_the_next_line_still_counts() -> None:
    assert site(findings="- It works, as a trial\n  showed ([A](sources/a.md)).") == []


def test_the_first_page_never_says_two_things_at_once() -> None:
    def at(step: str, now: str) -> Mapping[str, Json]:
        return {"extra": {"research": {**RESEARCH, "step": step, "next": now}}}

    assert any("has a Short answer" in p for p in site(config=at("verify", "Next: check them.")))
    assert any("next is empty" in p for p in site(config=at("define", "")))
    assert any("step must be one of" in p for p in site(config=at("done", "")))
    assert any("there are no findings" in p for p in site(findings="None yet."))


def test_every_missing_source_field_is_named() -> None:
    source = dict(SOURCE)
    del source["funding"]
    source["rating"] = ""
    problems = site(source_meta={"source": source})
    assert "sources/a.md: source.funding is missing or empty" in problems
    assert "sources/a.md: source.rating is missing or empty" in problems


def test_bad_source_values() -> None:
    source: dict[str, Json] = {
        **SOURCE,
        "link": "http://example.org",
        "doi": "not-a-doi",
        "kind": "blog",
        "retraction": "maybe",
        "checked": "2027-01-01",
    }
    problems = " ".join(site(source_meta={"source": source}))
    for expected in ("https URL", "not a DOI", "'blog'", "retraction must be", "in the future"):
        assert expected in problems


def test_an_uncited_source_fails_even_if_it_links_itself() -> None:
    orphan = Page("sources/b.md", SOURCE_META, "# B, see [this page](b.md)")
    assert site(extra_pages=(orphan,)) == ["sources/b.md: no page cites this source"]


def test_a_decision_needs_status_and_evidence() -> None:
    bare = Page("decisions/0001-x.md", {"decision": {"status": "maybe"}}, "# 0001")
    problems = site(extra_pages=(bare,))
    assert any("decision.status" in p for p in problems)
    assert any("at least one source" in p for p in problems)


def test_a_build_effort_needs_sector_and_security_pages() -> None:
    research: dict[str, Json] = {**RESEARCH, "kind": "build"}
    problems = site(config={**CONFIG, "extra": {"research": research}})
    assert "security.md: required page is missing" in problems
    assert "sector.md: required page is missing" in problems


def test_settings_are_checked() -> None:
    research = {
        "kind": "opinion",
        "question": "",
        "last_reviewed": "soon",
        "related": "x",
        "notice": ["not", "text"],
    }
    problems = " ".join(site(config={"extra": {"research": research}}))
    for expected in (
        "kind must be",
        "question is empty",
        "last_reviewed",
        "review_banner",
        "stale",
        "notice",
        "list",
    ):
        assert expected in problems


def test_front_matter() -> None:
    meta, body = split_front_matter("---\na: 1\n---\n# Title\n")
    assert meta == {"a": 1}
    assert body == "# Title\n"
    bad, _ = split_front_matter("---\na: [\n---\nx")
    assert bad.get("__invalid__") is True
    assert split_front_matter("no front matter") == ({}, "no front matter")


json_values = st.recursive(
    st.none() | st.booleans() | st.integers() | st.text(max_size=20) | st.dates(),
    lambda inner: (
        st.lists(inner, max_size=3) | st.dictionaries(st.text(max_size=8), inner, max_size=3)
    ),
    max_leaves=15,
)


@given(json_values, json_values, st.text(max_size=200))
def test_the_checker_never_crashes(config: Json, meta: Json, body: str) -> None:
    from research_kit.core.parse import obj

    pages = [Page("index.md", {}, body), Page("sources/x.md", obj(meta), body)]
    check_site(obj(config), pages, TODAY)
    exported = research_json(obj(config), pages)
    json.dumps(exported, default=str)


@given(st.text(max_size=300))
def test_front_matter_parsing_never_crashes(text: str) -> None:
    split_front_matter(text)


def test_online_check_catches_an_unmarked_retraction(tmp_path: Path) -> None:
    (tmp_path / "research" / "sources").mkdir(parents=True)
    (tmp_path / "mkdocs.yml").write_text("docs_dir: research\n", encoding="utf-8")
    page = (
        "---\nsource:\n  doi: 10.1016/S0140-6736(97)11096-0\n  retraction: none found\n---\n# W\n"
    )
    (tmp_path / "research" / "sources" / "w.md").write_text(page, encoding="utf-8")
    quoted = "10.1016/s0140-6736%2897%2911096-0"
    transport = ReplayTransport({f"/works/{quoted}": "cr_retracted.json"})
    out, err = io.StringIO(), io.StringIO()
    code = main(
        ["check", "--online", "--root", str(tmp_path)],
        transport=transport,
        settings=Settings(),
        out=out,
        err=err,
    )
    assert code == 1
    assert "RETRACTED, but the page says 'none found'" in err.getvalue()


def test_export_writes_research_json(tmp_path: Path) -> None:
    target = tmp_path / "research.json"
    code = main(["export", "--root", str(ROOT), "--out", str(target)], out=io.StringIO())
    data = json.loads(target.read_text(encoding="utf-8"))
    assert code == 0
    assert data["schema"] == "research-kit/research.json/0"
    # Holds in research-kit (one example source) and in a fresh topic repo (none yet).
    assert all(s["link"] for s in data["sources"])
