"""Merging records of the same paper from several indexes. Pure (ADR-0002).

The invariants, each property-tested in tests/test_merge_properties.py:
- no DOI is lost, and each DOI ends up in exactly one record;
- de-duplication is idempotent;
- a retraction reported by any source survives;
- the result doesn't depend on the order the indexes answered in.

Field choices are deterministic (max, min, longest), so `combine` is commutative and
associative and the last invariant holds.
"""

from collections.abc import Iterable, Sequence

from research_kit.core.model import Record


def _pick_str(a: str | None, b: str | None) -> str | None:
    """The longer of two optional strings; ties go to the alphabetically first."""
    options = [s for s in (a, b) if s]
    if not options:
        return None
    return min(options, key=lambda s: (-len(s), s))


def _pick_min(a: int | None, b: int | None) -> int | None:
    return b if a is None else a if b is None else min(a, b)


def _pick_max(a: int | None, b: int | None) -> int | None:
    return b if a is None else a if b is None else max(a, b)


def combine(a: Record, b: Record) -> Record:
    """One record holding everything two records of the same paper say."""
    return Record(
        doi=a.doi or b.doi,
        title=_pick_str(a.title, b.title) or "",
        year=_pick_min(a.year, b.year),
        venue=_pick_str(a.venue, b.venue),
        authors=min((a.authors, b.authors), key=lambda t: (-len(t), t)),
        designs=a.designs | b.designs,
        retracted=a.retracted or b.retracted,
        notices=a.notices | b.notices,
        cited_by=_pick_max(a.cited_by, b.cited_by),
        oa_url=_pick_str(a.oa_url, b.oa_url),
        ids=a.ids | b.ids,
        found_in=a.found_in | b.found_in,
        venue_flags=a.venue_flags | b.venue_flags,
        funders=a.funders | b.funders,
    )


def dedupe(records: Iterable[Record]) -> list[Record]:
    """Merge records of the same paper.

    Two records are the same paper if they share a DOI. A record without a DOI joins the
    record that shares one of its other identifiers (PMID, OpenAlex id), if exactly one does;
    otherwise it stays on its own. Records with different DOIs are never merged, even if an
    index wrongly gave them the same PMID.
    """
    by_doi: dict[str, Record] = {}
    loose: list[Record] = []
    for r in records:
        if r.doi is None:
            loose.append(r)
        else:
            by_doi[r.doi] = combine(by_doi[r.doi], r) if r.doi in by_doi else r

    # DOI-less records: first merge them with each other by shared identifier, so the result
    # doesn't depend on order, then attach each group to a DOI record if exactly one matches.
    groups: list[Record] = []
    for r in loose:
        overlapping = [g for g in groups if g.ids & r.ids]
        rest = [g for g in groups if not g.ids & r.ids]
        merged = r
        for g in overlapping:
            merged = combine(merged, g)
        groups = [*rest, merged]

    unattached: list[Record] = []
    for g in groups:
        matches = [doi for doi, rec in by_doi.items() if rec.ids & g.ids]
        if len(matches) == 1:
            by_doi[matches[0]] = combine(by_doi[matches[0]], g)
        else:
            unattached.append(g)

    return [by_doi[d] for d in sorted(by_doi)] + sorted(unattached, key=_loose_key)


def _loose_key(r: Record) -> tuple[object, ...]:
    """Every field, in a canonical order, so records with no identifiers at all still sort the
    same way whatever order they arrived in. Sets are sorted: their own order isn't stable."""
    return (
        sorted(r.ids),
        r.title,
        r.year or 0,
        r.venue or "",
        r.authors,
        sorted(d.value for d in r.designs),
        r.retracted,
        sorted(n.sort_key() for n in r.notices),
        r.cited_by or 0,
        r.oa_url or "",
        sorted(r.found_in),
        sorted(r.venue_flags),
        sorted(r.funders),
    )


def rank(records: Sequence[Record]) -> list[Record]:
    """Strongest design first, then most cited. Retracted papers stay in, flagged, at the end:
    hiding them would hide that the claim was once made."""

    def key(r: Record) -> tuple[bool, int, int, str]:
        design = r.strongest_design
        return (r.retracted, design.value if design else 99, -(r.cited_by or 0), r.doi or "")

    return sorted(records, key=key)
