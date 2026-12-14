"""選用目錄檢查。"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
LAYOUT_FILE = ROOT / "tools" / "layout.json"
CODE_EXT = {".py", ".r", ".sh", ".ps1", ".ipynb", ".jl", ".js", ".ts", ".sql", ".m", ".rmd", ".qmd"}


def load_layout() -> dict:
    if LAYOUT_FILE.is_file():
        return json.loads(LAYOUT_FILE.read_text(encoding="utf-8"))
    return {"root_allowed": [], "outputs_exempt": ["_scratch"]}


def find_issues() -> list[str]:
    layout = load_layout()
    allowed = set(layout.get("root_allowed", []))
    issues = []
    if allowed:
        for p in sorted(ROOT.iterdir()):
            if p.name not in allowed:
                issues.append(f"根目錄有未登記的項目「{p.name}」：移到該放的資料夾，或確定要留就加進 tools/layout.json")
    if (ROOT / "tools/prov.py").is_file() and OUT.is_dir():
        exempt = set(layout.get("outputs_exempt", ["_scratch"]))
        for p in sorted(OUT.iterdir()):
            if p.is_dir() and p.name not in exempt and not (p / "manifest.json").exists():
                issues.append(f"outputs/{p.name}/ 沒有 manifest.json：結果要用 prov.py run 產生，或用 prov.py record 補登")
            elif p.is_file() and p.name not in {"README.md", ".gitkeep", ".gitignore"}:
                issues.append(f"outputs/{p.name} 直接放在 outputs/ 底下：沒有血緣紀錄")
    scripts = ROOT / "scripts"
    index = scripts / "README.md"
    if LAYOUT_FILE.is_file() and index.is_file():
        registry = index.read_text(encoding="utf-8")
        if "<!-- skeleton:script-registry -->" not in registry:
            return issues
        for f in sorted(scripts.iterdir()):
            if f.is_file() and f.suffix.lower() in CODE_EXT and f.name not in registry:
                issues.append(f"scripts/{f.name} 沒有登記在 scripts/README.md：長期工具要登記；一次性的移到 scripts/experiments/")
    return issues


def cmd_check(a) -> int:
    if a.hook:  # Claude Code Stop hook：有問題就擋一次，讓 agent 收尾前處理
        try:
            data = json.loads(sys.stdin.read() or "{}")
        except json.JSONDecodeError:
            data = {}
        if data.get("stop_hook_active"):
            return 0
        issues = find_issues()
        if issues:
            reason = ("收尾前的歸檔檢查（tools/check_layout.py）發現：\n- " + "\n- ".join(issues) +
                      "\n請依專案規則處理；如果是使用者自己放的或刻意保留，"
                      "不要擅自搬動，回覆時提一句即可。")
            print(json.dumps({"decision": "block", "reason": reason}))  # ensure_ascii 預設 True，避開編碼問題
        return 0
    issues = find_issues()
    for i in issues:
        print("[!]", i)
    print(f"[layout] 版面檢查：{'沒有問題' if not issues else f'{len(issues)} 項待處理'}")
    return 1 if issues else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hook", action="store_true")
    sys.exit(cmd_check(parser.parse_args()))
