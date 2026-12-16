"""When a research site is due for review, and the two mkdocs.yml edits that follow. Pure.

The review banner shows only on a stale site (ADR-0021). Zensical's templates can't read today's
date (ADR-0020), so CI decides at build time: `research-kit review stamp` writes
`extra.research.stale` into its throwaway checkout, and a weekly scheduled build keeps that
current without anyone pushing. Finishing a review is `research-kit review done`, which moves
`last_reviewed` to today.
"""

import calendar
from dataclasses import dataclass
from datetime import date

from research_kit.core.topic import set_value

REVIEW_MONTHS = 6


def add_months(d: date, months: int) -> date:
    """The same day `months` later, or the month's last day if it has no such day
    (31 August + 6 months is 28 or 29 February)."""
    total = d.year * 12 + (d.month - 1) + months
    year, month = divmod(total, 12)
    month += 1
    return date(year, month, min(d.day, calendar.monthrange(year, month)[1]))


@dataclass(frozen=True)
class ReviewStatus:
    last_reviewed: date
    due: date
    stale: bool
    days_since: int


def status(last_reviewed: date, today: date, months: int = REVIEW_MONTHS) -> ReviewStatus:
    due = add_months(last_reviewed, months)
    return ReviewStatus(last_reviewed, due, today >= due, (today - last_reviewed).days)


def stamp(mkdocs_text: str, stale: bool) -> str:
    """mkdocs.yml with `stale:` set. Run by CI on its checkout before the build; never
    committed."""
    return set_value(mkdocs_text, "stale", "true" if stale else "false")


def mark_reviewed(mkdocs_text: str, today: date) -> str:
    """mkdocs.yml after a review: reviewed today, so not stale."""
    out = set_value(mkdocs_text, "last_reviewed", f'"{today.isoformat()}"')
    return stamp(out, False)
