# {{PROJECT_NAME}} — Agent 工作規則

> 這份是唯一的規則正本：Codex、Antigravity、Cursor 直接讀這份；Claude Code 讀 CLAUDE.md，而 CLAUDE.md 只有一行指向這裡。
> 給人看的說明放 README.md。這裡只寫**從程式碼看不出來**的事；agent 重複犯同一個錯，就在這裡補一條。

## 專案概要

- 目的：{{一句話說明這個專案要回答的問題或要交付的東西}}
- 主要產出：{{例：分析圖表與統計表／一個 CLI 工具／一份報告}}
- 負責人：{{名字}}　建立日期：{{DATE}}

## 常用指令

| 做什麼 | 指令 |
|---|---|
| 安裝環境 | `{{例：uv sync}}` |
| 跑測試（含歸檔護欄） | `python -m unittest discover -s tests` |
| 執行並記錄血緣 | `python tools/prov.py run --task <名稱> --input <輸入> -- <指令>` |
| 追溯某個結果怎麼來的 | `python tools/prov.py trace <檔案>` |
| 確認結果沒被改過 | `python tools/prov.py verify` |
| 歸檔檢查 | `python tools/prov.py check` |

## ⛔ 硬約束

違反這幾條不會報錯，但會讓結果無法追溯或資料毀損。

1. **會產生結果的執行一律經過 `tools/prov.py run`**。結果放在它建立的 `outputs/<日期時間>_<task>/`。腳本從環境變數 `PROV_RUN_DIR` 取得輸出資料夾，不要自己組 `outputs/...` 路徑。
2. **`outputs/` 裡已登記的結果不可修改或覆寫**。要改就重跑，產生新的一次執行。
3. **`inputs/` 是原始資料，只讀不寫**。清理或轉檔後的版本是結果，放 outputs。
4. **寫既有的共用檔**（設定、登記表、JSON）：先把新內容完整算好，寫成 `.tmp`，再用 `os.replace` 換上去。不要先 `open(..., "w")` 再做會失敗的計算。
5. {{專案特有的硬約束，例如：不可 push 到公開 repo／不可刪除原始資料／某服務只能讀不能寫}}

## 檔案放哪裡

| 東西 | 位置 |
|---|---|
| 原始輸入資料（只讀） | `inputs/` |
| 長期、會重用的腳本 | `scripts/`，並在 `scripts/README.md` 登記 |
| 一次性、探索用的腳本 | `scripts/experiments/` |
| 可匯入的程式模組（若有） | `src/` |
| 每次執行的結果＋manifest | `outputs/<日期時間>_<task>/`（由 prov.py 建立） |
| 試做、不需保留的輸出 | `outputs/_scratch/`（不進 git、不追溯，不可當正式結果） |
| 計畫文件 | `docs/plans/` |
| 重要決策 | `docs/decisions/` |
| 工作紀錄 | `docs/worklog.md` |
| 踩過的坑、可重用的經驗 | `docs/lessons.md` |
| 本專案的 agent skill | `.agents/skills/<名稱>/SKILL.md` |

根目錄只放設定、入口和規則文件。允許的項目列在 `tools/layout.json`。

## 程式碼歸檔（先重用，再新寫）

1. **寫新腳本之前**，先看 `scripts/README.md` 的登記表和 `docs/lessons.md`。已經有的就重用或加參數擴充，不要再寫一份相似的。
2. **一次性的探索**放 `scripts/experiments/`，檔名用 `YYYYMMDD_<主題>.py`，檔頭一行寫目的。
3. **同一段邏輯第二次要用**，就升級到 `scripts/`：路徑和參數改成命令列參數（不寫死路徑），輸出寫到 `PROV_RUN_DIR`，然後在 `scripts/README.md` 登記一列。
4. 護欄：`tests/test_layout.py` 和 Claude Code 的收尾 hook 會攔下三種狀況：沒登記的 `scripts/*.py`、沒有 manifest 的結果資料夾、根目錄多出來的檔案。

## 紀錄

- **計畫**：三個步驟以上的工作，先寫 `docs/plans/PLAN_<主題>.md`。每完成一個階段就更新勾選，不要等到最後才更新。
- **工作紀錄**：每次工作結束，在 `docs/worklog.md` 追加一段：做了什麼、相關的 run_id、還沒做完的部分。
- **經驗**：遇到不明顯的坑，或使用者糾正了做法，就追加到 `docs/lessons.md`。這是團隊共用的記憶，不要只留在個人的 agent 記憶裡。
- **決策**：會影響之後做法的選擇（換方法、換參數標準、排除某批資料），寫進 `docs/decisions/`。

## 完成條件

回報「完成」之前要做到：

- [ ] `python -m unittest discover -s tests` 全部通過
- [ ] `python tools/prov.py check` 沒有警告
- [ ] 這次產生的結果都有 manifest；回報時列出 run_id，以及主要輸出 SHA-256 的前 12 碼
- [ ] `docs/worklog.md` 已追加；有新經驗的話，已寫進 `docs/lessons.md`
- [ ] 沒做完或沒驗證的部分要明講，不可以寫成「已完成」

## 按任務讀取

| 任務 | 先讀 |
|---|---|
| 新增分析或工具 | `scripts/README.md`、`docs/lessons.md` |
| 追查某個數字或圖怎麼來的 | `python tools/prov.py trace <檔案>` |
| 使用專案 skill | `.agents/skills/README.md` |
| 接手上一次的工作 | `docs/worklog.md` 最後一段、`docs/plans/` |
