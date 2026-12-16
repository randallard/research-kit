"""Local settings: the contact email and API keys (ADR-0010).

They come from the environment, or from a git-ignored `.env` file in the working directory.
They are never committed. The environment wins over `.env`.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    contact_email: str | None = None  # RESEARCH_CONTACT_EMAIL: Crossref and PubMed etiquette
    openalex_api_key: str | None = None  # OPENALEX_API_KEY: without it, a small shared budget
    ncbi_api_key: str | None = None  # NCBI_API_KEY: raises PubMed's limit from 3 to 10 a second


def parse_dotenv(content: str) -> dict[str, str]:
    """KEY=value lines; blank lines and # comments are skipped; surrounding quotes removed."""
    values: dict[str, str] = {}
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, _, value = stripped.partition("=")
        key = key.removeprefix("export ").strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key] = value
    return values


def settings_from(env: Mapping[str, str], dotenv: Mapping[str, str]) -> Settings:
    def get(key: str) -> str | None:
        value = env.get(key) or dotenv.get(key)
        return value.strip() if value and value.strip() else None

    email = get("RESEARCH_CONTACT_EMAIL")
    if email == "you@example.org":  # the placeholder in .env.example
        email = None
    return Settings(
        contact_email=email,
        openalex_api_key=get("OPENALEX_API_KEY"),
        ncbi_api_key=get("NCBI_API_KEY"),
    )


def load_settings(directory: Path | None = None) -> Settings:
    path = (directory or Path.cwd()) / ".env"
    dotenv = parse_dotenv(path.read_text(encoding="utf-8")) if path.is_file() else {}
    return settings_from(os.environ, dotenv)
