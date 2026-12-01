# AEO / GEO 檢查清單

AEO（Answer Engine Optimization，答案引擎優化）跟 GEO（Generative Engine Optimization，生成式引擎優化）目標不同，容易混為一談：

| | AEO | GEO |
|---|---|---|
| 目標 | 傳統搜尋結果裡的零點擊區塊：精選摘要、People Also Ask、知識面板 | ChatGPT / Perplexity / Google AI Overview 這類生成式回答引擎的引用 |
| 關鍵訊號 | H-tag 問句化 + 40-55字直接答案、schema | AI crawler 可讀取、llms.txt、passage 自成一體、品牌被提及次數 |

## AEO：精選摘要與 PAA

- H2/H3 用**使用者真的會搜尋的問句**當標題（不是「殖利率的定義與公式」，是「殖利率是什麼？」）
- 標題底下**緊接著**放 40-55 字的直接答案（不是先鋪陳三段才回答）
- 清單型內容用 `<ol>`/`<ul>`，5-9 項，每項 ≤12 字
- 比較型內容用 `<table>`，≤4 欄
- 不要再用 FAQPage schema 包裝 Q&A：FAQ 複合式結果自 2026-05-07 起已從 Google 搜尋下架（見 `schema-pitfalls.md`）——Q&A 用一般 HTML 寫在頁面上就好
- 開頭避免「這是個好問題」「本文將介紹」這類贅字，Google 對 PAA 內容會扣分

## GEO：AI 引擎可發現性

**技術面（可以直接檢查/修）**：
- `robots.txt` 是否明確允許 GPTBot、ChatGPT-User、OAI-SearchBot、ClaudeBot、PerplexityBot、Google-Extended、Applebot-Extended
- `/llms.txt` 是否存在，內容是否清楚列出網站定位、主要頁面、聯絡/權威資訊。注意：Google Search Central 2026-06-15 的更新紀錄說明 **Google 搜尋不需要 llms.txt**（對 Google 搜尋的能見度或排名沒有正面、也沒有負面影響），為其他服務維護則沒問題（出處：<https://developers.google.com/search/updates>）——所以它是給其他 AI 服務的低成本加分項，不要在報告裡寫成「對 Google 排名有幫助」
- passage-level citability：每個 H2 區塊盡量寫成 **100-200 字自成一體**的段落（不依賴前文的代名詞開頭，例如不要用「這個」「它」開頭），可以被單獨截取當引用還完整
- SSR（伺服器端渲染）：AI crawler 不執行 JavaScript，如果內容是純前端渲染出來的，AI 引擎讀不到

**內容面（需要真人介入，不是改程式碼能解決的）**：
- **品牌被提及的權重遠高於反向連結**（Ahrefs 2025年12月研究：YouTube 提及與AI引用相關性 0.737，反向連結只有 0.266，差距近 3 倍）
- 具體做法：Wikipedia 條目、YouTube 頻道、Reddit 討論串、LinkedIn 活躍度——這些都是真實世界的品牌建設，**不是本技能包能自動生成的**，稽核時要誠實跟客戶說明「這塊需要你們投入內容/社群經營，不是技術債」
- 一次診斷/報告裡如果發現這塊完全空白，要明確列成獨立的「需要人為投入」項目，不要跟程式碼可修的項目混在一起，避免客戶誤以為這是外包廠商該搞定的事

## E-E-A-T（2025年12月核心更新後，適用所有競爭型查詢，不只 YMYL）

四個面向，Trustworthiness 權重最高（30%）：
- **Experience**：第一手經驗訊號（原創截圖、具體案例、真實流程紀錄）
- **Expertise**：作者身分、技術準確度、有沒有具體引用來源
- **Authoritativeness**：外部引用、媒體報導、GitHub/LinkedIn 等身分佐證
- **Trustworthiness**：HTTPS、隱私權政策、聯絡方式、透明揭露（含業配/聯盟行銷揭露）

稽核時分別評 Strong / Moderate / Weak / None，不要只給單一總分——客戶需要知道具體哪個面向弱，才知道該投資哪裡。

## GEO 實測：測不到的平台要明講，不准默默跳過

實際去問 AI 引擎、記錄它引用了哪些網域時（例如 Perplexity、ChatGPT、Gemini、Google AI Overview）：

- 報告開頭的「方法與限制」要列出：**測了哪幾個平台、哪幾題；哪幾個平台沒測到、為什麼**（要登入、額度用完、介面改版打不進去、跑失敗）
- 沒測到的平台**不准從報告裡消失**。只列有測到的平台，報告看起來就像全部測過了——這會讓讀者過度解讀結論
- 改用替代指標（例如用一般搜尋結果前段代替 AI 引用）的題目，要跟實測的題目**分開列**、標明是代理指標
- 需要登入的 AI 平台，由使用者本人操作後提供結果，不要用使用者的帳號自動登入去測
- 每次複測用同一組題目，題目換了就沒有可比性；「沒被引用」也是有效結果，要照實記錄當基準線
