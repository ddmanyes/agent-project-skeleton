"""建立可隨專案移動的相對連結。既有目錄保持原樣。"""
import os
from pathlib import Path
import sys


def link_skills(root):
    src = root / ".agents" / "skills"
    dst = root / ".claude" / "skills"
    if any(p.is_symlink() for p in (src.parent, src, dst.parent, dst)):
        return
    if not src.is_dir() or dst.exists():
        return
    try:
        dst.parent.mkdir(exist_ok=True)
        os.symlink(os.path.relpath(src, dst.parent), dst, target_is_directory=True)
    except OSError as err:
        print(f"無法建立 Skills 連結，請手動同步 {src} 至 {dst}（{err}）")


if __name__ == "__main__":
    link_skills(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd())
