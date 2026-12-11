#!/usr/bin/env python3
"""讓 Claude Code 讀得到專案 skill：建立 .claude/skills → .agents/skills 的連結。

Codex、Antigravity、Gemini CLI、Cursor 直接讀 .agents/skills；Claude Code 讀 .claude/skills。
skill 只放一份（.agents/skills），用連結共用。clone 下來之後跑一次即可：
    python tools/link_skills.py
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = ROOT / ".agents" / "skills"
dst = ROOT / ".claude" / "skills"

src.mkdir(parents=True, exist_ok=True)
dst.parent.mkdir(parents=True, exist_ok=True)
if dst.exists() or dst.is_symlink():
    print(f"已存在：{dst}")
    sys.exit(0)
try:
    os.symlink(src, dst, target_is_directory=True)
    print(f"已建立符號連結：{dst} → {src}")
except OSError:
    if os.name == "nt":  # Windows 沒開發人員模式時不能建 symlink，改用 junction（不需權限）
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(dst), str(src)], capture_output=True)
        if r.returncode == 0:
            print(f"已建立 junction：{dst} → {src}")
            sys.exit(0)
    shutil.copytree(src, dst)
    print(f"⚠ 無法建立連結，改成複製一份到 {dst}；之後改 skill 要改 .agents/skills 再重跑本程式")
