# aijob-seo-audit：免費開源 AI 網站 SEO／AEO／GEO 健檢工具

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-8A2BE2)](https://claude.com/claude-code)
[![GitHub stars](https://img.shields.io/github/stars/AIJobpublic/aijob-seo-audit?style=social)](https://github.com/AIJobpublic/aijob-seo-audit/stargazers)

> [English README](README.en.md)

**你的網站是不是也有 Google 排不上去、卻不知道問題在哪的狀況？** 這是一個免費、開源的白帽 SEO（搜尋引擎優化）／AEO（答案引擎優化）／GEO（生成式引擎優化）健檢工具，讓你的 AI 直接對任何網站跑一輪完整檢查——不是丟一份看不懂的分數報告給你，而是抓出真正的問題、告訴你為什麼重要、並且能自動生成修復建議。原生支援 [Claude Code](https://claude.com/claude-code) 自動觸發，底層腳本也能搭配 Codex、Cursor、Gemini CLI 等任何 AI 工具，或完全手動使用（見下方安裝說明）。

> 由 [AIJOB](https://aijob.com.tw) 開發並在真實上線網站驗證

## 目錄

- [為什麼不是又一份網路抄來的 SEO 檢查表](#為什麼不是又一份網路抄來的-seo-檢查表)
- [這是給誰用的](#這是給誰用的)
- [這套 Skill 幫你做什麼](#這套-skill-幫你做什麼)
- [怎麼安裝](#怎麼安裝)
- [需要的環境](#需要的環境)
- [常見問題](#常見問題)
- [授權](#授權)

## 為什麼不是又一份網路抄來的 SEO 檢查表

市面上的 SEO 檢查清單九成是理論——列一堆「該做的事」，但沒人真的驗證過踩了會發生什麼事。這套規則不一樣：每一項都是在一個真實上線的網站（120 篇文章、10 個工具的正式站台）上實測過，包含實際修過的真錯誤：

- 誤用了 Google 早在 2023 年 8 月就限制、商業網站掛了等於白掛的結構化資料標記（FAQPage schema）
- 全站 120 篇文章裡有 35 篇是「孤兒頁」——完全沒有其他頁面連過去，訪客跟搜尋引擎都很難找到
- Sitemap 漏掉 28 個早就上線的頁面，等於 Google 可能根本不知道這些頁存在
- 一次差點被誤判的「網站速度問題」——Lighthouse 分數只有 67 分，但 Google 實際排名依據的 CrUX 真實使用者資料根本是空的，代表這個「67 分」當下完全不影響排名，優化了也是白工

換句話說：這套工具解決的不是「理論上該做什麼」，是「真的會讓網站吃虧的事」。

## 這是給誰用的

- **自己管網站的中小企業主／個人站長**：不用懂技術，跟 AI 說一句「幫我的網站做 SEO 健檢」就會自動跑完整流程
- **接案的 SEO／網站顧問**：可以當成陌生開發或客戶健檢的標準化工具，幾分鐘產出一份專業報告
- **開發者／Growth 團隊**：五支腳本都能單獨呼叫，整合進自己的 CI 流程或內部工具鏈

## 這套 Skill 幫你做什麼

- 🔍 **技術基礎健檢**：robots.txt、llms.txt、安全性標頭、壞連結、內容陳舊檢查（例如首頁寫「9 大工具」但實際已經 10 個）
- 🏷️ **結構化資料稽核**：抓出過期或誤用的 schema 標記（例如很多人還在用、但 2023 年就被 Google 限制的 FAQPage）
- 🔗 **內部連結健檢（全站真掃，不是抽樣猜）**：全站掃描找出孤立頁面，並依標題語意自動分群、生成修復建議——抽樣爬蟲對沒爬到的頁面會系統性低估問題，全站真掃才準
- 📄 **Sitemap 缺漏檢查**：找出建好但忘記加進 sitemap 的頁面
- 🎯 **AEO／GEO 就緒度**：讓你的內容更容易被 Google AI 摘要、ChatGPT、Perplexity 這類生成式引擎直接引用
- ⚡ **網站速度健檢（含常被忽略的關鍵判讀）**：不只跑 Lighthouse 分數，還會先查 Google 真實使用者資料（CrUX），告訴你這個分數現在到底影不影響你的 Google 排名，避免為了衝一個不影響排名的分數浪費預算

## 怎麼安裝

底層的 5 支 Python 腳本跟任何 AI 工具都無關，**不是 Claude Code 專屬**——命令列直接跑就能用。差別只在於「自動觸發」這個體驗目前只有 Claude Code 支援，其他工具要手動跑腳本、自己餵結果給 AI 判讀。

### 方式一：Claude Code（自動觸發）

```bash
git clone https://github.com/AIJobpublic/aijob-seo-audit.git
ln -s "$PWD/aijob-seo-audit" ~/.claude/skills/aijob-seo-audit
```

裝好之後，在你的專案裡跟 Claude 說「幫我的網站做 SEO/AEO/GEO 健檢」（或「為什麼我的網站排名不好」「幫我檢查網站有沒有準備好被 AI 引用」這類問法也會觸發）就會自動開始，並自動判讀結果。

### 方式二：Codex、Cursor、Gemini CLI 或其他 AI 工具

```bash
git clone https://github.com/AIJobpublic/aijob-seo-audit.git
cd aijob-seo-audit
pip install beautifulsoup4 requests
python scripts/link_graph_audit.py --help   # 五支腳本都可以這樣單獨執行，用法見各腳本檔頭說明
```

跑完腳本後，把輸出結果貼給你慣用的 AI 工具（或直接把 `SKILL.md` 整份內容貼給它當背景說明），請它幫你判讀報告、生成修復建議即可——`SKILL.md` 本身就是寫給 AI 讀的判讀邏輯，不限定哪個工具才能理解。

### 方式三：完全手動，不用 AI

五支腳本本身就是獨立可執行的 Python 程式，直接看輸出結果自己判斷也可以，不強制要有 AI 輔助。

## 需要的環境

- Python 3.8+，`pip install beautifulsoup4 requests`
- （選用）免費 Google PageSpeed Insights API key，用於網站速度／CrUX 檢測——申請方式見 `scripts/pagespeed_crux_check.py` 檔頭說明，完全免費，每天 25,000 次額度

## 常見問題

**這個工具會直接修改我的網站嗎？**
不會自動上線修改。修復建議（例如內部連結補全）預設是 dry-run 模式，只會產出建議清單，要你確認過後手動套用（`--apply`）才會真的動手。

**跟 Google Search Console 有什麼不同？**
GSC 告訴你「結果」（曝光、點擊、排名），這套工具告訴你「原因」——具體是哪個技術問題造成排名或收錄不佳，並給出可執行的修復步驟。兩者建議搭配使用：GSC 抓出「哪裡有問題」的訊號，這套工具找出「為什麼」。

**FAQPage schema 真的不能用嗎？**
Google 自 2023 年 8 月起，把 FAQPage 的富結果（搜尋結果直接展開問答）限定僅政府與醫療權威網站可用。一般商業網站繼續掛這個 schema 不會有懲罰，但也不會有任何額外效果，等於白做工——內容照樣寫在頁面上給使用者看就好，不需要 schema 包裝。

**為什麼要先查 CrUX 再看 Lighthouse 分數？**
Lighthouse 是「實驗室分數」，Google 實際排名依據的是 CrUX（Chrome 真實使用者體驗資料）。很多小型或新網站流量不夠，CrUX 根本沒有資料——這種情況下 Lighthouse 分數再低，現在都不影響你的排名，貿然砸預算優化是浪費。

## 授權

MIT License，自由使用、修改、散布。

## 覺得有幫助？

給個 ⭐ 是最簡單的支持方式。如果你想要有人直接幫你把整個網站／自動化／AI 系統做出來，而不是自己動手處理健檢結果，這正是 [AIJOB](https://aijob.com.tw) 在做的事——[免費技術診斷](https://lin.ee/ZTgJbYG)。
