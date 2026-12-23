# Progress & Status

_Last updated: 2026-12-23_

## Status / next

**Standards:** last compliance review 2026-12-16: compliant on the Python adoption branch; its 1 gap, that it wasn't merged, is closed (#1) ([note](compliance/2026-12-16.md))

**2026-12-23: the site and the start, looked at as a visitor and a newcomer** (Ryan asked for a
design review of the whole flow), merged (#5). The
first page leads with the question, then the answer or the step reached
([ADR-0025](adr/0025-the-first-page-shows-the-answer-or-the-step-it-has-reached.md)).
The walkthrough and the skill start from the question, and leave keys to the first search. See
[journal](journal/2026-12-23-1-the-question-comes-first.md). cycle-in's *Research an
effort* quick start (step 8) is live too (rk-cycle-in/cycle-in#180). **research-flexibility keeps its old look**
(Ryan, 2026-12-23: leave it for now): bring it up to this when its research is picked up again. It's
at step 1, waiting on Ryan's four answers. This repo doesn't allow auto-merge, so its PRs are merged
by hand once CI passes.

**Next:**
1. Flexibility, when Ryan picks it up: his four answers, then its look and code brought up to this
   (what that takes is at the end of the 2026-12-23 journal).
2. The `Any` registry PR (ADR-0023).
3. Step 9: cycle-in reads `research.json`, once a research effort reaches a decision. It has the new
   `step` field.
4. A home copy of this repo and research-flexibility, with `gr create` from another machine.
5. How topic repos take kit updates (kit lesson 3, below).

**Status (2026-12-16): public on GitHub, and a template repo.** Steps 1 to 6 are done. Step 7
has started: the first topic repo, [research-flexibility](https://github.com/randallard/research-flexibility),
is set up and public, with its site on Pages. There's still no home copy (Next, above).

Before going public, history was rewritten to remove a copyrighted abstract from one old test
fixture, so **every commit id changed**. Journal `2026-12-16-1` maps old ids to new.

- **Steps 1 to 3:** scaffolding, the research rules, and the search scripts (`search`,
  `paper`, `pedro`, `config`).
- **Steps 4 and 5** (`f2942f9`): the site on Zensical (ADR-0020), `check`, `--online`,
  `export`, lychee and axe in CI, `init-topic`, and the research-partner skill.
- **Step 6** (`f73cca6`, `42ccc90`; ADR-0021): the banner once a site is six months stale,
  `research-kit review`, a weekly CI build, `research-review.yml`, CONTRIBUTING, the PR template.
- **2026-12-16:** a standing "new and still being verified" notice on every page, the README
  and the walkthrough; walkthrough sections 0 (how the three projects fit), 5 (publish) and 6
  (on another computer); `init-topic` writes a research section atop `CLAUDE.md`.

65 tests passed then; 72 do on 2026-12-23. axe finds no violations.

**2026-12-16 (later): adopting the template's Python standard (ADRs 1026–1035)** on branch
`adopt-python-standards-1026-1035`. ADR-0022 supersedes 0002 and 0003; ADR-0023 says yes to the
`Any` registry, switched on in a follow-up PR (64 `reportAny` today, nearly all parsed API JSON);
ADR-0024: no Rust core. Python 3.14 → 3.15, `no-build`, `required-version`, the two basedpyright
settings, pip-audit and the `python supply chain` job. All gates pass locally on 3.15.2 (65
tests), and the site builds. See journal `2026-12-16-2`. **Then:** the `Any` registry PR.

**Next:** step 7 continues in research-flexibility. Its first session is at Define, waiting
on Ryan's answers. Ryan is testing the flow from a fresh computer: walkthrough section 6, then
"let's carry on". Collect what goes wrong as research-kit issues.

**Kit lessons from step 7 so far:** (0) research-kit's own tests failed in a topic repo: fixed (journal `2026-12-16-1`). (1) a topic's `CLAUDE.md` said nothing about research:
fixed. (2) A new repo's first CI failed on a link to a private repo: gone now it's public.
(3) A topic repo copies research-kit's code at creation, and later kit changes don't reach it.
The notice and CLAUDE.md change were copied into research-flexibility by hand. This is the
template-propagation problem: decide how topic repos take kit updates (step 9 or later).

## Architecture

research-kit is a GitHub template repository. Each research effort is its own `research-<topic>`
repo made from it ([ADR-0005](adr/0005-each-research-effort-is-its-own-repo-made-from-research-kit-as-a-template.md)).
A repo holds:
- the research-partner skill;
- the rules;
- Python search scripts run with uv
  ([ADR-0001](adr/0001-the-search-scripts-are-python-run-with-uv.md));
- a static MkDocs Material site on GitHub Pages
  ([ADR-0004](adr/0004-research-is-files-in-git-and-sites-are-static-mkdocs-on-github-pages.md)).

- **Rigor tier:** provable-lite, in its Python form, now the template's standard
  ([ADR-0022](adr/0022-the-inherited-python-standard-replaces-this-projects-own.md),
  [ADR-1034](adr/1034-provable-lite-has-a-python-form.md)). Python 3.15; basedpyright strict, ruff
  (ADR-1027). The `Any` registry is adopted, to be switched on in a follow-up
  ([ADR-0023](adr/0023-the-any-registry-is-adopted-and-turned-on-in-a-follow-up.md)). No Rust core
  ([ADR-0024](adr/0024-no-rust-core.md)).
- **Storage:** files in git. Pull requests are the write path (ADR-0004).
- **Supply chain:** `uv sync --locked`, a one-day cooldown, wheels only, pip-audit beside OSV
  (ADR-1030 to ADR-1032).
- **Licences:** code MIT OR Apache-2.0, prose CC BY 4.0
  ([ADR-0006](adr/0006-code-is-mit-or-apache-and-research-content-is-cc-by-4.md)).
- **Accessibility:** axe on the built pages
  ([ADR-0007](adr/0007-built-research-pages-get-an-axe-accessibility-check-in-ci.md)).
- **No WASM core** (ADR-0008), and no API of our own (ADR-0009).
- **The contact email** is local and uncommitted (ADR-0010).
- **Reliability is enforced on the published site.** The build checks its invariants: citations
  resolve, source pages are complete, DOIs are live, and retractions are shown
  ([ADR-0011](adr/0011-the-published-site-is-held-to-the-highest-bar-and-the-build-proves-its-invariants.md)).
  It also explains why Python at provable-lite stands where TypeScript does.
- **Two kinds of effort, evidence and build,** each with its own source tiers. Build efforts add
  a sector page, implementation decisions and a security page
  ([ADR-0012](adr/0012-two-kinds-of-research-effort-evidence-and-build-each-with-its-own-source-standards.md)).
- **The definition and the research revise each other.** Each change to the definition cites
  its cause, and anything that depended on it is marked "to re-check"
  ([ADR-0013](adr/0013-defining-the-effort-and-researching-it-revise-each-other.md)).
- **Fetched content is untrusted data:** every citation is verified to exist, contributions run
  no workflows with secrets, and build efforts get a security page
  ([ADR-0014](adr/0014-fetched-content-is-untrusted-data-and-every-effort-is-secured-end-to-end.md)).

## Provability

Property-tested in `tests/test_merge_properties.py` and `tests/test_text.py` (Hypothesis):
- merging results never loses a DOI, and each DOI ends up in exactly one record;
- de-duplication is idempotent;
- a retraction flag from any source survives the merge;
- the result doesn't depend on the order the indexes answered in (`combine` is commutative and
  associative);
- ranking keeps every record and puts retracted ones last;
- cleaned text has no control characters, and cleaning is idempotent;
- DOI normalisation is idempotent;
- the parsers never crash on arbitrary JSON.

Not yet checked: the site's invariants (ADR-0011). They come with step 4.

## Worklist

The plan comes from `work/kiss-ai` (journal 2026-12-15).

1. ~~Stand up research-kit from the template~~. Done 2026-12-15.
2. **The research rules:** founding ADRs, plus `RULES.md`. Done 2026-12-15 (ADRs 0015–0018, Accepted).
   - one shared core, plus a tier list for each kind (evidence, build; ADR-0012);
   - the untrusted-content rules (ADR-0014).
3. ~~**The search scripts**~~. Done 2026-12-15. Semantic Scholar is deferred
   until there's a key (it rate-limits unauthenticated calls).
   - a pure core and HTTP clients, tested on recorded responses;
   - commands: `search`, `paper`, and a manual PEDro lookup;
   - the Python CI job: ruff, pyright, pytest, the site build, axe.
4. ~~**The site skeleton**~~. Done 2026-12-15, awaiting review (journal `-4`).
   - an index that summarises everything;
   - glossary tooltips;
   - `sources/`, `decisions/` and `ahead.md` (looking ahead, and what it's used for);
   - `research.json`;
   - `last_reviewed`;
   - `extra.related`.
5. ~~**The `research-partner` skill**~~. First version 2026-12-15, committed `f2942f9` (journal `-5`):
   - the three ways in;
   - the loop;
   - the interview rule;
   - a ledger per topic, so sessions can resume.
6. ~~**Review**~~. Built 2026-12-15, awaiting review (journal `-6`,
   [ADR-0021](adr/0021-the-review-banner-shows-only-once-a-site-is-six-months-stale.md)):
   - a weekly Action opens an issue once a site is six months past `last_reviewed`, bumps it
     monthly, and closes it after `research-kit review done`;
   - the banner shows only on a stale site, with links to CONTRIBUTING and the walkthrough. CI
     decides at build time (`research-kit review stamp`) and builds weekly. Ryan chose "the
     Action commits the flag"; building it showed a bot commit wouldn't rebuild the site, so
     ADR-0021 records the change;
   - `CONTRIBUTING.md` and a PR template.
7. **The first project, by the skill: running,** in research-flexibility ("more physically
   flexible"). The candidates were:
   - "a way to do good research and compile it in a public, useful, easy-to-read website";
   - "more physically flexible" (evidence);
   - "an automated drone to survey my property" (build).

   The order of the other two is not decided.
8. ~~**The walkthrough**, in research-kit's docs, and cycle-in's quick start that links to it~~
   (ADR-0019). Done 2026-12-23: it starts from the question, and cycle-in has *Research an effort*.
9. **The ties:** cycle-in reads `research.json`, and cycle-in-site posts link both ways.

## Open questions

- ~~How a topic repo sheds research-kit's own `docs/`~~. With `research-kit init-topic` (journal `-5`).
- ~~Whether uv's `exclude-newer` takes a relative duration~~. It does: `"1 day"`, recorded as
  `P1D` in the lock.
- ~~Whether OpenAlex asks for an API key~~. It has since 2026-02-13: `OPENALEX_API_KEY`, local.
- When to make the repo public: after the first project, or once the skeleton works.
  - Ryan, 2026-12-15: wait. **Before going public**, decide whether to rewrite `d0b2aaf`: its
    two fixtures still hold a paper's abstract (stripped since, ADR-0016). Rewriting it means a
    force-push and needs Ryan's OK. The commit emails are already public via cycle-in.
- The shape of `research.json`, worked out with cycle-in.

---

_History accretes below, oldest first. See [`journal/`](journal/README.md) for the narrative._

- 2026-12-15: created from the template. The new-project interview's answers are ADRs 0001–0010.
- 2026-12-15 (later): ADRs 0011–0014 added, and ADR-0004 gained the Pages limits. See the journal's `-2` entry.
- 2026-12-15: scaffolding committed (`ffa82be`), template flag on. Research rules drafted: `RULES.md` and ADRs 0015–0018 (Proposed).
- 2026-12-15: rules accepted. ADR-0019 proposed: the walkthrough lives here, and cycle-in links to it.
- 2026-12-15: step 3 written (search scripts and the Python CI job), awaiting Ryan's review. Both open API questions are answered. See journal `-3`.
- 2026-12-15: step 3 reviewed and committed. ADR-0019 accepted.
- 2026-12-15: CI on `d0b2aaf`: the Python job is green. The OSV scan is clean but went red on the SARIF upload (no code scanning on a private repo); fixed in the next commit.
- 2026-12-15: keys are stored once per computer in `~/.config/research-kit/env`. `research-kit config` shows where each comes from. The walkthrough is started with its "Get your keys" section.
- 2026-12-15: abstracts stripped from the fixtures (ADR-0016). Going public deferred (see Open questions).
- 2026-12-15: CI green on `1c73934`. Ryan chose Zensical over Material (ADR-0020). Site skeleton, content checks and the site CI job built, awaiting review. See journal `-4`.
- 2026-12-15: step 4 finished: lychee and axe in CI. axe caught a contrast failure in the theme, now fixed. Awaiting review.
- 2026-12-15: step 5's first version: the research-partner skill and `init-topic`. Awaiting review.
