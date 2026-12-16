"""Local settings: the contact email and API keys (ADR-0010).

Looked up in this order; the first that has a value wins:
1. the environment;
2. a git-ignored `.env` in the working directory, for a setting meant for one repo;
3. the user's own file, `$XDG_CONFIG_HOME/research-kit/env` (normally
   `~/.config/research-kit/env`). Set a key here once and every research repo uses it.

None of them is ever committed: the user file lives outside every repo.
"""

import os
from collections.abc import Mapping, Sequence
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


KEYS = ("RESEARCH_CONTACT_EMAIL", "OPENALEX_API_KEY", "NCBI_API_KEY")


def _lookup(key: str, layers: Sequence[Mapping[str, str]]) -> str | None:
    for layer in layers:
        value = layer.get(key, "").strip()
        if value:
            return value
    return None


def settings_from(*layers: Mapping[str, str]) -> Settings:
    """Settings from layers in priority order: the first layer with a value wins."""

    def get(key: str) -> str | None:
        return _lookup(key, layers)

    email = get("RESEARCH_CONTACT_EMAIL")
    if email == "you@example.org":  # the placeholder in .env.example
        email = None
    return Settings(
        contact_email=email,
        openalex_api_key=get("OPENALEX_API_KEY"),
        ncbi_api_key=get("NCBI_API_KEY"),
    )


def user_config_path(env: Mapping[str, str]) -> Path:
    base = env.get("XDG_CONFIG_HOME", "").strip()
    root = Path(base) if base else Path(env.get("HOME", str(Path.home()))) / ".config"
    return root / "research-kit" / "env"


def _read(path: Path) -> dict[str, str]:
    return parse_dotenv(path.read_text(encoding="utf-8")) if path.is_file() else {}


def sources(directory: Path | None = None) -> list[tuple[str, Mapping[str, str]]]:
    """The layers, named, in priority order."""
    env: Mapping[str, str] = os.environ
    repo = (directory or Path.cwd()) / ".env"
    user = user_config_path(env)
    return [("environment", env), (str(repo), _read(repo)), (str(user), _read(user))]


def load_settings(directory: Path | None = None) -> Settings:
    return settings_from(*(layer for _, layer in sources(directory)))


def describe(named_layers: Sequence[tuple[str, Mapping[str, str]]]) -> list[str]:
    """Where each setting comes from. Never shows a value: only whether it is set, and where."""
    lines: list[str] = []
    for key in KEYS:
        where = next((name for name, layer in named_layers if layer.get(key, "").strip()), None)
        if key == "RESEARCH_CONTACT_EMAIL" and where is not None:
            value = _lookup(key, [layer for _, layer in named_layers])
            if value == "you@example.org":
                where = None
        lines.append(f"{key}: {'set, from ' + where if where else 'not set'}")
    return lines
