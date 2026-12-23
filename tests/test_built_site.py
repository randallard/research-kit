"""What a visitor sees, from the built HTML. A template that reads a value the builder doesn't set
drops it without an error, so the strict build alone can't tell (ADR-0025)."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from research_kit.core.topic import set_value

ROOT = Path(__file__).parent.parent
SOURCE = """---
title: "A paper"
source:
  link: https://doi.org/10.1000/a
  authors: Surname A
  year: 2020
  venue: A Journal
  kind: peer-reviewed
  design: systematic review
  rating: not rated yet
  retraction: {retraction}
  checked: 2026-12-05
  funding: not stated
  conflicts: none declared
---

# A paper

## Summary

What it found.
"""


def build(tmp_path: Path, step: str, *, retraction: str = "none found") -> Path:
    for folder in ("research", "snippets", "overrides"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    for key, value in (
        ("step", step),
        ("next", '"Next: read them."'),
        ("last_reviewed", '"2026-12-05"'),
    ):
        config = set_value(config, key, value)
    (tmp_path / "mkdocs.yml").write_text(config, encoding="utf-8")
    (tmp_path / "research" / "index.md").write_text(
        "# Does it work?\n\n## Findings\n\n- Yes ([A](sources/a.md)).\n", encoding="utf-8"
    )
    (tmp_path / "research" / "sources" / "a.md").write_text(
        SOURCE.format(retraction=retraction), encoding="utf-8"
    )
    subprocess.run(  # noqa: S603 - this environment's own zensical, fixed arguments
        [str(Path(sys.executable).parent / "zensical"), "build"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
    )
    return tmp_path / "_site"


def test_until_theres_an_answer_the_first_page_marks_the_step(tmp_path: Path) -> None:
    site = build(tmp_path, "verify")
    first = (site / "index.html").read_text(encoding="utf-8")
    assert "No answer yet" in first
    assert "Next: read them." in first
    assert first.count('aria-current="step"') == 1
    assert '<li aria-current="step">Check each source' in first
    assert "Last reviewed" not in first
    other = (site / "definition" / "index.html").read_text(encoding="utf-8")
    assert "No answer yet" not in other


def test_an_answered_page_says_when_it_was_reviewed(tmp_path: Path) -> None:
    first = (build(tmp_path, "answered") / "index.html").read_text(encoding="utf-8")
    assert "No answer yet" not in first
    assert "Last reviewed 5 December 2026." in first


@pytest.mark.parametrize(
    ("retraction", "says"),
    [
        ("none found", "No notice found, checked 5 December 2026"),
        ("retracted", "Its publisher withdrew it"),
        ("corrected", "Read the corrected version"),
        ("expression of concern", "raised doubts about it"),
    ],
)
def test_a_source_page_says_whether_it_can_be_relied_on(
    tmp_path: Path, retraction: str, says: str
) -> None:
    page = build(tmp_path, "answered", retraction=retraction) / "sources" / "a" / "index.html"
    html = page.read_text(encoding="utf-8")
    assert says in html
    assert ('class="flagged"' in html) == (retraction != "none found")
    assert html.index("<h1") < html.index('class="facts"') < html.index("What it found.")
