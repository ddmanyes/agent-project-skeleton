#!/usr/bin/env python3
"""建立通用協作骨架，依需求加入模組。"""
import argparse
import datetime as dt
from pathlib import Path
import subprocess

from link_skills import link_skills

BASE = Path(__file__).resolve().parent
DEPENDENCIES = {
    "scripts": (), "experiments": ("scripts",), "layout": ("checks",),
    "provenance": ("checks",), "hooks": ("layout",),
}
PROFILES = {
    "core": (),
    "software": ("scripts", "layout"),
    "research": ("experiments", "provenance", "layout"),
    "full": tuple(DEPENDENCIES),
}


def sources(profile, extras):
    selected = set(PROFILES[profile]) | set(extras)
    pending = list(selected)
    while pending:
        for dependency in DEPENDENCIES.get(pending.pop(), ()):
            if dependency not in selected:
                selected.add(dependency)
                pending.append(dependency)
    yield BASE / "template"
    for name in sorted(selected):
        yield BASE / "modules" / name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target")
    parser.add_argument("--name", help="專案名稱，預設使用資料夾名稱")
    parser.add_argument("--merge", action="store_true", help="只補缺少的檔案")
    parser.add_argument("--no-git", action="store_true", help="略過 git init")
    parser.add_argument("--profile", choices=PROFILES, default="core")
    parser.add_argument("--with", dest="extras", choices=DEPENDENCIES, action="append",
                        default=[], help="加入模組，可重複指定")
    args = parser.parse_args()
    target = Path(args.target).resolve()
    if target.exists() and not target.is_dir():
        parser.error("目標必須是資料夾")
    if target.exists() and any(target.iterdir()) and not args.merge:
        parser.error("目標不是空的。既有專案請加 --merge。")
    target.mkdir(parents=True, exist_ok=True)
    created, skipped = [], []
    for folder in sources(args.profile, args.extras):
        for src in sorted(folder.rglob("*")):
            if not src.is_file() or "__pycache__" in src.parts or src.name == ".DS_Store":
                continue
            rel = src.relative_to(folder)
            dst = target / rel
            if dst.exists() or dst.is_symlink() or any((target / p).is_symlink() for p in rel.parents):
                skipped.append(rel.as_posix())
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            text = src.read_text(encoding="utf-8")
            if folder.name == "template":
                text = text.replace("{{DATE}}", dt.date.today().isoformat())
                text = text.replace("{{PROJECT_NAME}}", args.name or target.name)
            with dst.open("x", encoding="utf-8", newline="\n") as out:
                out.write(text)
            created.append(rel.as_posix())

    link_skills(target)
    if not args.no_git and not (target / ".git").exists():
        subprocess.run(["git", "init", "-q", str(target)], check=True)
    print(f"新增 {len(created)} 個檔案到 {target}")
    if skipped:
        print("保留既有檔案或略過連結路徑，請核對規則、設定與工具是否相容：", ", ".join(skipped))
    print("請填寫 AGENTS.md 與 README.md，再依專案慣例驗證。")
    if "tools/layout.json" in created:
        print("目錄檢查：python3 tools/check_layout.py")


if __name__ == "__main__":
    main()
