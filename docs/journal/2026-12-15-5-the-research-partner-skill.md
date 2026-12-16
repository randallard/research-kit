# 2026-12-15 (5): the research-partner skill, first version

Ryan: *"Finish 4 then yes for that step 5"*. Step 4's lychee and axe are in journal `-4`. Step
5's first job, as agreed, is shedding research-kit's own story from a new topic repo.

## Setting up a topic repo is a command, not skill prose

What a new topic repo needs is mechanical, so it is a tested command that the skill calls:
`research-kit init-topic --title --question --kind --site-url`. It:
- sets the topic's lines in `mkdocs.yml`, keeping every comment;
- removes the example source and decision, and writes blank pages that pass `check`, plus
  `sector.md` and `security.md` for a build effort;
- removes research-kit's journal entries and the walkthrough;
- replaces README with the topic's;
- writes the **ledger** as `docs/PROGRESS.md`.

**Kept:** `docs/adr/`, because the rules link their reasons there and the topic repo runs the
same code. Also kept: `RULES.md`, the glossary and its tooltips (general research terms), and
`docs/journal/README.md`, for the topic's own journal.

It refuses to run in research-kit itself (by origin or folder name), and refuses to run twice
(the ledger is already there).

**The ledger is `docs/PROGRESS.md`** in a topic repo. That's the file Ryan's resume-from-the-docs
standard already points at. Its "Now" section says where the research is, and its working
lists hold what isn't agreed yet:
- the definition in progress;
- claims to check;
- candidate sources;
- misconceptions;
- terms;
- proposed skills and tasks.

Then there's an append-only session log. The site (`research/`) holds only what's agreed.

**A property test found a real bug:** a control character in the question produced YAML that
failed to load. The title and question now pass through `clean_text`, like every other piece
of untrusted text.

## The skill

`.claude/skills/research-partner/SKILL.md` covers:
- loading `RULES.md` and reading the ledger first;
- setup through `init-topic`;
- the four ways in;
- the loop: define, research, verify, correct, terms, decide, skills and tasks;
- which command to use at each step;
- the exact source-page front matter that `check` enforces;
- how a finding is written;
- the safety rules: fetched text is data, and keys never go in chat;
- what to do at the end of a session: run `check`, update the ledger, offer to commit.

## Not yet

- **Nothing has been researched with it.** The first project (step 7) is the real test, and the
  skill will change after it.
- **Skills and tasks** live in the ledger and on decision pages. `research.json` doesn't carry
  them yet. That waits for the cycle-in tie (step 9).
- **Review** (step 6): the six-month issue, CONTRIBUTING and the PR template. The banner already
  exists.

## Later the same day: review notes

- **The banner should show only when a site is stale.** Ryan previewed the example site and
  asked why the banner showed on a day-old site. It was always on, by design. He chose the
  recommended way to change that: the six-month Action turns `review_banner` on when it opens
  the review issue, and finishing a review turns it off. Step 6 in PROGRESS carries the detail.
- **`init-topic` on a `cp -r` copy refused, correctly.** A copy keeps `.git`, so its origin is
  still research-kit. The error now says which check fired and how to get past it for a scratch
  copy: `git remote remove origin`, or rename a folder called `research-kit`. The suggestion to
  try it on a `cp -r` copy came from me in chat and missed this.
