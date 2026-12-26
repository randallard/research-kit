# Walkthrough: researching something with research-kit

This is the walkthrough for researching a topic and publishing it as a site
([ADR-0019](adr/0019-the-walkthrough-lives-in-research-kit-and-cycle-in-links-to-it.md)). It
starts with your question, and asks for each other thing when you get to it.

> **New and still being verified.** These steps are being tried end to end right now, with the
> first research site. If a step doesn't work as written, [open an issue](https://github.com/randallard/research-kit/issues):
> issues and pull requests are welcome.

1. [What you need](#1-what-you-need): four things, once per computer.
2. [Start with your question](#2-start-with-your-question): once per topic.
3. [Work it through with the research partner](#3-work-it-through-with-the-research-partner).
4. [Get your keys](#4-get-your-keys), at the first search: once per computer.
5. [Publish it](#5-publish-it): turn on GitHub Pages.
6. [On another computer](#6-on-another-computer): pick up where you left off.
7. [Keep it current](#7-keep-it-current-the-six-month-review): the six-month review.
8. [Where this fits](#8-where-this-fits): cycle-in, your public site, and research sites.

## 1. What you need

This works in a terminal on a computer, not on a phone. The site it makes reads well on both.

- a free [GitHub account](https://github.com/signup), where your research and its site live;
- the [GitHub CLI](https://cli.github.com/), signed in: run `gh auth login` once;
- [uv](https://docs.astral.sh/uv/getting-started/installation/), which runs the search scripts;
- [Claude Code](https://code.claude.com/docs/en/overview), which runs the research partner.

## 2. Start with your question

Each topic gets its own repo, made from research-kit. Put a word or two for yours in place of
`<topic>`:

```bash
gh repo create research-<topic> --template randallard/research-kit --public --clone
cd research-<topic>
uv sync
claude
```

**The repo is public from the start:** your question, your notes as you go (`docs/PROGRESS.md`) and
the site's files. If it's too personal for that, put `--private` in place of `--public`. Publishing
the site on a free account means making the repo public then.

Then say what you want to find out, in your own words. Any of these is a fine start:
- an intention: "I think I should get more physically flexible";
- a claim you met: "I saw this video and it says X";
- curiosity: "I wonder about Y";
- something to build: "I want an automated drone to survey my property".

The research partner sets the repo up around your question, and asks what you mean by it.
Underneath, it runs `research-kit init-topic`, which:
- puts your question at the top of the site, with the steps under it and the first one marked;
- sets the kind of effort (evidence or build), the site address and the repo's address;
- removes the example research and research-kit's own build history;
- starts the ledger, `docs/PROGRESS.md`, which is where the research stands.

The rules (`RULES.md`) and their reasons (`docs/adr/`) stay, because they apply to every topic.

## 3. Work it through with the research partner

The partner works it through with you, in four steps. The site's first page shows them, with the
one you're on marked, until there's an answer:
1. **Say what the question means:** what you really want to know, and what it's for.
2. **Find the best evidence,** peer-reviewed first. [Keys](#4-get-your-keys) help from the
   first search on.
3. **Check each source, and correct what's wrong:** that it exists, whether it was withdrawn, and
   who paid for it. You learn the terms as they come up.
4. **Decide what to do,** and which skills and tasks follow.

Any step can send you back to the first one: what you find changes what you're asking.

Nothing goes on the site until you agree to it. At the end of each session it updates the
ledger, so the next session picks up where you left off.

Before you push, preview the site with `uv run zensical serve`, and check it with
`uv run research-kit check`.

## 4. Get your keys

Leave this until the first search. The search scripts ask public scholarly indexes for papers, and
each key below is free and optional: without one, the scripts still run, but with smaller
allowances. **You only do this once.** The keys go in one file on your computer, and every
research repo you make uses that file.

Keys and your email never go in a repo
([ADR-0010](adr/0010-the-contact-email-for-scholarly-apis-is-a-local-uncommitted-setting.md)).
The file below lives outside every repo, so it can't be committed by accident.

### What to get

| Setting | What it's for | Without it | Where to get it |
|---|---|---|---|
| `OPENALEX_API_KEY` | OpenAlex, the main search index | A small daily allowance, shared with everyone on your network | Sign in at [openalex.org/settings/api](https://openalex.org/settings/api) and copy the key. Free, with $1 of use a day: plenty for research by hand. |
| `RESEARCH_CONTACT_EMAIL` | Sent to Crossref and PubMed, so they can contact you rather than block you if something goes wrong | Works, but less politely | Your own email. No sign-up. |
| `NCBI_API_KEY` | PubMed | 3 requests a second instead of 10. Rarely matters | Free. [The steps](#an-ncbi-key-if-you-want-one) are below. |

Get the key yourself, in your browser. If a tool or an AI offers to request one for you by
sending your email somewhere, decline: it's your account, and your address.

### An NCBI key, if you want one

NCBI runs PubMed. Skip this unless searches are being slowed down.

1. [Sign up](https://account.ncbi.nlm.nih.gov/signup/) with an account you have already: Google, Microsoft, ORCID,
   Login.gov or your university. New accounts sign in that way, with no separate NCBI password.
2. Click your username at the top right of any NCBI page, then **Account settings**.
3. Scroll down to **API Key Management** and click **Create an API Key**.
4. Copy the key it shows. Each account has one key at a time.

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

## 5. Publish it

The site deploys from CI whenever you push to `main`, once you turn it on. GitHub Pages on a free
account needs the repo to be **public**.

1. In the repo on GitHub: **Settings → Pages → Source: GitHub Actions**.
2. **Settings → Secrets and variables → Actions → Variables:** add `DEPLOY_PAGES` with the value
   `true`.
3. Push. CI checks everything first (the content, every DOI, links, accessibility), then
   deploys to the `site_url` in `mkdocs.yml`, `https://<you>.github.io/<repo>/`.

Or from a terminal, with the [GitHub CLI](https://cli.github.com/):

```bash
gh api -X POST repos/<you>/<repo>/pages -f build_type=workflow
gh variable set DEPLOY_PAGES --body true
```

Until you're ready to publish, `uv run zensical serve` previews it at http://localhost:8000.

## 6. On another computer

Everything you need is in the repo, except your keys:

```bash
gh repo clone <you>/research-<topic>
cd research-<topic>
uv sync
uv run research-kit config    # which keys this computer has; see section 4 for any missing
```

Then open Claude Code and say "let's carry on". The research partner reads the ledger,
`docs/PROGRESS.md`, and picks up where the last session left off. Commit and push at the end of
each session, so the other computer has it.

## 7. Keep it current: the six-month review

Research goes stale. Six months after the last review:
- **an issue opens** on the repo with the review checklist;
- **the site shows a banner** saying when it was last reviewed, inviting readers to contribute.

Do the review with the research partner ("let's do the six-month review"), or by hand from the
issue. When it's done, run `uv run research-kit review done` and commit. The issue closes
itself, and the banner comes down with the next build. `uv run research-kit review status` says
when the next one is due.

Readers can help in between: `CONTRIBUTING.md` tells them how to send newer evidence or a
correction as an issue or a pull request.

## 8. Where this fits

Three projects work together. You can use any one of them alone.

| | What it is | Where you start |
|---|---|---|
| **[cycle-in](https://github.com/rk-cycle-in/cycle-in)** | An app for what to practise or revisit now: skills, efforts and their tasks. It runs in your browser and keeps your data there. | [Use it](https://rk-cycle-in.github.io/cycle-in/): its QuickStart, then **What next?** |
| **[cycle-in-site](https://github.com/rk-cycle-in/cycle-in-site)** | A template for your own public site of posts, on GitHub Pages. | cycle-in's **What next? → Start your public site**, or "Use this template" |
| **research-kit** (here) | A template for researching one topic well and publishing it as a site of findings, sources and decisions. | This walkthrough |

A typical path for a newcomer:
1. **In cycle-in,** take the QuickStart, then **What next? → Start an effort**, for example
   "get more flexible".
2. **Research the effort** here: sections 1 to 5 above. The research ends in decisions, and each
   decision proposes skills and tasks.
3. **Back in cycle-in,** add those skills and tasks under the effort, and practise them. (Later,
   cycle-in will read them from the research site's `research.json` itself.)
4. **On your public site,** post about it and link to the research site. In the research site's
   `mkdocs.yml`, list the post under `used_for`, so readers can go both ways.
