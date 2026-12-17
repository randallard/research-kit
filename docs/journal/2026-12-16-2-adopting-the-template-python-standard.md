# 2026-12-16 (2): Adopting the template's Python standard

The template took this project's Python rules (ADR-0002, ADR-0003) as its starting point and made them
inherited standards: ADRs 1026 to 1035, accepted by Ryan on 2026-12-16 (template `168c1aa`, GitHub
`1724663`). This is the adoption.

## Changed

- **Copied in unchanged:** ADRs 1026–1035, the template's `project-conventions` and `renovate.json`.
  Before this, both files here were the template's `a3ddf1b` versions, unedited.
- **Our own ADRs:** 0022 (the inherited standard replaces ours; 0002 and 0003 flipped to Superseded),
  0023 (`Any` registry: yes, Ryan, *"Yes, but later"*), 0024 (no Rust core, ADR-1035's question).
- **`pyproject.toml`:** `requires-python >=3.15`; `required-version`; `no-build = true`; basedpyright
  `reportUnnecessaryTypeIgnoreComment` and `enableTypeIgnoreComments = false`; ruff's `target-version`
  and basedpyright's `pythonVersion` removed (inferred); pip-audit in the dev group.
  **`.python-version`:** 3.14 → 3.15.
- **`uv.lock`:** relocked on 3.15. No existing pin moved; the only additions are pip-audit and its dependencies.
- **CI:** `python supply chain` job (pip-audit on the hashed export); comments point at the 1NNN ADRs.

## Checked locally (Python 3.15.2, uv 0.13.12)

ruff, ruff format, basedpyright (0 errors), pytest (65 passed, `CI=true`), pip-audit (no known
vulnerabilities), docs hygiene. In a clean copy: `research-kit check`, `review stamp`,
`zensical build --strict`, `export`, and the a11y group installs with Playwright importing on 3.15.
**Not run here:** lychee, Chromium and axe, and the online DOI check; CI runs them.

## Next

The `Any` registry PR (ADR-0023): `reportAny` and `reportExplicitAny` on; `TypedDict`s or validating
constructors for the OpenAlex, PubMed and Crossref responses; `docs/any-registry.md` for what's left.
