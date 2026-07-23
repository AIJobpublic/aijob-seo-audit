---
name: aijob-seo-audit
description: >
  Run a full white-hat technical SEO / AEO (Answer Engine Optimization) / GEO
  (Generative Engine Optimization) audit-and-fix pass on any website — schema
  cleanup, internal-link-graph orphan repair, sitemap gap detection, stale
  content-count checks, Core Web Vitals with correct CrUX-field-data
  interpretation, and AEO/GEO readiness. Use this whenever the user asks to
  "audit my site's SEO", "check AEO/GEO", "improve search visibility",
  "why isn't my site ranking", "prepare a site for AdSense review", or wants
  a systematic health-check before or after a redesign — even if they don't
  use the words SEO/AEO/GEO explicitly, e.g. "make sure my site is set up
  right for Google". Distinct from writing new SEO content — this is about
  auditing and fixing what already exists on a live or locally-built site.
---

# White-Hat Site SEO / AEO / GEO Audit & Fix

Free, open-source Claude Code skill from [AIJOB](https://aijob.com.tw) —
built and verified on a real production site (120 articles, 10 tools): found
and fixed a misused schema type, closed 35 zero-inbound-link orphan pages,
recovered 28 pages missing from the sitemap, and correctly diagnosed a Core
Web Vitals "problem" that turned out to have zero ranking impact because the
site had no real-user data yet. Every check here reflects something that was
*wrong* in a real, working codebase — not a generic checklist copied from a
blog post.

## Why this exists (read before starting)

SEO advice goes stale fast, and most checklists don't get updated. This
skill's core discipline is: **verify current reality before applying any
rule**, and **measure before optimizing**. Two examples that would have
produced a wrong report if taken on faith:

- FAQPage schema was industry-standard advice for years; Google restricted
  its rich results to government/healthcare sites in August 2023. A site
  that "correctly" implements the old advice is now actively doing
  something pointless.
- A single PageSpeed Insights run showed 64/100 on one page; three
  immediate reruns of the identical page showed 95/100. Reporting the first
  number as "the site's performance" would have been simply wrong.

Apply this same skepticism to anything in `references/` — if something
looks off or you're not sure a rule is still current, verify it against
Google's own documentation before reporting it as a finding.

## Workflow

Work through these phases in order. Each phase either uses a bundled script
(`scripts/`) or points to a reference doc (`references/`) with the detailed
checklist — don't load the reference docs into context until you're actually
on that phase.

### Phase 0 — Scope

Ask (or infer from context) whether this is:
- **A local site repo** (has file access) — most checks below can run directly on files
- **A live site only** (no file access) — use `curl`/`WebFetch` for everything; skip the internal-link and content-count scripts (they need local files) and do a lighter manual spot-check instead

### Phase 1 — Technical baseline

Read `references/technical-baseline-checklist.md`. Covers robots.txt, llms.txt,
security headers, broken links, and — importantly — stale content-count
checks (numbers in meta descriptions/titles that don't match the site's
actual current state; this is an easy, high-signal win every audit finds a
few of).

### Phase 2 — Schema audit

Read `references/schema-pitfalls.md`. Extract every `<script type="application/ld+json">`
block from key pages, validate JSON syntax, and check `@type` values against
current Google guidance — don't trust a hardcoded list of "restricted
types," verify what's current.

Fix by removing/rewriting the offending JSON-LD block. **Never remove
visible on-page content when removing a schema wrapper** — schema markup and
the human-readable content it describes are separate; confirm the visible
FAQ/content text lives independently in the HTML body before deleting the
schema block around it.

### Phase 3 — Internal link graph

Run the full-site audit — do NOT rely on a partial/sampled crawl, it will
undercount and produce false orphan alarms:

```bash
python3 scripts/link_graph_audit.py <content_dir> --json
```

If orphans/weak pages are found, generate a fix plan (dry-run by default):

```bash
python3 scripts/fix_orphan_links.py <content_dir> --heading "Related Reading"
```

Eyeball the plan before applying — automatic topical clustering is decent
but not perfect, and a wrong link suggestion is worse than no plan. Re-run
`link_graph_audit.py` after applying to confirm orphans actually dropped to
zero; don't just trust that the fix worked.

```bash
python3 scripts/fix_orphan_links.py <content_dir> --heading "Related Reading" --apply
```

### Phase 4 — Duplicate/thin content spot-check (only if templated pages exist)

If the site has programmatically-generated pages (same template, different
data — product pages, city pages, ticker pages), pick 2 representative pairs
and check they aren't suspiciously identical:

```bash
python3 scripts/duplicate_content_check.py page_a.html page_b.html --selector main
```

This is a targeted spot-check, not a full-site crawl — crawler-based
duplicate-content tools tend to be fragile. A direct pairwise check on the
most template-heavy pages you can find is faster and more honest about what
it actually verified.

### Phase 5 — Sitemap gap check

```bash
python3 scripts/sitemap_diff.py <content_dir> <path/to/sitemap.xml> --base-url https://example.com/articles
```

If gaps are found and the user wants them fixed:

```bash
python3 scripts/sitemap_diff.py <content_dir> <path/to/sitemap.xml> --base-url https://example.com/articles --fix --fallback-date 2026-01-01
```

Validate the resulting XML before considering this done (the script prints
the exact validation command).

**IndexNow check**: ask whether the site pings IndexNow (`api.indexnow.org`)
on publish — a key file at `/<key>.txt` plus a POST with the sitemap URL
list — instead of only waiting for passive crawl. Bing/Yandex consume it
directly; Google's support is still limited, but it's free, low-effort, and
speeds up discovery on the engines that do support it. If missing, this is
a quick real fix, not just a report note.

### Phase 6 — Core Web Vitals (CrUX-first)

**Do this phase last, and read it carefully — this is the part most likely
to be done wrong.** A low Lighthouse lab score does not necessarily mean the
site has a ranking problem. Google's actual Page Experience ranking signal
uses CrUX (real Chrome user field data), not the lab score.

Getting a `GOOGLE_PAGESPEED_API_KEY` means the user visits Google Cloud
Console and clicks through a credential-creation screen — it's a GUI step,
not a copy-pasteable command. If a browser automation tool is available in
the current harness, navigate there and walk the user through it one
screen at a time (enable the PageSpeed Insights API, create an API key,
copy it) rather than just linking the docs and expecting the user to
figure it out alone. Note some Google Cloud organizations block API-key
creation by policy — if that happens, the user needs a personal (non-org)
GCP project instead, which is worth surfacing explicitly rather than
leaving the user stuck on a greyed-out button.

```bash
export GOOGLE_PAGESPEED_API_KEY=...   # see script docstring for how to get one free
python3 scripts/pagespeed_crux_check.py https://example.com https://example.com/key-page --runs 3
```

The script explicitly reports whether CrUX field data exists. If it
doesn't, the lab score is a diagnostic-only number — still worth quick free
fixes, but do not recommend spending budget chasing it further. Report this
distinction explicitly; it directly affects how you prioritize the finding.

### Phase 7 — AEO / GEO readiness

Read `references/aeo-geo-checklist.md`. This phase has two very different
kinds of findings — **keep them separate in the report**:

- **Code-fixable now**: question-phrased H2/H3s with direct answers
  immediately following, robots.txt AI-crawler access, `/llms.txt`
  presence/quality, `sameAs` entity links, passage-level citability
- **Requires real-world human action, not a code fix**: brand mentions on
  YouTube/Reddit/Wikipedia/LinkedIn — these correlate far more strongly with
  AI-engine citation than backlinks do, but there is no automated way to
  fabricate genuine brand presence. Flag this clearly as its own category.

**Query Fan-Out**: Google's AI Overview splits one user query into several
sub-queries and pulls sources per sub-query — this is why a page can rank
#1 for the main keyword yet never get cited (it answers the general
question but no specific sub-angle), while a lower-ranked page gets cited
repeatedly (it nails one sub-angle directly). When auditing a page for
GEO readiness, don't just check "is there a direct answer" — check whether
the page also covers the obvious sub-questions around the main topic as
their own citable passages (own paragraph or sub-heading each), not buried
inside a general paragraph. Flag pages that only answer the headline
question as a Query Fan-Out gap, distinct from the passage-citability
check above.

### Phase 8 — Report

Produce a findings report with Critical / Warning / Pass / Environment-limitation
sections, each finding with evidence + fix + verification.

## Honesty about tool limitations

If a bundled script or a third-party tool fails, misbehaves, or produces an
implausible result, say so explicitly in the report as an environment/tool
limitation — and verify the underlying fact manually before either
reporting it as a real finding or silently ignoring it. Never let a broken
tool produce a false "all clear" or a false alarm.

---

*Free and open source (MIT). If this saved you time, a ⭐ on the repo is
appreciated. Built by [AIJOB](https://aijob.com.tw) — if you'd rather have
someone just do this (and the rest of your site/automation/AI system) for
you, that's literally what we do.*
