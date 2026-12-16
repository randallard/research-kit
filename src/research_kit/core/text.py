"""Cleaning untrusted text and normalising DOIs. Pure: no IO (ADR-0002).

Everything an API returns is untrusted data (ADR-0014). A title can carry markup (Crossref's
JATS tags), control characters, or terminal escape sequences that would rewrite what the
person sees. Every string from an API passes through `clean_text` before it is shown or stored.
"""

import re
import unicodedata

_TAG = re.compile(r"<[^<>]{0,200}>")
_SPACE = re.compile(r"\s+")


def clean_text(raw: str) -> str:
    """Strip markup tags and control characters, and collapse whitespace."""
    # Control characters first: removing one can't then form a new tag, as "<\x00>" would.
    text = "".join(" " if unicodedata.category(ch).startswith("C") else ch for ch in raw)
    while True:  # removing one tag can expose another, as in "<<b>>": repeat until none is left
        stripped = _TAG.sub(" ", text)
        if stripped == text:
            break
        text = stripped
    return _SPACE.sub(" ", text).strip()


_DOI_PREFIXES = (
    "https://doi.org/",
    "http://doi.org/",
    "https://dx.doi.org/",
    "http://dx.doi.org/",
    "doi:",
)
_DOI_SHAPE = re.compile(r"^10\.\d{4,9}/\S+$")


def normalize_doi(raw: str) -> str | None:
    """Return the DOI in canonical form (lower case, no resolver prefix), or None if it isn't one.

    DOIs are case-insensitive, so lower case is the canonical form used for matching.
    """
    s = raw.strip()
    lowered = s.lower()
    for prefix in _DOI_PREFIXES:
        if lowered.startswith(prefix):
            s = s[len(prefix) :]
            break
    s = clean_text(s).lower()
    return s if _DOI_SHAPE.match(s) else None
