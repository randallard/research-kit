"""Property tests for the merge invariants (ADR-0002, ADR-0011)."""

import random

from hypothesis import given
from hypothesis import strategies as st

from research_kit.core.merge import combine, dedupe, rank
from research_kit.core.model import Design, Notice, NoticeKind, Record

dois = st.sampled_from(["10.1000/a", "10.1000/b", "10.1000/c", None])
ids = st.frozensets(
    st.tuples(st.sampled_from(["pmid", "openalex"]), st.sampled_from(["1", "2", "3"])), max_size=2
)
optional_text = st.one_of(st.none(), st.sampled_from(["x", "yy", "Venue", "zz"]))

records = st.builds(
    Record,
    doi=dois,
    title=st.sampled_from(["A title", "Another title", "T"]),
    year=st.one_of(st.none(), st.integers(1950, 2026)),
    venue=optional_text,
    authors=st.lists(st.sampled_from(["Ann", "Bo", "Cy"]), max_size=3).map(tuple),
    designs=st.frozensets(st.sampled_from(list(Design)), max_size=2),
    retracted=st.booleans(),
    notices=st.frozensets(
        st.builds(
            Notice,
            st.sampled_from(list(NoticeKind)),
            st.none(),
            st.sampled_from(["OpenAlex", "PubMed"]),
        ),
        max_size=2,
    ),
    cited_by=st.one_of(st.none(), st.integers(0, 1000)),
    oa_url=optional_text,
    ids=ids,
    found_in=st.frozensets(st.sampled_from(["OpenAlex", "PubMed", "Crossref"]), max_size=2),
)
record_lists = st.lists(records, max_size=12)


def _dois(rs: list[Record]) -> list[str]:
    return [r.doi for r in rs if r.doi is not None]


@given(record_lists)
def test_no_doi_is_lost_and_each_appears_once(rs: list[Record]) -> None:
    out = dedupe(rs)
    assert sorted(set(_dois(rs))) == sorted(_dois(out))


@given(record_lists)
def test_dedupe_is_idempotent(rs: list[Record]) -> None:
    once = dedupe(rs)
    assert dedupe(once) == once


@given(record_lists)
def test_a_retraction_from_any_source_survives(rs: list[Record]) -> None:
    out = dedupe(rs)
    for doi in {r.doi for r in rs if r.retracted and r.doi}:
        assert next(r for r in out if r.doi == doi).retracted
    if any(r.retracted for r in rs):
        assert any(r.retracted for r in out)


@given(record_lists, st.randoms(use_true_random=False))
def test_order_of_answers_does_not_matter(rs: list[Record], rnd: random.Random) -> None:
    shuffled = list(rs)
    rnd.shuffle(shuffled)
    assert dedupe(shuffled) == dedupe(rs)


@given(records, records)
def test_combine_is_commutative(a: Record, b: Record) -> None:
    if a.doi == b.doi:
        assert combine(a, b) == combine(b, a)


@given(records, records, records)
def test_combine_is_associative(a: Record, b: Record, c: Record) -> None:
    if a.doi == b.doi == c.doi:
        assert combine(combine(a, b), c) == combine(a, combine(b, c))


@given(record_lists)
def test_rank_keeps_every_record_and_puts_retractions_last(rs: list[Record]) -> None:
    out = dedupe(rs)
    ranked = rank(out)
    assert sorted(map(repr, ranked)) == sorted(map(repr, out))
    flags = [r.retracted for r in ranked]
    assert flags == sorted(flags)
