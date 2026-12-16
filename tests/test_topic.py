"""Setting up a topic repo from the template (`research-kit init-topic`)."""

import shutil
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from research_kit.core.parse import obj
from research_kit.core.site import check_site
from research_kit.core.text import clean_text
from research_kit.core.topic import Topic, TopicError, configure_mkdocs, ledger, pages
from research_kit.site_files import load_config, load_pages
from research_kit.topic_files import init_topic

ROOT = Path(__file__).parent.parent

# These tests set up a copy of research-kit itself. In a topic repo made from it there's no
# unprepared template to copy, so they skip there.
IS_TOPIC = (
    (ROOT / "docs" / "PROGRESS.md").read_text(encoding="utf-8").startswith("# Research ledger")
)
template_only = pytest.mark.skipif(IS_TOPIC, reason="tests research-kit itself, not a topic repo")
TOPIC = Topic(
    title="Flexibility",
    question="I think I should get more physically flexible",
    kind="evidence",
    site_url="https://example.github.io/research-flexibility/",
    started=date(2026, 12, 15),
)


def copy_template(tmp_path: Path) -> Path:
    root = tmp_path / "research-flexibility"
    root.mkdir()
    for name in ("mkdocs.yml", "README.md", "RULES.md", "CLAUDE.md"):
        shutil.copy(ROOT / name, root / name)
    for folder in ("research", "snippets", "overrides", "docs"):
        shutil.copytree(ROOT / folder, root / folder)
    return root


@template_only
def test_init_topic_makes_a_blank_site_that_passes(tmp_path: Path) -> None:
    root = copy_template(tmp_path)
    init_topic(root, TOPIC)
    config = load_config(root)
    assert check_site(config, load_pages(root, config), TOPIC.started) == []
    research = obj(obj(config.get("extra")).get("research"))
    assert research.get("question") == TOPIC.question
    assert config.get("site_name") == "Research: Flexibility"
    assert research.get("repo") == "https://github.com/example/research-flexibility"
    assert research.get("stale") is False
    assert not list((root / "research" / "sources").glob("lin-*.md"))
    claude = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert claude.startswith("# Research: Flexibility")
    assert "research-partner" in claude
    assert "# Project instructions" in claude  # research-kit's conventions are kept below


@template_only
def test_init_topic_sheds_research_kits_story_but_keeps_its_rules(tmp_path: Path) -> None:
    root = copy_template(tmp_path)
    init_topic(root, TOPIC)
    assert not (root / "docs" / "walkthrough.md").exists()
    assert list((root / "docs" / "journal").glob("2*.md")) == []
    assert (root / "docs" / "journal" / "README.md").exists()
    assert (root / "docs" / "adr").is_dir()  # the reasons behind RULES.md
    assert (root / "RULES.md").exists()
    assert (
        (root / "docs" / "PROGRESS.md").read_text(encoding="utf-8").startswith("# Research ledger")
    )


@template_only
def test_init_topic_runs_once(tmp_path: Path) -> None:
    root = copy_template(tmp_path)
    init_topic(root, TOPIC)
    with pytest.raises(TopicError, match="already set up"):
        init_topic(root, TOPIC)


def test_init_topic_refuses_research_kit_itself(tmp_path: Path) -> None:
    kit = tmp_path / "research-kit"
    kit.mkdir()
    with pytest.raises(TopicError, match="research-kit itself"):
        init_topic(kit, TOPIC)


def test_a_build_topic_gets_its_sector_and_security_pages() -> None:
    build = replace(TOPIC, kind="build")
    assert {"sector.md", "security.md"} <= set(pages(build))


def test_bad_topics_are_refused() -> None:
    for bad in (
        replace(TOPIC, kind="opinion"),
        replace(TOPIC, title=" "),
        replace(TOPIC, title="\x00\x1b"),  # nothing left once cleaned
        replace(TOPIC, site_url="http://example.org/"),
        replace(TOPIC, site_url="https://example.org"),
        replace(TOPIC, repo_url="https://github.com/a/b/"),
        replace(TOPIC, repo_url="github.com/a/b"),
    ):
        with pytest.raises(TopicError):
            ledger(bad)


@given(st.text(min_size=1, max_size=80).filter(lambda s: clean_text(s)))
def test_any_question_survives_the_round_trip_through_yaml(question: str) -> None:
    import yaml

    text = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    configured = configure_mkdocs(text, replace(TOPIC, question=question))
    loaded = obj(yaml.safe_load(configured))
    expected = clean_text(question)
    assert obj(obj(loaded.get("extra")).get("research")).get("question") == expected
    assert loaded.get("site_description") == expected
