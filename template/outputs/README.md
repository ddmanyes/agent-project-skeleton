# 結果

每個子資料夾是一次執行，由 `tools/prov.py run` 或 `record` 建立：

```
outputs/20261211_101500_清理資料/
├── manifest.json   ← 血緣紀錄：指令、git commit、輸入／輸出 SHA-256、上游執行
├── _log.txt        ← 執行時的完整輸出
├── _code/          ← 當時用的腳本副本＋未 commit 改動的 patch
└── clean.csv       ← 結果
```

- 已登記的結果不可修改；要改就重跑。
- `_scratch/` 是試做區，不追溯、不進 git。
- git 只收 `manifest.json`。結果檔要分享時，連同 manifest 一起給，對方用 `prov.py verify` 核對。
