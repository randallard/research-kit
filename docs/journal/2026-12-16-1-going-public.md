# 2026-12-16 (1): going public, and the flow for newcomers

Ryan asked to make everything public where it's going to live, with a visible note that the
system is still being verified and that issues and pull requests are welcome. He wants to test
the whole flow, from the quick start to research, from another computer.

## History rewritten before going public

Ryan chose to rewrite rather than publish the abstract. Commit `61650b3` (step 3) held a
copyrighted abstract (BJSM, free to read but not openly licensed) in two test fixtures, which
ADR-0016 forbids reproducing. `git filter-repo` replaced those two files in that commit with
the cleaned versions from `612ad5b`. Every commit was checked: no abstract text remains. Main
was force-pushed once while still private, and the 16 CI runs tied to the old commits were
deleted (Ryan agreed), so the Actions tab doesn't link back to the old commit. A mirror backup
was kept locally until this was confirmed.

GitHub's "Initial commit" lost its signature in the rewrite, so **every commit id changed**.
Earlier journal entries cite the old ids (they're append-only, so they stay as written):

| Old | New | What |
|---|---|---|
| `6318d80` | `72056c0` | Initial commit (from the template) |
| `f48485b` | `ffa82be` | architecture decided (ADRs 0001–0014) |
| `1026af4` | `5273a18` | research rules (RULES.md, ADRs 0015–0018) |
| `61650b3` | `d0b2aaf` | search scripts (the rewritten commit) |
| `612ad5b` | `1c73934` | keys stored once per computer, config command |
| `213ecfe` | `f2942f9` | site skeleton, lychee and axe, init-topic, the skill |
| `77d266a` | `f73cca6` | the six-month review, CONTRIBUTING, the PR template |
| `78fb533` | `42ccc90` | lychee uses the job's read-only token |

## What changed for newcomers

- **A standing notice:** `extra.research.notice` puts a line in every page's top bar,
  followed by a link to CONTRIBUTING: "Issues and pull requests are welcome". The template sets
  it to say the system is new and still being verified. `""` turns it off. It shares the bar
  with the stale banner when both apply. The same note heads the README and the walkthrough.
- **The walkthrough** gained section 0 (how cycle-in, cycle-in-site and research sites fit,
  and a newcomer's path through them), 5 (publish it: Pages and `DEPLOY_PAGES`) and 6 (on
  another computer). Its contents list was out of date and is current again.
- **`init-topic` puts a research section at the top of `CLAUDE.md`,** so a new Claude Code
  session in a topic repo goes to the research partner. Setting up research-flexibility showed
  that the inherited `CLAUDE.md` only talks about code. The topic README now links to the
  walkthrough.
- The second lesson from research-flexibility, that a new repo's first CI fails because the
  example links to research-kit's CONTRIBUTING, goes away now that research-kit is public.

## Checked

ruff, basedpyright (0 errors), 65 tests, `research-kit check`, the strict build, and axe with
the notice alone and with the notice and stale banner together (0 violations).

## Later: research-kit's tests in a topic repo

Running the inherited tests in research-flexibility found four failures, so its CI would have
gone red: the skeleton test pinned today as 2026-12-15 (the topic was set up on the 16th), and
three `init-topic` tests copy research-kit's unprepared state, which a topic repo no longer has.
The skeleton test now uses the real date and checks whichever site the repo holds. The three
skip in a topic repo, with the reason given. All of research-kit's code, tests, template and CI
were copied into research-flexibility by hand: a topic repo doesn't receive kit updates by
itself yet (PROGRESS, kit lesson 3).
