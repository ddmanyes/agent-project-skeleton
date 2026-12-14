# {{PROJECT_NAME}} — Agent 工作規則

- 目標與使用者：{{要解決什麼問題、給誰用}}
- 交付與驗收：{{交付內容、如何判斷完成}}
- 範圍與限制：{{可改動的範圍、需要事先確認的操作}}
- 常用指令或流程：{{如何開始、預覽、測試或審閱}}

## 接手工作

1. 先讀 README.md 與 docs/worklog.md 最新一段，核對目前檔案和未完成事項。
2. 按任務查閱 docs/plans/、docs/decisions/、docs/lessons.md 與 .agents/skills/。紀錄與現況不符時，先釐清差異。
3. 沿用專案已有的目錄、工具和命名。保留使用者的變更，避免把機密寫入檔案或紀錄。

## 執行與交接

- 跨階段或有依賴的工作先在 docs/plans/ 寫目標與驗收條件，小改動可直接進行。
- 影響後續工作的取捨寫入 docs/decisions/，容易重犯的問題記到 docs/lessons.md。
- 依變更選擇驗證方式，例如測試、建置、預覽或人工核對。說明實際結果和未驗證之處。
- 收尾時在 docs/worklog.md 留下變更、驗證證據、未決事項和下一步。

## 選用功能

只在相關模組已安裝且任務需要時使用。腳本管理見 scripts/README.md，追溯規則見 inputs/README.md 與 outputs/README.md。若有 tools/layout.json，可用 `python3 tools/check_layout.py` 檢查目錄。專案本身的驗收流程仍須執行。
