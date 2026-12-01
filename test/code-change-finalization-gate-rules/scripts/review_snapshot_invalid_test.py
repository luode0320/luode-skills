"""验证无法审核的 .m 内容与缺失 Git 对象。"""

from __future__ import annotations

import stat

from review_snapshot_fixture import SnapshotFixture


class ReviewSnapshotInvalidTests(SnapshotFixture):
    """覆盖无法取得真实受审内容时的阻断行为。"""

    def test_invalid_m_full_content_is_blocked_in_worktree_and_commit(self) -> None:
        """验证 .m 首行可读但正文含 NUL 或非法 UTF-8 时不能通过。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，检查工作树及 Git 对象的完整内容。
        """
        path = self.repo / "binary.m"
        path.write_bytes(b"function x = test()\n" + b"x" * 70000 + b"\x00\xff\x10")
        row = self.record("binary.m", ("matlab.md",))
        mode = ("worktree",)
        token, output = self.snapshot({"args": mode})
        self.assertIn("NUL", output)
        result = self.verify({"args": mode, "token": token, "rows": [row]})
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(b"[ocr-evidence-ok]", result.stdout)
        path.write_bytes(b"function x = test()\n" + b"x" * 70000 + b"\xff\x10")
        self.git(["add", "binary.m"])
        self.git(["commit", "-qm", "binary m"])
        mode = ("commit", "HEAD")
        token, _ = self.snapshot({"args": mode})
        result = self.verify({"args": mode, "token": token, "rows": [row]})
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(b"[ocr-evidence-ok]", result.stdout)

    def test_missing_blob_blocks_history_but_not_current_file_review(self) -> None:
        """验证历史对象缺失时阻断，同时保留当前文件全文审核。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖本地缺失对象与 code 边界。
        """
        object_id = self.git(["rev-parse", "HEAD:base.py"])
        object_path = self.repo / ".git" / "objects" / object_id[:2] / object_id[2:]
        self.assertTrue(object_path.is_file(), "夹具的松散 Git 对象不存在")
        object_path.chmod(stat.S_IWRITE)
        object_path.unlink()
        row = self.record("base.py", ("python.md",))
        for mode in (("commit", "HEAD"), ("--", "base.py")):
            with self.subTest(mode=mode):
                token, output = self.snapshot({"args": mode})
                self.assertIn("blob", output)
                result = self.verify({"args": mode, "token": token, "rows": [row]})
                self.assertEqual(result.returncode, 2)
                self.assertNotIn(b"[ocr-evidence-ok]", result.stdout)
        mode = ("code", "base.py")
        token, _ = self.snapshot({"args": mode})
        result = self.verify({"args": mode, "token": token, "rows": [row]})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unmerged_index_requires_coverage_explanation(self) -> None:
        """验证真实三方冲突必须在结论中说明未解决。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖索引 1、2、3 三个阶段。
        """
        original = self.git(["branch", "--show-current"])
        self.git(["checkout", "-qb", "conflict-branch"])
        self.write("base.py", "VERSION = 2\n")
        self.git(["commit", "-qam", "branch change"])
        self.git(["checkout", "-q", original])
        self.write("base.py", "VERSION = 3\n")
        self.git(["commit", "-qam", "main change"])
        merge = self.run_process(["git", "merge", "conflict-branch"])
        self.assertEqual(merge.returncode, 1, merge.stderr)
        mode = ("worktree",)
        token, _ = self.snapshot({"args": mode})
        row = self.record("base.py", ("python.md",))
        result = self.verify({"args": mode, "token": token, "rows": [row]})
        self.assertEqual(result.returncode, 2)
        row["conclusion"] = "存在未合并索引阶段，工作树冲突未解决"
        result = self.verify({"args": mode, "token": token, "rows": [row]})
        self.assertEqual(result.returncode, 0, result.stderr)
