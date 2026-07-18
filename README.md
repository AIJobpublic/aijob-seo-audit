# aijob-seo-audit

一個免費、開源的 **Claude Code Skill**：讓你的 AI 對任何網站跑一輪完整的白帽 SEO / AEO（答案引擎優化）/ GEO（生成式引擎優化）健檢，抓出問題、自動修，不是丟一份看不懂的報告給你。

不是網路上抄來的檢查表——每一項規則都在一個真實上線的網站（120篇文章、10個工具）上實測過，包含修過的真實錯誤：誤用已被 Google 限制的結構化資料標記、35 篇文章內部連結斷鏈、Sitemap 漏掉 28 個頁面、還有一次差點誤判的網站速度問題（後來發現根本不影響排名）。

## 這能幫你做什麼

- 🔍 **技術基礎健檢**：robots.txt、llms.txt、安全性標頭、壞連結、內容陳舊檢查
- 🏷️ **結構化資料稽核**：抓出過期或誤用的 schema 標記（例如很多人還在用、但 2023 年就被限制的 FAQPage）
- 🔗 **內部連結健檢**：全站掃描找出「孤立」的頁面（沒有其他頁面連過去），自動生成修復建議
- 📄 **Sitemap 缺漏檢查**：找出建好但忘記加進 sitemap 的頁面
- 🎯 **AEO/GEO 就緒度**：讓你的內容更容易被 Google 精選摘要、ChatGPT、Perplexity 這類工具引用
- ⚡ **網站速度健檢（含常被忽略的關鍵判讀）**：不只跑分數，還會告訴你這個分數現在到底影不影響你的 Google 排名

## 怎麼安裝

需要先裝好 [Claude Code](https://claude.com/claude-code)。

```bash
git clone https://github.com/jacky6658/aijob-seo-audit.git
ln -s "$PWD/aijob-seo-audit" ~/.claude/skills/aijob-seo-audit
```

裝好之後，在你的專案裡跟 Claude 說「幫我的網站做 SEO/AEO/GEO 健檢」就會自動觸發。

## 需要的環境

- Python 3.8+，`pip install beautifulsoup4 requests`
- （選用）免費 Google PageSpeed Insights API key，用於網站速度檢測——申請方式見 `scripts/pagespeed_crux_check.py` 檔頭說明，完全免費，每天 25,000 次額度

## 授權

MIT License，自由使用、修改、散布。

## 覺得有幫助？

給個 ⭐ 是最簡單的支持方式。如果你想要有人直接幫你把整個網站/自動化/AI 系統做出來，而不是自己動手，這正是 [AIJOB](https://aijob.com.tw) 在做的事——[免費技術診斷](https://lin.ee/ZTgJbYG)。
