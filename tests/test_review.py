"""The six-month review (ADR-0021): when it's due, and the mkdocs.yml edits."""

import io
import shutil
from argparse import Namespace
from collections.abc import Mapping
from datetime import date, timedelta
from pathlib import Path

import yaml
from hypothesis import given
from hypothesis import strategies as st

from research_kit.cli import review_command
from research_kit.core.parse import Json, obj
from research_kit.core.review import add_months, mark_reviewed, stamp, status
from research_kit.core.topic import derive_repo_url

ROOT = Path(__file__).parent.parent
MKDOCS = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
dates = st.dates(min_value=date(1900, 1, 1), max_value=date(2900, 12, 31))


def research(text: str) -> Mapping[str, Json]:
    return obj(obj(obj(yaml.safe_load(text)).get("extra")).get("research"))


@given(dates, st.integers(0, 120))
def test_add_months_lands_in_the_right_month_on_the_same_or_last_day(d: date, n: int) -> None:
    out = add_months(d, n)
    assert (out.year * 12 + out.month) - (d.year * 12 + d.month) == n
    assert out.day == d.day or (out.day < d.day and (out + timedelta(days=1)).day == 1)


@given(dates, dates)
def test_add_months_keeps_order(a: date, b: date) -> None:
    lo, hi = sorted((a, b))
    assert add_months(lo, 6) <= add_months(hi, 6)


def test_month_ends_clamp() -> None:
    assert add_months(date(2026, 8, 31), 6) == date(2027, 2, 28)
    assert add_months(date(2027, 8, 31), 6) == date(2028, 2, 29)


@given(dates, st.integers(0, 2000))
def test_stale_exactly_from_the_due_date(last: date, days: int) -> None:
    today = last + timedelta(days=days)
    s = status(last, today)
    assert s.stale == (today >= s.due)
    assert s.days_since == days
    assert not status(last, s.due - timedelta(days=1)).stale
    assert status(last, s.due).stale


@given(st.booleans())
def test_stamp_sets_only_stale(stale: bool) -> None:
    out = stamp(MKDOCS, stale)
    assert research(out)["stale"] is stale
    changed = [a for a, b in zip(MKDOCS.splitlines(), out.splitlines(), strict=True) if a != b]
    assert all(line.strip().startswith("stale:") for line in changed)
    assert stamp(out, stale) == out


@given(dates)
def test_mark_reviewed_moves_the_date_and_clears_stale(today: date) -> None:
    out = mark_reviewed(stamp(MKDOCS, True), today)
    r = research(out)
    assert r["last_reviewed"] == today.isoformat()
    assert r["stale"] is False


def test_repo_url_from_a_pages_address() -> None:
    assert (
        derive_repo_url("https://ann.github.io/research-x/") == "https://github.com/ann/research-x"
    )
    assert derive_repo_url("https://research.example.org/") == ""
    assert derive_repo_url("https://ann.github.io/") == ""


def run_review(root: Path, action: str, today: date, env: dict[str, str]) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    code = review_command(Namespace(root=str(root), action=action), out, err, env, today)
    return code, out.getvalue() + err.getvalue()


def test_review_commands(tmp_path: Path) -> None:
    shutil.copy(ROOT / "mkdocs.yml", tmp_path / "mkdocs.yml")
    gh_out = tmp_path / "github_output"
    last = date.fromisoformat(str(research(MKDOCS)["last_reviewed"]))
    later = add_months(last, 7)

    code, text = run_review(tmp_path, "status", later, {"GITHUB_OUTPUT": str(gh_out)})
    assert code == 0
    assert "due now" in text
    assert "stale=true" in gh_out.read_text(encoding="utf-8")

    assert run_review(tmp_path, "stamp", later, {})[0] == 0
    assert research((tmp_path / "mkdocs.yml").read_text(encoding="utf-8"))["stale"] is True

    code, text = run_review(tmp_path, "done", later, {})
    assert code == 0
    assert later.isoformat() in text
    r = research((tmp_path / "mkdocs.yml").read_text(encoding="utf-8"))
    assert r["stale"] is False
    assert r["last_reviewed"] == later.isoformat()
    code, text = run_review(tmp_path, "status", later, {})
    assert "not due yet" in text


def test_review_without_mkdocs_is_an_error(tmp_path: Path) -> None:
    code, text = run_review(tmp_path, "status", date(2026, 12, 15), {})
    assert code == 2
    assert "error" in text
