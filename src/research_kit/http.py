"""The HTTP shell. The only module that touches the network.

Tests replace `UrllibTransport` with a transport that replays recorded responses (ADR-0002):
tests never call the live APIs.
"""

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Protocol

USER_AGENT = "research-kit/0.1 (+https://github.com/randallard/research-kit)"
RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})
MAX_ATTEMPTS = 3
MAX_WAIT_SECONDS = 30.0


class HttpError(Exception):
    def __init__(self, url: str, status: int | None, reason: str) -> None:
        super().__init__(f"{status or 'no response'}: {reason}")
        self.url = url
        self.status = status


class Transport(Protocol):
    def get_json(self, url: str, params: Mapping[str, str]) -> object:
        """GET the URL with these query parameters and return the parsed JSON body.

        Raises HttpError on a non-2xx status, a network failure, or a body that isn't JSON.
        """
        ...


def build_url(url: str, params: Mapping[str, str]) -> str:
    return f"{url}?{urllib.parse.urlencode(sorted(params.items()))}" if params else url


@dataclass
class UrllibTransport:
    """The standard library's urllib, with retries on rate limits and server errors."""

    contact_email: str | None = None
    timeout: float = 30.0
    sleep: Callable[[float], None] = field(default=time.sleep)

    def get_json(self, url: str, params: Mapping[str, str]) -> object:
        full = build_url(url, params)
        if not full.startswith("https://"):
            raise HttpError(full, None, "only https URLs are fetched")
        agent = f"{USER_AGENT} mailto:{self.contact_email}" if self.contact_email else USER_AGENT
        headers = {"User-Agent": agent, "Accept": "application/json"}
        request = urllib.request.Request(full, headers=headers)  # noqa: S310 - https checked above
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:  # noqa: S310 - https checked above
                    body: bytes = response.read()
            except urllib.error.HTTPError as e:
                if e.code in RETRY_STATUSES and attempt < MAX_ATTEMPTS:
                    self.sleep(_wait(e.headers.get("Retry-After"), attempt))
                    continue
                raise HttpError(full, e.code, str(e.reason)) from e
            except (urllib.error.URLError, TimeoutError) as e:
                raise HttpError(full, None, str(e)) from e
            try:
                parsed: object = json.loads(body)
            except ValueError as e:
                raise HttpError(full, None, "response was not JSON") from e
            return parsed
        raise HttpError(full, None, "retries exhausted")  # unreachable: the loop returns or raises


def _wait(retry_after: str | None, attempt: int) -> float:
    """Seconds to wait before retrying: the server's Retry-After if it gave a number, else
    exponential backoff. Capped either way."""
    if retry_after and retry_after.strip().isdigit():
        return min(float(retry_after.strip()), MAX_WAIT_SECONDS)
    return min(2.0**attempt, MAX_WAIT_SECONDS)
