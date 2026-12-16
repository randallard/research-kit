"""Recorded responses, replayed. Tests never call the live APIs (ADR-0002).

The fixtures in tests/fixtures/ were recorded from the live APIs on 2026-12-15, with no key or
email sent. Abstracts were removed from them: we summarise and link, never reproduce (ADR-0016).
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from research_kit.http import HttpError

FIXTURES = Path(__file__).parent / "fixtures"


def fixture(name: str) -> object:
    data: object = json.loads((FIXTURES / name).read_text(encoding="utf-8"))
    return data


@dataclass
class ReplayTransport:
    """Answers each URL whose path ends with a registered suffix with a recorded fixture."""

    routes: dict[str, str | int]  # URL suffix -> fixture name, or an HTTP status to fail with
    calls: list[tuple[str, dict[str, str]]] = field(default_factory=lambda: [])

    def get_json(self, url: str, params: Mapping[str, str]) -> object:
        self.calls.append((url, dict(params)))
        for suffix, answer in self.routes.items():
            if url.endswith(suffix):
                if isinstance(answer, int):
                    raise HttpError(url, answer, "recorded failure")
                return fixture(answer)
        raise HttpError(url, 404, "no recording for this URL")
