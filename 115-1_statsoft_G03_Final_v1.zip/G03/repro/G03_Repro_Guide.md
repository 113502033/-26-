# G03 獨立重跑驗收指南與紀錄表

> 依課程指引（v1.1）第 08 節要求：交件前須由**非主要作者**於全新資料夾下載固定版本，依 README 建立環境並重跑驗證。

## 1. 重跑步驟（驗證 `simulation.csv` 與報告數值）

1. 自 GitHub Release `final-v1.0` 或壓縮包 `115-1_StatSoft_G03_Final_v1.zip` 解壓至全新資料夾。
2. 確認環境：開啟終端機，執行 `python3 --version`（需 3.8+）。
3. 核對檔案雜湊：
   ```bash
   shasum -a 256 G03/repro/simulation.csv
   ```
   應為 `291d15d35851a585d544046e0372c01992b3cbbb01306c65de088fb303b6397f`。
4. 執行獨立驗證腳本（正常案例）：
   ```bash
   python3 G03/repro/G03_Repro_Check.py G03/repro/simulation.csv
   ```
   確認結束碼為 `0`，所有 C0–C11 項目為 `PASS`。
5. （選做）執行異常案例測試：複製 `simulation.csv`，刪掉幾列或把某筆 `count` 改為 `-1` 後再跑同一指令，確認結束碼為 `1` 且正確觸發 `FAIL` 阻擋。
6. R 模擬重跑（待 R 腳本與 `renv.lock` 上傳 GitHub repo 後執行）：執行 `renv::restore()` 並重跑主模擬腳本，將輸出匯出為 CSV 後再以 `G03_Repro_Check.py` 檢核。

## 2. 非主要作者獨立重跑紀錄（待填）

| 欄位 | 填寫內容 |
| :--- | :--- |
| 測試者（非主要作者） | `待補` |
| 測試日期 | `待補` |
| 作業系統與 Python / R 版本 | `待補` |
| 測試之版本標籤 / Commit SHA | `final-v1.0` / `待補` |
| 實際執行指令 | `python3 G03/repro/G03_Repro_Check.py G03/repro/simulation.csv` |
| 實際結果（結束碼、PASS/FAIL） | `待補` |
| 失敗原因與修正紀錄 | `待補` |
| 截圖或輸出紀錄連結 | `待補` |
