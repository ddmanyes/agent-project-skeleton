import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

GEN = Path(__file__).resolve().parents[1] / "new_project.py"


class SkeletonTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "測試 project"
        self.root.mkdir()

    def call(self, *args, code=0, stdin=""):
        result = subprocess.run(
            args, cwd=self.root, encoding="utf-8", capture_output=True, input=stdin,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def create(self, *args, **kwargs):
        return self.call(sys.executable, GEN, ".", "--no-git", *args, **kwargs)

    def prov(self, *args, **kwargs):
        return self.call(sys.executable, "tools/prov.py", *args, **kwargs)

    def test_minimal(self):
        self.create("--name", "網站")
        self.assertIn("網站", (self.root / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertTrue((self.root / "docs/worklog.md").is_file())
        self.assertTrue((self.root / ".agents/skills/README.md").is_file())
        for name in ("inputs", "outputs", "scripts", "tests", "tools", ".claude/settings.json", ".git"):
            self.assertFalse((self.root / name).exists(), name)
        self.create(code=2)
        self.create("--merge", "--with", "unknown", code=2)

    def test_merge(self):
        for path in ("AGENTS.md", ".claude/settings.json", "tools/link_skills.py", "README.md"):
            f = self.root / path
            f.parent.mkdir(exist_ok=True)
            f.write_text("keep me")
        self.create("--merge", "--profile", "full")
        self.assertIn("新增 0", self.create("--merge", "--profile", "full"))
        for path in ("AGENTS.md", ".claude/settings.json", "tools/link_skills.py", "README.md"):
            self.assertEqual((self.root / path).read_text(), "keep me")

    def test_software(self):
        self.create("--profile", "software")
        for name in ("package.json", "Cargo.toml", "Dockerfile", "Makefile"):
            (self.root / name).touch()
        for name in ("app", "public", ".github", "outputs"):
            (self.root / name).mkdir()
        (self.root / "outputs/unmanaged").touch()
        self.call(sys.executable, "-m", "unittest", "discover", "-s", "tests")
        self.assertFalse((self.root / "tools/prov.py").exists())
        (self.root / "tools/layout.json").write_text('{"root_allowed":["app"]}')
        self.assertIn("Dockerfile", self.call(sys.executable, "tools/check_layout.py", code=1))

    def test_add_modules(self):
        self.create()
        self.create("--merge", "--with", "experiments", "--with", "hooks")
        self.assertTrue((self.root / "scripts/experiments/README.md").exists())
        self.assertTrue((self.root / ".claude/settings.json").exists())
        (self.root / "scripts/build.ts").touch()
        args = (sys.executable, "tools/check_layout.py", "--hook")
        result = json.loads(self.call(*args, stdin="{}"))
        self.assertEqual(result["decision"], "block")
        self.assertIn("build.ts", result["reason"])
        self.assertEqual(self.call(*args, stdin='{"stop_hook_active":true}'), "")
        with (self.root / "scripts/README.md").open("a") as f:
            f.write("build.ts")
        self.assertEqual(self.call(*args), "")

    def test_provenance_only(self):
        self.create("--with", "provenance")
        for name in ("scripts", "tests", "tools/layout.json", ".claude/settings.json"):
            self.assertFalse((self.root / name).exists())
        self.prov("check")
        (self.root / "outputs/untracked").mkdir()
        self.assertIn("manifest.json", self.prov("check", code=1))

    def test_research(self):
        self.call(sys.executable, GEN, ".", "--profile", "research")
        self.assertFalse((self.root / ".claude/settings.json").exists())
        self.call(sys.executable, "-m", "unittest", "discover", "-s", "tests")
        (self.root / "inputs/raw.txt").write_text("hello")
        script = "scripts/experiments/demo.py"
        (self.root / script).write_text(
            'import os, pathlib\n'
            'out = pathlib.Path(os.environ["PROV_RUN_DIR"])\n'
            '(out / "result.txt").write_text(pathlib.Path("inputs/raw.txt").read_text().upper())\n')
        self.prov("run", "--task", "demo", "--input", "inputs/raw.txt", "--", sys.executable, script)
        result = next(self.root.glob("outputs/*/result.txt"))
        manifest = result.parent / "manifest.json"
        self.assertTrue(json.loads(manifest.read_text(encoding="utf-8"))["code"]["snapshot"])
        self.call("git", "check-ignore", result.relative_to(self.root).as_posix())
        self.call("git", "check-ignore", manifest.relative_to(self.root).as_posix(), code=1)
        self.assertIn(hashlib.sha256(b"HELLO").hexdigest(), self.prov("hash", result))
        (self.root / "edited.txt").write_text("HELLO!")
        self.prov("record", "--task", "edit", "--input", result, "--output", "edited.txt", "--note", "manual")
        self.assertIn(result.parent.name, self.prov("trace", "edited.txt"))
        self.prov("check")
        self.prov("verify")
        result.write_text("changed")
        self.prov("verify", code=1)

    def test_existing_layout_and_registry(self):
        (self.root / "scripts").mkdir()
        (self.root / "scripts/README.md").write_text("# Project scripts")
        (self.root / "scripts/build.js").touch()
        self.create("--merge", "--profile", "software")
        self.call(sys.executable, "tools/check_layout.py")

    def test_full(self):
        self.create("--profile", "full")
        self.prov("check")
        self.assertTrue((self.root / ".claude/settings.json").is_file())
        self.assertTrue((self.root / "scripts/experiments").is_dir())
        (self.root / "scripts/test.sh").touch()
        self.assertIn("test.sh", self.prov("check", code=1))
        self.prov("run", "--task", "failure", "--", sys.executable, "-c", "import sys; sys.exit(3)", code=3)
        manifest = next(self.root.glob("outputs/*/manifest.json"))
        self.assertEqual(json.loads(manifest.read_text(encoding="utf-8"))["status"], "failed")

    def test_unicode_and_skills(self):
        log = self.create("--name", "跨平台專案", "--with", "provenance")
        skills = self.root / ".claude/skills"
        if skills.is_symlink():
            self.assertTrue(skills.samefile(self.root / ".agents/skills"))
        else:
            self.assertIn("無法建立 Skills 連結", log)
            self.assertTrue((self.root / ".agents/skills/README.md").is_file())
        source = self.root / "inputs/測試 資料.txt"
        source.write_bytes("跨平台".encode("utf-8"))
        self.prov("record", "--task", "核對", "--output", source, "--note", "手動核對")
        self.assertIn("手動核對", self.prov("trace", source))
        self.prov("verify")
