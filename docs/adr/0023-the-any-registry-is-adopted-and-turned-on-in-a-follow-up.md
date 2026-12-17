# ADR-0023: The `Any` registry is adopted, and turned on in a follow-up change
- Status: Accepted
- Date: 2026-12-16
- Deciders: Ryan

## Context
[ADR-1028](1028-python-strictness-extras-offered-at-project-start.md) asks every Python project to say
yes or no to an `Any` registry. With basedpyright's `reportAny` and `reportExplicitAny` on, this code
gives 64 `reportAny` errors (counted 2026-12-16), nearly all parsed JSON from the scholarly APIs. That's
the boundary where a misread field would misreport evidence. Accessibility checks, the other extra, are
already in place ([ADR-0007](0007-built-research-pages-get-an-axe-accessibility-check-in-ci.md)).

## Decision
**Yes.** `reportAny` and `reportExplicitAny` become errors, the API responses get `TypedDict`s or
validating constructors, and any `Any` that remains is justified inline and listed in
`docs/any-registry.md`. It's done in a **separate change after the standards adoption**, so the
standards change and the code change are reviewed apart.

## Consequences
- Until that change lands, an `Any` passes CI here. PROGRESS tracks it as the next code step.
