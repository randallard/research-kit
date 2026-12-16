# Walkthrough: researching something with research-kit

This is the walkthrough for researching a topic and publishing it as a site
([ADR-0019](adr/0019-the-walkthrough-lives-in-research-kit-and-cycle-in-links-to-it.md)). It
grows as the tools do. Only the sections marked ready describe something that works today.

1. [Get your keys](#1-get-your-keys): once per computer. **Ready.**
2. Start a research repo from the template. *Written with the site skeleton (worklist step 4).*
3. Work it through with the research partner. *Written with the skill (step 5).*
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
