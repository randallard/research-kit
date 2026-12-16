"""The record of one paper, as the core sees it. Pure data (ADR-0002)."""

from dataclasses import dataclass
from enum import Enum


class Design(Enum):
    """A study design, ordered by where it sits in the evidence pyramid (Oxford CEBM).

    The order is for sorting results only. A design is what the indexes tag a paper as; it is
    not a grade of how well that particular study was done (GRADE, RoB 2 and PEDro do that, and
    the person reads them). See ADR-0011's promotion condition: we report, we don't score.
    """

    META_ANALYSIS = 1
    SYSTEMATIC_REVIEW = 2
    RANDOMIZED_TRIAL = 3
    CONTROLLED_TRIAL = 4
    COHORT = 5
    CASE_CONTROL = 6
    CROSS_SECTIONAL = 7
    CASE_REPORT = 8
    GUIDELINE = 9
    NARRATIVE_REVIEW = 10
    OPINION = 11

    @property
    def label(self) -> str:
        return _LABELS[self]


_LABELS = {
    Design.META_ANALYSIS: "meta-analysis",
    Design.SYSTEMATIC_REVIEW: "systematic review",
    Design.RANDOMIZED_TRIAL: "randomised controlled trial",
    Design.CONTROLLED_TRIAL: "controlled trial (not randomised)",
    Design.COHORT: "cohort study",
    Design.CASE_CONTROL: "case-control study",
    Design.CROSS_SECTIONAL: "cross-sectional study",
    Design.CASE_REPORT: "case report or series",
    Design.GUIDELINE: "practice guideline",
    Design.NARRATIVE_REVIEW: "narrative review",
    Design.OPINION: "editorial, comment or letter",
}


class NoticeKind(Enum):
    RETRACTION = "retraction"
    EXPRESSION_OF_CONCERN = "expression of concern"
    CORRECTION = "correction"


@dataclass(frozen=True)
class Notice:
    """An editorial notice attached to a paper, and who reported it."""

    kind: NoticeKind
    notice_doi: str | None
    reported_by: str

    def sort_key(self) -> tuple[str, str, str]:
        return (self.kind.value, self.notice_doi or "", self.reported_by)


@dataclass(frozen=True)
class Record:
    """One paper. Identifiers are sets so records from different indexes can merge.

    `retracted` is true if any source says so; merging never clears it.
    """

    doi: str | None
    title: str
    year: int | None = None
    venue: str | None = None
    authors: tuple[str, ...] = ()
    designs: frozenset[Design] = frozenset()
    retracted: bool = False
    notices: frozenset[Notice] = frozenset()
    cited_by: int | None = None
    oa_url: str | None = None
    ids: frozenset[tuple[str, str]] = frozenset()  # ("pmid", "123"), ("openalex", "W1")
    found_in: frozenset[str] = frozenset()  # which indexes returned it
    venue_flags: frozenset[str] = frozenset()  # e.g. "suspected hijacked journal"
    funders: frozenset[str] = frozenset()

    @property
    def strongest_design(self) -> Design | None:
        return min(self.designs, key=lambda d: d.value) if self.designs else None
