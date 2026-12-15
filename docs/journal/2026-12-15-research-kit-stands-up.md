# 2026-12-15: research-kit stands up

## Why it exists

Ryan wants a way to do good research and publish it as a public site that is useful and easy to
read. Each research effort can be tied to what it's used for: a skill in cycle-in, or a post in
cycle-in-site.

The idea grew in `work/kiss-ai` (journals 2026-12-14 and 2026-12-15). It joins three things:
- kiss-ai's "documentation-building search" idea, which became the research partner;
- the patterns of a docs site built earlier at work: an index that summarises everything,
  glossary tooltips, and an interview-style build;
- cycle-in's research stories. R1's in-app notebook was withdrawn in favour of this.

## What happened

- Created `randallard/research-kit` from `cr-ci-cd-rust-typescript-template`, private for now.
- Ran the new-project interview. Ryan chose:
  - Python via uv for the scripts;
  - research-kit as a template repo, one repo per effort;
  - CC BY 4.0 for prose;
  - axe in CI.

  The rest followed from decisions already made in kiss-ai: MkDocs on Pages, related efforts as
  links, the contact email kept local, and review after six months.
- Recorded ADRs 0001–0010, one decision each.
- Replaced the template README and PROGRESS, and added the CC BY notice and `.env.example`.
  Added a `template` remote and removed the `new-project` skill.

## Left open

These are in PROGRESS: the exact uv cooldown setting, whether OpenAlex wants a key, when to go
public, and the shape of `research.json`.
