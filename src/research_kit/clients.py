"""One small client per index (ADR-0009). Each builds its request, asks the transport, and hands
the JSON to the pure parsers in `core.parse`."""

from dataclasses import dataclass
from urllib.parse import quote

from research_kit.config import Settings
from research_kit.core import parse
from research_kit.core.model import Record
from research_kit.http import Transport

OPENALEX = "https://api.openalex.org"
CROSSREF = "https://api.crossref.org"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


@dataclass(frozen=True)
class OpenAlex:
    transport: Transport
    settings: Settings

    def _params(self, extra: dict[str, str]) -> dict[str, str]:
        key = self.settings.openalex_api_key
        return {**extra, "api_key": key} if key else extra

    def search(self, query: str, limit: int, from_year: int | None = None) -> list[Record]:
        params = {"search": query, "per_page": str(limit)}
        if from_year is not None:
            params["filter"] = f"from_publication_date:{from_year}-01-01"
        return parse.openalex_search(
            self.transport.get_json(f"{OPENALEX}/works", self._params(params))
        )

    def work(self, doi: str) -> Record | None:
        url = f"{OPENALEX}/works/doi:{quote(doi, safe='/')}"
        return parse.openalex_work(self.transport.get_json(url, self._params({})))


@dataclass(frozen=True)
class PubMed:
    transport: Transport
    settings: Settings

    def _params(self, extra: dict[str, str]) -> dict[str, str]:
        params = {**extra, "tool": "research-kit", "retmode": "json"}
        if self.settings.contact_email:
            params["email"] = self.settings.contact_email
        if self.settings.ncbi_api_key:
            params["api_key"] = self.settings.ncbi_api_key
        return params

    def search(self, query: str, limit: int, from_year: int | None = None) -> list[Record]:
        params = {"db": "pubmed", "term": query, "retmax": str(limit), "sort": "relevance"}
        if from_year is not None:
            params |= {"datetype": "pdat", "mindate": str(from_year), "maxdate": "3000"}
        ids = parse.pubmed_ids(
            self.transport.get_json(f"{EUTILS}/esearch.fcgi", self._params(params))
        )
        if not ids:
            return []
        summary = self.transport.get_json(
            f"{EUTILS}/esummary.fcgi", self._params({"db": "pubmed", "id": ",".join(ids)})
        )
        return parse.pubmed_summaries(summary)


@dataclass(frozen=True)
class Crossref:
    transport: Transport
    settings: Settings

    def work(self, doi: str) -> Record | None:
        params = {"mailto": self.settings.contact_email} if self.settings.contact_email else {}
        url = f"{CROSSREF}/works/{quote(doi, safe='/')}"
        return parse.crossref_work(self.transport.get_json(url, params))
