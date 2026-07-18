#!/usr/bin/env python3
"""
Diff a content directory against sitemap.xml to find pages that were built
but never added to the sitemap — a silent gap that means Google may never
discover them (found 28 missing pages this way on gulicalc.com; they were
all "vs-comparison" and "weekly-report" pages added after the sitemap
generator script was last touched).

Usage:
    python3 sitemap_diff.py <content_dir> <sitemap.xml> --base-url https://example.com/articles
    python3 sitemap_diff.py <content_dir> <sitemap.xml> --base-url https://example.com/articles --fix --priority 0.8
"""
import argparse
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
DRAFT_DIR_MARKERS = ("draft", "staging", "wip", "archive")


def is_in_draft_dir(path, content_dir):
    rel_parts = os.path.relpath(path, content_dir).split(os.sep)[:-1]
    return any(marker in part.lower() for part in rel_parts for marker in DRAFT_DIR_MARKERS)


def extract_date_from_html(path, fallback):
    html = open(path, encoding="utf-8").read()
    m = re.search(r"20\d\d-\d\d-\d\d", html)
    return m.group(0) if m else fallback


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content_dir")
    ap.add_argument("sitemap")
    ap.add_argument("--base-url", required=True, help="URL prefix pages should be reachable at, e.g. https://example.com/articles")
    ap.add_argument("--ext", default=".html")
    ap.add_argument("--fix", action="store_true", help="Write missing <url> entries into the sitemap")
    ap.add_argument("--priority", default="0.8")
    ap.add_argument("--fallback-date", default=None, help="Used when no date pattern is found in a page; defaults to today via caller-supplied value")
    args = ap.parse_args()

    ET.register_namespace("", NS)
    tree = ET.parse(args.sitemap)
    root = tree.getroot()
    ns = {"s": NS}

    sitemap_slugs = set()
    for url in root.findall("s:url", ns):
        loc = url.find("s:loc", ns).text
        sitemap_slugs.add(loc.rstrip("/").split("/")[-1])

    all_files = glob.glob(os.path.join(args.content_dir, f"**/*{args.ext}"), recursive=True)
    files = [f for f in all_files if not is_in_draft_dir(f, args.content_dir)]
    if len(all_files) != len(files):
        print(f"(Skipping {len(all_files) - len(files)} file(s) in draft/staging directories)")
    local_slugs = {os.path.basename(f)[: -len(args.ext)]: f for f in files}

    missing = sorted(set(local_slugs) - sitemap_slugs)
    print(f"Local pages: {len(local_slugs)}  |  In sitemap: {len(sitemap_slugs)}  |  Missing: {len(missing)}")
    for slug in missing:
        print(f"  - {slug}")

    if not missing:
        return

    if args.fix:
        if not args.fallback_date:
            print("\n--fix requires --fallback-date YYYY-MM-DD (used when a page has no date pattern in its HTML)", file=sys.stderr)
            sys.exit(1)
        for slug in missing:
            date = extract_date_from_html(local_slugs[slug], args.fallback_date)
            url_el = ET.SubElement(root, f"{{{NS}}}url")
            ET.SubElement(url_el, f"{{{NS}}}loc").text = f"{args.base_url.rstrip('/')}/{slug}"
            ET.SubElement(url_el, f"{{{NS}}}lastmod").text = date
            ET.SubElement(url_el, f"{{{NS}}}priority").text = args.priority
        tree.write(args.sitemap, encoding="UTF-8", xml_declaration=True)
        print(f"\nAdded {len(missing)} entries to {args.sitemap}. Validate before deploying:")
        print(f"  python3 -c \"import xml.dom.minidom as m; m.parse('{args.sitemap}'); print('XML valid')\"")


if __name__ == "__main__":
    main()
