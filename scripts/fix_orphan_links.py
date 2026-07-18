#!/usr/bin/env python3
"""
Fix orphan / weakly-linked pages by inserting "related reading" links from
topically-similar sibling pages — the same approach that took gulicalc.com's
35 zero-inbound articles to zero, verified by re-running link_graph_audit.py.

How clustering works (no site-specific config needed): pages are grouped by
Jaccard similarity of their title's significant words (CJK-aware: falls back
to character bigrams when no ASCII word-boundaries are found, since Chinese
titles don't tokenize on whitespace). This is intentionally simple — it needs
no per-site keyword taxonomy to be useful, though a real editor's judgment
will always beat automatic clustering, so ALWAYS eyeball the dry-run plan
before applying it. Bad link suggestions are worse than no plan at all.

Insertion is intentionally low-risk: it looks for an existing "related
reading" section (default heading text "延伸閱讀", override with --heading)
and inserts <li><a> before its closing </ul>. If a donor page has no such
section, this script skips it rather than guessing where to inject a new
one — different site templates put related-content blocks in wildly
different places, and a wrong guess can break page layout.

Usage (ALWAYS dry-run first):
    python3 fix_orphan_links.py <content_dir> --heading "延伸閱讀"
    python3 fix_orphan_links.py <content_dir> --heading "Related Posts" --apply

Requires link_graph_audit.py in the same directory.
"""
import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from link_graph_audit import audit, slug_of  # noqa: E402

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("Missing dependency: pip install beautifulsoup4", file=sys.stderr)
    sys.exit(1)


def tokenize_title(title):
    ascii_words = re.findall(r"[A-Za-z]{3,}|\d+", title)
    if len(ascii_words) >= 3:
        return set(w.lower() for w in ascii_words)
    # CJK fallback: character bigrams capture "配息" vs "配股" style overlap
    chars = re.sub(r"[^\w]", "", title)
    return set(chars[i:i + 2] for i in range(len(chars) - 1)) or {title}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def build_plan(audit_result, links_per_orphan=2):
    titles = audit_result["titles"]
    token_map = {slug: tokenize_title(t) for slug, t in titles.items()}
    has_heading_section = audit_result["_has_heading"]  # injected by main()

    targets = audit_result["orphans_zero_inbound"] + audit_result["weak_one_inbound"]
    donor_load = {}
    plan = {}  # donor_slug -> [(target_slug, target_title), ...]

    for target in targets:
        sims = []
        for slug in titles:
            if slug == target or not has_heading_section.get(slug):
                continue
            score = jaccard(token_map[target], token_map[slug])
            sims.append((score, slug))
        sims.sort(key=lambda x: (-x[0], donor_load.get(x[1], 0)))
        chosen = [s for _, s in sims[:links_per_orphan]]
        for donor in chosen:
            donor_load[donor] = donor_load.get(donor, 0) + 1
            plan.setdefault(donor, []).append((target, titles[target]))

    return plan


def apply_plan(content_dir, plan, heading, apply_changes):
    applied, skipped = 0, 0
    for donor_slug, items in plan.items():
        path_candidates = glob.glob(os.path.join(content_dir, f"**/{donor_slug}.html"), recursive=True)
        if not path_candidates:
            print(f"WARN: could not resolve file for {donor_slug}")
            continue
        path = path_candidates[0]
        html = open(path, encoding="utf-8").read()

        idx = html.find(heading)
        if idx == -1:
            skipped += len(items)
            continue
        ul_start = html.find("<ul", idx)
        if ul_start == -1:
            skipped += len(items)
            continue
        ul_open_end = html.find(">", ul_start) + 1
        ul_close = html.find("</ul>", ul_open_end)
        if ul_close == -1:
            skipped += len(items)
            continue

        ul_block = html[ul_open_end:ul_close]
        indent_match = re.search(r"([ \t]*)<li>", ul_block)
        indent = indent_match.group(1) if indent_match else "  "
        style_match = re.search(r'<a href="[^"]*"\s*(style="[^"]*")?', ul_block)
        style = style_match.group(1) if (style_match and style_match.group(1)) else ""

        new_lis = []
        for target_slug, target_title in items:
            href = f"/{os.path.relpath(content_dir, '.')}/{target_slug}" if content_dir != "." else f"/{target_slug}"
            if target_slug in ul_block:
                continue
            new_lis.append(f'{indent}<li><a href="{href}" {style}>{target_title}</a></li>')

        if not new_lis:
            continue
        insertion = "\n" + "\n".join(new_lis)
        new_html = html[:ul_close] + insertion + "\n" + html[ul_close:]

        print(f"{'APPLY' if apply_changes else 'PLAN '} {donor_slug}: +{len(new_lis)} links -> {[t for t, _ in items]}")
        if apply_changes:
            open(path, "w", encoding="utf-8").write(new_html)
        applied += len(new_lis)

    print(f"\n{'Applied' if apply_changes else 'Would apply'}: {applied} links. Skipped (no matching heading): {skipped}.")
    if not apply_changes:
        print("Dry run only — re-run with --apply to write changes.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content_dir")
    ap.add_argument("--heading", default="延伸閱讀", help="Text marking the related-links section header")
    ap.add_argument("--links-per-orphan", type=int, default=2)
    ap.add_argument("--apply", action="store_true", help="Actually write changes (default is dry-run)")
    args = ap.parse_args()

    result = audit(args.content_dir)
    files = glob.glob(os.path.join(args.content_dir, "**/*.html"), recursive=True)
    result["_has_heading"] = {}
    for f in files:
        slug = slug_of(f, args.content_dir)
        html = open(f, encoding="utf-8").read()
        result["_has_heading"][slug] = args.heading in html

    n_orphans = len(result["orphans_zero_inbound"])
    n_weak = len(result["weak_one_inbound"])
    print(f"Found {n_orphans} zero-inbound + {n_weak} one-inbound pages needing links.\n")
    if n_orphans == 0 and n_weak == 0:
        print("Nothing to fix.")
        return

    plan = build_plan(result, args.links_per_orphan)
    apply_plan(args.content_dir, plan, args.heading, args.apply)


if __name__ == "__main__":
    main()
