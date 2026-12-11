#!/usr/bin/env python3
"""prov.py — 執行紀錄與 SHA-256 電子血緣（只用 Python 標準函式庫）。

每次「會產生結果」的執行都經過這支工具，它會：
  1. 建一個結果資料夾 outputs/<YYYYMMDD_HHMMSS>_<task>/，並用環境變數
     PROV_RUN_DIR 告訴你的腳本輸出要寫到哪裡；
  2. 記下指令、git commit、未 commit 的改動、腳本副本、輸入檔與輸出檔的
     SHA-256、環境鎖定檔；
  3. 如果輸入檔是別次執行的輸出，就連到那次執行（parent），並記下對方
     manifest 的 SHA-256，形成一條可驗證的雜湊鏈。

用法：
  python tools/prov.py run --task 清理資料 --input inputs/raw.csv -- python scripts/clean.py inputs/raw.csv
  python tools/prov.py record --task 手動標註 --input a.tif --output b.csv --note "用 ImageJ 手動圈選"
  python tools/prov.py trace outputs/20261211_101500_清理資料/clean.csv   # 這個檔案怎麼來的
  python tools/prov.py verify            # 重算所有結果的 SHA-256，看有沒有被改過
  python tools/prov.py check             # 版面檢查：未登記腳本、沒有 manifest 的結果、根目錄雜物
  python tools/prov.py hash 檔案...      # 只算 SHA-256
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
LAYOUT_FILE = ROOT / "tools" / "layout.json"
SCHEMA = "prov/1"
CODE_EXT = {".py", ".r", ".sh", ".ps1", ".ipynb", ".jl", ".js", ".ts", ".sql", ".m", ".rmd", ".qmd"}
LOCKFILES = ["uv.lock", "pyproject.toml", "requirements.txt", "requirements-dev.txt",
             "environment.yml", "renv.lock", "package-lock.json"]
RESERVED = {"manifest.json", "_log.txt"}  # 由 prov 產生、不算結果的檔名

for _s in (sys.stdout, sys.stderr):  # Windows cp950 主控台遇到罕見字元不要整支崩潰
    try:
        _s.reconfigure(errors="backslashreplace")
    except AttributeError:
        pass


# ---------- 小工具 ----------

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(p: Path) -> str:
    try:
        return p.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(p.resolve())


def iter_files(p: Path):
    if p.is_file():
        yield p
    elif p.is_dir():
        yield from sorted(x for x in p.rglob("*") if x.is_file())


def entries(paths) -> list[dict]:
    return [{"path": rel(f), "sha256": sha256(f), "bytes": f.stat().st_size}
            for p in paths for f in iter_files(Path(p))]


def write_json_atomic(path: Path, obj) -> None:
    data = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"  # 先算好內容，再動檔案
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(data, encoding="utf-8")
    os.replace(tmp, path)


def git(*args: str) -> str | None:
    try:
        r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return None
    return r.stdout if r.returncode == 0 else None


def slug(s: str) -> str:
    s = re.sub(r"[\\/:*?\"<>|\s]+", "-", s.strip())
    return s.strip("-.")[:60] or "run"


def new_run_dir(task: str) -> Path:
    base = f"{dt.datetime.now():%Y%m%d_%H%M%S}_{slug(task)}"
    d, n = OUT / base, 2
    while d.exists():
        d, n = OUT / f"{base}_{n}", n + 1
    d.mkdir(parents=True)
    return d


def manifests():
    if not OUT.is_dir():
        return
    for d in sorted(OUT.iterdir()):
        m = d / "manifest.json"
        if d.is_dir() and m.is_file():
            yield d, m, json.loads(m.read_text(encoding="utf-8"))


def output_index() -> dict[str, list[tuple[str, Path, dict]]]:
    """sha256 → 產生過這個內容的執行（同內容可能被重跑產生多次，依時間排序）。"""
    idx: dict[str, list] = {}
    for d, m, man in manifests():
        for e in man.get("outputs", []):
            idx.setdefault(e["sha256"], []).append((man["run_id"], m, man))
    return idx


def code_and_env(cmd: list[str], run_dir: Path) -> tuple[dict, dict]:
    """把指令裡提到的腳本複製進 _code/，未 commit 的改動存成 patch。"""
    code_dir = run_dir / "_code"
    for arg in cmd:
        p = Path(arg) if Path(arg).is_absolute() else ROOT / arg
        if p.is_file() and p.suffix.lower() in CODE_EXT:
            code_dir.mkdir(exist_ok=True)
            shutil.copy2(p, code_dir / rel(p).replace("/", "__").replace(":", ""))
    commit = (git("rev-parse", "HEAD") or "").strip() or None
    status = git("status", "--porcelain", "--untracked-files=no")  # 沒進 git 的腳本已複製進 _code/
    dirty = bool(status and status.strip())
    if dirty:
        diff = git("diff", "HEAD")
        if diff:
            code_dir.mkdir(exist_ok=True)
            (code_dir / "git_diff.patch").write_text(diff, encoding="utf-8")
    code = {"git_commit": commit, "git_dirty": dirty,
            "snapshot": entries([code_dir]) if code_dir.exists() else []}
    env = {"prov_python": sys.version.split()[0], "platform": platform.platform(),
           "lockfiles": entries([ROOT / f for f in LOCKFILES if (ROOT / f).is_file()])}
    return code, env


def parents_of(inputs: list[dict], idx) -> list[dict]:
    out, seen = [], set()
    for e in inputs:
        for run_id, m, _ in idx.get(e["sha256"], [])[:1]:
            if run_id not in seen:
                seen.add(run_id)
                out.append({"run_id": run_id, "via": e["path"], "manifest_sha256": sha256(m)})
    return out


def finish(run_dir: Path, man: dict) -> str:
    man["outputs"] = [e for e in entries([run_dir])
                      if Path(e["path"]).name not in RESERVED and "/_code/" not in e["path"]]
    log = run_dir / "_log.txt"
    if log.exists():
        man["log"] = entries([log])[0]
    m = run_dir / "manifest.json"
    write_json_atomic(m, man)
    digest = sha256(m)
    print(f"\n[prov] {man['run_id']}  狀態={man['status']}  輸出 {len(man['outputs'])} 個檔")
    print(f"[prov] manifest sha256 = {digest}")
    for p in man["parents"]:
        print(f"[prov] 上游：{p['run_id']}（經由 {p['via']}）")
    if man["status"] == "ok" and not man["outputs"]:
        print("[prov] [!] 沒有產出任何檔案：腳本有把結果寫到 $PROV_RUN_DIR 嗎？")
    return digest


# ---------- 子指令 ----------

def cmd_run(a) -> int:
    cmd = a.command[1:] if a.command and a.command[0] == "--" else a.command
    if not cmd:
        sys.exit("用法：prov.py run --task 名稱 [--input 檔案 ...] -- 指令 參數...")
    missing = [p for p in a.input if not Path(p).exists()]
    if missing:
        sys.exit(f"找不到輸入：{missing}")
    inputs = entries(a.input)
    idx = output_index()
    run_dir = new_run_dir(a.task)
    code, env = code_and_env(cmd, run_dir)
    man = {"schema": SCHEMA, "run_id": run_dir.name, "task": a.task, "note": a.note,
           "kind": "command", "command": cmd, "status": None, "exit_code": None,
           "started_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "code": code, "environment": env, "inputs": inputs,
           "parents": parents_of(inputs, idx)}
    run_env = dict(os.environ, PROV_RUN_DIR=str(run_dir), PROV_RUN_ID=run_dir.name)
    exe = shutil.which(cmd[0]) or cmd[0]
    print(f"[prov] 結果資料夾：{rel(run_dir)}")
    rc = None
    with open(run_dir / "_log.txt", "wb") as log:
        try:
            proc = subprocess.Popen([exe, *cmd[1:]], cwd=ROOT, env=run_env,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            for line in proc.stdout:
                log.write(line)
                sys.stdout.buffer.write(line)
                sys.stdout.flush()
            rc = proc.wait()
            man["status"] = "ok" if rc == 0 else "failed"
        except KeyboardInterrupt:
            proc.terminate()
            rc = proc.wait()
            man["status"] = "interrupted"
        except OSError as e:
            log.write(f"無法啟動指令：{e}\n".encode("utf-8"))
            rc, man["status"] = 127, "failed"
    man["exit_code"] = rc
    man["ended_at"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    finish(run_dir, man)
    return rc


def cmd_record(a) -> int:
    """登記不是用指令跑出來的結果（GUI 軟體、手動處理、外部收到的檔）。檔案會複製進結果資料夾。"""
    missing = [p for p in [*a.input, *a.output] if not Path(p).exists()]
    if missing:
        sys.exit(f"找不到：{missing}")
    if not a.output:
        sys.exit("至少要給一個 --output")
    if not a.note:
        sys.exit("record 一定要寫 --note：用什麼軟體、什麼設定、誰做的")
    inputs = entries(a.input)
    idx = output_index()
    run_dir = new_run_dir(a.task)
    for p in map(Path, a.output):
        if p.is_dir():
            shutil.copytree(p, run_dir / p.name)
        else:
            shutil.copy2(p, run_dir / p.name)
    code, env = code_and_env([], run_dir)
    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    man = {"schema": SCHEMA, "run_id": run_dir.name, "task": a.task, "note": a.note,
           "kind": "manual", "command": None, "status": "ok", "exit_code": None,
           "started_at": now, "ended_at": now, "code": code, "environment": env,
           "inputs": inputs, "parents": parents_of(inputs, idx),
           "recorded_from": [rel(Path(p)) for p in a.output]}
    finish(run_dir, man)
    return 0


def verify_runs(dirs=None) -> list[str]:
    problems = []
    wanted = {Path(d).resolve() for d in dirs} if dirs else None
    for d, m, man in manifests():
        if wanted and d.resolve() not in wanted:
            continue
        files = man.get("outputs", []) + man.get("code", {}).get("snapshot", [])
        if man.get("log"):
            files.append(man["log"])
        for e in files:
            p = ROOT / e["path"]
            if not p.is_file():
                problems.append(f"{man['run_id']}: 缺檔 {e['path']}")
            elif sha256(p) != e["sha256"]:
                problems.append(f"{man['run_id']}: 內容被改過 {e['path']}")
        for par in man.get("parents", []):
            pm = OUT / par["run_id"] / "manifest.json"
            if not pm.is_file():
                problems.append(f"{man['run_id']}: 上游 {par['run_id']} 的 manifest 不見了")
            elif sha256(pm) != par["manifest_sha256"]:
                problems.append(f"{man['run_id']}: 上游 {par['run_id']} 的 manifest 被改過")
    return problems


def cmd_verify(a) -> int:
    problems = verify_runs(a.run_dir)
    for p in problems:
        print("[X]", p)
    n = sum(1 for _ in manifests())
    print(f"[prov] 檢查 {n} 次執行，{'全部相符' if not problems else f'{len(problems)} 個問題'}")
    return 1 if problems else 0


def cmd_trace(a) -> int:
    target = a.file
    sha = target if re.fullmatch(r"[0-9a-f]{64}", target) else sha256(Path(target))
    idx = output_index()

    def walk(sha: str, label: str, depth: int, seen: set) -> None:
        pad = "    " * depth
        runs = idx.get(sha)
        if not runs:
            print(f"{pad}{label}  （原始輸入，沒有產生紀錄）sha256:{sha[:12]}")
            return
        run_id, _, man = runs[0]
        extra = f"（同內容另有 {len(runs) - 1} 次重跑）" if len(runs) > 1 else ""
        commit = (man["code"].get("git_commit") or "無git")[:8] + ("+未commit改動" if man["code"].get("git_dirty") else "")
        how = " ".join(man["command"]) if man.get("command") else f"手動：{man.get('note')}"
        print(f"{pad}{label}  sha256:{sha[:12]}")
        print(f"{pad}  ← {run_id} [{man['status']}] @ {commit}{extra}")
        print(f"{pad}    {how}")
        if run_id in seen:
            return
        for e in man.get("inputs", []):
            walk(e["sha256"], e["path"], depth + 1, seen | {run_id})

    walk(sha, target, 0, set())
    return 0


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
    if OUT.is_dir():
        exempt = set(layout.get("outputs_exempt", ["_scratch"]))
        for p in sorted(OUT.iterdir()):
            if p.is_dir() and p.name not in exempt and not (p / "manifest.json").exists():
                issues.append(f"outputs/{p.name}/ 沒有 manifest.json：結果要用 prov.py run 產生，或用 prov.py record 補登")
            elif p.is_file() and p.name not in {"README.md", ".gitkeep"}:
                issues.append(f"outputs/{p.name} 直接放在 outputs/ 底下：沒有血緣紀錄")
    scripts = ROOT / "scripts"
    registry = (scripts / "README.md").read_text(encoding="utf-8") if (scripts / "README.md").is_file() else ""
    if scripts.is_dir():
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
            reason = ("收尾前的歸檔檢查（tools/prov.py check）發現：\n- " + "\n- ".join(issues) +
                      "\n請照 AGENTS.md 的「程式碼歸檔」與「紀錄」處理；如果是使用者自己放的或刻意保留，"
                      "不要擅自搬動，回覆時提一句即可。")
            print(json.dumps({"decision": "block", "reason": reason}))  # ensure_ascii 預設 True，避開編碼問題
        return 0
    issues = find_issues()
    for i in issues:
        print("[!]", i)
    print(f"[prov] 版面檢查：{'沒有問題' if not issues else f'{len(issues)} 項待處理'}")
    return 1 if issues else 0


def cmd_hash(a) -> int:
    for e in entries(a.paths):
        print(f"{e['sha256']}  {e['path']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="執行指令並記錄血緣")
    r.add_argument("--task", required=True, help="這次在做什麼（會成為資料夾名稱的一部分）")
    r.add_argument("--input", action="append", default=[], help="輸入檔或資料夾，可重複")
    r.add_argument("--note", default="", help="補充說明")
    r.add_argument("command", nargs=argparse.REMAINDER)
    r.set_defaults(fn=cmd_run)
    rc = sub.add_parser("record", help="補登不是用指令產生的結果")
    rc.add_argument("--task", required=True)
    rc.add_argument("--input", action="append", default=[])
    rc.add_argument("--output", action="append", default=[], help="要登記的結果檔，會複製進結果資料夾")
    rc.add_argument("--note", default="")
    rc.set_defaults(fn=cmd_record)
    v = sub.add_parser("verify", help="重算 SHA-256，確認結果沒被改過")
    v.add_argument("run_dir", nargs="*")
    v.set_defaults(fn=cmd_verify)
    t = sub.add_parser("trace", help="追溯一個檔案是怎麼來的")
    t.add_argument("file", help="檔案路徑或 64 碼 sha256")
    t.set_defaults(fn=cmd_trace)
    c = sub.add_parser("check", help="版面與歸檔檢查")
    c.add_argument("--hook", action="store_true", help="給 Claude Code Stop hook 用")
    c.set_defaults(fn=cmd_check)
    h = sub.add_parser("hash", help="計算 SHA-256")
    h.add_argument("paths", nargs="+")
    h.set_defaults(fn=cmd_hash)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
