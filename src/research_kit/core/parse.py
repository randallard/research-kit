"""Turning the indexes' JSON into records. Pure (ADR-0002): JSON in, records out.

The JSON is untrusted (ADR-0014). Every field is checked for its type, a missing or malformed
field becomes "unknown" rather than an error, and every string is cleaned.
"""

from collections.abc import Mapping
from typing import cast

from research_kit.core.design import designs_from_labels
from research_kit.core.model import Notice, NoticeKind, Record
from research_kit.core.text import clean_text, normalize_doi

type Json = object


def obj(x: Json) -> Mapping[str, Json]:
    return cast(Mapping[str, Json], x) if isinstance(x, dict) else {}


def items(x: Json) -> list[Json]:
    return cast(list[Json], x) if isinstance(x, list) else []


def text(x: Json) -> str | None:
    if not isinstance(x, str):
        return None
    cleaned = clean_text(x)
    return cleaned or None


def integer(x: Json) -> int | None:
    return x if isinstance(x, int) and not isinstance(x, bool) else None


def _texts(xs: Json) -> list[str]:
    return [t for t in (text(x) for x in items(xs)) if t]


def _ids(pairs: Mapping[str, str | None]) -> frozenset[tuple[str, str]]:
    return frozenset((k, v) for k, v in pairs.items() if v)


# ── OpenAlex ─────────────────────────────────────────────────────────────────────


def _openalex_short_id(url: str | None) -> str | None:
    return url.rsplit("/", 1)[-1] if url else None


def _pmid_from_url(url: str | None) -> str | None:
    if not url:
        return None
    tail = url.rstrip("/").rsplit("/", 1)[-1]
    return tail if tail.isdigit() else None


def openalex_work(work: Json) -> Record | None:
    """A record from one OpenAlex work object, or None if it has no title."""
    w = obj(work)
    title = text(w.get("title")) or text(w.get("display_name"))
    if title is None:
        return None
    ids = obj(w.get("ids"))
    primary = obj(w.get("primary_location"))
    source = obj(primary.get("source"))
    best = obj(w.get("best_oa_location"))
    oa = obj(w.get("open_access"))

    flags: set[str] = set()
    if source.get("is_suspected_hijacked") is True:
        flags.add("suspected hijacked journal")
    if source.get("is_in_doaj") is True:
        flags.add("listed in DOAJ")
    if w.get("is_paratext") is True:
        flags.add("paratext (not a research article)")

    design_labels = [text(obj(d).get("display_name")) or "" for d in items(w.get("study_designs"))]
    authors = tuple(
        a
        for a in (
            text(obj(obj(x).get("author")).get("display_name")) for x in items(w.get("authorships"))
        )
        if a
    )
    funders = frozenset(
        f for f in (text(obj(x).get("display_name")) for x in items(w.get("funders"))) if f
    )
    retracted = w.get("is_retracted") is True
    doi_raw = text(w.get("doi"))
    return Record(
        doi=normalize_doi(doi_raw) if doi_raw else None,
        title=title,
        year=integer(w.get("publication_year")),
        venue=text(source.get("display_name")),
        authors=authors,
        designs=designs_from_labels(design_labels),
        retracted=retracted,
        notices=frozenset({Notice(NoticeKind.RETRACTION, None, "OpenAlex")})
        if retracted
        else frozenset(),
        cited_by=integer(w.get("cited_by_count")),
        oa_url=text(best.get("pdf_url"))
        or text(best.get("landing_page_url"))
        or text(oa.get("oa_url")),
        ids=_ids(
            {
                "openalex": _openalex_short_id(text(w.get("id"))),
                "pmid": _pmid_from_url(text(ids.get("pmid"))),
            }
        ),
        found_in=frozenset({"OpenAlex"}),
        venue_flags=frozenset(flags),
        funders=funders,
    )


def openalex_search(response: Json) -> list[Record]:
    return [r for r in (openalex_work(x) for x in items(obj(response).get("results"))) if r]


# ── PubMed (E-utilities esearch + esummary) ──────────────────────────────────────


def pubmed_ids(esearch: Json) -> list[str]:
    ids = items(obj(obj(esearch).get("esearchresult")).get("idlist"))
    return [i for i in (text(x) for x in ids) if i and i.isdigit()]


def pubmed_summaries(esummary: Json) -> list[Record]:
    result = obj(obj(esummary).get("result"))
    records: list[Record] = []
    for uid in _texts(result.get("uids")):
        s = obj(result.get(uid))
        title = text(s.get("title"))
        if title is None:
            continue
        pubtypes = _texts(s.get("pubtype"))
        doi: str | None = None
        for aid in items(s.get("articleids")):
            a = obj(aid)
            if a.get("idtype") == "doi":
                raw = text(a.get("value"))
                doi = normalize_doi(raw) if raw else None
        year_text = (text(s.get("pubdate")) or "")[:4]
        retracted = "Retracted Publication" in pubtypes
        records.append(
            Record(
                doi=doi,
                title=title,
                year=int(year_text) if year_text.isdigit() else None,
                venue=text(s.get("fulljournalname")) or text(s.get("source")),
                authors=tuple(
                    a for a in (text(obj(x).get("name")) for x in items(s.get("authors"))) if a
                ),
                designs=designs_from_labels(pubtypes),
                retracted=retracted,
                notices=frozenset({Notice(NoticeKind.RETRACTION, None, "PubMed")})
                if retracted
                else frozenset(),
                ids=_ids({"pmid": uid if uid.isdigit() else None}),
                found_in=frozenset({"PubMed"}),
            )
        )
    return records


# ── Crossref ─────────────────────────────────────────────────────────────────────

_NOTICE_KINDS = {
    "retraction": NoticeKind.RETRACTION,
    "removal": NoticeKind.RETRACTION,
    "withdrawal": NoticeKind.RETRACTION,
    "expression_of_concern": NoticeKind.EXPRESSION_OF_CONCERN,
    "expression-of-concern": NoticeKind.EXPRESSION_OF_CONCERN,
    "correction": NoticeKind.CORRECTION,
    "corrigendum": NoticeKind.CORRECTION,
    "erratum": NoticeKind.CORRECTION,
}


def crossref_work(response: Json) -> Record | None:
    """A record from Crossref's /works/{doi} response. Crossref is the check that a DOI exists
    (ADR-0014), and it carries Retraction Watch's notices in `updated-by`."""
    m = obj(obj(response).get("message"))
    titles = _texts(m.get("title"))
    doi_raw = text(m.get("DOI"))
    doi = normalize_doi(doi_raw) if doi_raw else None
    if not titles or doi is None:
        return None
    notices: set[Notice] = set()
    for u in items(m.get("updated-by")):
        update = obj(u)
        kind = _NOTICE_KINDS.get((text(update.get("type")) or "").lower())
        if kind is None:
            continue
        notice_doi_raw = text(update.get("DOI"))
        reporter = text(update.get("source")) or "publisher"
        notices.add(
            Notice(
                kind,
                normalize_doi(notice_doi_raw) if notice_doi_raw else None,
                f"Crossref ({reporter})",
            )
        )
    issued = items(obj(m.get("issued")).get("date-parts"))
    first = items(issued[0]) if issued else []
    year = integer(first[0]) if first else None
    authors = tuple(
        " ".join(p for p in (text(obj(a).get("given")), text(obj(a).get("family"))) if p)
        for a in items(m.get("author"))
    )
    return Record(
        doi=doi,
        title=titles[0],
        year=year,
        venue=(_texts(m.get("container-title")) or [None])[0],
        authors=tuple(a for a in authors if a),
        retracted=any(n.kind is NoticeKind.RETRACTION for n in notices),
        notices=frozenset(notices),
        cited_by=integer(m.get("is-referenced-by-count")),
        found_in=frozenset({"Crossref"}),
        funders=frozenset(
            f for f in (text(obj(x).get("name")) for x in items(m.get("funder"))) if f
        ),
    )
