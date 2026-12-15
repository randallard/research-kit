# ADR-0001: The search scripts are Python, run with uv
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (interview at project start, with Claude)

## Context
research-kit holds four things:
- a Claude Code skill (the research partner);
- the research rules;
- a few scripts that query scholarly APIs (paper search, retraction checks, open-access links);
- the skeleton of a research site.

The template offers TypeScript or Rust (ADR-1001, ADR-1002), but the research sites are MkDocs
Material, which is Python (ADR-0004). Whoever runs a research site already needs Python.

## Decision
The scripts are **Python**, run through **uv** (`uv run`). There is no virtualenv to manage and
no `requirements.txt`. This departs from the template's TypeScript-or-Rust choice.

## Alternatives considered
- **TypeScript/Node.** It matches cycle-in and the template's tooling, but a research site would
  then need both Node and Python installed. Rejected for the second toolchain.
- **A Rust CLI.** It has the strongest guarantees, but it is heavy for a handful of scripts that
  mostly call HTTP APIs and reshape JSON. Rejected for cost against what is at stake.

## Consequences
- One runtime and one command (`uv run`) for the scripts and the site alike.
- The template's TS and Rust CI paths stay dormant here (no `package.json`, no `Cargo.toml`), so
  CI needs a Python job of its own: ruff, the type checker, pytest and the site build.
- The template's TS and Rust rules (ADR-1006 to ADR-1016) don't apply. Their supply-chain intent
  carries over in ADR-0003.
- **Promotion condition:** if the scripts grow logic whose failure misleads a reader about
  evidence, such as ranking or grading code beyond plain filtering, revisit whether that logic
  needs stronger guarantees than Python gives.
