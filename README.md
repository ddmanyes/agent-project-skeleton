# agent-project-skeleton

一套讓人和 AI agent 共同維護專案的通用骨架。把工作規則、進度和決策留在專案裡，換對話、換工具或換人時，都能接著做。

## 為什麼要用這個骨架？

你開了一個新對話，請 agent「接著上次的進度做」。它看得到檔案，卻可能不知道哪些設計已經定案、哪個做法試過但行不通，或哪些地方不能改。如果這些資訊只留在上一段對話裡，每次接手都得重新交代，還可能重踩同一個坑。

無論是開發網站、維護自動化工具、編寫技術文件，還是做研究分析，接手的人和 agent 都可以從三個問題開始。

- **這個專案有哪些規則？** 在 `AGENTS.md` 寫下專案目標、工作方式和限制，讓不同工具共用同一份規則。
- **上次做到哪裡，下一步要做什麼？** 從 `docs/worklog.md` 看最近的進度，再對照 `docs/plans/` 裡的計畫，找出還沒完成的工作。
- **當初為什麼這樣做？** 把重要選擇和取捨記在 `docs/decisions/`，把試過但行不通的方法和原因寫進 `docs/lessons.md`，讓後續接手的人知道哪些方案已經評估過。

**可以從一份規則和一份工作紀錄開始。** 如果專案也會執行腳本，再用 `scripts/experiments/` 區分一次性嘗試，把可重用的工具登記在 `scripts/README.md`。需要追溯產出時，才用 `tools/prov.py` 記錄執行指令、指定的輸入檔和程式版本。

只需要 Python 3.9 以上，不用安裝任何套件。

## 三步驟開始

```bash
git clone https://github.com/ddmanyes/agent-project-skeleton.git ~/git-repos/agent-project-skeleton

# 建新專案
python ~/git-repos/agent-project-skeleton/new_project.py ~/projects/my-project --name 我的專案

# 或替既有專案補骨架（只補缺的檔，不覆寫任何東西）
python ~/git-repos/agent-project-skeleton/new_project.py ~/projects/old-project --merge
```

建好之後：

1. 打開 `AGENTS.md`，把 `{{…}}` 的地方填掉（專案目的、安裝指令、專案特有的硬約束）。
2. `python -m unittest discover -s tests` 確認結構正常。
3. 照常用 Claude Code／Codex／Antigravity 開這個資料夾工作。

## 產生的骨架

```
my-project/
├── AGENTS.md              ← 給 agent 的規則正本（各家工具共用）
├── CLAUDE.md              ← 只有一行 @AGENTS.md
├── README.md              ← 給人看的說明
├── .agents/skills/        ← 專案專屬 skill（開放標準，各家共用）
├── .claude/
│   ├── settings.json      ← 收尾時自動跑歸檔檢查（Claude Code）
│   └── skills → ../.agents/skills
├── inputs/                ← 原始資料，只讀
├── scripts/               ← 長期工具，README.md 是登記表
│   └── experiments/       ← 一次性探索
├── outputs/               ← 每次執行一個資料夾，內含 manifest.json
├── docs/
│   ├── plans/             ← 計畫
│   ├── decisions/         ← 決策紀錄
│   ├── worklog.md         ← 工作紀錄
│   └── lessons.md         ← 踩過的坑（團隊共用記憶）
├── tools/prov.py          ← 執行紀錄與血緣工具
└── tests/test_layout.py   ← 歸檔護欄
```

## 選用範例：追溯腳本產出

```bash
# 跑分析：結果自動放進 outputs/<日期時間>_清理/，並寫 manifest.json
python tools/prov.py run --task 清理 --input inputs/raw.csv -- python scripts/clean.py inputs/raw.csv

# 這個檔案怎麼來的？
python tools/prov.py trace outputs/20261211_101500_加總/total.txt

# 結果有沒有被動過？
python tools/prov.py verify
```

完整說明見 [docs/教學.md](docs/教學.md)。

## 各工具怎麼讀到規則

| 工具 | 規則 | 專案 skill |
|---|---|---|
| Codex | `AGENTS.md` | `.agents/skills/` |
| Antigravity | `AGENTS.md` | `.agents/skills/` |
| Cursor、Gemini CLI | `AGENTS.md` | `.agents/skills/` |
| Claude Code | `CLAUDE.md`（內容是 `@AGENTS.md`，會把它載入） | `.claude/skills`（連結到 `.agents/skills`） |

clone 別人用這個骨架建的專案之後，跑一次 `python tools/link_skills.py`，Claude Code 才讀得到 skill。
