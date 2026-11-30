import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts/micro_function.py"
sys.path.insert(0, str(SCRIPT.parent))
from micro_history import Baseline, HistoryCheck, check_append_only, moved_unit_sources


class MicroFunctionTest(unittest.TestCase):
    def test_missing_git_baseline_fails_closed(self):
        """验证微函数检查的对应边界。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 新增检查回归。
        """
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(["python", "-B", str(SCRIPT), "check", "--root", directory], capture_output=True)
            self.assertEqual(result.returncode, 2)

    def test_moved_versions_match_git_tree(self):
        """验证微函数检查的对应边界。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 新增检查回归。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            old = root / "internal/account/service/read.go"
            old.parent.mkdir(parents=True)
            old.write_text("package service\nfunc Read() int {\n return read_v1()\n}\nfunc read_v1() int {\n return 1\n}\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            base = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            new = old.parent / "balance/read.go"
            new.parent.mkdir()
            new.write_text(old.read_text(encoding="utf-8"), encoding="utf-8")
            old.unlink()
            errors = []
            moved = moved_unit_sources(Baseline(root, base), errors)
            check_append_only(Baseline(root, base), HistoryCheck(errors, moved))
            self.assertFalse(errors, errors)
            new.write_text(new.read_text(encoding="utf-8").replace("return 1", "return 2"), encoding="utf-8")
            check_append_only(Baseline(root, base), HistoryCheck(errors, moved))
            self.assertTrue(any("原地修改" in error for error in errors), errors)

    def test_ambiguous_move_is_rejected(self):
        """验证微函数检查的对应边界。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 新增检查回归。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            old = root / "internal/account/service/read.go"
            old.parent.mkdir(parents=True)
            old.write_text("package service\nfunc Read() int {\n return read_v1()\n}\nfunc read_v1() int {\n return 1\n}\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            base = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            text = old.read_text(encoding="utf-8")
            old.unlink()
            for group in ("one", "two"):
                target = old.parent / group / "read.go"
                target.parent.mkdir()
                target.write_text(text, encoding="utf-8")
            errors = []
            moved_unit_sources(Baseline(root, base), errors)
            self.assertTrue(any("不唯一" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
