# Progress & Status

_Last updated: 2026-12-15_

## Status / next

**Status:** scaffolded and committed (`f48485b`). Marked as a GitHub template repo. CI is
green. There's no home copy yet: `gr create` couldn't reach the home server.  The repo was created from `cr-ci-cd-rust-typescript-template`, and the
new-project interview ran on 2026-12-15. Its answers are ADRs 0001–0010. Nothing is built: no
skill, rules, scripts, site skeleton or Python CI. The repo is private on GitHub until there is
something worth showing.

**Step 3 is done:** reviewed by Ryan and committed. It holds the
search scripts (`search`, `paper`, `pedro`) and the `python fast gates` CI job: 31 tests
(Hypothesis properties, recorded responses), with ruff and basedpyright strict clean. See
journal `2026-12-15-3`.

**Steps 4 and 5 are done and uncommitted until Ryan reviews them** (journal `-4`, `-5`).
- **Step 4:** the site skeleton on Zensical (ADR-0020), `check`, `--online`, `export`, lychee
  and axe, all in the `research site` CI job.
- **Step 5:** the `research-partner` skill and `research-kit init-topic`. It turns a fresh copy
  of the template into a topic repo, with the ledger as its `docs/PROGRESS.md`.

56 tests pass. axe finds no violations.

**Next:** Ryan reviews and commits. Then step 6 (the six-month review issue, CONTRIBUTING, the
PR template), or go straight to step 7, the first project, to test the skill for real.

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

- **Rigor tier:** provable-lite, in its Python form
  ([ADR-0002](adr/0002-provable-lite-in-python-pure-core-hypothesis-strict-types.md)).
- **Storage:** files in git. Pull requests are the write path (ADR-0004).
- **Supply chain:** locked, with a one-day cooldown
  ([ADR-0003](adr/0003-python-dependencies-wait-one-day-and-are-locked.md)).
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
5. ~~**The `research-partner` skill**~~. First version 2026-12-15, awaiting review (journal `-5`):
   - the three ways in;
   - the loop;
   - the interview rule;
   - a ledger per topic, so sessions can resume.
6. **Review:**
   - a scheduled Action opens an issue after six months;
   - an optional banner shows the last review date, with links to the tools, the training and
     the PR process. **It shows only when a site is stale** (Ryan, 2026-12-15): the six-month
     Action sets `review_banner: true` when it opens the issue, and finishing a review sets it
     back to `false` with a new `last_reviewed`. Static HTML, no JavaScript; Zensical's
     templates can't read today's date, so the build can't decide this itself. Until step 6
     is built, the banner shows whenever `review_banner` is true, as it is in the example.
     Record it in an ADR when built;
   - `CONTRIBUTING.md` and a PR template.
7. **The first project, by the skill.** The candidates:
   - "a way to do good research and compile it in a public, useful, easy-to-read website";
   - "more physically flexible" (evidence);
   - "an automated drone to survey my property" (build).

   The order is not decided.
8. **The walkthrough**, in research-kit's docs. cycle-in gets a thin "Research this effort" quick
   start that links to it (ADR-0019, Accepted).
9. **The ties:** cycle-in reads `research.json`, and cycle-in-site posts link both ways.

## Open questions

- ~~How a topic repo sheds research-kit's own `docs/`~~. With `research-kit init-topic` (journal `-5`).
- ~~Whether uv's `exclude-newer` takes a relative duration~~. It does: `"1 day"`, recorded as
  `P1D` in the lock.
- ~~Whether OpenAlex asks for an API key~~. It has since 2026-02-13: `OPENALEX_API_KEY`, local.
- When to make the repo public: after the first project, or once the skeleton works.
  - Ryan, 2026-12-15: wait. **Before going public**, decide whether to rewrite `61650b3`: its
    two fixtures still hold a paper's abstract (stripped since, ADR-0016). Rewriting it means a
    force-push and needs Ryan's OK. The commit emails are already public via cycle-in.
- The shape of `research.json`, worked out with cycle-in.

---

_History accretes below, oldest first. See [`journal/`](journal/README.md) for the narrative._

- 2026-12-15: created from the template. The new-project interview's answers are ADRs 0001–0010.
- 2026-12-15 (later): ADRs 0011–0014 added, and ADR-0004 gained the Pages limits. See the journal's `-2` entry.
- 2026-12-15: scaffolding committed (`f48485b`), template flag on. Research rules drafted: `RULES.md` and ADRs 0015–0018 (Proposed).
- 2026-12-15: rules accepted. ADR-0019 proposed: the walkthrough lives here, and cycle-in links to it.
- 2026-12-15: step 3 written (search scripts and the Python CI job), awaiting Ryan's review. Both open API questions are answered. See journal `-3`.
- 2026-12-15: step 3 reviewed and committed. ADR-0019 accepted.
- 2026-12-15: CI on `61650b3`: the Python job is green. The OSV scan is clean but went red on the SARIF upload (no code scanning on a private repo); fixed in the next commit.
- 2026-12-15: keys are stored once per computer in `~/.config/research-kit/env`. `research-kit config` shows where each comes from. The walkthrough is started with its "Get your keys" section.
- 2026-12-15: abstracts stripped from the fixtures (ADR-0016). Going public deferred (see Open questions).
- 2026-12-15: CI green on `612ad5b`. Ryan chose Zensical over Material (ADR-0020). Site skeleton, content checks and the site CI job built, awaiting review. See journal `-4`.
- 2026-12-15: step 4 finished: lychee and axe in CI. axe caught a contrast failure in the theme, now fixed. Awaiting review.
- 2026-12-15: step 5's first version: the research-partner skill and `init-topic`. Awaiting review.
