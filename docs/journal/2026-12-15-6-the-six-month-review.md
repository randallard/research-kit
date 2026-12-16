# 2026-12-15 (6): the six-month review

Worklist step 6, after Ryan committed steps 4 and 5 (`213ecfe`; CI green, including the first
run of the `research site` job with lychee, axe and Chromium on GitHub).

## What was built

- **`research-kit review`**: `status` says when the review is due, and writes it to
  `$GITHUB_OUTPUT` in Actions; `stamp` sets `extra.research.stale` for one build; `done` sets
  `last_reviewed` to today. Due means six calendar months on, clamped to the month's end
  (31 August is due 28 or 29 February). The date logic is pure, in `core/review.py`, with
  Hypothesis properties.
- **The banner** shows only when `review_banner` and `stale` are both true. It links to the
  repo's CONTRIBUTING and to research-kit's walkthrough. `init-topic` records the repo's address
  as `extra.research.repo`, working it out from a github.io site URL, or from `--repo-url`.
- **CI** stamps before the build, and now also runs weekly and on demand.
- **`research-review.yml`** opens, bumps or closes the review issue, and re-enables both
  scheduled workflows. It's skipped in research-kit itself.
- **`CONTRIBUTING.md`**, a PR template, the issue text, walkthrough section 4, and a review
  section in the skill.

## A change from what Ryan chose

Ryan picked the recommendation: the Action commits `review_banner: true` when the site goes
stale, and the review sets it back. Building it showed three problems:
- a push made with `GITHUB_TOKEN` doesn't start other workflows, so the site wouldn't rebuild
  and the banner wouldn't appear;
- the Action would need `contents: write`;
- branch protection would refuse the push.

Stamping `stale` at build time gives readers exactly what Ryan chose (a banner only on a stale
site, static HTML, no JavaScript) without those problems. It's recorded in ADR-0021 and flagged
for Ryan's review.

## Found on the way

- **GitHub disables schedules in a public repo idle for 60 days,** which is exactly a stale
  research site. The review workflow re-enables both schedules each week. That this resets the
  clock comes from community tools (gh-workflow-immortality), not GitHub's documentation.
  GitHub emails the owner before disabling, so a failure would be noticed.
- **MiniJinja renders the banner fine with `{% set repo = r.repo if r.repo else r.kit %}`.**
  Checked by building a scratch copy with `stale: true`. axe passes it in both schemes.

## Checked

ruff, basedpyright (0 errors), 65 tests, `research-kit check`, the strict build, docs hygiene,
axe on a stale build, and an end-to-end `init-topic` on a scratch copy (build kind) that passes
`check` and builds.

## Not yet

- The workflows have only run locally in pieces. Seeing them work needs a topic repo on GitHub:
  run `gh workflow run research-review.yml` there.

## After the commit: lychee and private repos

CI on `77d266a` failed in lychee: the example's "how to contribute" link to research-kit's
`CONTRIBUTING.md` is a 404 to an anonymous request while the repo is private. ADR-0021 expected
this only for private topic repos; it hit research-kit first, and the first topic repo will be
private too (Ryan, step 7). The fix gives the lychee step the job's read-only `GITHUB_TOKEN`,
which lychee uses only for GitHub links and which can read the repo the workflow runs in.
Checked locally: anonymous, one 404; with a token, none.
