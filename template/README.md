# {{PROJECT_NAME}}

{{一段話：這個專案在做什麼、給誰用}}

## 開始使用

```bash
# 1. 安裝環境
{{例：uv sync}}

# 2. 確認專案結構正常
python -m unittest discover -s tests
```

## 怎麼跑出結果

所有正式結果都透過 `tools/prov.py` 執行，結果會自動帶上 SHA-256 血緣紀錄：

```bash
python tools/prov.py run --task <名稱> --input inputs/<資料> -- python scripts/<腳本>.py inputs/<資料>
```

結果在 `outputs/<日期時間>_<名稱>/`，裡面的 `manifest.json` 記錄了用哪份程式（git commit 加上腳本副本）、哪些輸入、產生了哪些檔案，每個檔案都有 SHA-256。

想知道某個檔案怎麼來的：

```bash
python tools/prov.py trace outputs/<某次執行>/<檔案>
```

## 目錄

| 位置 | 內容 |
|---|---|
| `inputs/` | 原始資料（只讀） |
| `scripts/` | 長期工具（登記表見 `scripts/README.md`） |
| `outputs/` | 每次執行的結果與 manifest |
| `docs/` | 計畫、決策、工作紀錄、經驗 |
| `AGENTS.md` | 給 AI agent 的規則（人也值得讀一次） |
