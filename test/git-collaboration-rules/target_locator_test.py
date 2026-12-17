#!/usr/bin/env python3
"""自动定位目标的共享模块契约测试。

覆盖四类语义：最新目标按修改时间定位、暂存目标只认已暂存内容、歧义与零候选失败关闭、
目录归属过滤只取指定文档域。
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "git-collaboration-rules" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import target_locator  # noqa: E402


def run_git(root: Path, *args: str) -> subprocess.CompletedProcess:
    """在临时仓库内执行 Git 命令。

    [参数] root: 临时仓库根目录；args: Git 命令参数。
    [返回] CompletedProcess：含 returncode 与 stdout 的进程结果。
    最近修改时间：2026-12-17 03:50:00；抽出 Git 调用入口，供暂存夹具构造复用。
    """
    # 1. 临时仓库内的 Git 调用统一走 cwd，避免污染工作仓库。
    return subprocess.run(
        ["git", *args],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


class TargetLocatorLatestTests(unittest.TestCase):
    """验证最新目标按修改时间定位。"""

    def test_latest_picks_newest_file(self) -> None:
        """多个候选时取修改时间最新者。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 03:50:00；新增最新目标定位正例。
        """
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            documents = root / "doc" / "3-实施"
            documents.mkdir(parents=True)
            older = documents / "older.md"
            newer = documents / "newer.md"
            older.write_text("old", encoding="utf-8")
            newer.write_text("new", encoding="utf-8")
            # 1. 显式拉开修改时间差，避免同刻写入造成假歧义。
            os.utime(older, (1_000_000, 1_000_000))
            os.utime(newer, (2_000_000, 2_000_000))

            target, reason = target_locator.resolve_latest(
                root, ("doc/3-实施",), (".md",)
            )

            self.assertEqual(reason, "")
            self.assertIsNotNone(target)
            assert target is not None
            self.assertEqual(target.name, "newer.md")

    def test_latest_without_candidate_reports_no_target(self) -> None:
        """搜索目录内无候选时返回无目标说明。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 03:50:00；新增零候选失败关闭正例。
        """
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "doc" / "3-实施").mkdir(parents=True)

            target, reason = target_locator.resolve_latest(
                root, ("doc/3-实施",), (".md",)
            )

            self.assertIsNone(target)
            self.assertEqual(reason, target_locator.NO_TARGET_MESSAGE)

    def test_latest_with_same_mtime_reports_ambiguity(self) -> None:
        """多个候选修改时间相同时判为歧义，不静默挑选。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 03:50:00；新增歧义失败关闭正例。
        """
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            documents = root / "doc" / "3-实施"
            documents.mkdir(parents=True)
            first = documents / "first.md"
            second = documents / "second.md"
            first.write_text("a", encoding="utf-8")
            second.write_text("b", encoding="utf-8")
            # 1. 把两个候选的修改时间拉到同一时刻，制造真实歧义。
            os.utime(first, (1_500_000, 1_500_000))
            os.utime(second, (1_500_000, 1_500_000))

            target, reason = target_locator.resolve_latest(
                root, ("doc/3-实施",), (".md",)
            )

            self.assertIsNone(target)
            self.assertEqual(reason, target_locator.AMBIGUOUS_TARGET_MESSAGE)

    def test_latest_respects_suffix_filter(self) -> None:
        """后缀不符的文件不参与候选。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 03:50:00；新增后缀过滤正例。
        """
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            documents = root / "doc" / "3-实施"
            documents.mkdir(parents=True)
            markdown = documents / "plan.md"
            packet = documents / "packet.json"
            markdown.write_text("m", encoding="utf-8")
            packet.write_text("{}", encoding="utf-8")
            os.utime(markdown, (1_000_000, 1_000_000))
            os.utime(packet, (2_000_000, 2_000_000))

            target, _ = target_locator.resolve_latest(root, ("doc/3-实施",), (".md",))

            self.assertIsNotNone(target)
            assert target is not None
            self.assertEqual(target.name, "plan.md")


class TargetLocatorStagedTests(unittest.TestCase):
    """验证暂存目标只认已暂存内容。"""

    def test_staged_returns_only_staged_file(self) -> None:
        """暂存区只返回已暂存文件，未跟踪文件被排除。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 03:50:00；新增暂存区过滤正例。
        """
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run_git(root, "init", "-q")
            run_git(root, "config", "user.email", "test@example.com")
            run_git(root, "config", "user.name", "test")
            documents = root / "doc" / "3-实施"
            documents.mkdir(parents=True)
            staged = documents / "staged.md"
            untracked = documents / "untracked.md"
            staged.write_text("s", encoding="utf-8")
            untracked.write_text("u", encoding="utf-8")
            run_git(root, "add", "doc/3-实施/staged.md")

            target, reason = target_locator.resolve_staged(root, (".md",))

            self.assertEqual(reason, "")
            self.assertIsNotNone(target)
            assert target is not None
            self.assertEqual(target.name, "staged.md")

    def test_staged_excludes_worktree_only_modification(self) -> None:
        """已暂存后又修改的文件按暂存内容定位，不受工作区改动影响。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 03:50:00；新增暂存与工作区区分正例。
        """
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run_git(root, "init", "-q")
            run_git(root, "config", "user.email", "test@example.com")
            run_git(root, "config", "user.name", "test")
            documents = root / "doc" / "3-实施"
            documents.mkdir(parents=True)
            target_file = documents / "plan.md"
            target_file.write_text("original", encoding="utf-8")
            run_git(root, "add", "doc/3-实施/plan.md")
            # 1. 暂存后再改工作区内容，确认定位结果仍指向同一文件。
            target_file.write_text("modified in worktree", encoding="utf-8")

            target, reason = target_locator.resolve_staged(root, (".md",))

            self.assertEqual(reason, "")
            self.assertIsNotNone(target)
            assert target is not None
            self.assertEqual(target.name, "plan.md")

    def test_staged_with_empty_index_reports_no_target(self) -> None:
        """暂存区为空时返回无目标说明。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 03:50:00；新增暂存区为空正例。
        """
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run_git(root, "init", "-q")
            run_git(root, "config", "user.email", "test@example.com")
            run_git(root, "config", "user.name", "test")
            documents = root / "doc" / "3-实施"
            documents.mkdir(parents=True)
            (documents / "plan.md").write_text("m", encoding="utf-8")

            target, reason = target_locator.resolve_staged(root, (".md",))

            self.assertIsNone(target)
            self.assertEqual(reason, target_locator.NO_TARGET_MESSAGE)

    def test_staged_with_multiple_files_reports_ambiguity(self) -> None:
        """暂存区有多份同类目标时判为歧义。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 03:50:00；新增暂存区歧义正例。
        """
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run_git(root, "init", "-q")
            run_git(root, "config", "user.email", "test@example.com")
            run_git(root, "config", "user.name", "test")
            documents = root / "doc" / "3-实施"
            documents.mkdir(parents=True)
            (documents / "first.md").write_text("a", encoding="utf-8")
            (documents / "second.md").write_text("b", encoding="utf-8")
            run_git(root, "add", "doc/3-实施/first.md", "doc/3-实施/second.md")

            target, reason = target_locator.resolve_staged(root, (".md",))

            self.assertIsNone(target)
            self.assertEqual(reason, target_locator.AMBIGUOUS_TARGET_MESSAGE)

    def test_staged_respects_directory_filter(self) -> None:
        """目录限定把其他文档域的暂存文件排除在外。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 03:50:00；新增暂存区目录过滤正例。
        """
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run_git(root, "init", "-q")
            run_git(root, "config", "user.email", "test@example.com")
            run_git(root, "config", "user.name", "test")
            implementation = root / "doc" / "3-实施"
            tests = root / "doc" / "5-tests"
            implementation.mkdir(parents=True)
            tests.mkdir(parents=True)
            (implementation / "plan.md").write_text("p", encoding="utf-8")
            (tests / "record.md").write_text("r", encoding="utf-8")
            run_git(root, "add", "doc/3-实施/plan.md", "doc/5-tests/record.md")

            target, reason = target_locator.resolve_staged(
                root, (".md",), ("doc/3-实施",)
            )

            self.assertEqual(reason, "")
            self.assertIsNotNone(target)
            assert target is not None
            self.assertEqual(target.name, "plan.md")


class TargetLocatorDirectoryTests(unittest.TestCase):
    """验证目录归属判定。"""

    def test_directory_match_requires_path_boundary(self) -> None:
        """目录前缀必须精确到目录边界。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 03:50:00；新增目录边界判定正例。
        """
        self.assertTrue(
            target_locator._in_directories("doc/3-实施/plan.md", ("doc/3-实施",))
        )
        self.assertFalse(
            target_locator._in_directories("doc/3-实施其他/plan.md", ("doc/3-实施",))
        )


if __name__ == "__main__":
    unittest.main()
