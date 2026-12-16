"""`research-kit`: search the indexes, check one paper, and look up a PEDro score.

Each index that fails is skipped with a message, and the rest still answer (ADR-0010).
"""

import argparse
import json
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import TextIO

from research_kit.clients import Crossref, OpenAlex, PubMed
from research_kit.config import Settings, describe, load_settings, sources, user_config_path
from research_kit.core import review
from research_kit.core.merge import combine, dedupe, rank
from research_kit.core.model import Record
from research_kit.core.report import detail_lines, summary_lines, to_dict
from research_kit.core.site import (
    Page,
    Problem,
    as_date,
    check_site,
    is_source_page,
    research_json,
    research_settings,
    source_dois,
)
from research_kit.core.text import normalize_doi
from research_kit.core.topic import Topic, TopicError
from research_kit.http import HttpError, Transport, UrllibTransport
from research_kit.site_files import SiteError, load_config, load_pages
from research_kit.topic_files import init_topic

PEDRO_URL = "https://pedro.org.au/"


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="research-kit", description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("search", help="search OpenAlex and PubMed, merged and ranked")
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=10, help="results per index (default 10)")
    s.add_argument("--from-year", type=int, default=None)
    s.add_argument("--json", action="store_true", help="print JSON instead of text")

    d = sub.add_parser("paper", help="verify one DOI and gather what the indexes say about it")
    d.add_argument("doi")
    d.add_argument("--json", action="store_true")

    c = sub.add_parser("check", help="check the research site's invariants (ADR-0011)")
    c.add_argument("--root", default=".", help="the repo holding mkdocs.yml (default: here)")
    c.add_argument(
        "--online", action="store_true", help="also check each DOI exists and isn't retracted"
    )

    x = sub.add_parser("export", help="write research.json from the site's pages")
    x.add_argument("--root", default=".")
    x.add_argument("--out", default="_site/research.json")

    t = sub.add_parser("init-topic", help="set up a repo made from the template as one effort")
    t.add_argument("--title", required=True, help='short, for the site name: "Flexibility"')
    t.add_argument("--question", required=True, help="the question, in the person's own words")
    t.add_argument("--kind", required=True, choices=["evidence", "build"])
    t.add_argument("--site-url", required=True, help="https://<user>.github.io/<repo>/")
    t.add_argument(
        "--repo-url",
        default="",
        help="https://github.com/<user>/<repo>; worked out from a github.io site URL if left out",
    )
    t.add_argument("--root", default=".")

    r = sub.add_parser("review", help="the six-month review: is it due, and mark it done")
    r.add_argument(
        "action",
        choices=["status", "stamp", "done"],
        help="status: when it's due. stamp: set `stale` for this build (CI). done: reviewed today",
    )
    r.add_argument("--root", default=".")

    sub.add_parser("config", help="show which keys are set and where from (never their values)")

    e = sub.add_parser("pedro", help="how to look up a trial's PEDro score (there is no API)")
    e.add_argument("title", nargs="?", default=None)
    return p


def _try(name: str, call: Callable[[], list[Record]], err: TextIO) -> list[Record]:
    try:
        return call()
    except HttpError as e:
        print(f"skipped {name}: {e}", file=err)
        return []


def search(
    args: argparse.Namespace, transport: Transport, settings: Settings, out: TextIO, err: TextIO
) -> int:
    query: str = args.query
    limit: int = max(1, min(int(args.limit), 50))
    from_year: int | None = args.from_year
    if settings.openalex_api_key is None:
        print(
            "note: no OPENALEX_API_KEY, so OpenAlex shares a small daily budget "
            "(see docs/walkthrough.md, Get your keys)",
            file=err,
        )
    found = _try(
        "OpenAlex", lambda: OpenAlex(transport, settings).search(query, limit, from_year), err
    )
    found += _try(
        "PubMed", lambda: PubMed(transport, settings).search(query, limit, from_year), err
    )
    results = rank(dedupe(found))
    if args.json:
        json.dump(
            {
                "query": query,
                "checked": date.today().isoformat(),
                "results": [to_dict(r) for r in results],
            },
            out,
            indent=2,
        )
        out.write("\n")
    else:
        if not results:
            print("no results", file=out)
        for i, r in enumerate(results, 1):
            print("\n".join(summary_lines(i, r)), file=out)
        print(
            "\nDesigns are the indexes' tags, not grades. "
            "Check each one with `research-kit paper <doi>`.",
            file=out,
        )
    return 0


def paper(
    args: argparse.Namespace, transport: Transport, settings: Settings, out: TextIO, err: TextIO
) -> int:
    doi = normalize_doi(str(args.doi))
    if doi is None:
        print(f"not a DOI: {args.doi!r}", file=err)
        return 2
    verified: Record | None = None
    try:
        verified = Crossref(transport, settings).work(doi)
    except HttpError as e:
        if e.status != 404:
            print(f"could not reach Crossref ({e}); existence not checked", file=err)
            return 1
    others: list[Record] = []
    try:
        found = OpenAlex(transport, settings).work(doi)
        others = [found] if found else []
    except HttpError as e:
        if e.status != 404:  # a 404 only means OpenAlex doesn't index this DOI
            print(f"skipped OpenAlex: {e}", file=err)
    records = [r for r in [verified, *others] if r]
    if not records:
        print(
            f"{doi}: no index has a record of this DOI. It is not usable as a source (ADR-0014).",
            file=err,
        )
        return 1
    merged = records[0]
    for r in records[1:]:
        merged = combine(merged, r)
    if args.json:
        json.dump(
            {
                **to_dict(merged),
                "verified": verified is not None,
                "checked": date.today().isoformat(),
            },
            out,
            indent=2,
        )
        out.write("\n")
    else:
        print("\n".join(detail_lines(merged, verified is not None)), file=out)
        print(f"  checked:     {date.today().isoformat()}", file=out)
    return 0 if verified is not None else 1


def site_command(
    args: argparse.Namespace,
    out: TextIO,
    err: TextIO,
    transport: Transport | None,
    settings: Settings | None,
) -> int:
    root = Path(str(args.root))
    try:
        config = load_config(root)
        pages = load_pages(root, config)
    except SiteError as e:
        print(f"error: {e}", file=err)
        return 2
    if args.command == "export":
        target = Path(str(args.out))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            json.dumps(research_json(config, pages), indent=2) + "\n", encoding="utf-8"
        )
        print(f"wrote {target}", file=out)
        return 0
    problems = check_site(config, pages, date.today())
    if args.online:
        settings = settings or load_settings()
        problems += online_problems(
            pages, Crossref(transport or UrllibTransport(settings.contact_email), settings), err
        )
    for p in problems:
        print(f"error: {p}", file=err)
    sources = sum(1 for p in pages if is_source_page(p.path))
    print(f"checked {len(pages)} pages, {sources} sources: {len(problems)} problem(s)", file=out)
    return 1 if problems else 0


def online_problems(pages: list[Page], crossref: Crossref, err: TextIO) -> list[Problem]:
    """ADR-0011: every DOI resolves, and no source is retracted unless its page says so."""
    problems: list[Problem] = []
    for path, doi, claimed in source_dois(pages):
        try:
            record = crossref.work(doi)
        except HttpError as e:
            if e.status == 404:
                problems.append(Problem(path, f"DOI {doi} doesn't exist in Crossref"))
            else:
                problems.append(Problem(path, f"couldn't check DOI {doi}: {e}"))
            continue
        if record is None:
            problems.append(Problem(path, f"Crossref's record for {doi} is unreadable"))
        elif record.retracted and claimed != "retracted":
            problems.append(
                Problem(path, f"Crossref reports {doi} RETRACTED, but the page says {claimed!r}")
            )
    return problems


def init_topic_command(args: argparse.Namespace, out: TextIO, err: TextIO) -> int:
    topic = Topic(
        title=str(args.title),
        question=str(args.question),
        kind=str(args.kind),
        site_url=str(args.site_url),
        started=date.today(),
        repo_url=str(args.repo_url),
    )
    try:
        done = init_topic(Path(str(args.root)), topic)
    except TopicError as e:
        print(f"error: {e}", file=err)
        return 2
    print("\n".join(f"- {line}" for line in done), file=out)
    print("Next: `uv run research-kit check`, then start the research partner.", file=out)
    return 0


def review_command(
    args: argparse.Namespace, out: TextIO, err: TextIO, env: Mapping[str, str], today: date
) -> int:
    """The six-month review (ADR-0021). `status` also writes `stale`, `last` and `due` to
    $GITHUB_OUTPUT when it is set, for the review workflow."""
    root = Path(str(args.root))
    path = root / "mkdocs.yml"
    try:
        last = as_date(research_settings(load_config(root)).get("last_reviewed"))
    except SiteError as e:
        print(f"error: {e}", file=err)
        return 2
    if last is None:
        print("error: mkdocs.yml has no valid extra.research.last_reviewed", file=err)
        return 2
    st = review.status(last, today)
    text = path.read_text(encoding="utf-8")
    try:
        if args.action == "stamp":
            path.write_text(review.stamp(text, st.stale), encoding="utf-8")
        elif args.action == "done":
            path.write_text(review.mark_reviewed(text, today), encoding="utf-8")
            print(
                f"Marked reviewed {today.isoformat()}. Commit mkdocs.yml with the review's "
                + "changes; the next review is due "
                + f"{review.add_months(today, review.REVIEW_MONTHS).isoformat()}.",
                file=out,
            )
            return 0
    except TopicError as e:
        print(f"error: {e}", file=err)
        return 2
    state = "due now" if st.stale else "not due yet"
    print(
        f"Last reviewed {last.isoformat()} ({st.days_since} days ago). Next review "
        + f"{st.due.isoformat()}: {state}.",
        file=out,
    )
    github_output = env.get("GITHUB_OUTPUT")
    if args.action == "status" and github_output:
        with Path(github_output).open("a", encoding="utf-8") as f:
            f.write(
                f"stale={str(st.stale).lower()}\nlast={last.isoformat()}\n"
                + f"due={st.due.isoformat()}\ndays={st.days_since}\n"
            )
    return 0


def pedro(args: argparse.Namespace, out: TextIO) -> int:
    title: str | None = args.title
    lines = [
        "PEDro rates physiotherapy trials 0-10 on internal validity and reporting. It has no API.",
        f"1. Open {PEDRO_URL} and search for the trial{f': {title}' if title else ''}.",
        "2. Record the total score and the date you checked it on the source page.",
        "   6-10 is commonly read as good to excellent, 4-5 fair, under 4 poor. It rates how the",
        "   trial was run and reported, not whether the treatment works.",
    ]
    print("\n".join(lines), file=out)
    return 0


def main(
    argv: Sequence[str] | None = None,
    transport: Transport | None = None,
    settings: Settings | None = None,
    out: TextIO = sys.stdout,
    err: TextIO = sys.stderr,
) -> int:
    args = _parser().parse_args(argv)
    if args.command == "pedro":
        return pedro(args, out)
    if args.command == "init-topic":
        return init_topic_command(args, out, err)
    if args.command == "review":
        return review_command(args, out, err, os.environ, date.today())
    if args.command in ("check", "export"):
        return site_command(args, out, err, transport, settings)
    if args.command == "config":
        print("\n".join(describe(sources())), file=out)
        print(f"Your own settings file: {user_config_path(os.environ)}", file=out)
        return 0
    settings = settings or load_settings()
    transport = transport or UrllibTransport(contact_email=settings.contact_email)
    if args.command == "search":
        return search(args, transport, settings, out, err)
    return paper(args, transport, settings, out, err)


if __name__ == "__main__":
    raise SystemExit(main())
