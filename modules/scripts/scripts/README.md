# 共用腳本

新增前先查表，優先重用既有工具。登記可重用的腳本，列出參數和副作用。安裝 layout 後可用 `python3 tools/check_layout.py` 檢查登記。

| 腳本 | 用途 | 用法 | 可能改動的檔案 |
|---|---|---|---|

採用專案慣用的語言與測試工具。若有 experiments 模組，一次性試作放在 experiments/。使用 provenance 追溯時，將產出寫入 PROV_RUN_DIR，詳見 outputs/README.md。

<!-- skeleton:script-registry -->
