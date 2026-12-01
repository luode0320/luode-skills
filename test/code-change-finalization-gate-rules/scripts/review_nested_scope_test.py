"""验证嵌套仓库与已跟踪子模块的审核范围。"""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from review_scope_test import REVIEW_SCRIPT, ReviewScopeFixture


class ReviewNestedScopeTests(ReviewScopeFixture):
    """覆盖未跟踪嵌套仓库的明确限制。"""

    def test_rejects_selected_untracked_nested_repository(self) -> None:
        """验证未跟踪嵌套仓库不能作为普通文件通过审核。

        [参数] 无。
        [返回] 无，断言范围采集失败且包含独立审核提示。
        最近修改时间：2026-12-01，覆盖目录及其内部文件的范围。
        """
        nested = self.repo / "nested repo"
        nested.mkdir()
        self.run_command(["git", "init", "--quiet", str(nested)])
        (nested / "example.py").write_text("value = 1\n", encoding="utf-8")

        for args in (["worktree"], ["code", "nested repo"], ["code", "nested repo/example.py"], ["code", "."]):
            with self.subTest(args=args):
                result = subprocess.run(
                    ["bash", REVIEW_SCRIPT.as_posix(), *args],
                    cwd=self.repo,
                    env=self.env,
                    capture_output=True,
                    encoding="utf-8",
                    timeout=30,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("嵌套 Git 仓库", result.stderr)
                self.assertIn("nested\\ repo/", result.stderr)
                self.assertIn("独立审核", result.stderr)
                self.assertNotIn("[ocr-ready]", result.stdout)

    def test_unselected_nested_repository_does_not_block_code_scope(self) -> None:
        """验证未选中的嵌套仓库不影响指定普通目录。

        [参数] 无。
        [返回] 无，断言选中目录的文件正常进入审核。
        最近修改时间：2026-12-01，覆盖指定范围的边界。
        """
        nested = self.repo / "other repo"
        nested.mkdir()
        self.run_command(["git", "init", "--quiet", str(nested)])
        (nested / "example.py").touch()

        result = self.run_command(["bash", REVIEW_SCRIPT.as_posix(), "code", "src"])
        self.assertIn('"src/中文 文件.txt"\tdefault.md', result)
        self.assertIn("[ocr-ready] files=1 rules=1", result)

    def test_ignored_nested_repository_and_file_remain_excluded(self) -> None:
        """验证已忽略的嵌套仓库和普通文件不进入审核。

        [参数] 无。
        [返回] 无，断言两种已忽略路径均被排除。
        最近修改时间：2026-12-01，覆盖 Git 忽略规则。
        """
        (self.repo / ".git" / "info" / "exclude").write_text("ignored repo/\n", encoding="utf-8")
        nested = self.repo / "ignored repo"
        nested.mkdir()
        self.run_command(["git", "init", "--quiet", str(nested)])
        (nested / "example.py").touch()
        (self.repo / "ignored.txt").touch()

        result = self.run_command(["bash", REVIEW_SCRIPT.as_posix(), "worktree"])
        self.assertNotIn("ignored repo", result)
        self.assertNotIn("ignored.txt", result)
        self.assertIn("[ocr-ready] files=0 rules=0", result)

    def test_reports_dirty_submodule_worktree(self) -> None:
        """验证子模块内已跟踪和未跟踪的改动均进入审核范围。

        [参数] 无。
        [返回] 无，断言子模块路径出现在未暂存范围。
        最近修改时间：2026-12-01，覆盖子模块改动漏报。
        """
        # 1. 用父仓库之外的临时仓库建立已跟踪子模块。
        source = tempfile.TemporaryDirectory(prefix="review-submodule-source-")
        self.addCleanup(source.cleanup)
        child = Path(source.name)
        self.run_command(["git", "init", "--quiet", "-b", "main"], child)
        self.run_command(["git", "config", "user.name", "Review Fixture"], child)
        self.run_command(["git", "config", "user.email", "fixture@example.invalid"], child)
        (child / "tracked.txt").write_text("initial\n", encoding="utf-8")
        self.run_command(["git", "add", "tracked.txt"], child)
        self.run_command(["git", "commit", "--quiet", "-m", "fixture"], child)
        self.run_command(["git", "-c", "protocol.file.allow=always", "submodule", "add", "--quiet", str(child), "module"])
        self.run_command(["git", "add", ".gitmodules", "module"])
        self.run_command(["git", "commit", "--quiet", "-m", "add submodule"])

        # 2. 两种子模块改动均进入工作树范围，指定子模块仍可选取。
        module = self.repo / "module"
        (module / "tracked.txt").write_text("changed\n", encoding="utf-8")
        result = self.run_command(["bash", REVIEW_SCRIPT.as_posix(), "worktree"])
        self.assertIn("[unstaged]\nM\tmodule\n", result)
        self.assertIn('"module"\tdefault.md', self.run_command(["bash", REVIEW_SCRIPT.as_posix(), "code", "module"]))
        self.run_command(["git", "checkout", "--", "tracked.txt"], module)
        (module / "new.txt").touch()
        result = self.run_command(["bash", REVIEW_SCRIPT.as_posix(), "worktree"])
        self.assertIn("[unstaged]\nM\tmodule\n", result)


if __name__ == "__main__":
    unittest.main()
