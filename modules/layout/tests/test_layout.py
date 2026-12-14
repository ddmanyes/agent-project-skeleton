"""歸檔護欄：沒登記的腳本、沒有 manifest 的結果、根目錄雜物都會讓這個測試失敗。

執行：python -m unittest discover -s tests
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_layout  # noqa: E402


class LayoutTest(unittest.TestCase):
    def test_no_layout_issues(self):
        issues = check_layout.find_issues()
        self.assertEqual(issues, [], "\n" + "\n".join(issues))


if __name__ == "__main__":
    unittest.main()
