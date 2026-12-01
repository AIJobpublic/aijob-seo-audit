# 技術基礎檢查清單

這些是每次稽核第一輪就該做的，成本低、風險零，通常也是客戶最容易理解「有沒有做好」的部分。

## robots.txt

```bash
curl -s https://example.com/robots.txt
```
確認：
- 有沒有 `Sitemap:` 指向 sitemap.xml
- 沒有誤擋到重要頁面的 `Disallow`
- AI crawler（GPTBot、ClaudeBot、PerplexityBot、Google-Extended 等）是否明確允許（見 `aeo-geo-checklist.md` 的 GEO 段落）

## llms.txt

```bash
curl -s https://example.com/llms.txt
```
不存在可以列為低成本的加分項（一個 markdown 檔），內容要包含：網站定位一句話描述、主要分類頁面連結、關鍵事實。

**不要誇大它的效果**：Google Search Central 2026-06-15 的更新紀錄說明 Google 搜尋不需要 llms.txt（對 Google 搜尋的能見度或排名沒有正面、也沒有負面影響），為其他服務維護沒問題（出處：<https://developers.google.com/search/updates>）。報告裡把它歸在「給其他 AI 服務的加分項」，不要寫成影響 Google 排名的問題，也不要排成高優先級。

## 安全性標頭

```bash
curl -sI https://example.com | grep -i "strict-transport\|content-security\|x-frame\|x-content-type"
```
檢查：HSTS、CSP、X-Frame-Options、X-Content-Type-Options、Referrer-Policy。這些不太影響排名本身，但影響 Trustworthiness（E-E-A-T）與使用者信任度，也是專業度的訊號。

## 壞連結

抽測站內連結，不用全站爬，抽 20-30 條有代表性的（首頁、主要分類頁、幾篇內容頁）看有沒有 404/逾時。

## 內容量與陳舊資訊

**這是最容易被忽略、但客戶最在意的一類問題**：頁面上寫的數字（工具數量、文章篇數、案例數）跟網站實際狀態不一致。實測踩過的坑：

- 某頁 meta description 寫「9 大工具」，但網站其實已經有 10 個工具——這種數字會直接顯示在 Google 搜尋結果摘要裡，使用者看到的第一印象就是「這個網站沒在更新」
- 檢查方式：用 grep 找頁面上所有數字/計數用詞（「共 X 個」「N 篇」「X 大」），跟網站實際內容（掃資料夾、算真實檔案數）逐一核對

不要假設「網站主人自己會記得更新這些數字」——這類 staleness 幾乎每個稽核都會抓到幾個，值得每次都主動掃一輪。
