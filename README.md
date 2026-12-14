# agent-project-skeleton

讓你換一個 AI agent、開新對話，或隔幾週回來，都能從專案檔案看懂工作進度，查出結果怎麼來的。

## 為什麼要用這個骨架？

假設上週你請 Claude Code 清理資料，今天換 Codex 更新報表。資料夾裡有兩份清理腳本、三份 CSV。**上次報表用的是哪一份？這次只換了資料，還是連清理邏輯也改了？**

Git 能告訴你程式碼改了什麼，但光看 commit，很難知道某張報表實際用了哪份輸入、跑了哪條指令。這個骨架把接手時最常問的三個問題，放在固定的地方回答。

- **上次做到哪裡？** 把共用規則寫在 `AGENTS.md`，進度記在 `docs/worklog.md`，重要決定和理由放進 `docs/decisions/`。換工具時，新 agent 可以直接讀這些檔案。
- **哪支腳本可以重跑？** 一次性嘗試放在 `scripts/experiments/`，長期使用的工具登記在 `scripts/README.md`。接手的人可以先查登記表，避免誤用實驗版本。
- **這個結果怎麼來的？** 用 `prov.py run` 執行分析並指定輸入，每次執行都會留下獨立的結果資料夾和 `manifest.json`。用 `trace` 回查指令、輸入和程式版本，用 `verify` 比對 SHA-256，檢查檔案是否變動。

如果你會定期更新報表、反覆跑分析，或需要把工作交給別人，這套紀錄就值得保留。只想試跑一段用完即丟的程式，通常可以省下建骨架的步驟。

只需要 Python 3.9 以上，不用安裝任何套件。

## 三步驟開始

```bash
git clone https://github.com/ddmanyes/agent-project-skeleton.git ~/git-repos/agent-project-skeleton

# 建新專案
python ~/git-repos/agent-project-skeleton/new_project.py ~/projects/my-analysis --name 我的分析

# 或替既有專案補骨架（只補缺的檔，不覆寫任何東西）
python ~/git-repos/agent-project-skeleton/new_project.py ~/projects/old-project --merge
```

建好之後：

1. 打開 `AGENTS.md`，把 `{{…}}` 的地方填掉（專案目的、安裝指令、專案特有的硬約束）。
2. `python -m unittest discover -s tests` 確認結構正常。
3. 照常用 Claude Code／Codex／Antigravity 開這個資料夾工作。

## 產生的骨架

```
my-analysis/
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

## 每天怎麼用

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
