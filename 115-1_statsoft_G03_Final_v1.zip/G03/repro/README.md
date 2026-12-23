# G03 可重現性分析說明（NCCU TaxiShare）

本資料夾存放 G03 期末專題「**NCCU TaxiShare — 政大學生往返台北車站共乘需求模擬與媒合平台原型**」之公開模擬資料、重現說明與獨立驗證腳本。

## 1. 專案摘要與固定版本資訊

- **專題問題**：探討 2026/03–2026/06（122 天）政大學生於 LINE 與 Dcard 尋求前往台北車站共乘之時間集中性與雙平台碎片化現象，並建立統一整合之共乘媒合平台原型。
- **組員**：史庭瑜、羅怡婷、吳妍希（分工詳見 `../docs/G03_Team_Roles.md`）
- **GitHub Repository**：`待補（請填入 https://github.com/<帳號>/<repo名稱>）`
- **交件版本標籤（Tag / Release）**：`final-v1.0`（待上傳後建立並填入 commit SHA，詳見 [G03_Repo_Info.md](./G03_Repo_Info.md)）
- **成果入口**：`../index.htm`
- **授權說明**：詳見 `../docs/G03_License_List.md`
- ## 交件版本（final-v1.0）
- Release：[final-v1.0](https://github.com/113502033/-26-/releases/tag/final-v1.0
)
- 對應 commit：`4337000`
- 附件：書面報告（DOCX／PDF）、簡報（PPTX／PDF）、成果包 ZIP
- 影片：依課程規定上傳教師指定 Google 雲端硬碟，連結：【貼上連結】
- 說明：final-v1.0 之後的 commit 僅更新連結與文件說明，不更動分析結果。

## 2. 本資料夾檔案說明

| 檔案 | 說明 |
| :--- | :--- |
| `README.md` | 本說明文件（環境、資料快照、執行與驗證方式） |
| `G03_Simulation_Data.xlsx` | 原始模擬 Excel 備份（唯讀保留；244 列，SHA-256 見下表） |
| `simulation.csv` | 清理後標準 CSV（244 列，欄位 `date,platform,scenario,count`；已去除 `platform` 尾端空白並固定排序） |
| `G03_Repro_Check.py` | **免額外套件**之 Python 3 獨立核對腳本（對應 Skill A C0–C11 規則） |
| `G03_Repro_Guide.md` | 非主要作者獨立重跑驗收步驟與紀錄表（待補簽收） |
| `G03_Repo_Info.md` | GitHub 連結、固定版本 `final-v1.0`、環境鎖定檔（`renv.lock` / `requirements.txt`）補齊清單 |

### 資料快照 SHA-256

- `G03_Simulation_Data.xlsx`：`abd050856cb5fcef7d7134029eb6f4867de6c8e78cc7416b59c4b5c3e7c547b5`
- `simulation.csv`：`291d15d35851a585d544046e0372c01992b3cbbb01306c65de088fb303b6397f`

## 3. 環境需求與執行順序

- **R（主要統計模擬與繪圖，需另上傳至 GitHub repo）**：
  - 待補：R 版本（`sessionInfo()`）、`renv.lock`、啟動腳本檔名、各情境 λ 參數表與隨機種子 `set.seed(...)`。
- **Python（獨立驗證腳本）**：
  - Python 3.8+（`G03_Repro_Check.py` **僅使用 Python 標準函式庫**，無需額外安裝套件，可離線執行）。

### 最小重現與驗證指令

在專案根目錄執行：

```bash
python3 G03/repro/G03_Repro_Check.py G03/repro/simulation.csv
```

執行時間：**< 1 秒**（離線可跑，無需網路或 API 金鑰）。

### 預期輸出基準（數值容差 `±0.01`）

- 總列數：`244`（122 天 × 2 平台，無重複、無缺失）
- 總需求：`134` 趟（`Line`: `74`、`Dcard`: `60`）
- 情境天數與日均：
  - `weekday`：`80` 天 / `42` 趟 / 日均 `0.525`（報告四捨五入顯示 `0.53`）
  - `weekend`：`28` 天 / `39` 趟 / 日均 `1.393`（報告四捨五入顯示 `1.39`）
  - `pre_holiday`：`3` 天 / `10` 趟 / 日均 `3.333`（報告四捨五入顯示 `3.33`）
  - `holiday`：`11` 天 / `43` 趟 / 日均 `3.909`（報告四捨五入顯示 `3.91`）
- 連假與前夕占比：`14 / 122 = 11.5%` 天數、`53 / 134 = 39.6%` 需求
- 有需求天數：`80` 天（全期單邊 `56 / 80 = 70.0%`；一般日活躍 `66` 天中單邊 `56 / 66 = 84.8%`）
- 預期結束碼：`0`（`PASS`）

## 4. 已知問題與離線備援

1. **原始觀察資料限制**：LINE 與 Dcard 原始 22 則貼文因平台權利與去識別化考量不公開原文，改提供彙整說明與可公開模擬資料 `simulation.csv`。
2. **尚未納入本資料夾之專案程式**：R 模擬腳本、`renv.lock`、Skill A/B 完整目錄（`skills/`）與網站原始碼尚未放入本公開包，請於推上 GitHub repo 後補齊連結。
3. **跨語言亂數提醒**：若日後重跑 R 模擬，相同種子在不同語言不保證逐筆相同；應比較情境分布、日均與合理誤差，並透過 CSV 與 Python 驗證銜接。
4. **已知資料與報告差異**：詳見 `../docs/G03_Testing_Log.md` 第 3 節（F01–F05）。
5. **離線展示**：`../index.htm` 與 `../assets/` 皆為純本地靜態資源，無需後端伺服器或網路即可離線瀏覽與操作示意車資計算機。
