"""`research-kit init-topic`: the file work around `core.topic`."""

import subprocess
from pathlib import Path

from research_kit.core.topic import (
    REMOVE,
    REMOVE_GLOBS,
    Topic,
    TopicError,
    claude_md_head,
    configure_mkdocs,
    ledger,
    pages,
    readme,
)

LEDGER_HEADING = "# Research ledger"


def _origin(root: Path) -> str:
    try:
        done = subprocess.run(
            ["git", "remote", "get-url", "origin"],  # noqa: S607 - git from PATH, fixed arguments
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return ""
    return done.stdout.strip()


def init_topic(root: Path, topic: Topic) -> list[str]:
    """Set up a repo made from the template as one research effort. Returns what it did.

    Refuses to run in research-kit itself, or twice.
    """
    origin = _origin(root)
    if origin.rstrip("/").removesuffix(".git").endswith("/research-kit"):
        raise TopicError(
            f"this repo's git origin is research-kit itself ({origin}); run init-topic in a repo "
            + "made from the template, which has its own origin. For a scratch copy, run "
            + "`git remote remove origin` in the copy first"
        )
    if root.name == "research-kit":
        raise TopicError(
            "this folder is named research-kit, so it looks like research-kit itself; run "
            + "init-topic in a repo made from the template (for a scratch copy, rename the folder)"
        )
    progress = root / "docs" / "PROGRESS.md"
    if progress.is_file() and progress.read_text(encoding="utf-8").startswith(LEDGER_HEADING):
        raise TopicError("this repo is already set up as a topic (docs/PROGRESS.md is a ledger)")

    done: list[str] = []
    mkdocs = root / "mkdocs.yml"
    mkdocs.write_text(configure_mkdocs(mkdocs.read_text(encoding="utf-8"), topic), encoding="utf-8")
    done.append("set the topic in mkdocs.yml")

    docs = root / "research"
    for folder in ("sources", "decisions"):
        for example in sorted((docs / folder).glob("*.md")):
            if example.name != "index.md":
                example.unlink()
                done.append(f"removed the example {folder[:-1]} {example.name}")
    for rel, content in pages(topic).items():
        target = docs / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    done.append("wrote the blank research pages")

    for rel in REMOVE:
        if (root / rel).is_file():
            (root / rel).unlink()
            done.append(f"removed research-kit's {rel}")
    for pattern in REMOVE_GLOBS:
        for f in sorted(root.glob(pattern)):
            f.unlink()
            done.append(f"removed research-kit's {f.relative_to(root).as_posix()}")

    progress.parent.mkdir(parents=True, exist_ok=True)
    progress.write_text(ledger(topic), encoding="utf-8")
    (root / "README.md").write_text(readme(topic), encoding="utf-8")
    done.append("wrote the ledger (docs/PROGRESS.md) and README.md")

    claude = root / "CLAUDE.md"
    kept = claude.read_text(encoding="utf-8") if claude.is_file() else ""
    claude.write_text(claude_md_head(topic) + kept, encoding="utf-8")
    done.append("put the research partner at the top of CLAUDE.md")
    return done
