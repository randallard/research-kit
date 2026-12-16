"""Untrusted text and DOI normalisation (ADR-0014)."""

import unicodedata

from hypothesis import given
from hypothesis import strategies as st

from research_kit.core.text import clean_text, normalize_doi


@given(st.text())
def test_clean_text_leaves_no_control_characters(raw: str) -> None:
    assert not any(unicodedata.category(ch).startswith("C") for ch in clean_text(raw))


@given(st.text())
def test_clean_text_is_idempotent(raw: str) -> None:
    assert clean_text(clean_text(raw)) == clean_text(raw)


def test_a_control_character_cannot_hide_a_tag() -> None:
    assert clean_text(clean_text("<\x00>")) == clean_text("<\x00>")


def test_terminal_escapes_and_markup_are_removed() -> None:
    hostile = "Real title\x1b]0;owned\x07 <jats:italic>in vivo</jats:italic>\x1b[2J"
    assert clean_text(hostile) == "Real title ]0;owned in vivo [2J"


@given(st.text())
def test_normalize_doi_is_idempotent(raw: str) -> None:
    once = normalize_doi(raw)
    assert once is None or normalize_doi(once) == once


def test_doi_forms_agree() -> None:
    forms = [
        "10.1136/BJSPORTS-2018-099878",
        "https://doi.org/10.1136/bjsports-2018-099878",
        "doi:10.1136/bjsports-2018-099878",
        "  http://dx.doi.org/10.1136/bjsports-2018-099878 ",
    ]
    assert {normalize_doi(f) for f in forms} == {"10.1136/bjsports-2018-099878"}


def test_non_dois_are_rejected() -> None:
    for bad in ["", "hello", "10.12/x", "https://example.org/10.1000/a", "10.1000/"]:
        assert normalize_doi(bad) is None
