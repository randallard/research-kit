# ADR-0020: Sites are built with Zensical, from an mkdocs.yml it shares with Material
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (with Claude)
- Supersedes: the build-engine part of [ADR-0004](0004-research-is-files-in-git-and-sites-are-static-mkdocs-on-github-pages.md).
  The rest of ADR-0004 still stands: files in git, static sites, GitHub Pages.

## Context
ADR-0004 chose MkDocs Material, because the CMM plan docs had proved its shape. When the site
skeleton was about to be built (worklist step 4), the engine's state had changed:
- **Material for MkDocs is in maintenance mode.** Feature work ended in November 2025. It gets
  critical and security fixes only until 2027-05-05
  ([announcement](https://squidfunk.github.io/mkdocs-material/blog/2025/11/05/zensical/)).
- **MkDocs itself** has been unmaintained since August 2024, according to the same post. Its 2.0
  development line is not compatible with Material.
- **Zensical** is the same team's successor: MIT-licensed, at 0.1.6 (2026-12-08), on a release
  line called dependable since 2026-11-05. It reads an existing `mkdocs.yml`. It has a strict
  build that fails on broken links and anchors
  ([validation](https://zensical.org/docs/setup/validation/)). It documents the glossary-tooltip
  pattern (`abbr` plus `pymdownx.snippets` `auto_append`), and page front matter is available
  to template overrides.
- **What Zensical lacks:** MkDocs hooks, and the MkDocs plugin API. Plugins it doesn't know are
  ignored without a warning.

## Decision
- Sites are built with **Zensical**: `zensical build --strict`.
- The config stays in **`mkdocs.yml`** and uses only what both engines support, so Material can
  build the same site.
- **No hooks or engine plugins** carry the site's guarantees. The content checks of ADR-0011
  run as `research-kit check`, a separate Python step in CI, so they don't depend on either
  engine's plugin API.

## Alternatives considered
- **Stay on Material.** Proven today, but out of security support in May 2027, so this decision
  would come back within six months, after every topic repo had copied the old engine.
- **Support both, and build with both in CI.** Rejected: slower CI, two sets of quirks, and the
  decision only postponed. Keeping the config compatible gives the same escape route for free.

## Consequences
- Zensical is young (0.1.x). A missing feature is worked around in content or in
  `research-kit check`, never with a hook.
- **Fallback:** if Zensical fails us, the change is one CI line, `mkdocs build --strict` with
  Material pinned, until May 2027.
- Template overrides use MiniJinja, which can't call Python, so overrides only read page front
  matter and `config.extra`.
