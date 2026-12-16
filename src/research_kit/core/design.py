"""Mapping the indexes' own labels to study designs. Pure (ADR-0002).

PubMed tags papers with publication types; OpenAlex tags them with study designs. Both are
labels the index assigned, sometimes by machine, so they are reported as tags, not verified
facts. An unknown label maps to nothing rather than to a guess.
"""

from collections.abc import Iterable

from research_kit.core.model import Design

_BY_LABEL: dict[str, Design] = {
    # PubMed publication types
    "meta-analysis": Design.META_ANALYSIS,
    "systematic review": Design.SYSTEMATIC_REVIEW,
    "randomized controlled trial": Design.RANDOMIZED_TRIAL,
    "controlled clinical trial": Design.CONTROLLED_TRIAL,
    "clinical trial": Design.CONTROLLED_TRIAL,
    "observational study": Design.COHORT,
    "case reports": Design.CASE_REPORT,
    "practice guideline": Design.GUIDELINE,
    "guideline": Design.GUIDELINE,
    "review": Design.NARRATIVE_REVIEW,
    "editorial": Design.OPINION,
    "comment": Design.OPINION,
    "letter": Design.OPINION,
    # OpenAlex study designs (display names)
    "randomised controlled trial": Design.RANDOMIZED_TRIAL,
    "cohort study": Design.COHORT,
    "case-control study": Design.CASE_CONTROL,
    "case control study": Design.CASE_CONTROL,
    "cross-sectional study": Design.CROSS_SECTIONAL,
    "case report": Design.CASE_REPORT,
    "case series": Design.CASE_REPORT,
    "narrative review": Design.NARRATIVE_REVIEW,
}


def designs_from_labels(labels: Iterable[str]) -> frozenset[Design]:
    """The designs named by these labels. Unknown labels are ignored."""
    found: set[Design] = set()
    for label in labels:
        design = _BY_LABEL.get(label.strip().lower())
        if design is not None:
            found.add(design)
    return frozenset(found)
