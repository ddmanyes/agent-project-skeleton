# agent-project-skeleton

[![跨平台測試](https://github.com/ddmanyes/agent-project-skeleton/actions/workflows/tests.yml/badge.svg?branch=master)](https://github.com/ddmanyes/agent-project-skeleton/actions/workflows/tests.yml)

讓人和 AI agent 共同維護專案的通用骨架。**預設只建立協作文件、Skills 入口與基本 Git 忽略規則**，保留你原本的目錄、語言和驗收方式。

## 為什麼要用這個骨架？

你開了新對話，請 agent「接著上次的進度做」。它能看到現在的檔案，卻未必知道上次為什麼放棄某個方案、哪些變更已驗證，或下一步還在等誰確認。

把這些資訊留在專案裡，隔週接手的同事、換工具後的你和下一個 agent 都有共同的起點。

| 接手時想知道 | 到哪裡找 |
|---|---|
| 可以改什麼？怎樣算完成？ | `AGENTS.md` 集中說明目標、限制和驗收方式，`CLAUDE.md` 引用同一份規則 |
| 上次做到哪裡？ | `docs/worklog.md` 記錄變更、驗證和下一步，`docs/plans/` 追蹤跨階段工作 |
| 為什麼這樣做？ | `docs/decisions/` 保存取捨，`docs/lessons.md` 記下容易重犯的錯誤 |
| 哪些流程可以重用？ | `.agents/skills/` 保存專案專屬的操作步驟 |

## 開始使用

產生器使用 Python 3.9 以上的標準函式庫。預設執行 `git init`，不需要 Git 時加 `--no-git`。只想手動導入協作文件，也可以直接複製 [template](template/) 的內容，包含隱藏檔，再填入範本欄位。

```bash
git clone https://github.com/ddmanyes/agent-project-skeleton.git
cd agent-project-skeleton

# 建立新專案
python3 new_project.py ../my-project --name 我的專案

# 或替既有專案補上缺少的檔案
python3 new_project.py ../existing-project --merge
```

填寫產生的 `AGENTS.md` 和 `README.md`，把專案真正使用的建置、預覽或審閱流程寫進去。預設沒有 Python 測試、目錄白名單或自動 hook。

## 需要更多功能時

| `--profile` | 包含的功能 | 適合情境 |
|---|---|---|
| `core`（預設） | 通用核心 | 網站、文件、設計、產品開發，或已有工具鏈的專案 |
| `software` | 核心＋scripts、layout | 想登記共用腳本並檢查目錄 |
| `research` | software＋experiments、provenance | 需要區分試作、保存輸入與追溯結果 |
| `full` | research＋hooks | 同時需要 Claude Code 收尾檢查 |

```bash
# 建立含原有分析、SHA-256 追溯與收尾檢查的專案
python3 new_project.py ../analysis --profile full

# 也可以只替現有專案加入追溯，不要求登記腳本
python3 new_project.py ../my-project --merge --with provenance
```

`--with` 可重複指定。模組會自動帶入必要的相依功能。`--merge` 只補檔案，保留既有內容。請檢查列出的略過項目，尤其是規則、設定和同名工具。

詳見[完整教學](docs/教學.md)，包含第一次交接、模組組合、舊版移轉與可直接執行的追溯範例。

## 維護骨架

在本儲存庫根目錄執行 `python3 -m unittest discover -s tests -v`。整合測試使用暫存專案，需有 Git。

每次推送或提出 Pull Request 時，GitHub Actions 會在 Windows、Linux（Ubuntu）和 macOS 上各用 Python 3.9、3.13 執行整合測試。也可從 Actions 頁面手動執行。
