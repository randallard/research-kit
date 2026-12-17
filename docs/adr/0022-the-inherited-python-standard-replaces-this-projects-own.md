# ADR-0022: The template's Python standard replaces this project's own
- Status: Accepted
- Date: 2026-12-16
- Deciders: Ryan

## Context
This project wrote its own Python rules before the template had any: a rigor tier
([ADR-0002](0002-provable-lite-in-python-pure-core-hypothesis-strict-types.md)) and a supply-chain
posture ([ADR-0003](0003-python-dependencies-wait-one-day-and-are-locked.md)). The template took them
as its starting point and added to them on 2026-12-16 as inherited ADRs 1026 to 1035. The template's
versions go further: basedpyright settings that make every suppression name its rule, the Python 3.15
line, wheels-only installs, pip-audit beside OSV, and the mapping of the ladder's rungs.
[ADR-0001](0001-the-search-scripts-are-python-run-with-uv.md) stays: choosing Python for this project
is still this project's decision, and it's no longer a departure from the template.

## Decision
The inherited ADRs 1026 to 1035 govern Python here. ADR-0002 and ADR-0003 are superseded. The tier is
still provable-lite, now as [ADR-1034](1034-provable-lite-has-a-python-form.md) defines it.

## Consequences
- The project moves from Python 3.14 (`requires-python >=3.13`) to 3.15 (ADR-1029).
- `pyproject.toml` gains `required-version`, `no-build` and the two basedpyright settings, and the dev
  group gains pip-audit (ADR-1027, ADR-1030 to ADR-1032).
- CI gains the `python supply chain` job.
