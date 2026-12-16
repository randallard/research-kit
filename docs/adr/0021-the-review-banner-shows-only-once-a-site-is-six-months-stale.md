# ADR-0021: The review banner shows only once a site is six months stale
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (with Claude)

## Context
Worklist step 6 asked for a reminder to review each research site every six months, and an
optional banner with the last review date and links to the tools and the contribution process.

The first banner (step 4) showed on every page whenever `review_banner` was on. Previewing the
example site, Ryan asked why a day-old site carried it. A banner that's always there reads as a
warning about nothing, and readers learn to ignore it before it matters.

Two constraints shape how a banner can know a site is stale:
- **Zensical's templates can't read today's date** (ADR-0020), so the build can't decide by
  itself.
- **GitHub turns scheduled workflows off** in a public repo with no activity for 60 days. A
  stale research site is exactly such a repo, so a schedule alone would stop just when needed.

## Decision
The banner shows only once a site is stale: six calendar months after
`extra.research.last_reviewed` (clamped to the month's last day). `review_banner: false` still
turns it off entirely.

- **CI decides at build time.** `research-kit review stamp` writes `extra.research.stale` into
  CI's throwaway checkout before the build. The committed value stays `false`.
- **CI builds weekly** on a schedule, so the banner appears without anyone pushing.
- **`research-review.yml`** runs weekly. It opens an issue with the review checklist when the
  site is due, bumps it monthly, and closes it once the review is done. It also re-enables both
  scheduled workflows through the API, which resets GitHub's 60-day clock.
- **Finishing a review** is `research-kit review done`: `last_reviewed` becomes today, and the
  commit's build takes the banner down.
- The banner links to the repo's `CONTRIBUTING.md` (`extra.research.repo`, which `init-topic`
  works out from a github.io site URL) and to research-kit's walkthrough.
- Both workflows use only the default `GITHUB_TOKEN`, with the narrowest permissions
  (ADR-0014): `issues: write` for the reminder, `actions: write` for re-enabling.

## Alternatives considered
- **The Action commits `review_banner: true` when the site goes stale, and the review sets it
  back.** Recommended first, and chosen by Ryan in that form. Rejected on building it: a commit
  pushed with `GITHUB_TOKEN` doesn't start other workflows, so the site wouldn't rebuild; the
  push needs `contents: write`; and it fails under branch protection. Stamping at build time
  shows the reader the same thing with none of these.
- **A script in the page compares the date on each visit.** Rejected: JavaScript on every page
  for one line, and nothing at all when JavaScript is off.
- **Always on.** What step 4 shipped. Rejected for the reason above.

## Consequences
- A preview (`zensical serve`) shows no banner until the date passes, like the live site. To see
  it, run `research-kit review stamp` on a copy whose `last_reviewed` is old.
- The weekly build also re-runs lychee, so link rot is caught within a week. A failing link
  check blocks that week's deploy until it's fixed.
- The banner's CONTRIBUTING link is checked by lychee only while the banner shows. A private
  topic repo would fail it; research sites are public.
- Whether re-enabling a workflow really resets the 60-day clock is from community tools
  (gh-workflow-immortality), not GitHub's documentation. GitHub emails the owner before it
  disables a schedule, so a failure here is noisy, not silent.
