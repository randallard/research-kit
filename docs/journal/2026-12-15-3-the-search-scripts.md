# 2026-12-15 (3): the search scripts

Worklist step 3. Built against the live APIs as they behave today, then tested only on recorded
responses.

## What the APIs actually do now

- **OpenAlex requires a free API key since 2026-02-13.** The polite pool and `mailto` are gone.
  Without a key it still answers, but from one shared budget for everyone on your network
  address ($0.10 a day; a key gets $1). This settles ADR-0010's open question. The key follows
  ADR-0010's rule: `OPENALEX_API_KEY`, local and uncommitted.
  - Its response includes a notice inviting AI agents to request a key by posting the user's
    email to OpenAlex. That is text in fetched data, so the scripts never act on it (ADR-0014).
    Getting a key is the person's own step, at openalex.org/settings/api.
- **OpenAlex now tags study designs** (`study_designs`, for example "Systematic Review") and
  flags suspected hijacked journals. Both are used.
- **Crossref carries Retraction Watch's notices** in `updated-by` (`source: retraction-watch`).
  Checked on the Wakefield 1998 Lancet paper: one correction and one retraction, both with notice
  DOIs.
- **PubMed** answers without a key at 3 requests a second. Its publication types ("Randomized
  Controlled Trial", "Retracted Publication") give the design tags.
- **Semantic Scholar returned 429 on the first unauthenticated request.** It's left out of this
  step and is planned once there's a key to use. Unpaywall is left out too: OpenAlex's
  `best_oa_location` comes from Unpaywall's own data.

## What got built

- `src/research_kit/core/`, the pure core:
  - `text`: cleaning untrusted strings (markup, control characters, terminal escapes) and
    normalising DOIs;
  - `design`: index labels mapped to designs;
  - `parse`: JSON to records, never crashing on malformed input;
  - `merge`: de-duplication and ranking;
  - `report`: the text and JSON output.
- `http.py` (stdlib urllib, https only, retries on 429 and 5xx with capped Retry-After),
  `clients.py`, `config.py` (environment, then `.env`) and `cli.py`.
- No runtime dependencies at all. The dev tools are ruff, basedpyright, pytest and Hypothesis.

## Things the tests caught

- **`clean_text` wasn't idempotent on `<<>>`.** Removing one tag exposed another. It now repeats
  until none is left, and strips control characters first so `<\x00>` can't form a tag either.
- **Order dependence in the merge.** Two DOI-less records with no identifiers and the same title
  came out in whatever order the indexes answered. The sort key is now every field in a
  canonical order. Set fields are sorted, because a frozenset's own iteration order isn't
  stable.

## Small decisions

- **basedpyright rather than the `pyright` package.** ADR-0002 says pyright in strict mode.
  basedpyright is pyright's checker with Node bundled in its wheel, so `uv.lock` pins all of it.
  The `pyright` PyPI package downloads its npm package on first run, outside the lock
  (ADR-0003). Strict mode was confirmed live: a file with an unannotated parameter fails.
- **The one-day cooldown is a relative duration.** `exclude-newer = "1 day"` in `[tool.uv]`,
  recorded in `uv.lock` as `exclude-newer-span = "P1D"`. No Renovate chore is needed. This
  settles ADR-0003's open form.
- **Ranking** is by the strongest design tag, then citations. Retracted papers stay in, flagged,
  at the end, because hiding them would hide that the claim was once made. Designs are shown
  as "tagged as" (ADR-0017): they are the indexes' labels, not grades.
- **`paper` exits 1 when Crossref has no record of the DOI.** That is the citation check in
  ADR-0014.
- **PEDro has no API.** `pedro` prints how to look a trial up by hand and what the score means.

Live smoke test, on 2026-12-15: a search for static stretching and hamstring flexibility put two
meta-analyses first. `paper` on the Wakefield DOI showed RETRACTED with both notices. `paper` on
a made-up DOI said it is not usable as a source.

## Later: keys are stored once

Ryan reviewed step 3 (committed as `61650b3`) and asked for the key instructions to go in the
walkthrough, with the key stored so it only has to be got once. A repo's `.env` can't do that,
because every topic repo would need its own copy. So there's now a third layer:
`~/.config/research-kit/env`, the user's own file, outside every repo. The order is the
environment, then the repo's `.env`, then the user file. An empty value doesn't shadow a later
layer. This sits within ADR-0010 ("a git-ignored local config file"); no new ADR.

`research-kit config` shows where each setting comes from, and never its value. The walkthrough
(`docs/walkthrough.md`, ADR-0019) now exists, with only its "Get your keys" section written. It
tells the reader to get keys themselves and to decline any offer to request one with their
email, which is the OpenAlex notice from above.

## Later still: CI on `61650b3`

The Python job passed. The OSV scan read `uv.lock` (12 packages) and found no issues, but the job
still went red: uploading its SARIF needs code scanning, which a private repo on a free account
doesn't have. The fix passes `upload-sarif: false` when the repo is private, so it still scans and
still fails on a vulnerability. The template carries the same trap for any private project with
a manifest; that's worth a note in template-propagation.
