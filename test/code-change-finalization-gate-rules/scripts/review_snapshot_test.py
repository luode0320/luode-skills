"""验证快照与受审版本之间的绑定。"""

from __future__ import annotations

import os
import unittest

from review_snapshot_fixture import SnapshotFixture


class ReviewSnapshotTests(SnapshotFixture):
    """覆盖不同审核入口、文件类型和片段输入。"""

    def test_staged_and_worktree_changes_invalidate_snapshot(self) -> None:
        """验证路径状态不变时，索引或工作树内容变化仍会拒绝旧证据。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖工作树、指定文件和收口路径。
        """
        self.write("base.py", "VERSION = 2\n")
        self.git(["add", "base.py"])
        self.write("base.py", "VERSION = 1\n")
        modes = (("worktree",), ("code", "base.py"), ("--", "base.py"))
        snapshots = {mode: self.snapshot({"args": mode})[0] for mode in modes}
        self.write("base.py", "VERSION = 3\n")
        self.git(["add", "base.py"])
        self.write("base.py", "VERSION = 1\n")
        for mode in modes:
            with self.subTest(mode=mode):
                result = self.verify({"args": mode, "token": snapshots[mode],
                                      "rows": [self.record("base.py", ("python.md",))]})
                self.assertEqual(result.returncode, 2)
                self.assertNotIn(b"[ocr-evidence-ok]", result.stdout)

    def test_current_commit_or_range_rejects_moved_head(self) -> None:
        """验证可变引用指向新提交时不能认证旧内容。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖单提交和连续范围。
        """
        base = self.git(["rev-parse", "HEAD"])
        self.write("base.py", "VERSION = 2\n")
        self.git(["commit", "-qam", "second"])
        modes = (("commit", "HEAD"), ("range", base, "HEAD"))
        snapshots = {mode: self.snapshot({"args": mode})[0] for mode in modes}
        self.write("base.py", "VERSION = 3\n")
        self.git(["commit", "-qam", "third"])
        for mode in modes:
            with self.subTest(mode=mode):
                result = self.verify({"args": mode, "token": snapshots[mode],
                                      "rows": [self.record("base.py", ("python.md",))]})
                self.assertEqual(result.returncode, 2)
                self.assertIn("快照已变化", result.stderr.decode("utf-8"))

    def test_direct_paths_from_subdirectory_bind_index(self) -> None:
        """验证从子目录收口时，根相对路径的索引变化仍会使快照失效。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，固定 Git 查询的仓库根目录。
        """
        self.write("src/demo.py", "VERSION = 1\n")
        self.git(["add", "src/demo.py"])
        self.git(["commit", "-qm", "add demo"])
        mode = ("--", "src/demo.py")
        self.process_directory = self.repo / "src"
        token, _ = self.snapshot({"args": mode})
        self.process_directory = self.repo
        self.write("src/demo.py", "VERSION = 2\n")
        self.git(["add", "src/demo.py"])
        self.write("src/demo.py", "VERSION = 1\n")
        self.process_directory = self.repo / "src"
        result = self.verify({"args": mode, "token": token,
                              "rows": [self.record("src/demo.py", ("python.md",))]})
        self.assertEqual(result.returncode, 2)
        self.assertIn("快照已变化", result.stderr.decode("utf-8"))

    def test_empty_scope_is_bound_to_head(self) -> None:
        """验证空范围必须提供快照，且 HEAD 变化会使其失效。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖零文件验证。
        """
        mode = ("worktree",)
        token, _ = self.snapshot({"args": mode})
        result = self.verify({"args": mode, "token": token, "rows": []})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"[ocr-evidence-ok] files=0", result.stdout)
        self.git(["commit", "--allow-empty", "-qm", "empty"])
        result = self.verify({"args": mode, "token": token, "rows": []})
        self.assertEqual(result.returncode, 2)

    def test_special_path_and_binary_content(self) -> None:
        """验证边界标记文件名、空格路径和二进制文件能够稳定对账。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖范围解析和字节摘要。
        """
        self.write("[scope-end]", "scope\n")
        (self.repo / "file name.bin").write_bytes(b"\x00\xffbinary\n")
        mode = ("worktree",)
        token, output = self.snapshot({"args": mode})
        self.assertIn('"[scope-end]"', output)
        rows = [self.record("[scope-end]", ("default.md",)), self.record("file name.bin", ("default.md",))]
        result = self.verify({"args": mode, "token": token, "rows": rows})
        self.assertEqual(result.returncode, 0, result.stderr)
        (self.repo / "file name.bin").write_bytes(b"\x00\xffchanged\n")
        result = self.verify({"args": mode, "token": token, "rows": rows})
        self.assertEqual(result.returncode, 2)

    def test_snippet_content_is_bound_without_echo(self) -> None:
        """验证片段正文参与快照与语言选择，但不会在验证输出中回显。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖 UTF-8 与 CRLF 片段。
        """
        mode = ("snippet", "sample.m")
        snippet = "#import <Foundation/Foundation.h>\r\nunique_snippet_content\r\n"
        token, output = self.snapshot({"args": mode, "snippet": snippet})
        self.assertNotIn("unique_snippet_content", output)
        row = self.record("sample.m", ("objc.md",))
        result = self.verify({"args": mode, "token": token, "snippet": snippet, "rows": [row]})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(b"unique_snippet_content", result.stdout)
        result = self.verify({"args": mode, "token": token, "snippet": snippet + "changed", "rows": [row]})
        self.assertEqual(result.returncode, 2)

    def test_newline_in_git_path_is_not_a_scope_separator(self) -> None:
        """验证历史对象中包含换行符的路径可完整记录和校验。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，使用 Git 树对象构造换行路径。
        """
        blob = self.run_process(["git", "hash-object", "-w", "--stdin"], b"VERSION = 1\n")
        self.assertEqual(blob.returncode, 0, blob.stderr)
        name = "line\nname.py"
        base_blob = self.git(["rev-parse", "HEAD:base.py"])
        tree_bytes = (b"100644 base.py\0" + bytes.fromhex(base_blob) + b"100644 line\nname.py\0"
                      + bytes.fromhex(blob.stdout.decode().strip()))
        tree = self.run_process(["git", "hash-object", "-t", "tree", "-w", "--stdin"], tree_bytes)
        self.assertEqual(tree.returncode, 0, tree.stderr)
        commit = self.git(["commit-tree", tree.stdout.decode().strip(), "-p", "HEAD", "-m", "newline path"])
        mode = ("commit", commit)
        token, output = self.snapshot({"args": mode})
        self.assertIn('"line\\nname.py"', output)
        result = self.verify({"args": mode, "token": token, "rows": [self.record(name, ("python.md",))]})
        self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipIf(os.name == "nt", "Windows 不支持可靠的可执行权限位测试")
    def test_file_mode_changes_invalidate_snapshot(self) -> None:
        """验证内容不变而可执行权限改变时旧快照失效。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖 Git 追踪的权限变化。
        """
        self.write("base.py", "VERSION = 2\n")
        mode = ("worktree",)
        token, _ = self.snapshot({"args": mode})
        os.chmod(self.repo / "base.py", 0o755)
        result = self.verify({"args": mode, "token": token,
                              "rows": [self.record("base.py", ("python.md",))]})
        self.assertEqual(result.returncode, 2)
