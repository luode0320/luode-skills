"""验证标点检查脚本的增量模式、失败语义与既有文件模式契约。"""

from __future__ import annotations

import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "delivery-rules" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import check_punctuation as punctuation  # noqa: E402

CLEAN_MARKDOWN = "# 标题\n\n这是干净的中文，没有违例。\n"
DIRTY_LINE = "新增一行含中文破折号 \u2014 结束。\n"


def _init_git_repo(root: Path, files: dict[str, str]) -> None:
    """初始化临时 git 仓库并提交给定文件。

    [参数] root：临时仓库根目录；files：相对路径到文件内容的映射。
    [返回] 无；初始化或提交失败时由子进程异常抛出。
    最近修改时间：2026-12-19 23:55:00；新增增量标点用例的 git 工作区夹具。
    """

    # 1. 以 UTF-8 无 BOM 写入文件后完成首次提交，形成可比较的 HEAD 基线。
    for name, content in files.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
    subprocess.run(["git", "init", "-q"], cwd=str(root), check=True, capture_output=True)
    subprocess.run(["git", "add", "-A"], cwd=str(root), check=True, capture_output=True)
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-q",
            "-m",
            "init",
        ],
        cwd=str(root),
        check=True,
        capture_output=True,
    )


def _write_markdown(root: Path, relative: str, content: str) -> None:
    """把 Markdown 文本写入临时仓库中的指定路径。

    [参数] root：临时仓库根目录；relative：相对路径；content：完整文本。
    [返回] 无；写入失败时由文件系统异常抛出。
    最近修改时间：2026-12-19 23:55:00；为增量用例提供工作区修改文件。
    """

    # 1. 统一使用 LF 换行，避免平台换行差异干扰 diff 行号解析。
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8", newline="\n")


def _run_main(arguments: list[str]) -> tuple[int, str, str]:
    """进程内调用标点检查入口并捕获标准输出与标准错误。

    [参数] arguments：传给 main 的命令行参数列表。
    [返回] (code, stdout, stderr)：退出码与两路文本输出。
    最近修改时间：2026-12-19 23:55:00；新增进程内调用封装以加速用例执行。
    """

    # 1. 重定向标准输出与标准错误，避免测试输出污染测试运行器结果。
    out_buffer = io.StringIO()
    err_buffer = io.StringIO()
    with redirect_stdout(out_buffer), redirect_stderr(err_buffer):
        code = punctuation.main(arguments)
    return code, out_buffer.getvalue(), err_buffer.getvalue()


class CheckPunctuationDiffOnlyTests(unittest.TestCase):
    """验证 --diff-only 只检查工作区新增的 Markdown 行。"""

    def test_diff_only_passes_when_added_line_is_clean(self) -> None:
        """验证新增行无违例时输出 PASS 汇总并返回 0。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖增量模式的正向汇总路径。
        """

        # 1. 提交干净基线，再追加一段干净文本形成待检查的新增行。
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        root = Path(holder.name)
        _init_git_repo(root, {"note.md": CLEAN_MARKDOWN})
        _write_markdown(root, "note.md", CLEAN_MARKDOWN + "\n补充说明。\n")

        # 2. 增量检查返回 0 并输出文件计数行。
        code, stdout, stderr = _run_main(["--root", str(root), "--diff-only", "--summary", "--lang", "zh"])
        self.assertEqual(code, 0, stdout + stderr)
        self.assertIn("PUNCTUATION: PASS（检查 1 个文件）", stdout)

    def test_diff_only_reports_violation_on_added_line(self) -> None:
        """验证新增行含破折号违例时返回 1 并输出 FAIL 汇总与明细。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖门禁阻断标记的触发路径。
        """

        # 1. 提交干净基线，再追加一行带破折号的违例文本。
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        root = Path(holder.name)
        _init_git_repo(root, {"note.md": CLEAN_MARKDOWN})
        _write_markdown(root, "note.md", CLEAN_MARKDOWN + DIRTY_LINE)

        # 2. 增量检查返回 1 并输出 FAIL 汇总与 dash 明细。
        code, stdout, stderr = _run_main(["--root", str(root), "--diff-only", "--summary", "--lang", "zh"])
        self.assertEqual(code, 1, stdout + stderr)
        self.assertIn("PUNCTUATION: FAIL（1 处违例）", stdout)
        self.assertIn("dash", stdout)

    def test_diff_only_ignores_existing_violation_on_unchanged_line(self) -> None:
        """验证存量违例位于未改动行时增量检查仍然通过。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖只过滤新增行的增量语义。
        """

        # 1. 基线文件首行已有存量违例，随后仅追加干净新行。
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        root = Path(holder.name)
        baseline = "存量中文\u2014破折号\n\n干净的一行。\n"
        _init_git_repo(root, {"note.md": baseline})
        _write_markdown(root, "note.md", baseline + "新增干净行。\n")

        # 2. 未改动行的违例不得导致增量检查失败。
        code, stdout, stderr = _run_main(["--root", str(root), "--diff-only", "--summary", "--lang", "zh"])
        self.assertEqual(code, 0, stdout + stderr)
        self.assertIn("PUNCTUATION: PASS", stdout)

    def test_diff_only_checks_untracked_markdown(self) -> None:
        """验证未跟踪的 Markdown 文件同样进入增量检查范围。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖新增未跟踪文件的全量检查路径。
        """

        # 1. 提交干净基线后新建未跟踪的违例 Markdown 文件。
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        root = Path(holder.name)
        _init_git_repo(root, {"note.md": CLEAN_MARKDOWN})
        _write_markdown(root, "new.md", DIRTY_LINE)

        # 2. 未跟踪文件必须被检出并返回 1。
        code, stdout, stderr = _run_main(["--root", str(root), "--diff-only", "--summary", "--lang", "zh"])
        self.assertEqual(code, 1, stdout + stderr)
        self.assertIn("PUNCTUATION: FAIL", stdout)
        self.assertIn("new.md", stdout)

    def test_diff_only_ignores_non_markdown_changes(self) -> None:
        """验证非 Markdown 文件变更不进入增量检查范围。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖仅检查 Markdown 的范围边界。
        """

        # 1. 只新增带违例文本的普通文本文件，不改动任何 Markdown。
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        root = Path(holder.name)
        _init_git_repo(root, {"note.md": CLEAN_MARKDOWN})
        _write_markdown(root, "notes.txt", DIRTY_LINE)

        # 2. 检查范围为空，返回 0 并输出 PASS。
        code, stdout, stderr = _run_main(["--root", str(root), "--diff-only", "--summary", "--lang", "zh"])
        self.assertEqual(code, 0, stdout + stderr)
        self.assertIn("PUNCTUATION: PASS", stdout)

    def test_diff_only_rejects_fix_flag(self) -> None:
        """验证 --fix 与 --diff-only 同时出现时按参数错误返回 2。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖增量模式禁止就地修复的约束。
        """

        # 1. 组合参数在进入检查前即被拒绝，并在标准错误说明冲突。
        code, stdout, stderr = _run_main(["--diff-only", "--fix"])
        self.assertEqual(code, 2)
        self.assertIn("--fix", stderr)
        self.assertIn("--diff-only", stderr)

    def test_diff_only_outside_git_repository_returns_two(self) -> None:
        """验证非 git 目录下增量检查按读取错误返回 2。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖 git 读取失败的错误语义。
        """

        # 1. 普通临时目录没有仓库元数据，diff 读取失败。
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        code, stdout, stderr = _run_main(["--root", holder.name, "--diff-only", "--summary"])
        self.assertEqual(code, 2)
        self.assertIn("git 读取失败", stderr)


class CheckPunctuationLegacyModeTests(unittest.TestCase):
    """验证非增量模式的文件检查行为保持不变。"""

    def test_file_mode_reports_clean_text(self) -> None:
        """验证文件模式检查干净文本时仍输出原成功提示并返回 0。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖新增参数不影响既有调用方式。
        """

        # 1. 将干净 Markdown 写入临时文件后按既有参数调用。
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        target = Path(holder.name) / "legacy.md"
        target.write_text(CLEAN_MARKDOWN, encoding="utf-8", newline="\n")
        code, stdout, stderr = _run_main(["--lang", "zh", str(target)])

        # 2. 原有输出版本不变且退出码为 0。
        self.assertEqual(code, 0, stdout + stderr)
        self.assertIn("punctuation: ok", stdout)


if __name__ == "__main__":
    unittest.main()
