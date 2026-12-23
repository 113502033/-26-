# G03 團隊分工與交叉審查表

> 本文件依據 `G03/report/G03_Report.docx` 第 9.1 節整理。公開版不包含完整學號、聯絡資訊或保密組內互評（保密回饋請另交教師私密收件區）。

| 成員 | 主要負責項目 | 對應成果位置 | 交叉審查／核對人 |
| :--- | :--- | :--- | :--- |
| **史庭瑜** | 1. 統計分析（Poisson 分配模擬）、圖表生成與專案 workflow<br>2. 書面報告：四、方法與假設；五、系統流程<br>3. 簡報：資料與方法、數據展示與成果 | `G03/report/G03_Report.docx`（第四、五節，含圖 1–3 與專案流程圖）；`G03/repro/G03_Simulation_Data.xlsx`、`G03/repro/simulation.csv`；R 模擬腳本（待上傳 repo）；`G03/slides/G03_Slides.pdf` 對應頁 | 羅怡婷 |
| **羅怡婷** | 1. LINE／Dcard 共乘需求蒐集、清理與資料字典整理<br>2. 以實測資料為基礎建立模擬需求數據（11/26 決議）<br>3. 書面報告與簡報：一、摘要；二、動機與問題；三、資料蒐集 | `G03/report/G03_Report.docx`（第一至三節，含原始觀察說明）；`G03/docs/G03_Data_Dictionary.md`；`G03/slides/G03_Slides.pdf` 對應頁 | 吳妍希 |
| **吳妍希** | 1. Lovable 建置 NCCU TaxiShare 網站原型與 Prompts 撰寫／迭代<br>2. 書面報告：六、結果；七、測試與 AI 驗證；八、限制與反思；九、分工及會議紀錄；十、參考資料；附錄 B<br>3. 簡報：成果展示、驗證與 AI 協作、操作、結論與限制 | `G03/report/G03_Report.docx`（第六至十節與附錄 B.1–B.5）；`G03/docs/G03_AI_Disclosure.md`、`G03/docs/G03_Testing_Log.md`；`skills/`（待補至 GitHub repo）與網站原型；`G03/slides/G03_Slides.pdf` 對應頁 | 史庭瑜 |

## 交叉審查檢核重點

- 統計分析與圖文一致性：由獨立腳本（`G03/repro/G03_Repro_Check.py`）核對 `simulation.csv` 與報告文字數字。
- 報告與簡報一致性：交件前須確認題目、成員、核心數字、截圖說明與版本標記在 `index.htm`、`G03_Report.docx`、`G03_Slides.pdf`、影片及 GitHub repo 間完全一致。
- 個人貢獻證據：每位成員另須獨立撰寫 800–1200 字個人反思並附 2–4 項可查核證據，繳交至**教師私密收件區**。
