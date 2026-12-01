# Schema (JSON-LD) 常見誤用

## 核心原則：先驗證現況，不要背版本過期的清單

SEO 最佳實踐清單過期得很快。實測過的例子：

- **FAQPage 富結果（FAQ 複合式搜尋結果）**：**現在任何網站都不會出現 FAQ 複合式結果。**
  - 現況（官方原文）：Google Search Central 的文件更新紀錄寫明，FAQ 複合式結果**自 2026-05-07 起不再出現在 Google 搜尋**，並於 **2026-06-15 移除該功能的說明文件**。出處：<https://developers.google.com/search/updates>
  - 歷史脈絡：2023 年 8 月起 Google 先把它限縮成只有政府與醫療權威網站會顯示；2026 年則是整個功能下架。很多舊文章、舊檢查表還停在「限政府與醫療網站」的說法，那已經過期。
  - 對網站的意義：掛 `FAQPage` 不會帶來任何搜尋結果上的視覺效果，等於白做工。schema.org 詞彙本身仍是合法語法，不需要為了「怕被懲罰」緊急移除，但不要再把它當成 SEO 交付項目，新站也不用再加。
  - **要拿掉時**：刪掉 `"@type": "FAQPage"` 這個 JSON-LD 區塊即可，頁面上可見的 Q&A **文字內容不用動**——使用者看得到的內容跟 schema 是兩回事，很多人誤以為刪 schema 會讓內容消失。
  - 檢查方式：JSON-LD 裡有沒有 `"@type": "FAQPage"`，或巢狀在 FAQPage 底下的 `"@type": "Question"`。
  - 新站特別容易重蹈覆轍：從範本或舊專案複製過來的頁面常常帶著 FAQPage。把「不加 FAQPage」列進上線前檢查清單，不要只靠「應該記得」。

- **HowTo schema**：2023 年 9 月起富結果**完全下架**，不用再加。

- **FID (First Input Delay)**：2024 年 9 月 9 日起被 **INP (Interaction to Next Paint)** 取代，是唯一互動性指標。看到任何文件、腳本、清單提到 FID，視為過期資訊。

## 通用檢查流程

1. 抓每個頁面的 `<script type="application/ld+json">` 區塊
2. `json.loads()` 驗證語法（很多網站有語法錯誤的 JSON-LD 卻沒發現，因為瀏覽器不會報錯，只是 Google 讀不到）
3. 對照 `@type` 是否為目前 Google 支援、非限制的類型（上網查最新規則，不要背固定清單——這個領域變動快）
4. 檢查有沒有 placeholder 文字沒換掉（常見於用範本產生的頁面，例如 `"name": "範例問題"` 忘記改）

## E-E-A-T 實體訊號（Person/Organization schema）

`sameAs` 陣列應該指向真實、可驗證的外部身分頁面：GitHub、LinkedIn、Medium、Portfolio、Wikipedia（如果有）。

**注意**：加 `sameAs` 連結本身只是「宣告」，Google 看的是這些連結背後的真實權威性（例如 LinkedIn 帳號本身有沒有活動紀錄）。不要把這個當成填空題，要跟客戶確認每個連結是真的、活躍的帳號。
