# BeSEO

[![Русский](https://img.shields.io/badge/%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-555555?style=for-the-badge)](README.md) [![English](https://img.shields.io/badge/English-FB5E01?style=for-the-badge)](README.en.md)

SEO, free promotion and measurement for a website, SaaS or Telegram bot — in one kit for your AI assistant. For vibe coders: people who built a product with AI and don't know how to get it found.

The AI goes through six steps with you, in order: technical audit → meaning, intents and visibility in AI answers (GEO) → measurement before launch → promotion plan → launch → weekly review. A report and a plan come first; changes only after your «ок» ("ok").

The kit itself — skills, checklists, templates — is written in Russian. SEO covers Google, Bing and Yandex.

Promotion works for any country. Platforms are chosen by your audience and its language, by type: your own videos and posts (Reels, TikTok, YouTube, a Telegram channel, X, Threads, LinkedIn), your own blog, communities and chats (Reddit, Discord, Slack, forums), launches, directories, a free mini-tool, collaborations, referrals, a newsletter. For a Russian-speaking audience there's a separate "Runet" section: vc.ru, Habr, Dzen, VK, MAX, Product Radar and Russian advertising rules.

## Why

Vibe-coded sites are often invisible to search: an empty page without JavaScript, no sitemap, identical titles, pages closed to AI bots, a link preview pointing to a test address. And promotion turns into "posted everywhere — nobody came" with no idea which channel worked. BeSEO puts checks, platform rules and measurement into one sequence where each step builds on the previous one.

## Installation

**1. Claude Code plugin (easiest)**

```
/plugin marketplace add mo184-daniil/BeSEO
/plugin install beseo@beseo
```

**2. Manually in Claude Code.** Copy four folders into your project's `.claude/` (or into `~/.claude/` for all projects): `agents/`, `skills/`, `knowledge/` and `scripts/`. The `knowledge/` and `scripts/` folders must sit next to `skills/` — the skills refer to them.

**3. Codex, Cursor and others.** Copy `skills/`, `knowledge/` and `scripts/` into the project's `.agents/`, and [AGENTS.md](AGENTS.md) into the project root (or append its contents to your own `AGENTS.md`). The agents in `agents/` work only in Claude Code; without them the skills run in the main conversation.

Scripts — Python 3.10+, no dependencies.

## What to tell the AI

| Say | What happens |
|---|---|
| `/beseo` or "check my SEO and help with promotion" | The whole path in order, with a stop before changes |
| "tech audit and plan" or "quick SEO check" | Only the technical part and only what matters → a plan; content, measurement and promotion later |
| "continue BeSEO" | Picks up where it stopped, using `.beseo/state.md` |
| `/beseo-audit` | Technical audit only; «повтор» ("repeat") — re-check after changes |
| `/beseo-content` | Intents, pages for real questions, GEO |
| `/beseo-measure` | Measurement: website or Telegram bot |
| `/beseo-promo` | Platforms for your audience: your own videos and posts, blog, communities, launches, directories, Runet; a 4-week plan, drafts and video scripts |
| `/beseo-fix` | Changes according to the agreed plan |
| `/beseo-launch` | Acceptance check and launch day |
| `/beseo-weekly` | Weekly review: what to keep, what to drop |

In the plugin the commands have a prefix: `/beseo:beseo`, `/beseo:beseo-audit` and so on.

The AI puts its working files into the `.beseo/` folder at the root of the working copy where it is open (in a git worktree — in the worktree, not in the main copy): report, plan, source codes, drafts. The folder gets a `.gitignore` with a single `*` right away — it stays out of git and the repository itself is not changed. Prefer something else — add `.beseo/` to `.git/info/exclude` (only on your machine) or to the project's `.gitignore`.

If the project already has its own SEO documents (a registry, a promotion plan, a UTM table), the AI finds them first, links to them and doesn't duplicate them. Your own counter (your own code that records UTM and first touch) counts as a counter too — it won't suggest adding Yandex Metrica on top of it.

The `check_site.py` script: each request waits up to 10 seconds, checking the sitemap pages takes at most 5 minutes (`--timeout`, `--max-time`), progress shows right away, and Cyrillic doesn't break on Windows — no need for `PYTHONIOENCODING` or `python -u`. Exit code 1 means "the site has ✗ findings", not a script failure. An address that didn't answer is shown as "?" (not checked) and listed in the "сеть" (network) block at the end, not as a site error. Site running on your machine — `check_site.py http://localhost:8000` (production-only checks are skipped with a note); not running yet — `check_site.py --local <folder>`, from the code. Requests run in 6 threads: two domains with 40–80 sitemap pages usually take under a minute. `--json .beseo/scan-<date>.json` saves the result, `--compare <previous file>` shows what changed since the last check — this is how the weekly review works. Whatever you decided to keep as is ("intended"), the AI writes to `.beseo/decisions.md`: the script doesn't count those findings.

The `consoles_csv.py` script parses a queries export from Search Console and Yandex Webmaster: what is almost in the top but gets no clicks, what dropped, what brings clicks. How to export — [knowledge/seo/consoles.md](knowledge/seo/consoles.md), section 5 (in Russian).

## What's inside

```
BeSEO/
├── AGENTS.md, CLAUDE.md        entry point for the AI
├── skills/                     main beseo + one per step
├── agents/                     5 thin Claude Code agents
├── knowledge/
│   ├── checklist/              INDEX.md + 18 groups of items (including TG — for a bot)
│   ├── seo/                    search consoles, GEO and intents, pages from a template
│   ├── templates/              robots.txt, llms.txt, JSON-LD, meta tags
│   ├── promo/                  promotion by type: your own content, blog, communities, launches, directories, more ways; Runet separately; leads, templates, rules
│   ├── measure/                source codes, Telegram bot, AI cost, weekly review
│   └── tools.md                free tools and other people's kits
├── scripts/
│   ├── check_site.py           quick check of a site, channel and bot (before deploy — http://localhost:<port> or from the code, --local)
│   ├── indexnow.py             submitting URLs to IndexNow (dry run by default)
│   └── consoles_csv.py         parsing a queries export from Search Console and Yandex Webmaster
├── tests/                      script tests on fixture sites: python -m unittest discover -s tests -v
├── .github/workflows/          the same tests on every push (Linux and Windows)
├── .claude-plugin/             plugin and marketplace manifest
└── SOURCES.md, THIRD_PARTY.md  sources and licenses
```

| Agent | What it does | Changes files? |
|---|---|---|
| `seo-tech-auditor` | Technical audit and re-check | no |
| `seo-content` | Intents, page copy, GEO | no, drafts |
| `seo-fixer` | Changes according to the plan after "ok" | yes |
| `promo-planner` | Platforms, promotion plan, launch | no, drafts |
| `measure` | Counters, goals, source codes; Telegram bot mode | after "ok" |

## What BeSEO doesn't do

- Doesn't publish posts, register accounts, submit to directories, or touch DNS and search consoles — you do that.
- Doesn't promise positions in search or in AI answers.
- Doesn't read `.env` or key files, installs nothing, doesn't use paid services without asking.
- Doesn't give legal advice. Audience in Russia — ad labeling, personal data and other legal matters are in the sister repository [BeRKN](https://github.com/mo184-daniil/BeRKN). EU and UK — a short note on consent for analytics in [knowledge/measure/README.md](knowledge/measure/README.md), section 3 (in Russian). Other countries — check local rules.

## Ethics

No sock puppets, fake reviews, hidden ads, bots or bought links. On platforms we write "I'm the author" or "I'm on the [product] team". The grey schemes from the videos the kit draws on are listed under "we don't do this": [knowledge/promo/platform-rules.md](knowledge/promo/platform-rules.md).

## Sources and license

Facts checked as of 2 December 2026; what couldn't be confirmed is marked **[не проверено]** (not verified) or **[вторично]** (secondary source). Videos — [SOURCES.md](SOURCES.md), other people's kits and their licenses — [THIRD_PARTY.md](THIRD_PARTY.md). License — MIT ([LICENSE](LICENSE)).

## About the author

Hi! I'm a motion designer and a team lead in performance advertising. I'm not a programmer: I build products with AI agents — just like the people this kit is for.

On my Telegram channel [беЦк](https://t.me/danil_betsk) (in Russian) I share how I build products with AI and post free resources.

[![Telegram: беЦк](https://img.shields.io/badge/Telegram-%D0%B1%D0%B5%D0%A6%D0%BA-26A5E4?logo=telegram&logoColor=white)](https://t.me/danil_betsk)

This kit is one of the steps before launch: security — [BeSecurity](https://github.com/mo184-daniil/BeSecurity), Russian law — [BeRKN](https://github.com/mo184-daniil/BeRKN), SEO and promotion — [BeSEO](https://github.com/mo184-daniil/BeSEO).
