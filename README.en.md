# aijob-seo-audit: Free Open-Source AI Website SEO/AEO/GEO Audit Tool

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-8A2BE2)](https://claude.com/claude-code)
[![GitHub stars](https://img.shields.io/github/stars/AIJobpublic/aijob-seo-audit?style=social)](https://github.com/AIJobpublic/aijob-seo-audit/stargazers)

> [繁體中文版 README](README.md)

**Is your site not ranking on Google and you don't know why?** This is a free, open-source white-hat SEO (search engine optimization) / AEO (answer engine optimization) / GEO (generative engine optimization) audit tool that lets your AI run a full check against any website — instead of dumping an unreadable score report on you, it finds the real problems, explains why they matter, and can generate fix suggestions automatically. Natively auto-triggers in [Claude Code](https://claude.com/claude-code); the underlying scripts also work standalone with Codex, Cursor, Gemini CLI, or any other AI tool, or fully manually (see Install below).

> Built by [AIJOB](https://aijob.com.tw) and verified on a real production site

## Contents

- [Why this isn't another checklist copied off the internet](#why-this-isnt-another-checklist-copied-off-the-internet)
- [Who this is for](#who-this-is-for)
- [What this skill does](#what-this-skill-does)
- [Install](#install)
- [Requirements](#requirements)
- [FAQ](#faq)
- [License](#license)

## Why this isn't another checklist copied off the internet

Most SEO checklists floating around online are theoretical — a long list of "things you should do" that nobody has actually verified the consequences of skipping. This rule set is different: every item was tested on a real, live production site (120 articles, 10 tools) and includes actual bugs that were found and fixed:

- FAQPage structured-data markup still in place — Google first restricted it to government/health sites in August 2023, and **from 2026-05-07 the FAQ rich result no longer appears in Google Search at all** ([official changelog](https://developers.google.com/search/updates)). Today it accomplishes nothing on any site.
- 35 out of 120 articles on the site were "orphan pages" — no other page linked to them, making them hard for both visitors and search engines to find.
- The sitemap was missing 28 pages that were already live, meaning Google might not even know they existed.
- A near-miss misdiagnosis of a "site speed problem" — Lighthouse scored only 67, but the real-user CrUX data Google actually ranks on didn't exist yet for this site, meaning that "67" had zero ranking impact at the time, and optimizing it further would have been wasted effort.

In short: this tool isn't about "what you theoretically should do" — it's about what actually costs a site real ranking and traffic.

## Who this is for

- **Small business owners / independent site owners managing their own site**: no technical background needed — just tell your AI "audit my site's SEO" and it runs the full process automatically.
- **Freelance SEO / web consultants**: use it as a standardized tool for cold outreach or client audits, producing a professional report in minutes.
- **Developers / growth teams**: all six scripts can be called independently and wired into your own CI pipeline or internal tooling.

## What this skill does

- 🧭 **Find the breakpoint before fixing anything (eight-ring model)**: walks the chain "demand → indexed → top 100 → top 10–20 → clicked → actually answered → takes action → converts", finds the first ring with no evidence of passing, invests only there, and tells you which part of this toolkit to run.
- 🕰️ **Check current state first**: Google Search Console numbers typically lag 2–3 days and are a period average, so a "problem" in the report may already be fixed and still converging. It checks redirects with curl, recent changes with git log, and whether the sitemap is clean before deciding to act.
- 🔍 **Technical baseline check**: robots.txt, llms.txt, security headers, broken links, stale-content detection (e.g. the homepage says "9 tools" but there are actually 10 now).
- 🏷️ **Structured data audit**: flags outdated or misused schema markup (e.g. FAQPage, which many people still use even though the FAQ rich result was removed from Google Search in 2026).
- 🔗 **Internal link graph audit (full site scan, not a sampled guess)**: scans the whole site to find orphaned pages, auto-clusters them by heading semantics, and generates fix suggestions — a sampled crawler systematically undercounts problems on pages it never reached, so only a full scan is accurate.
- 📄 **Sitemap gap check**: finds pages that were built but never added to the sitemap.
- 🎯 **AEO/GEO readiness**: makes your content easier for Google AI Overviews, ChatGPT, Perplexity, and similar generative engines to cite directly.
- ⚔️ **Keyword cannibalization scan**: when several of your own pages split impressions for the same query, rewriting titles does nothing — and this is only visible by crossing the query and page dimensions. A bundled script scans for it and filters out three false positives: already converging (top page ≥90% share), brand queries, and positions beyond 30.
- 🧪 **Experiment discipline and review dates**: change one thing at a time, record a baseline first, set a date to come back and verify (zero impressions → 4 weeks, existing impressions → 8 weeks, page merge → 2 weeks for convergence and 4 for ranking), and write down "what a miss means" up front.
- 📢 **No silently skipped AI platforms**: when actually testing AI engines for citations, any platform that couldn't be tested (login wall, quota, failed run) is named in the report — it never just lists the ones that worked so the report looks complete.
- ⚡ **Site speed check (including a commonly-skipped but critical read)**: doesn't just run Lighthouse — checks Google's real-user data (CrUX) first and tells you whether that score is actually affecting your ranking right now, so you don't waste budget optimizing a number that doesn't matter yet.

## Install

The six underlying Python scripts have nothing to do with any specific AI tool and are **not Claude Code-exclusive** — they run directly from the command line. The only difference is that automatic triggering is currently a Claude Code-only experience; with other tools you run the scripts manually and feed the results to your AI yourself.

### Option 1: Claude Code (auto-triggers)

```bash
git clone https://github.com/AIJobpublic/aijob-seo-audit.git
ln -s "$PWD/aijob-seo-audit" ~/.claude/skills/aijob-seo-audit
```

Once installed, telling Claude "audit my site's SEO/AEO/GEO" in your project (or "why isn't my site ranking," "check if my site is ready to be cited by AI," etc.) will trigger it automatically and interpret the results for you.

### Option 2: Codex, Cursor, Gemini CLI, or any other AI tool

```bash
git clone https://github.com/AIJobpublic/aijob-seo-audit.git
cd aijob-seo-audit
pip install beautifulsoup4 requests
python scripts/link_graph_audit.py --help   # each of the six scripts can be run standalone; see each script's header for usage
```

After running the scripts, paste the output to your AI tool of choice (or paste the full contents of `SKILL.md` as context) and ask it to interpret the report and generate fix suggestions. `SKILL.md` itself is written as interpretation logic for an AI to read — it isn't locked to any specific tool.

### Option 3: Fully manual, no AI required

The six scripts are independent, standalone Python programs — you can read their output and make your own judgment calls without any AI assistance at all.

## Requirements

- Python 3.8+, `pip install beautifulsoup4 requests`
- (Optional) A free Google PageSpeed Insights API key, for site-speed/CrUX checks — see the header of `scripts/pagespeed_crux_check.py` for how to get one; it's completely free with a 25,000-request daily quota.
- (Optional) The keyword cannibalization scan `scripts/cannibalization_scan.py` reads Google Search Console data. **You supply your own credentials — the tool ships with no account or key**:
  1. In Google Cloud, create a service account, download its JSON key, and enable the Search Console API
  2. In Search Console, go to Settings → Users and permissions and add the service account's email as a user (read access is enough)
  3. `pip install google-auth google-api-python-client`
  4. Run: `GSC_KEY=/path/to/key.json python3 scripts/cannibalization_scan.py --site sc-domain:yourdomain --brand "yourbrand"`

  No service account? In the Search Console Performance report, filter to one query and switch to the Pages tab to see how many pages share its impressions (one query at a time, spot-check only).

## FAQ

**Will this tool modify my site directly?**
No, it never pushes changes live automatically. Fix suggestions (e.g. filling in internal links) default to dry-run mode — it only produces a suggestion list. It only makes real changes if you review it and explicitly run it again with `--apply`.

**How is this different from Google Search Console?**
GSC tells you the "what" — impressions, clicks, ranking. This tool tells you the "why" — which specific technical issue is hurting your ranking or indexing, with concrete fix steps. They're meant to be used together: GSC surfaces the signal that something's wrong, this tool finds the root cause.

**Is FAQPage schema really unusable now?**
No site gets the FAQ rich result (the expandable Q&A shown directly in search results) anymore. Google first restricted it to government and health-authority sites in August 2023; according to Google Search Central's official changelog, **the feature no longer appears in Google Search starting 2026-05-07**, and its documentation was removed on 2026-06-15 (source: https://developers.google.com/search/updates ). Keeping the schema won't get you penalized, but it does nothing. The Q&A content itself can stay on the page for users to read; it just doesn't need the schema wrapper.

**The report says there's a problem — why does the tool tell me not to change anything yet?**
Because Search Console numbers usually lag 2–3 days and are an average over the whole window. A real case: a diagnosis said two pages were competing and needed a 301 — the git history showed the 301 had shipped ten days earlier and the numbers were just converging. Doing it again would have been wasted work and pushed the verification date back. So the tool checks current state first, then tells you whether to act.

**How long until I know whether a change worked?**
It depends on the starting point: pages with zero impressions → 4 weeks; pages that already have impressions → 8 weeks; merged pages → 2 weeks to check convergence, 4 weeks to check ranking. A single week's clicks is often just 0 or 1 — that's noise, don't draw conclusions from it.

**Why check CrUX before looking at the Lighthouse score?**
Lighthouse is a "lab score." Google's actual ranking signal is based on CrUX (real Chrome user experience data). Many small or new sites simply don't have enough traffic for CrUX data to exist yet — in that case, no matter how low the Lighthouse score is, it currently has zero ranking impact, and spending budget to optimize it is wasted.

## License

MIT License — free to use, modify, and distribute.

## Found this useful?

A ⭐ is the easiest way to show support. If you want someone to build out your entire website / automation / AI system for you, rather than handling audit results yourself, that's literally what [AIJOB](https://aijob.com.tw) does — [free technical consultation](https://lin.ee/ZTgJbYG).
