# Architecture Decision Records (ADRs)

Significant decisions for **research-kit**, one file per decision, with the context and
consequences — so the *why* survives, not just the *what*.

The recognized practice is the **ADR** (Michael Nygard, 2011), commonly written with the
**MADR** (Markdown Any Decision Records) template. We use a MADR-lite form.

## Conventions

- Files: `NNNN-kebab-title.md`, zero-padded, monotonically increasing.
- **Two number ranges.** `0001`–`0999` are this project's own decisions. **`1000` and up ("1NNN")
  are inherited standards ADRs** from `cr-ci-cd-rust-typescript-template`
  ([ADR-1000](1000-template-standards-adrs-are-inherited.md)). The same number means the same
  decision in every project built from the template.
- Status values: `Proposed` · `Accepted` · `Superseded by ADR-XXXX` · `Deprecated`.

### One decision per file

An ADR records **one** decision. If your file has a numbered list of decisions in it, you have
written a policy document, not an ADR — split it.

The test: **if you can't supersede one part of it, it's too big.** A file bundling eleven
decisions can never be superseded, because a new ADR replacing it would throw out the ten that
were fine. So the only available move becomes editing it in place — which is how bloat quietly
destroys immutability. These are not two separate failures; the first causes the second.

`docs-hygiene` warns when an ADR crosses the size tripwire. Treat the warning as a prompt to
split, not a number to tune.

### Immutable in substance

To change a decision, write a **new** ADR that supersedes the old one, and flip the old one's
status to `Superseded by ADR-XXXX`. Don't rewrite history.

Precisely what that allows and forbids:

| Part of the file | Mutable? |
|---|---|
| The `- Status:` line | ✅ that's what it's for |
| The index table in this README | ✅ it's an index |
| Typo / broken-link fixes | ✅ |
| `## Context`, `## Decision`, `## Consequences` | ❌ **frozen once Accepted** |
| Adding a new decision to an existing ADR | ❌ **write a new ADR** |
| "Amended on <date>" blocks | ❌ that's an edit wearing a hat |

If you find yourself writing "amended" inside an accepted ADR, stop: what you have is a new
decision, and it deserves its own number and its own supersession link.

### Superseding

1. Write `NNNN-new-title.md` with the new decision. In its Context, say what it replaces and
   **why the old reasoning stopped holding** — that's the valuable part, and it's the thing
   an in-place edit destroys.
2. In the old ADR, change only the Status line to `Superseded by [ADR-NNNN](NNNN-new-title.md)`.
3. Update the index below.

A superseded ADR stays in the repo, unedited, forever. Someone reading the new one needs to see
what was believed before and what changed.

### Inherited standards ADRs (1NNN)

These belong to the template. In a project, **don't edit them and don't flip their Status**: only
the template supersedes a 1NNN, with a new 1NNN. When the template adds one, copy it in
unchanged. If this project deviates from one, record that in **your own** 0NNN ADR, citing the
1NNN it departs from, and say why. A recorded deviation is a decision. An unrecorded one is
drift.

## Template

Copy [`TEMPLATE.md`](TEMPLATE.md).

```markdown
# ADR-NNNN: <title>
- Status: Proposed | Accepted | Superseded by ADR-XXXX
- Date: YYYY-MM-DD
- Deciders: <names>

## Context
<forces at play, constraints, what makes this non-obvious>

## Decision
<what we chose, stated plainly — ONE decision>

## Consequences
<results, good and bad; what this commits us to>
```

## Index

| ADR | Title | Status |
|-----|-------|--------|
| [0000](0000-record-architecture-decisions.md) | Record architecture decisions (use ADRs) | Accepted |
| [0001](0001-the-search-scripts-are-python-run-with-uv.md) | The search scripts are Python, run with uv | Accepted |
| [0002](0002-provable-lite-in-python-pure-core-hypothesis-strict-types.md) | Rigor tier: provable-lite, in its Python form | Superseded by [ADR-0022](0022-the-inherited-python-standard-replaces-this-projects-own.md) |
| [0003](0003-python-dependencies-wait-one-day-and-are-locked.md) | Python dependencies are locked, and new versions wait one day | Superseded by [ADR-0022](0022-the-inherited-python-standard-replaces-this-projects-own.md) |
| [0004](0004-research-is-files-in-git-and-sites-are-static-mkdocs-on-github-pages.md) | Research is files in git, and each site is static MkDocs Material on GitHub Pages | Superseded by 0020 (engine only) |
| [0005](0005-each-research-effort-is-its-own-repo-made-from-research-kit-as-a-template.md) | Each research effort is its own repo, made from research-kit as a GitHub template | Accepted |
| [0006](0006-code-is-mit-or-apache-and-research-content-is-cc-by-4.md) | Code is MIT OR Apache-2.0, and research content is CC BY 4.0 | Accepted |
| [0007](0007-built-research-pages-get-an-axe-accessibility-check-in-ci.md) | Built research pages get an axe accessibility check in CI | Accepted |
| [0008](0008-no-wasm-core.md) | No Rust/WASM core | Accepted |
| [0009](0009-no-http-api-of-our-own-third-party-scholarly-apis-are-consumed-only.md) | No HTTP API of our own; third-party scholarly APIs are consumed only | Accepted |
| [0010](0010-the-contact-email-for-scholarly-apis-is-a-local-uncommitted-setting.md) | The contact email for scholarly APIs is a local, uncommitted setting | Accepted |
| [0011](0011-the-published-site-is-held-to-the-highest-bar-and-the-build-proves-its-invariants.md) | The published site is held to the highest bar, and the build checks its invariants | Accepted |
| [0012](0012-two-kinds-of-research-effort-evidence-and-build-each-with-its-own-source-standards.md) | Two kinds of research effort, evidence and build, each with its own source standards | Accepted |
| [0013](0013-defining-the-effort-and-researching-it-revise-each-other.md) | Defining the effort and researching it revise each other | Accepted |
| [0014](0014-fetched-content-is-untrusted-data-and-every-effort-is-secured-end-to-end.md) | Fetched content is untrusted data, and every effort is secured end to end | Accepted |
| [0015](0015-nothing-lands-in-a-research-site-without-the-persons-agreement.md) | Nothing lands in a research site without the person's agreement | Accepted |
| [0016](0016-sources-are-summarised-in-our-own-words-and-linked-never-reproduced.md) | Sources are summarised in our own words and linked, never reproduced | Accepted |
| [0017](0017-uncertainty-is-stated-plainly.md) | Uncertainty is stated plainly: weak, mixed and missing evidence are findings | Accepted |
| [0018](0018-each-source-records-who-paid-for-it-and-any-conflicts.md) | Each source records who paid for it and any declared conflicts | Accepted |
| [0019](0019-the-walkthrough-lives-in-research-kit-and-cycle-in-links-to-it.md) | The walkthrough lives in research-kit, and cycle-in's quick start links to it | Accepted |
| [0020](0020-sites-are-built-with-zensical-from-an-mkdocs-compatible-config.md) | Sites are built with Zensical, from an mkdocs.yml it shares with Material | Accepted |
| [0021](0021-the-review-banner-shows-only-once-a-site-is-six-months-stale.md) | The review banner shows only once a site is six months stale | Accepted |
| [0022](0022-the-inherited-python-standard-replaces-this-projects-own.md) | The template's Python standard replaces this project's own | Accepted |
| [0023](0023-the-any-registry-is-adopted-and-turned-on-in-a-follow-up.md) | The `Any` registry is adopted, and turned on in a follow-up change | Accepted |
| [0024](0024-no-rust-core.md) | No Rust core | Accepted |
| [0025](0025-the-first-page-shows-the-answer-or-the-step-it-has-reached.md) | The first page shows the answer, or the step the research has reached | Accepted |

### Inherited standards (from the template; don't edit here)

| ADR | Title | Status |
|-----|-------|--------|
| [1000](1000-template-standards-adrs-are-inherited.md) | Template standards ADRs are inherited, numbered 1000 and up | Accepted |
| [1001](1001-project-conventions-is-the-canonical-standard.md) | project-conventions is the canonical provable-code standard | Accepted |
| [1002](1002-provable-is-a-four-rung-ladder.md) | "Provable" means a four-rung ladder, and a project claims only the rungs CI enforces | Accepted |
| [1003](1003-provable-plus-tier-verus-for-named-invariants.md) | Opt-in provable+ tier: Verus for named invariants, with a human-reviewed spec | Accepted |
| [1004](1004-kani-job-fails-without-harnesses.md) | The Kani CI job fails when there are no proof harnesses | Accepted |
| [1005](1005-every-ci-job-has-a-timeout.md) | Every CI job has a timeout: 30 minutes for proofs, 15 for the rest | Accepted |
| [1006](1006-cargo-runs-locked-in-ci.md) | Cargo runs with `--locked` in CI | Accepted |
| [1007](1007-one-day-crate-cooldown-via-cargo-min-publish-age.md) | New crate versions wait one day, via Cargo's native `min-publish-age` | Accepted |
| [1008](1008-build-scripts-are-the-rust-attack-surface.md) | Build scripts and proc-macros are treated as the Rust attack surface | Accepted |
| [1009](1009-miri-runs-without-secrets-or-shared-target-cache.md) | Miri runs without secrets and without a shared `target/` cache | Accepted |
| [1010](1010-typescript-stays-on-6-until-the-lint-gate-supports-7.md) | TypeScript stays on 6.x until the type-aware lint gate supports 7 | Accepted |
| [1011](1011-typescript-strictness-bar.md) | The TypeScript strictness bar matches what the repos already run | Accepted |
| [1012](1012-strictness-extras-offered-at-project-start.md) | Engineering-Strategy's TS extras are offered as an opt-in at every project start | Accepted |
| [1013](1013-node-24-lts-in-ci.md) | CI runs Node 24 LTS | Superseded by [ADR-1020](1020-ci-runs-the-active-lts-and-the-engines-floor-trails-it.md) |
| [1014](1014-npm-trusted-publishing-hygiene.md) | npm trusted publishing: bind by repository ID, never from comment- or fork-triggered workflows | Accepted |
| [1015](1015-logic-beyond-provable-lite-moves-to-a-rust-core.md) | UI logic that needs more than provable-lite moves into a Rust core compiled to WASM | Accepted |
| [1016](1016-pnpm-supply-chain-settings-stay-explicit.md) | pnpm supply-chain settings stay explicit, and major pnpm bumps are evaluated first | Accepted |
| [1017](1017-state-is-managed-facts-managed-position-derived-values.md) | State is managed facts, managed position and derived values, and a screen's transitions go through one pure, property-tested reducer | Accepted |
| [1018](1018-osv-scanner-reads-the-whole-lockfile.md) | OSV-Scanner is at least v2.7.0, and a scan is read by its package count, not just its verdict | Accepted |
| [1019](1019-http-apis-lint-against-a-vendored-api-standards-ruleset.md) | HTTP APIs are linted in CI against a vendored, pinned api-standards ruleset | Accepted |
| [1020](1020-ci-runs-the-active-lts-and-the-engines-floor-trails-it.md) | CI runs the Active LTS (Node 26); the engines floor stays one LTS behind (24) | Superseded by [ADR-1022](1022-ci-the-engines-floor-and-types-node-share-the-active-lts.md) |
| [1021](1021-projects-start-with-a-renovate-config.md) | Projects start with a Renovate config that encodes the standards it could break | Accepted |
| [1022](1022-ci-the-engines-floor-and-types-node-share-the-active-lts.md) | CI, the engines floor and `@types/node` all follow the Active LTS (Node 26) | Accepted |
| [1023](1023-routine-renovate-updates-merge-themselves.md) | Routine Renovate updates merge themselves once CI passes; majors stay manual | Accepted |
| [1024](1024-the-template-ships-an-explicit-deny-toml.md) | The template ships an explicit `deny.toml`, and unmaintained crates are checked across the whole graph | Accepted |
| [1025](1025-security-fixes-wait-out-the-age-gate-by-default.md) | A security fix waits out the one-day age gate unless we're exposed and it's urgent | Accepted |
| [1026](1026-python-is-a-supported-language-run-through-uv.md) | Python is a supported language, always run through uv | Accepted |
| [1027](1027-python-strictness-bar-basedpyright-strict-and-ruff.md) | The Python strictness bar is basedpyright strict, ruff and ruff format, with no warnings | Accepted |
| [1028](1028-python-strictness-extras-offered-at-project-start.md) | Python's strictness extras are offered at every project start | Accepted |
| [1029](1029-python-line-requires-python-and-python-version-move-together.md) | CI, `.python-version` and the `requires-python` floor share the newest stable Python line | Accepted |
| [1030](1030-uv-installs-locked-and-new-releases-wait-one-day.md) | uv installs are locked in CI, and new releases wait one day, set explicitly in `pyproject.toml` | Accepted |
| [1031](1031-source-builds-are-the-python-attack-surface.md) | Source builds are Python's install-script surface, so uv installs wheels only | Accepted |
| [1032](1032-python-advisories-are-checked-by-pip-audit-and-osv-scanner.md) | Python advisories are checked by pip-audit and OSV-Scanner, and every ignore is written in both | Accepted |
| [1033](1033-pypi-trusted-publishing-from-a-protected-environment.md) | Publishing to PyPI uses trusted publishing from a protected environment, never a token | Accepted |
| [1034](1034-provable-lite-has-a-python-form.md) | provable-lite has a Python form, and symbolic search strengthens rung 3 without reaching rung 4 | Accepted |
| [1035](1035-python-logic-beyond-provable-lite-moves-to-a-rust-core.md) | Python logic that needs more than provable-lite moves into a Rust core | Accepted |
| [1036](1036-no-behaviour-analysing-dependency-scanner-yet.md) | No behaviour-analysing dependency scanner yet; revisit when a compromise reaches a version range in use | Accepted |
