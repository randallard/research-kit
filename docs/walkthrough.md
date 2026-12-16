# Walkthrough: researching something with research-kit

This is the walkthrough for researching a topic and publishing it as a site
([ADR-0019](adr/0019-the-walkthrough-lives-in-research-kit-and-cycle-in-links-to-it.md)). It
grows as the tools do. Only the sections marked ready describe something that works today.

1. [Get your keys](#1-get-your-keys): once per computer. **Ready.**
2. [Start a research repo](#2-start-a-research-repo): once per topic. **Ready.**
3. [Work it through with the research partner](#3-work-it-through-with-the-research-partner).
   **Ready, first version.**
4. Publish, review and contribute. *Written with the review tools (step 6).*

## 1. Get your keys

The search scripts ask public scholarly indexes for papers. Each key below is free and
optional: without one, the scripts still run, but with smaller allowances. **You only do this
once.** The keys go in one file on your computer, and every research repo you make uses that
file.

Keys and your email never go in a repo
([ADR-0010](adr/0010-the-contact-email-for-scholarly-apis-is-a-local-uncommitted-setting.md)).
The file below lives outside every repo, so it can't be committed by accident.

### What to get

| Setting | What it's for | Without it | Where to get it |
|---|---|---|---|
| `OPENALEX_API_KEY` | OpenAlex, the main search index | A small daily allowance, shared with everyone on your network | Sign in at [openalex.org/settings/api](https://openalex.org/settings/api) and copy the key. Free, with $1 of use a day: plenty for research by hand. |
| `RESEARCH_CONTACT_EMAIL` | Sent to Crossref and PubMed, so they can contact you rather than block you if something goes wrong | Works, but less politely | Your own email. No sign-up. |
| `NCBI_API_KEY` | PubMed | 3 requests a second instead of 10. Rarely matters | In your NCBI account's settings, under API Key Management. |

Get the key yourself, in your browser. If a tool or an AI offers to request one for you by
sending your email somewhere, decline: it's your account, and your address.

### Store them once

Create the file, readable only by you:

```bash
mkdir -p ~/.config/research-kit
touch ~/.config/research-kit/env
chmod 600 ~/.config/research-kit/env
```

Open it in your editor and add the settings you have, one per line:

```bash
OPENALEX_API_KEY=your-key-here
RESEARCH_CONTACT_EMAIL=you@your-address
NCBI_API_KEY=your-ncbi-key
```

(If you set `XDG_CONFIG_HOME`, the file is `$XDG_CONFIG_HOME/research-kit/env` instead.)

### Check it worked

From any research repo:

```bash
uv run research-kit config
```

It lists each setting as set or not set, and where it came from. It never prints the values.

### Overriding for one repo or one run

The first place that has a value wins:

1. **the environment**, for a single run: `OPENALEX_API_KEY=... uv run research-kit search ...`;
2. **a `.env` file in the repo**, for one repo only. It is git-ignored, and
   [`.env.example`](../.env.example) shows the format;
3. **your own file**, `~/.config/research-kit/env`, for everything else.

### If a key leaks

Revoke it where you got it, then make a new one and put it in the file. OpenAlex and NCBI both
let you regenerate a key from the same settings page.

## 2. Start a research repo

Each topic gets its own repo, made from research-kit:

```bash
gh repo create research-<topic> --template randallard/research-kit --public --clone
cd research-<topic>
uv sync
```

Then open Claude Code in it and say what you want to research. The research partner sets the
repo up with you. Underneath, it runs `research-kit init-topic`, which:
- sets the title, the question, the kind of effort (evidence or build), the site address and
  the repo's address;
- replaces the example research with blank pages;
- removes research-kit's own build history;
- starts the ledger, `docs/PROGRESS.md`, which is where the research stands.

The rules (`RULES.md`) and their reasons (`docs/adr/`) stay, because they apply to every topic.

## 3. Work it through with the research partner

Start a session and bring what you have. Any of these is a fine start:
- an intention: "I think I should get more physically flexible";
- a claim you met: "I saw this video and it says X";
- curiosity: "I wonder about Y";
- something to build: "I want an automated drone to survey my property".

The partner works it through with you, a step at a time:
- **define** what you really mean;
- **research** it, peer-reviewed evidence first;
- **verify** each source: it exists, it isn't retracted, and you can see who paid for it;
- **correct** misconceptions;
- **learn** the terms;
- **decide**;
- **propose** the skills and tasks that follow.

Nothing goes on the site until you agree to it. At the end of each session it updates the
ledger, so the next session picks up where you left off.

Before you push, preview the site with `uv run zensical serve`, and check it with
`uv run research-kit check`.

## 4. Keep it current: the six-month review

Research goes stale. Six months after the last review:
- **an issue opens** on the repo with the review checklist;
- **the site shows a banner** saying when it was last reviewed, inviting readers to contribute.

Do the review with the research partner ("let's do the six-month review"), or by hand from the
issue. When it's done, run `uv run research-kit review done` and commit. The issue closes
itself, and the banner comes down with the next build. `uv run research-kit review status` says
when the next one is due.

Readers can help in between: `CONTRIBUTING.md` tells them how to send newer evidence or a
correction as an issue or a pull request.
