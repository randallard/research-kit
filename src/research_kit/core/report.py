"""Showing records to the person, as text or JSON. Pure (ADR-0002).

The wording follows ADR-0017 (uncertainty stated plainly): a design is "tagged as", because
the index assigned it; a paper with no retraction notice is "none found", not "not retracted".
"""

from research_kit.core.model import Record


def doi_url(doi: str) -> str:
    return f"https://doi.org/{doi}"


def link(r: Record) -> str | None:
    if r.doi:
        return doi_url(r.doi)
    pmid = next((v for k, v in sorted(r.ids) if k == "pmid"), None)
    return f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else None


def retraction_line(r: Record) -> str:
    if not r.notices:
        return "RETRACTED" if r.retracted else "none found"
    parts: list[str] = []
    for n in sorted(r.notices, key=lambda n: n.sort_key()):
        where = f" ({doi_url(n.notice_doi)})" if n.notice_doi else ""
        parts.append(f"{n.kind.value}{where}, per {n.reported_by}")
    return ("RETRACTED: " if r.retracted else "") + "; ".join(parts)


def design_line(r: Record) -> str:
    if not r.designs:
        return "not tagged"
    labels = ", ".join(d.label for d in sorted(r.designs, key=lambda d: d.value))
    return f"tagged as {labels}"


def to_dict(r: Record) -> dict[str, object]:
    return {
        "doi": r.doi,
        "link": link(r),
        "title": r.title,
        "year": r.year,
        "venue": r.venue,
        "authors": list(r.authors),
        "designs": [d.label for d in sorted(r.designs, key=lambda d: d.value)],
        "retracted": r.retracted,
        "notices": [
            {"kind": n.kind.value, "notice_doi": n.notice_doi, "reported_by": n.reported_by}
            for n in sorted(r.notices, key=lambda n: n.sort_key())
        ],
        "cited_by": r.cited_by,
        "open_access_url": r.oa_url,
        "ids": {k: v for k, v in sorted(r.ids)},
        "found_in": sorted(r.found_in),
        "venue_flags": sorted(r.venue_flags),
        "funders": sorted(r.funders),
    }


def _authors(r: Record) -> str:
    if not r.authors:
        return "authors unknown"
    return ", ".join(r.authors[:3]) + (" et al." if len(r.authors) > 3 else "")


def summary_lines(index: int, r: Record) -> list[str]:
    """A few lines for one search result."""
    head = f"{index}. {'[RETRACTED] ' if r.retracted else ''}{r.title}"
    meta = " · ".join(
        s
        for s in (
            str(r.year) if r.year else None,
            r.venue,
            design_line(r),
            f"cited by {r.cited_by}" if r.cited_by is not None else None,
        )
        if s
    )
    lines = [head, f"   {meta}", f"   {link(r) or 'no link'}"]
    if r.venue_flags:
        lines.append(f"   venue: {', '.join(sorted(r.venue_flags))}")
    return lines


_EXISTS = "yes, the DOI resolves in Crossref"
_NOT_VERIFIED = "NOT VERIFIED: Crossref has no record of this DOI"


def detail_lines(r: Record, verified: bool) -> list[str]:
    """Everything known about one paper, for the `paper` command."""
    lines = [
        r.title,
        f"  link:        {link(r) or 'none'}",
        f"  exists:      {_EXISTS if verified else _NOT_VERIFIED}",
        f"  authors:     {_authors(r)}",
        f"  year:        {r.year or 'unknown'}",
        f"  venue:       {r.venue or 'unknown'}",
        f"  design:      {design_line(r)}",
        f"  retraction:  {retraction_line(r)}",
        f"  cited by:    {r.cited_by if r.cited_by is not None else 'unknown'}",
        f"  open access: {r.oa_url or 'none found'}",
        f"  funders:     {', '.join(sorted(r.funders)) or 'none listed (check the paper)'}",
    ]
    if r.venue_flags:
        lines.append(f"  venue flags: {', '.join(sorted(r.venue_flags))}")
    lines.append(f"  found in:    {', '.join(sorted(r.found_in))}")
    return lines
