"""The commands end to end, on replayed responses."""

import io
import json
from collections.abc import Mapping
from pathlib import Path

from research_kit.cli import main
from research_kit.config import Settings, describe, parse_dotenv, settings_from, user_config_path
from research_kit.http import _wait  # pyright: ignore[reportPrivateUsage]

from .conftest import ReplayTransport

SEARCH_ROUTES: dict[str, str | int] = {
    "/works": "oa_search.json",
    "/esearch.fcgi": "pm_search.json",
    "/esummary.fcgi": "pm_summary.json",
}


def run(
    argv: list[str], transport: ReplayTransport, settings: Settings | None = None
) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    code = main(argv, transport=transport, settings=settings or Settings(), out=out, err=err)
    return code, out.getvalue(), err.getvalue()


def test_search_merges_both_indexes() -> None:
    code, out, err = run(
        ["search", "hamstring stretching", "--json"], ReplayTransport(SEARCH_ROUTES)
    )
    assert code == 0
    data = json.loads(out)
    assert len(data["results"]) >= 4
    assert {"OpenAlex", "PubMed"} <= {s for r in data["results"] for s in r["found_in"]}
    assert "OPENALEX_API_KEY" in err


def test_search_skips_a_failing_index() -> None:
    routes: dict[str, str | int] = {**SEARCH_ROUTES, "/esearch.fcgi": 429}
    code, out, err = run(["search", "q"], ReplayTransport(routes), Settings(openalex_api_key="k"))
    assert code == 0
    assert "skipped PubMed" in err
    assert "not grades" in out


def test_search_sends_keys_but_never_records_them_in_output() -> None:
    t = ReplayTransport(SEARCH_ROUTES)
    settings = Settings(contact_email="me@example.org", openalex_api_key="secret-key")
    _, out, _ = run(["search", "q", "--json"], t, settings)
    assert any(p.get("api_key") == "secret-key" for _, p in t.calls)
    assert any(p.get("email") == "me@example.org" for _, p in t.calls)
    assert "secret-key" not in out
    assert "me@example.org" not in out


def test_paper_verifies_and_merges() -> None:
    t = ReplayTransport(
        {
            "/works/10.1136/bjsports-2018-099878": "cr_work.json",
            "doi:10.1136/bjsports-2018-099878": "oa_work.json",
        }
    )
    code, out, _ = run(["paper", "https://doi.org/10.1136/BJSPORTS-2018-099878"], t)
    assert code == 0
    assert "the DOI resolves in Crossref" in out
    assert "tagged as systematic review" in out
    assert "retraction:  none found" in out


def test_paper_shows_a_retraction() -> None:
    doi = "10.1016/s0140-6736(97)11096-0"
    quoted = "10.1016/s0140-6736%2897%2911096-0"  # parentheses are percent-encoded in the path
    t = ReplayTransport(
        {f"/works/{quoted}": "cr_retracted.json", f"doi:{quoted}": "oa_retracted.json"}
    )
    code, out, _ = run(["paper", doi, "--json"], t)
    data = json.loads(out)
    assert code == 0
    assert data["retracted"]
    assert data["verified"]
    assert {"Crossref", "OpenAlex"} == set(data["found_in"])


def test_paper_that_does_not_exist_is_not_a_source() -> None:
    code, _, err = run(["paper", "10.9999/made-up"], ReplayTransport({}))
    assert code == 1
    assert "not usable as a source" in err


def test_paper_rejects_a_non_doi() -> None:
    code, _, _ = run(["paper", "not a doi"], ReplayTransport({}))
    assert code == 2


def test_pedro_needs_no_network() -> None:
    t = ReplayTransport({})
    code, out, _ = run(["pedro", "Some trial"], t)
    assert code == 0
    assert "Some trial" in out
    assert not t.calls


def test_settings() -> None:
    dotenv = parse_dotenv(
        '# c\nRESEARCH_CONTACT_EMAIL="a@b.org"\nexport OPENALEX_API_KEY=k\nNCBI_API_KEY=\n'
    )
    s = settings_from({"OPENALEX_API_KEY": "env-wins"}, dotenv)
    assert s == Settings(contact_email="a@b.org", openalex_api_key="env-wins", ncbi_api_key=None)
    assert settings_from({}, {"RESEARCH_CONTACT_EMAIL": "you@example.org"}).contact_email is None


def test_retry_wait_is_capped() -> None:
    assert _wait("5", 1) == 5.0
    assert _wait("99999", 1) == 30.0
    assert _wait(None, 1) == 2.0
    assert _wait("soon", 10) == 30.0


def test_first_layer_with_a_value_wins() -> None:
    env = {"OPENALEX_API_KEY": ""}
    repo = {"NCBI_API_KEY": "repo-ncbi"}
    user = {"OPENALEX_API_KEY": "user-key", "NCBI_API_KEY": "user-ncbi"}
    s = settings_from(env, repo, user)
    assert s.openalex_api_key == "user-key"  # an empty value doesn't shadow a later layer
    assert s.ncbi_api_key == "repo-ncbi"


def test_user_config_path() -> None:
    assert user_config_path({"XDG_CONFIG_HOME": "/x"}) == Path("/x/research-kit/env")
    assert user_config_path({"HOME": "/h"}) == Path("/h/.config/research-kit/env")


def test_describe_never_shows_values() -> None:
    layers: list[tuple[str, Mapping[str, str]]] = [
        ("environment", {}),
        ("~/.config/research-kit/env", {"OPENALEX_API_KEY": "secret-key"}),
        ("./.env", {"RESEARCH_CONTACT_EMAIL": "you@example.org"}),
    ]
    text = "\n".join(describe(layers))
    assert "secret-key" not in text
    assert "OPENALEX_API_KEY: set, from ~/.config/research-kit/env" in text
    assert "RESEARCH_CONTACT_EMAIL: not set" in text  # the placeholder doesn't count
    assert "NCBI_API_KEY: not set" in text
