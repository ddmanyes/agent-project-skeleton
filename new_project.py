#!/usr/bin/env python3
"""用骨架建立新專案，或替既有專案補上缺的骨架檔。

    python new_project.py <目標資料夾> [--name 專案名稱] [--merge] [--no-git]

--merge：目標資料夾已有內容時使用。只補缺的檔案，任何既有檔案都不覆寫。
只用 Python 標準函式庫，Windows／macOS／Linux 都能跑。
"""
import argparse
import datetime as dt
import subprocess
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent / "template"
TEXT_EXT = {".md", ".json", ".py", ".txt", ".toml", ".yml", ".yaml", ""}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--name", help="專案名稱，預設用資料夾名稱")
    ap.add_argument("--merge", action="store_true", help="既有專案：只補缺的檔，不覆寫")
    ap.add_argument("--no-git", action="store_true", help="不要執行 git init")
    a = ap.parse_args()

    target = Path(a.target).resolve()
    if target.exists() and any(target.iterdir()) and not a.merge:
        sys.exit(f"{target} 不是空的。既有專案請加 --merge（只補缺的檔，不覆寫任何既有檔案）。")
    target.mkdir(parents=True, exist_ok=True)
    subs = {"{{PROJECT_NAME}}": a.name or target.name, "{{DATE}}": f"{dt.date.today():%Y-%m-%d}"}

    created, skipped = [], []
    for src in sorted(TEMPLATE.rglob("*")):
        if not src.is_file() or "__pycache__" in src.parts:
            continue
        rel = src.relative_to(TEMPLATE)
        dst = target / rel
        if dst.exists():
            skipped.append(rel.as_posix())
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix in TEXT_EXT:
            text = src.read_text(encoding="utf-8")
            for k, v in subs.items():
                text = text.replace(k, v)
            dst.write_text(text, encoding="utf-8", newline="\n")
        else:
            dst.write_bytes(src.read_bytes())
        created.append(rel.as_posix())

    subprocess.run([sys.executable, str(target / "tools" / "link_skills.py")])
    if not a.no_git and not (target / ".git").exists():
        subprocess.run(["git", "init", "-q", str(target)])

    print(f"\n新增 {len(created)} 個檔案到 {target}")
    if skipped:
        print(f"已存在而略過 {len(skipped)} 個：{', '.join(skipped)}")
        if "AGENTS.md" in skipped or "CLAUDE.md" in skipped:
            print("  → 既有的 AGENTS.md／CLAUDE.md 沒有動。請對照 template/AGENTS.md，把缺的章節手動併入，"
                  "並讓 CLAUDE.md 只剩一行 @AGENTS.md（規則只留一份正本）。")
        if ".claude/settings.json" in skipped:
            print("  → 既有的 .claude/settings.json 沒有動。要啟用收尾檢查，請把 template/.claude/settings.json 的 Stop hook 併進去。")
    print("\n下一步：")
    print("  1. 填 AGENTS.md 的「專案概要」與「常用指令」（大括號 {{…}} 的地方）")
    print("  2. python -m unittest discover -s tests")
    print("  3. git add -A && git commit -m \"init: 專案骨架\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())
