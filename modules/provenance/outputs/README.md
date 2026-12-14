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

## 需要追溯時

用 `python3 tools/prov.py run --task 名稱 --input 輸入檔 -- 指令` 執行，讓指令把檔案寫到環境變數 `PROV_RUN_DIR` 指向的資料夾。每個輸入各列一次 --input。手動產出用 record 補登。
執行後用 `python3 tools/prov.py trace 檔案` 查來源、`python3 tools/prov.py verify` 核對結果。交接時附上 run_id 和關鍵檔案的 SHA-256。
不要在指令或備註放密碼，分享前先檢查 manifest、日誌和程式副本。
