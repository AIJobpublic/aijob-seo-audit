#!/usr/bin/env python3
"""
Char-shingling Jaccard similarity check for suspected near-duplicate pages —
built for the common case of templated/programmatic content (e.g. one
template stamped out for 15 different stock tickers, product SKUs, or
city names). Bundled SEO tools that try to crawl-and-compare a whole site
tend to be fragile (the one used on gulicalc.com silently returned 0 pages
crawled); a direct, targeted pairwise check on 2-3 representative pairs is
faster and more honest about what it actually verified.

This does NOT tell you content is good — only that two pages aren't
suspiciously identical. A 15% overlap is normal (shared boilerplate: labels,
formulas, disclaimers). Above ~40-50% char-shingle overlap on the main
content area is worth a manual look.

Usage:
    python3 duplicate_content_check.py page_a.html page_b.html
    python3 duplicate_content_check.py page_a.html page_b.html --selector main
"""
import argparse
import re
import sys

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("Missing dependency: pip install beautifulsoup4", file=sys.stderr)
    sys.exit(1)


def extract_text(path, selector):
    html = open(path, encoding="utf-8").read()
    soup = BeautifulSoup(html, "html.parser")
    node = soup.find(selector) or soup
    return re.sub(r"\s+", " ", node.get_text(" ", strip=True))


def shingles(text, n=6):
    chars = list(text)
    return set(tuple(chars[i:i + n]) for i in range(len(chars) - n + 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page_a")
    ap.add_argument("page_b")
    ap.add_argument("--selector", default="main", help="Tag to extract main content from (try 'article' if 'main' is too broad)")
    ap.add_argument("--shingle-size", type=int, default=6)
    args = ap.parse_args()

    a = extract_text(args.page_a, args.selector)
    b = extract_text(args.page_b, args.selector)
    sa, sb = shingles(a, args.shingle_size), shingles(b, args.shingle_size)

    if not sa or not sb:
        print("One or both pages had no extractable text — check --selector.")
        return

    jacc = len(sa & sb) / len(sa | sb)
    print(f"{args.page_a}: {len(a)} chars")
    print(f"{args.page_b}: {len(b)} chars")
    print(f"{args.shingle_size}-gram char-shingle Jaccard similarity: {jacc:.1%}")
    if jacc > 0.5:
        print("⚠️  High overlap — worth a manual read to confirm these aren't near-duplicate content.")
    elif jacc > 0.3:
        print("ℹ️  Moderate overlap — likely fine if this is templated/structured content, but spot-check.")
    else:
        print("✅ Low overlap — content is substantively different, not a duplicate-content risk.")


if __name__ == "__main__":
    main()
