"""Accessibility check of the built research site with axe (ADR-0007).

Serves the built site locally, opens every page in Chromium through Playwright, runs axe-core
against WCAG 2.1 A and AA, and exits 1 on any violation. The same bar as cycle-in's e2e job.

    uv run --group a11y python scripts/axe_check.py _site path/to/axe.min.js [--chromium PATH]

axe-core is not a Python package: CI downloads its npm tarball at a pinned version and checks
its checksum before running this. Locally, point `--chromium` at an installed browser, or run
`uv run --group a11y playwright install chromium` once.
"""

import argparse
import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

WCAG_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        pass


def pages(site: Path) -> list[str]:
    """Every built page as a URL path: index.html files, 404 excluded."""
    found = []
    for f in sorted(site.rglob("index.html")):
        rel = f.parent.relative_to(site).as_posix()
        found.append("/" if rel == "." else f"/{rel}/")
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("site", type=Path)
    ap.add_argument("axe", type=Path, help="axe.min.js from the axe-core package")
    ap.add_argument("--chromium", default=None, help="a Chromium to use instead of Playwright's")
    args = ap.parse_args()

    site: Path = args.site.resolve()
    axe_source = Path(args.axe).read_text(encoding="utf-8")
    handler = functools.partial(_QuietHandler, directory=str(site))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"

    failures = 0
    urls = pages(site)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.chromium)
        for scheme in ("light", "dark"):
            context = browser.new_context(color_scheme=scheme)
            page = context.new_page()
            for path in urls:
                page.goto(base + path, wait_until="load")
                page.add_script_tag(content=axe_source)
                result = page.evaluate(
                    "tags => axe.run(document, {runOnly: {type: 'tag', values: tags}})", WCAG_TAGS
                )
                for v in result["violations"]:
                    failures += 1
                    targets = ", ".join(str(n["target"]) for n in v["nodes"][:3])
                    print(f"{path} ({scheme}): {v['id']} [{v['impact']}] {v['help']}: {targets}")
            context.close()
        browser.close()
    server.shutdown()

    print(f"axe: {len(urls)} pages x 2 colour schemes, {failures} violation(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
