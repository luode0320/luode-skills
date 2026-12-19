"""验证前端静态检查聚合入口的变更范围、子检查汇总与失败关闭语义。"""

from __future__ import annotations

import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "frontend-design" / "scripts"
ENTRY_SCRIPT = SCRIPTS_DIR / "run_static_checks.py"
sys.path.insert(0, str(SCRIPTS_DIR))

import run_static_checks as aggregator  # noqa: E402


def _run_entry(arguments: list[str]) -> subprocess.CompletedProcess[str]:
    """以子进程方式执行聚合入口并收集输出。

    [参数] arguments：追加到脚本后的命令行参数列表。
    [返回] CompletedProcess：含退出码、标准输出与标准错误。
    最近修改时间：2026-12-19 23:55:00；新增聚合入口命令行契约测试执行封装。
    """

    # 1. 统一关闭字节码写入并固定 UTF-8，避免测试污染工作树与中文乱码。
    return subprocess.run(
        [sys.executable, "-B", str(ENTRY_SCRIPT), *arguments],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(REPO_ROOT),
        check=False,
    )


def _init_git_repo(root: Path) -> None:
    """在临时目录初始化一个空的 git 仓库。

    [参数] root：临时仓库根目录。
    [返回] 无；初始化失败时由子进程异常抛出。
    最近修改时间：2026-12-19 23:55:00；新增变更路径收集用例的 git 工作区夹具。
    """

    # 1. 只需仓库元数据即可读取 porcelain 变更，无需提交历史。
    subprocess.run(["git", "init", "-q"], cwd=str(root), check=True, capture_output=True)


class FrontendStaticChecksEntryTests(unittest.TestCase):
    """验证聚合入口的 SKIP、PASS、FAIL 与退出码语义。"""

    def test_skip_when_change_outside_frontend(self) -> None:
        """验证变更不落在 frontend-design 目录时输出 SKIP 并返回 0。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖门禁范围判定为跳过的路径。
        """

        # 1. 只改动仓库根文档，不触及前端目录。
        result = _run_entry(["--root", str(REPO_ROOT), "--changed", "README.md"])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("FRONTEND_STATIC: SKIP", result.stdout)

    def test_changed_frontend_runs_all_checks(self) -> None:
        """验证触及前端目录时运行全部 11 项静态检查并输出 PASS。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖聚合子检查全部通过的正向路径。
        """

        # 1. 传入前端目录内路径触发完整子脚本执行。
        result = _run_entry(["--root", str(REPO_ROOT), "--changed", "frontend-design/README.md"])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("FRONTEND_STATIC: PASS（11/11 项通过）", result.stdout)

    def test_invalid_component_root_returns_two(self) -> None:
        """验证组件根不可用时入口返回 2 并在标准错误输出失败原因。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖组件根参数错误关闭路径。
        """

        # 1. 临时目录存在但缺少 src 子目录，组件根解析必须失败。
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        result = _run_entry(
            [
                "--root",
                str(REPO_ROOT),
                "--component-root",
                holder.name,
                "--changed",
                "frontend-design/README.md",
            ]
        )

        # 2. 退出码为 2 且标准错误包含统一失败标记。
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("FRONTEND_STATIC: FAIL", result.stderr)

    def test_git_failure_returns_two(self) -> None:
        """验证未指定变更路径且 git 读取失败时入口返回 2。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖 git 读取失败关闭路径。
        """

        # 1. 普通临时目录不是 git 仓库，变更收集必然失败。
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        result = _run_entry(["--root", holder.name])
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("FRONTEND_STATIC: FAIL", result.stderr)

    def test_failing_child_reports_fail_summary(self) -> None:
        """验证任一子检查失败时输出失败汇总与失败明细并返回 1。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖子检查失败汇总的阻断路径。
        """

        # 1. 将子脚本执行替换为稳定失败，避免依赖真实检查缺陷。
        out_buffer = io.StringIO()
        err_buffer = io.StringIO()
        with mock.patch.object(aggregator, "run_static_script", return_value=(1, "子检查失败")):
            with redirect_stdout(out_buffer), redirect_stderr(err_buffer):
                code = aggregator.main(
                    ["--root", str(REPO_ROOT), "--changed", "frontend-design/README.md"]
                )

        # 2. 汇总行标出 11/11 项未通过，并附带失败子脚本明细。
        stdout = out_buffer.getvalue()
        self.assertEqual(code, 1)
        self.assertIn("FRONTEND_STATIC: FAIL（11/11 项未通过）", stdout)
        self.assertIn("子检查失败", stdout)

    def test_collect_git_changed_paths_reads_dirty_repo(self) -> None:
        """验证变更路径收集返回未跟踪文件且无错误描述。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖 git porcelain 解析的成功路径。
        """

        # 1. 在临时 git 仓库新建一个未跟踪文件后调用收集函数。
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        root = Path(holder.name)
        _init_git_repo(root)
        target = root / "frontend-design" / "probe.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("# probe\n", encoding="utf-8", newline="\n")
        paths, error = aggregator.collect_git_changed_paths(root)

        # 2. 收集成功且路径采用相对仓库根的正斜杠形式。
        self.assertEqual(error, "")
        self.assertIn("frontend-design/probe.md", paths)


if __name__ == "__main__":
    unittest.main()
