# ADR-0005: Each research effort is its own repo, made from research-kit as a GitHub template
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (interview at project start, with Claude)

## Context
Research efforts are independent: each has its own question, sources, review dates and readers.
Some are related. New ones should be easy for anyone to start, not only Ryan.

## Decision
- **research-kit is a GitHub template repository.** A new effort starts with
  `gh repo create research-<topic> --template randallard/research-kit`.
- **One repo per research effort, named `research-<topic>`.** Related efforts are linked rather
  than nested: a short `extra.related` list in `mkdocs.yml` shows on the index and the
  looking-ahead page and goes into `research.json`.

## Alternatives considered
- **A "new topic" command that stamps out only the site.** Rejected for now: it is more to build,
  and topic repos would lose the skill and scripts they need.
- **Topics as folders in one repo.** Simpler at first. Rejected: review dates, banners,
  contributors and Pages sites are all per effort.
- **A hub repo above related efforts.** Deferred: there's no need until enough sites exist.

## Consequences
- Every topic repo carries the skill, rules and scripts, as they were when it was made.
  Improvements reach it only by pulling from research-kit, as the template-drift habit already
  does for cr-ci-cd projects.
- **Promotion condition:** if topic repos drift badly from research-kit, revisit the
  "new topic command" alternative, or a shared package for the scripts.
