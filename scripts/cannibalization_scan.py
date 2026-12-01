#!/usr/bin/env python3
"""掃出「同一個查詢詞底下有兩個以上自家頁面在拿曝光」的情況（關鍵字互搶 / cannibalization）。

為什麼要獨立寫一支：GSC 介面的「查詢」表與「網頁」表是分開的，
單看任何一張都看不出互搶——只有把 query × page 交叉拉出來才看得到。

判讀原則（細節見 references/cannibalization.md）：
  - 主頁（曝光最多的那頁）佔該詞曝光 ≥90% → 視為已收斂，不用處理
  - 品牌詞（導覽型查詢）多頁拿曝光是正常現象，用 --brand 排除
  - 最佳排名在 30 名以後的互搶先不用管，那是內容深度問題不是互搶問題

事前準備（使用者自己準備，這支腳本不附任何金鑰）：
  1. 在 Google Cloud 建一個 service account，下載 JSON 金鑰，並啟用 Search Console API
  2. 到 Search Console 的「設定 → 使用者和權限」，把 service account 的 email
     加成該資源的使用者（「受限」權限即可，只需要讀）
  3. pip install google-auth google-api-python-client

用法：
    export GSC_KEY=/path/to/your-service-account.json
    python3 cannibalization_scan.py --site sc-domain:example.com
    python3 cannibalization_scan.py --site https://example.com/ --days 7 --min-impr 8
    python3 cannibalization_scan.py --site sc-domain:example.com --key /path/to/key.json --brand "examplebrand,範例品牌"
    python3 cannibalization_scan.py --site sc-domain:example.com --json > cannibalization.json

--site 的格式要跟 Search Console 裡的資源名稱一致：
網域資源用 sc-domain:example.com，網址前置字元資源用 https://example.com/（結尾斜線要有）。
"""
import argparse
import datetime
import json
import os
import sys
from collections import defaultdict

SCOPE = ['https://www.googleapis.com/auth/webmasters.readonly']
PAGE_SIZE = 25000  # GSC Search Analytics API 單次回傳上限


def client(key_path):
    try:
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
    except ImportError:
        sys.exit('缺少套件：pip install google-auth google-api-python-client')
    creds = service_account.Credentials.from_service_account_file(key_path, scopes=SCOPE)
    return build('searchconsole', 'v1', credentials=creds, cache_discovery=False)


def pull(sc, site, start, end):
    """分頁把 query × page 全部拉下來。"""
    out = []
    start_row = 0
    while True:
        r = sc.searchanalytics().query(siteUrl=site, body={
            'startDate': start, 'endDate': end,
            'dimensions': ['query', 'page'],
            'rowLimit': PAGE_SIZE, 'startRow': start_row,
            'dataState': 'final',
        }).execute()
        got = r.get('rows', [])
        out += got
        if len(got) < PAGE_SIZE:
            break
        start_row += len(got)
    return out


def main():
    ap = argparse.ArgumentParser(description='GSC query × page 交叉掃描，找出多頁互搶的查詢詞')
    ap.add_argument('--site', required=True,
                    help='Search Console 資源名稱，例如 sc-domain:example.com 或 https://example.com/')
    ap.add_argument('--key', default=os.environ.get('GSC_KEY'),
                    help='service account JSON 金鑰路徑（也可用環境變數 GSC_KEY）')
    ap.add_argument('--days', type=int, default=28, help='往回看幾天（預設 28）')
    ap.add_argument('--lag', type=int, default=3,
                    help='結束日往前推幾天，避開 GSC 尚未定稿的資料（預設 3）')
    ap.add_argument('--min-impr', type=int, default=20,
                    help='一個詞的總曝光低於這個數就不看——量太小的波動是雜訊（預設 20）')
    ap.add_argument('--converged-share', type=float, default=0.9,
                    help='主頁曝光佔比達到這個值視為已收斂（預設 0.9）')
    ap.add_argument('--max-pos', type=float, default=30,
                    help='最佳排名比這個數差的詞先不列為互搶（預設 30）')
    ap.add_argument('--brand', default='',
                    help='品牌詞，逗號分隔；查詢詞包含任一個就排除（導覽型查詢多頁曝光是正常的）')
    ap.add_argument('--json', action='store_true', help='輸出 JSON')
    a = ap.parse_args()

    if not a.key:
        sys.exit('請用 --key 或環境變數 GSC_KEY 指定 service account 金鑰路徑（見檔頭說明）')
    key_path = os.path.expanduser(a.key)
    if not os.path.isfile(key_path):
        sys.exit(f'找不到金鑰檔：{key_path}')

    brands = [b.strip().lower() for b in a.brand.split(',') if b.strip()]

    end = datetime.date.today() - datetime.timedelta(days=a.lag)
    start = end - datetime.timedelta(days=a.days - 1)

    rows = pull(client(key_path), a.site, str(start), str(end))

    by_q = defaultdict(list)
    for r in rows:
        q, page = r['keys']
        by_q[q].append({
            'page': page, 'impr': r['impressions'], 'clicks': r['clicks'],
            'pos': round(r['position'], 1),
        })

    hits, brand_skipped, deep_skipped = [], [], []
    for q, pages in by_q.items():
        total = sum(p['impr'] for p in pages)
        if len(pages) < 2 or total < a.min_impr:
            continue
        if any(b in q.lower() for b in brands):
            brand_skipped.append(q)
            continue
        pages.sort(key=lambda x: -x['impr'])
        best_pos = min(p['pos'] for p in pages)
        if best_pos > a.max_pos:
            deep_skipped.append(q)
            continue
        share = pages[0]['impr'] / total
        hits.append({
            'query': q, 'total_impr': total,
            'clicks': sum(p['clicks'] for p in pages),
            'best_pos': best_pos,
            'pages': pages, 'top_share': round(share, 2),
            'converged': share >= a.converged_share,
        })

    # 還沒收斂、曝光大的優先——那些是處理了最有感的
    hits.sort(key=lambda h: (h['converged'], -h['total_impr']))

    if a.json:
        print(json.dumps({
            'site': a.site, 'start': str(start), 'end': str(end),
            'hits': hits, 'brand_skipped': brand_skipped, 'deep_skipped': deep_skipped,
        }, ensure_ascii=False, indent=1))
        return

    real = [h for h in hits if not h['converged']]
    print(f"\n  {a.site}　{start} ~ {end}（{a.days} 天）")
    print(f"  共 {len(by_q)} 個查詢詞；{len(hits)} 個有多頁拿曝光（曝光 ≥{a.min_impr}，"
          f"最佳排名 ≤{a.max_pos:g}），其中 {len(real)} 個尚未收斂\n")

    if not real:
        print('  沒有需要處理的互搶。')
    for h in real:
        flag = '[前10]' if h['best_pos'] <= 10 else '      '
        print(f"  {flag} 「{h['query']}」　曝光 {h['total_impr']}　點擊 {h['clicks']}　"
              f"最佳排名 {h['best_pos']}　主頁佔比 {int(h['top_share'] * 100)}%")
        for p in h['pages'][:4]:
            path = p['page'].replace('https://', '').replace('http://', '').replace('www.', '')
            print(f"         {p['impr']:>5} 曝光　排名 {p['pos']:>5}　{path}")
        print()

    conv = [h for h in hits if h['converged']]
    if conv:
        print(f"  （另有 {len(conv)} 個詞主頁已拿走 {int(a.converged_share * 100)}% 以上曝光，"
              f"視為已收斂：{'、'.join(h['query'] for h in conv[:6])}）")
    if brand_skipped:
        print(f"  （已排除 {len(brand_skipped)} 個品牌詞）")
    if deep_skipped:
        print(f"  （另有 {len(deep_skipped)} 個詞多頁曝光但最佳排名在 {a.max_pos:g} 名以後，"
              f"先當內容深度問題處理，不列為互搶）")

    print('\n  [前10] = 最佳排名已進前 10，這種互搶解掉最有感。'
          '\n  動手前先看 references/cannibalization.md：確認不是合併進行中、記下基準、設回收日。')


if __name__ == '__main__':
    main()
