# scripts 登記表

`scripts/` 只放**長期會重用**的工具，每支都要在下表登記一列（`tools/prov.py check` 會檢查）。
一次性的探索放 `scripts/experiments/`。

| 腳本 | 用途 | 用法 | 輸入 → 輸出 | 建立日期 |
|---|---|---|---|---|
| （範例）`clean_table.py` | 去除空列、統一欄名 | `python tools/prov.py run --task 清理 --input inputs/x.csv -- python scripts/clean_table.py inputs/x.csv` | CSV → `clean.csv` | 2026-01-01 |

## 寫新腳本的規則

1. 輸入路徑和參數用命令列參數傳入，不要寫死路徑。
2. 輸出寫到 `PROV_RUN_DIR`：

   ```python
   import os
   from pathlib import Path

   OUT = Path(os.environ.get("PROV_RUN_DIR", "outputs/_scratch"))
   OUT.mkdir(parents=True, exist_ok=True)
   df.to_csv(OUT / "clean.csv", index=False)
   ```

   直接執行（沒經過 prov.py）時，結果會落到 `outputs/_scratch/`。那裡不追溯、不進 git，只能試做，不可當正式結果。
3. 隨機性要固定 seed，並把 seed 當參數傳入，這樣它會被記錄在 manifest 的指令裡。
