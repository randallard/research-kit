"""Reading the research site from disk: the shell around `core.site`."""

from collections.abc import Mapping
from pathlib import Path

import yaml

from research_kit.core.parse import Json, obj
from research_kit.core.site import Page, split_front_matter


class SiteError(Exception):
    pass


def load_config(root: Path) -> Mapping[str, Json]:
    path = root / "mkdocs.yml"
    if not path.is_file():
        raise SiteError(f"no mkdocs.yml in {root}")
    try:
        loaded: Json = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise SiteError(f"mkdocs.yml is not plain YAML: {e}") from e
    return obj(loaded)


def load_pages(root: Path, config: Mapping[str, Json]) -> list[Page]:
    docs_dir = config.get("docs_dir")
    docs = root / (docs_dir if isinstance(docs_dir, str) else "docs")
    if not docs.is_dir():
        raise SiteError(f"docs directory {docs} not found")
    pages: list[Page] = []
    for file in sorted(docs.rglob("*.md")):
        meta, body = split_front_matter(file.read_text(encoding="utf-8"))
        pages.append(Page(file.relative_to(docs).as_posix(), meta, body))
    return pages
