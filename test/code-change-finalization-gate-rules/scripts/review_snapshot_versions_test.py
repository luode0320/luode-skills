"""验证多版本语言规则与元数据覆盖边界。"""

from __future__ import annotations

import os
import tempfile

from review_snapshot_fixture import SnapshotFixture


class ReviewSnapshotVersionTests(SnapshotFixture):
    """覆盖 MATLAB、Objective-C 和元数据审核。"""

    def test_added_and_split_versions_require_real_languages(self) -> None:
        """验证新增及暂存、未暂存版本分别使用实际语言规则。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，禁止错误候选规则单独通过。
        """
        self.write("sample.m", "% MATLAB\nx = 1;\n")
        self.git(["add", "sample.m"])
        self.write("sample.m", "#import <Foundation/Foundation.h>\n")
        self.write("new.m", "#import <Foundation/Foundation.h>\n")
        mode = ("worktree",)
        token, _ = self.snapshot({"args": mode})
        for wrong in (("matlab.md",), ("objc.md",)):
            rows = [self.record("sample.m", wrong), self.record("new.m", ("objc.md",))]
            result = self.verify({"args": mode, "token": token, "rows": rows})
            self.assertEqual(result.returncode, 2)
        rows = [self.record("sample.m", ("matlab.md", "objc.md")), self.record("new.m", ("objc.md",))]
        result = self.verify({"args": mode, "token": token, "rows": rows})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_deleted_file_uses_head_language(self) -> None:
        """验证删除文件仍根据 HEAD 中的首行选取规则。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖已删除 .m 版本。
        """
        self.write("deleted.m", "#import <Foundation/Foundation.h>\n")
        self.git(["add", "deleted.m"])
        self.git(["commit", "-qm", "add objc"])
        self.git(["rm", "-q", "deleted.m"])
        mode = ("worktree",)
        token, _ = self.snapshot({"args": mode})
        wrong = self.verify({"args": mode, "token": token,
                             "rows": [self.record("deleted.m", ("matlab.md",))]})
        self.assertEqual(wrong.returncode, 2)
        correct = self.verify({"args": mode, "token": token,
                               "rows": [self.record("deleted.m", ("objc.md",))]})
        self.assertEqual(correct.returncode, 0, correct.stderr)

    def test_commit_and_range_require_both_languages(self) -> None:
        """验证历史基线与目标各自包含不同语言时均需核对。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖提交和连续范围。
        """
        self.write("changed.m", "% MATLAB\nx = 1;\n")
        self.git(["add", "changed.m"])
        self.git(["commit", "-qm", "add matlab"])
        base = self.git(["rev-parse", "HEAD"])
        self.write("changed.m", "#import <Foundation/Foundation.h>\n")
        self.git(["commit", "-qam", "change language"])
        for mode in (("commit", "HEAD"), ("range", base, "HEAD")):
            with self.subTest(mode=mode):
                token, _ = self.snapshot({"args": mode})
                wrong = self.verify({"args": mode, "token": token,
                                     "rows": [self.record("changed.m", ("objc.md",))]})
                self.assertEqual(wrong.returncode, 2)
                correct = self.verify({"args": mode, "token": token,
                                       "rows": [self.record("changed.m", ("matlab.md", "objc.md"))]})
                self.assertEqual(correct.returncode, 0, correct.stderr)

    def test_rename_uses_each_paths_versions(self) -> None:
        """验证重命名前后路径各自按实际版本选择语言。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖带改动的 .m 重命名。
        """
        body = "same line\n" * 50
        self.write("old.m", "% MATLAB\n" + body)
        self.git(["add", "old.m"])
        self.git(["commit", "-qm", "add old"])
        self.git(["mv", "old.m", "new.m"])
        self.write("new.m", "#import <Foundation/Foundation.h>\n" + body)
        self.git(["add", "new.m"])
        self.assertIn("R", self.git(["diff", "--cached", "--name-status", "-M"]))
        mode = ("worktree",)
        token, _ = self.snapshot({"args": mode})
        rows = [self.record("old.m", ("matlab.md",)), self.record("new.m", ("objc.md",))]
        result = self.verify({"args": mode, "token": token, "rows": rows})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_external_symlink_only_verifies_link_metadata(self) -> None:
        """验证外部链接只绑定自身元数据，并要求声明目标未覆盖。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，禁止泄漏链接目标内容。
        """
        outside = tempfile.TemporaryDirectory(prefix="review-outside-")
        self.addCleanup(outside.cleanup)
        target = os.path.join(outside.name, "target.txt")
        with open(target, "w", encoding="utf-8") as stream:
            stream.write("private_target_body")
        try:
            os.symlink(target, self.repo / "linked.txt")
        except OSError as error:
            self.skipTest(f"系统不允许创建符号链接：{error}")
        mode = ("worktree",)
        token, output = self.snapshot({"args": mode})
        self.assertNotIn("private_target_body", output)
        row = self.record("linked.txt", ("default.md",))
        result = self.verify({"args": mode, "token": token, "rows": [row]})
        self.assertEqual(result.returncode, 2)
        row["conclusion"] = "仅审核符号链接元数据，未覆盖链接目标内容"
        result = self.verify({"args": mode, "token": token, "rows": [row]})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(b"private_target_body", result.stdout)

    def test_submodule_only_verifies_parent_pointer(self) -> None:
        """验证子模块只绑定父仓库指针并声明内部不在覆盖范围。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，避免读取子模块内部文件。
        """
        commit = self.git(["rev-parse", "HEAD"])
        self.git(["update-index", "--add", "--cacheinfo", f"160000,{commit},module"])
        self.write("module/private.txt", "private_module_body\n")
        mode = ("worktree",)
        token, output = self.snapshot({"args": mode})
        self.assertNotIn("private_module_body", output)
        row = self.record("module", ("default.md",))
        result = self.verify({"args": mode, "token": token, "rows": [row]})
        self.assertEqual(result.returncode, 2)
        row["conclusion"] = "仅审核子模块指针元数据，未覆盖子模块内部"
        result = self.verify({"args": mode, "token": token, "rows": [row]})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(b"private_module_body", result.stdout)

    def test_index_symlink_metadata_never_exposes_target(self) -> None:
        """验证 Git 符号链接对象只审核元数据且不输出目标。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，覆盖无创建链接权限的 Windows 环境。
        """
        blob = self.run_process(["git", "hash-object", "-w", "--stdin"], b"../private_link_target")
        self.assertEqual(blob.returncode, 0, blob.stderr)
        self.git(["update-index", "--add", "--cacheinfo", f"120000,{blob.stdout.decode().strip()},link.txt"])
        mode = ("worktree",)
        token, output = self.snapshot({"args": mode})
        self.assertNotIn("private_link_target", output)
        row = self.record("link.txt", ("default.md",))
        row["conclusion"] = "仅审核符号链接元数据，未覆盖链接目标内容"
        result = self.verify({"args": mode, "token": token, "rows": [row]})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(b"private_link_target", result.stdout)
