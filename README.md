# agent-project-skeleton

一個讓 AI agent（Claude Code、Codex、Antigravity，以及 Cursor、Gemini CLI）一起工作的專案骨架。
重點有三個：

1. **規則只寫一份**：`AGENTS.md` 是正本，各家工具都讀得到。
2. **程式碼有地方歸**：一次性腳本、長期工具、結果分開放，而且有自動檢查。
3. **每個結果都有 SHA-256 血緣**：任何一張圖、一個數字，都能追回是哪份程式、哪些輸入、哪個 commit 跑出來的，也能驗證有沒有被改過。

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
