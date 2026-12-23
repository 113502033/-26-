# G03 GitHub Repository 與固定版本資訊

> 完成 GitHub 推送與建立 Release 後，請將下方「待補」欄位填寫完整，並同步更新 `G03_manifest.csv` 與 `G03/index.htm`。

## 1. Repository 與版本標記

| 項目 | 資訊 |
| :--- | :--- |
| **GitHub Repository 網址** | `待補（例：https://github.com/<帳號>/<repo名稱>）` |
| **交件 Release / Tag 名稱** | `final-v1.0`（依課程指引第 10 頁規定） |
| **Commit SHA（固定版本）** | `待補（推送後執行 git rev-parse HEAD 取得）` |
| **Release 永久連結** | `待補（例：https://github.com/<帳號>/<repo名稱>/releases/tag/final-v1.0）` |
| **公開成果包 ZIP 檔名** | `115-1_StatSoft_G03_Final_v1.zip` |
| **網站部署入口（選用）** | `待補（例：GitHub Pages 或教師指定主機網址）` |
| **Lovable 原型展示連結** | `待補（若公開展示請確認不含個資，並留意需登入限制）` |
| **影片 Google 雲端硬碟連結** | `待補（勿只放私人 YouTube 連結；另存於 G03/media/）` |

## 2. 上傳至 GitHub repo 的建議必備項目檢核

- [ ] `README.md`（可同步使用 `G03/repro/README.md` 作為基礎）
- [ ] `.gitignore`（排除 `.DS_Store`、`.env`、`.venv/`、`*.mp4`、`*_private_submit*`、`*PRIVATE*`）
- [ ] R 模擬腳本 + `renv.lock` + `sessionInfo()` 紀錄
- [ ] Python 驗證腳本 + `requirements.txt`（若有外部套件；`G03_Repro_Check.py` 本身免套件）
- [ ] `skills/poisson-sim-figure-auditor/`（`SKILL.md`、`check_sim.py`、`claims_report.json`、`examples/`）
- [ ] `skills/web-prototype-qa-auditor/`（`SKILL.md`、`check_fare.py`、`test_cases.csv`）
- [ ] `LICENSE`（確認程式／資料授權聲明）
- [ ] 確認所有組員皆有可查核貢獻紀錄（commits / issues / PR reviews）
- [ ] 建立 Tag 與 Release：`git tag final-v1.0 && git push origin final-v1.0`
