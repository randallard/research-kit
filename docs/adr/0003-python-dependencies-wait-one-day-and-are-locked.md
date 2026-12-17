# ADR-0003: Python dependencies are locked, and new versions wait one day
- Status: Superseded by [ADR-0022](0022-the-inherited-python-standard-replaces-this-projects-own.md)
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (interview at project start, with Claude)

## Context
The template's supply-chain posture is written for Cargo and pnpm:
- a one-day cooldown on new versions (ADR-1007, ADR-1016);
- locked installs in CI (ADR-1006);
- security fixes wait out the cooldown unless the project is exposed and the fix is urgent
  (ADR-1025).

None of that is wired up for Python.

## Decision
- `uv.lock` is committed.
- CI installs with `uv sync --locked`.
- New package versions wait **one day** before uv will resolve them, using uv's `exclude-newer`
  setting. The exact form (a relative duration, or a date moved forward by Renovate) is
  confirmed when the lockfile is first created.
- Security fixes follow ADR-1025.
- Dependencies stay few: MkDocs Material, an HTTP client, Hypothesis, pyright and ruff.

## Consequences
- The same posture as the template's other languages, carried into Python.
- If uv's `exclude-newer` takes no relative duration, keeping the date current becomes a small
  Renovate or CI chore. That is recorded when it is set up.
