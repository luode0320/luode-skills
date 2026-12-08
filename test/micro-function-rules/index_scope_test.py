import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"
sys.path.insert(0, str(SCRIPTS))
from micro_history import git_changed_source_files


class IndexScopeTest(unittest.TestCase):
    def test_staged_and_worktree_must_agree(self):
        """验证暂存与工作区差异不会让源码改动消失。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-01 防止暂存版本被工作区还原掩盖。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            path = root / "service" / "read.go"
            path.parent.mkdir()
            original = "package service\nfunc read_v1() int { return 1 }\n"
            changed = "package service\nfunc read_v1() int { return 2 }\n"
            path.write_text(original, encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            base = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            path.write_text(changed, encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            self.assertEqual(git_changed_source_files(root, base), ["service/read.go"])
            path.write_text(original, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "暂存区与工作区源码不一致"):
                git_changed_source_files(root, base)
            path.unlink()
            with self.assertRaisesRegex(ValueError, "暂存区与工作区源码不一致"):
                git_changed_source_files(root, base)
            subprocess.run(["git", "add", "-u"], cwd=root, check=True)
            path.write_text(original, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "暂存区与工作区源码不一致"):
                git_changed_source_files(root, base)


if __name__ == "__main__":
    unittest.main()
