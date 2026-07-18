#!/usr/bin/env python3
"""
Full-site internal link graph audit — computes REAL inbound link counts per page
by parsing every HTML file's content area, not by trusting a partial crawler sample.

Why this exists: a partial crawl (e.g. depth-1, max-pages=20) will systematically
undercount inbound links for pages the crawler never reached, producing false
"orphan page" alarms. This script reads every file on disk once and builds the
true link graph — same cost as a partial crawl, correct result.

Usage:
    python3 link_graph_audit.py <content_dir> [--ext .html] [--content-selector article,main] [--json]

Example:
    python3 link_graph_audit.py ./articles --json > link_audit.json
"""
import argparse
import glob
import json
import os
import sys

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("Missing dependency: pip install beautifulsoup4", file=sys.stderr)
    sys.exit(1)


def slug_of(path, content_dir):
    rel = os.path.relpath(path, content_dir)
    return rel[:-5] if rel.endswith(".html") else rel  # strip .html


DRAFT_DIR_MARKERS = ("draft", "staging", "wip", "archive")


def is_in_draft_dir(path, content_dir):
    rel_parts = os.path.relpath(path, content_dir).split(os.sep)[:-1]  # exclude filename
    return any(marker in part.lower() for part in rel_parts for marker in DRAFT_DIR_MARKERS)


def audit(content_dir, ext=".html", content_selectors=("article", "main"), include_drafts=False):
    all_files = sorted(glob.glob(os.path.join(content_dir, f"**/*{ext}"), recursive=True))
    files = all_files if include_drafts else [f for f in all_files if not is_in_draft_dir(f, content_dir)]
    skipped = len(all_files) - len(files)
    if skipped:
        print(f"Skipping {skipped} file(s) in draft/staging directories (use --include-drafts to include them)", file=sys.stderr)
    if not files:
        raise SystemExit(f"No {ext} files found under {content_dir}")

    slugs = {slug_of(f, content_dir) for f in files}
    inbound = {s: 0 for s in slugs}
    outbound_map = {}
    titles = {}

    for f in files:
        slug = slug_of(f, content_dir)
        html = open(f, encoding="utf-8").read()
        soup = BeautifulSoup(html, "html.parser")

        h1 = soup.find("h1")
        titles[slug] = h1.get_text(strip=True) if h1 else slug

        content = None
        for sel in content_selectors:
            content = soup.find(sel)
            if content:
                break
        content = content or soup

        found_links = set()
        for a in content.find_all("a", href=True):
            href = a["href"].rstrip("/")
            # normalize to a slug relative to content_dir naming convention
            for candidate in slugs:
                if href.endswith(candidate) or href.endswith(candidate.split("/")[-1]):
                    found_links.add(candidate)
                    break
        outbound_map[slug] = found_links
        for target in found_links:
            if target != slug:
                inbound[target] = inbound.get(target, 0) + 1

    orphans = sorted([s for s in slugs if inbound.get(s, 0) == 0])
    weak = sorted([s for s in slugs if inbound.get(s, 0) == 1])

    return {
        "total_pages": len(slugs),
        "orphans_zero_inbound": orphans,
        "weak_one_inbound": weak,
        "inbound_counts": inbound,
        "outbound_map": {k: sorted(v) for k, v in outbound_map.items()},
        "titles": titles,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content_dir")
    ap.add_argument("--ext", default=".html")
    ap.add_argument("--content-selector", default="article,main",
                     help="Comma-separated tag names to search for the main content area, in priority order")
    ap.add_argument("--include-drafts", action="store_true",
                     help="Also scan files under draft/staging-looking directories (_drafts, staging, _wip, etc.)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    result = audit(args.content_dir, args.ext, tuple(args.content_selector.split(",")), args.include_drafts)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    print(f"Total pages: {result['total_pages']}")
    print(f"Zero-inbound (orphan) pages: {len(result['orphans_zero_inbound'])}")
    for s in result["orphans_zero_inbound"]:
        print(f"  - {s}  ({result['titles'].get(s, '')})")
    print(f"\nOne-inbound (weak) pages: {len(result['weak_one_inbound'])}")
    for s in result["weak_one_inbound"]:
        print(f"  - {s}  ({result['titles'].get(s, '')})")


if __name__ == "__main__":
    main()
