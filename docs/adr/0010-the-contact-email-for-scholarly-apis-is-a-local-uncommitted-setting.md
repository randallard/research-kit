# ADR-0010: The contact email for scholarly APIs is a local, uncommitted setting
- Status: Accepted
- Date: 2026-12-15
- Deciders: Ryan Khetlyr (interview at project start, with Claude)

## Context
OpenAlex's faster access and Unpaywall ask callers for a contact email. Only the search scripts
call these APIs, on the machine of whoever runs them. The built sites never do, and neither does
cycle-in, which only reads `research.json`. The repos are public, and an address committed to
one gets scraped.

## Decision
- The contact email comes from the environment variable `RESEARCH_CONTACT_EMAIL`, or from a
  git-ignored local config file. Each user sets their own in their own copy.
- It is **never committed**: `.env.example` carries a placeholder.
- If it is unset, the scripts run whatever works without it and say what they skipped. Unpaywall
  needs it; OpenAlex only rate-limits without it.

## Consequences
- No personal data in any public repo.
- Whether OpenAlex has moved to API keys gets checked when the client is written. A key would
  follow this same rule.
