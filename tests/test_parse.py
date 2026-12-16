"""The parsers, on recorded responses and on malformed input."""

from hypothesis import given
from hypothesis import strategies as st

from research_kit.core import parse
from research_kit.core.model import Design, NoticeKind

from .conftest import fixture

json_values = st.recursive(
    st.none() | st.booleans() | st.integers() | st.floats(allow_nan=False) | st.text(),
    lambda inner: (
        st.lists(inner, max_size=4) | st.dictionaries(st.text(max_size=12), inner, max_size=4)
    ),
    max_leaves=20,
)


@given(json_values)
def test_parsers_never_crash_on_malformed_json(value: object) -> None:
    parse.openalex_work(value)
    parse.openalex_search(value)
    parse.pubmed_ids(value)
    parse.pubmed_summaries(value)
    parse.crossref_work(value)


def test_openalex_work() -> None:
    r = parse.openalex_work(fixture("oa_work.json"))
    assert r is not None
    assert r.doi == "10.1136/bjsports-2018-099878"
    assert Design.SYSTEMATIC_REVIEW in r.designs
    assert not r.retracted
    assert ("pmid", "30826805") in r.ids
    assert r.oa_url
    assert r.oa_url.startswith("https://")


def test_openalex_search() -> None:
    rs = parse.openalex_search(fixture("oa_search.json"))
    assert len(rs) == 3
    assert all(r.doi and r.found_in == {"OpenAlex"} for r in rs)


def test_openalex_flags_a_retraction() -> None:
    r = parse.openalex_work(fixture("oa_retracted.json"))
    assert r is not None
    assert r.retracted


def test_crossref_work_and_funders() -> None:
    r = parse.crossref_work(fixture("cr_work.json"))
    assert r is not None
    assert r.doi == "10.1136/bjsports-2018-099878"
    assert r.year == 2019  # issued: first published online
    assert "National Health and Medical Research Council" in r.funders
    assert not r.notices


def test_crossref_carries_retraction_watch_notices() -> None:
    r = parse.crossref_work(fixture("cr_retracted.json"))
    assert r is not None
    assert r.retracted
    kinds = {n.kind for n in r.notices}
    assert kinds == {NoticeKind.RETRACTION, NoticeKind.CORRECTION}
    assert all("retraction-watch" in n.reported_by for n in r.notices)


def test_pubmed() -> None:
    ids = parse.pubmed_ids(fixture("pm_search.json"))
    assert len(ids) == 3
    assert all(i.isdigit() for i in ids)
    rs = parse.pubmed_summaries(fixture("pm_summary.json"))
    assert [("pmid", i) in r.ids for r, i in zip(rs, ids, strict=True)] == [True] * 3
    assert all(r.found_in == {"PubMed"} for r in rs)
