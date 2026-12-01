#!/usr/bin/env python3
"""
CrUX-aware Core Web Vitals checker — this is the single most important thing
this skill teaches: Google's Page Experience ranking signal uses CrUX (real
Chrome user field data), NOT the Lighthouse lab score PageSpeed Insights
shows you by default. A low lab score on a low-traffic site is often
completely irrelevant to ranking, because the site has no CrUX data yet —
verified on a real production site, where a "67/100" lab score turned out to have zero
ranking impact because loadingExperience/originLoadingExperience were both
empty. Chasing a synthetic lab number with no CrUX data is wasted client
budget; this script checks that BEFORE reporting a performance problem.

Also runs each URL multiple times by default — a single Lighthouse run can
be a one-off anomaly (seen firsthand: 64/100 on one run, 95/100 on the next
three, for the identical page/network conditions).

Get a free API key: console.cloud.google.com -> new project -> enable
"PageSpeed Insights API" -> Credentials -> Create API key. Restrict it to
"None" or "IP addresses" — NOT "Websites" (HTTP referrer restriction breaks
server-side/CLI calls, which have no Referer header).

Usage:
    export GOOGLE_PAGESPEED_API_KEY=AIza...
    python3 pagespeed_crux_check.py https://example.com https://example.com/pricing --runs 3
"""
import argparse
import json
import os
import sys
import time

try:
    import requests
except ImportError:
    print("Missing dependency: pip install requests", file=sys.stderr)
    sys.exit(1)

API = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"


def check_one(url, api_key, strategy, runs):
    scores, lcps = [], []
    field_data_present = False
    for i in range(runs):
        params = {"url": url, "strategy": strategy, "key": api_key, "category": "performance"}
        r = requests.get(API, params=params, timeout=90)
        data = r.json()
        if "error" in data:
            print(f"  run {i+1}: ERROR {data['error'].get('message')}")
            continue
        lh = data.get("lighthouseResult", {})
        score = lh.get("categories", {}).get("performance", {}).get("score")
        lcp = lh.get("audits", {}).get("largest-contentful-paint", {}).get("displayValue")
        scores.append(round(score * 100) if score is not None else None)
        lcps.append(lcp)
        le = data.get("loadingExperience", {})
        ole = data.get("originLoadingExperience", {})
        if "metrics" in le or "metrics" in ole:
            field_data_present = True
        if i < runs - 1:
            time.sleep(1)

    return {
        "url": url,
        "strategy": strategy,
        "lab_scores": scores,
        "lab_lcp": lcps,
        "score_variance": (max(scores) - min(scores)) if len(scores) > 1 and all(s is not None for s in scores) else 0,
        "has_crux_field_data": field_data_present,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--strategy", default="mobile", choices=["mobile", "desktop"])
    ap.add_argument("--runs", type=int, default=3, help="Repeat each URL this many times to catch anomalies")
    ap.add_argument("--api-key", default=os.environ.get("GOOGLE_PAGESPEED_API_KEY"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if not args.api_key:
        print("No API key. Set --api-key or GOOGLE_PAGESPEED_API_KEY env var. See script docstring for how to get one free.", file=sys.stderr)
        sys.exit(1)

    results = []
    for url in args.urls:
        print(f"Checking {url} ({args.strategy}, {args.runs} runs)...")
        res = check_one(url, args.api_key, args.strategy, args.runs)
        results.append(res)

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return

    print()
    for res in results:
        scores = [s for s in res["lab_scores"] if s is not None]
        print(f"=== {res['url']} ===")
        print(f"  Lab scores across {len(scores)} runs: {scores}  (variance: {res['score_variance']})")
        print(f"  LCP readings: {res['lab_lcp']}")
        if res["has_crux_field_data"]:
            print("  ✅ CrUX field data EXISTS for this page/origin — the lab score IS relevant to ranking. Worth optimizing.")
        else:
            print("  ⚠️  NO CrUX field data. Google's ranking signal isn't affected by this lab score yet — "
                  "the site doesn't have enough real Chrome traffic for Google to have collected field data. "
                  "Fix obvious wins (they're free), but don't burn client budget chasing this number further.")
        if res["score_variance"] and res["score_variance"] > 15:
            print(f"  ⚠️  High run-to-run variance ({res['score_variance']} pts) — treat the lowest single run as a possible anomaly, not the true baseline.")
        print()


if __name__ == "__main__":
    main()
