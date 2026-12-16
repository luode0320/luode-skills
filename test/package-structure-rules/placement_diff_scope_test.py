"""验证 PLACEMENT 入口的 --diff-only 增量范围与全树模式兼容。"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "package-structure-rules" / "scripts" / "placement_catalog.py"


def run_git(root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    """在临时仓库执行 Git 命令。

    [参数] root：临时仓库根；arguments：git 参数列表。
    [返回] subprocess.CompletedProcess[str]：命令结果。
    最近修改时间: 2026-12-16 11:45:00 新增增量检查测试夹具。
    """
    return subprocess.run(
        ["git", "-C", str(root), *arguments],
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=False,
    )


def initialize_repository(root: Path, files: dict[str, str]) -> None:
    """创建临时 Git 仓库并提交初始文件。

    [参数] root：临时仓库根；files：相对路径到文件内容的映射。
    [返回] 无。
    最近修改时间: 2026-12-16 11:45:00 新增增量检查测试夹具。
    """
    for arguments in (
        ("init", "-q"),
        ("config", "user.name", "Placement Test"),
        ("config", "user.email", "placement@example.com"),
        ("config", "commit.gpgsign", "false"),
        ("config", "core.autocrlf", "false"),
    ):
        result = run_git(root, *arguments)
        if result.returncode != 0:
            raise AssertionError(result.stderr)
    for relative, content in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
    added = run_git(root, "add", "-A")
    if added.returncode != 0:
        raise AssertionError(added.stderr)
    committed = run_git(root, "commit", "-qm", "init")
    if committed.returncode != 0:
        raise AssertionError(committed.stderr)


def baseline_files() -> dict[str, str]:
    """返回满足 strict 约束的最小后端仓库初始文件。

    [参数] 无。
    [返回] dict[str, str]：相对路径到文件内容的映射。
    最近修改时间: 2026-12-16 11:45:00 新增增量检查测试夹具。
    """
    return {
        "go.mod": "module example.com/demo\n\ngo 1.22\n",
        "Dockerfile": "FROM scratch\n",
        "AGENTS.md": "# rules\n",
        "CLAUDE.md": "# rules\n",
        "internal/order/service/order.go": "package service\n",
    }


def run_check(root: Path, *extra: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    """调用 placement_catalog.py check 子命令。

    [参数] root：待检查项目根；extra：附加命令行参数；env：可选子进程环境变量。
    [返回] subprocess.CompletedProcess[str]：命令结果。
    最近修改时间: 2026-12-16 12:15:00 支持覆盖子进程环境以验证 Git 不可用。
    """
    return subprocess.run(
        [
            sys.executable, "-X", "utf8", str(CLI),
            "check", "--root", str(root), "--policy", "strict",
            "--project-kind", "backend", "--language", "go", *extra,
        ],
        cwd=ROOT,
        env=env,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=False,
    )


def tree_snapshot(root: Path) -> dict[str, bytes]:
    """采集除 .git 外的全部工作区文件内容用于只读断言。

    [参数] root：仓库根目录。
    [返回] dict[str, bytes]：相对路径到字节内容。
    最近修改时间: 2026-12-16 11:45:00 新增增量检查只读断言夹具。
    """
    snapshot: dict[str, bytes] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file() or ".git" in path.relative_to(root).parts:
            continue
        snapshot[path.relative_to(root).as_posix()] = path.read_bytes()
    return snapshot


class PlacementDiffScopeTests(unittest.TestCase):
    """覆盖 --diff-only 的改动路径范围、全局触发与失败关闭语义。"""

    def test_diff_only_ignores_history_violations_and_missing_dockerfile(self) -> None:
        """确认历史存量违规与缺失根文件不会阻断合法改动。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间: 2026-12-16 11:45:00；覆盖历史存量不阻断增量检查。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = baseline_files()
            files.pop("Dockerfile")
            files["common/legacy/legacy.go"] = "package legacy\n"
            initialize_repository(root, files)
            target = root / "internal/order/service/order.go"
            target.write_text("package service\n\nvar ready = true\n", encoding="utf-8", newline="\n")

            full = run_check(root)
            self.assertEqual(2, full.returncode, full.stdout)
            self.assertIn("缺少必需根文件: Dockerfile", full.stdout)
            self.assertIn("非法子目录: common/legacy/legacy.go", full.stdout)

            diff = run_check(root, "--diff-only")
            self.assertEqual(0, diff.returncode, diff.stdout)
            payload = json.loads(diff.stdout)
            self.assertTrue(payload["ok"])
            self.assertEqual([], payload["errors"])

    def test_diff_only_reports_changed_path_violations_in_worktree_states(self) -> None:
        """确认未跟踪、已暂存与未暂存改动中的非法路径都会被报告。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间: 2026-12-16 11:45:00；覆盖三种 Git 工作区状态。
        """
        for state in ("untracked", "staged", "unstaged"):
            with self.subTest(state=state), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                files = baseline_files()
                if state == "unstaged":
                    files["common/legacy/legacy.go"] = "package legacy\n"
                initialize_repository(root, files)
                if state == "unstaged":
                    target = root / "common/legacy/legacy.go"
                    target.write_text("package legacy\n\nvar changed = true\n", encoding="utf-8", newline="\n")
                else:
                    target = root / "common/bad/new.go"
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text("package bad\n", encoding="utf-8", newline="\n")
                    if state == "staged":
                        result = run_git(root, "add", str(target.relative_to(root)))
                        self.assertEqual(0, result.returncode, result.stderr)
                diff = run_check(root, "--diff-only")
                self.assertEqual(2, diff.returncode, diff.stdout)
                self.assertIn("非法子目录: ", diff.stdout)
                self.assertIn(target.relative_to(root).as_posix(), diff.stdout)

    def test_diff_only_handles_rename_and_delete_of_required_root_file(self) -> None:
        """确认重命名或删除根必需文件会触发缺失检查，重命名目标路径会被检查。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间: 2026-12-16 11:45:00；覆盖重命名与删除路径触发。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            initialize_repository(root, baseline_files())
            moved = run_git(root, "mv", "Dockerfile", "Dockerfile.bak")
            self.assertEqual(0, moved.returncode, moved.stderr)
            diff = run_check(root, "--diff-only")
            self.assertEqual(2, diff.returncode, diff.stdout)
            self.assertIn("缺少必需根文件: Dockerfile", diff.stdout)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            initialize_repository(root, baseline_files())
            (root / "Dockerfile").unlink()
            diff = run_check(root, "--diff-only")
            self.assertEqual(2, diff.returncode, diff.stdout)
            self.assertIn("缺少必需根文件: Dockerfile", diff.stdout)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            initialize_repository(root, baseline_files())
            moved = run_git(
                root, "mv", "internal/order/service/order.go", "common/bad/order.go",
            )
            if moved.returncode != 0:
                (root / "common/bad").mkdir(parents=True, exist_ok=True)
                moved = run_git(
                    root, "mv", "internal/order/service/order.go", "common/bad/order.go",
                )
            self.assertEqual(0, moved.returncode, moved.stderr)
            diff = run_check(root, "--diff-only")
            self.assertEqual(2, diff.returncode, diff.stdout)
            self.assertIn("common/bad/order.go", diff.stdout)

    def test_diff_only_triggers_rule_consistency_only_when_rules_changed(self) -> None:
        """确认规则文件一致性只在改动触及规则文件时检查。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间: 2026-12-16 11:45:00；覆盖规则文件按需触发。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = baseline_files()
            files["CLAUDE.md"] = "# different\n"
            initialize_repository(root, files)
            target = root / "internal/order/service/order.go"
            target.write_text("package service\n\nvar ready = true\n", encoding="utf-8", newline="\n")
            unrelated = run_check(root, "--diff-only")
            self.assertEqual(0, unrelated.returncode, unrelated.stdout)
            self.assertNotIn("规则文件内容不一致", unrelated.stdout)

            claude = root / "CLAUDE.md"
            claude.write_text("# changed again\n", encoding="utf-8", newline="\n")
            related = run_check(root, "--diff-only")
            self.assertEqual(2, related.returncode, related.stdout)
            self.assertIn("规则文件内容不一致", related.stdout)

    def test_diff_only_triggers_embedded_config_only_when_touched(self) -> None:
        """确认废弃 embedded 目录只在改动触及该目录时报告。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间: 2026-12-16 11:45:00；覆盖废弃配置目录按需触发。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = baseline_files()
            files["config/embedded/config.go"] = "package embedded\n"
            initialize_repository(root, files)
            target = root / "internal/order/service/order.go"
            target.write_text("package service\n\nvar ready = true\n", encoding="utf-8", newline="\n")
            unrelated = run_check(root, "--diff-only")
            self.assertEqual(0, unrelated.returncode, unrelated.stdout)
            self.assertNotIn("config/embedded/ 已废弃", unrelated.stdout)

            embedded = root / "config/embedded/config.go"
            embedded.write_text("package embedded\n\nvar changed = true\n", encoding="utf-8", newline="\n")
            related = run_check(root, "--diff-only")
            self.assertEqual(2, related.returncode, related.stdout)
            self.assertIn("config/embedded/ 已废弃", related.stdout)

    def test_diff_only_fails_closed_outside_git_repository_or_root(self) -> None:
        """确认非 Git 目录或 Git 子目录使用 --diff-only 时失败关闭。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间: 2026-12-16 11:45:00；覆盖非 Git 与子目录失败关闭。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = run_check(root, "--diff-only")
            self.assertEqual(2, result.returncode, result.stdout)
            payload = json.loads(result.stdout)
            self.assertFalse(payload["ok"])
            self.assertIn("--diff-only 需要 Git 仓库", result.stdout)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            initialize_repository(root, baseline_files())
            subdirectory = root / "internal"
            result = run_check(subdirectory, "--diff-only")
            self.assertEqual(2, result.returncode, result.stdout)
            self.assertIn("--diff-only 必须在 Git 仓库根目录运行", result.stdout)

    def test_diff_only_reports_staged_path_deleted_from_worktree(self) -> None:
        """确认已暂存新增但工作区删除的非法路径仍会被报告。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间: 2026-12-16 12:15:00；覆盖 AD 状态暂存路径检查。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            initialize_repository(root, baseline_files())
            target = root / "common/bad/staged.go"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("package bad\n", encoding="utf-8", newline="\n")
            added = run_git(root, "add", str(target.relative_to(root)))
            self.assertEqual(0, added.returncode, added.stderr)
            target.unlink()
            status = run_git(root, "status", "--porcelain=v1").stdout
            self.assertIn("AD common/bad/staged.go", status)

            diff = run_check(root, "--diff-only")
            self.assertEqual(2, diff.returncode, diff.stdout)
            self.assertIn("common/bad/staged.go", diff.stdout)

    def test_diff_only_fails_closed_when_git_is_unavailable(self) -> None:
        """确认 Git 可执行文件不可用时失败关闭而不是抛出未捕获异常。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间: 2026-12-16 12:15:00；覆盖 Git 执行 OSError 失败关闭。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            initialize_repository(root, baseline_files())
            empty_path = root / "empty-bin"
            empty_path.mkdir()
            env = dict(os.environ)
            env["PATH"] = str(empty_path)
            result = run_check(root, "--diff-only", env=env)
            self.assertEqual(2, result.returncode, result.stdout + result.stderr)
            payload = json.loads(result.stdout)
            self.assertFalse(payload["ok"])
            self.assertIn("--diff-only 无法执行 Git", result.stdout)

    def test_diff_only_is_read_only_and_preserves_git_status(self) -> None:
        """确认增量检查不修改工作区文件、Git 索引与状态。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间: 2026-12-16 12:15:00；增加 Git 索引字节只读断言。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            initialize_repository(root, baseline_files())
            target = root / "internal/order/service/order.go"
            target.write_text("package service\n\nvar ready = true\n", encoding="utf-8", newline="\n")
            snapshot_before = tree_snapshot(root)
            status_before = run_git(root, "status", "--porcelain=v1", "--untracked-files=all").stdout
            index_path = root / ".git" / "index"
            index_before = index_path.read_bytes()

            result = run_check(root, "--diff-only")
            self.assertEqual(0, result.returncode, result.stdout)
            self.assertEqual(snapshot_before, tree_snapshot(root))
            self.assertEqual(index_before, index_path.read_bytes())
            self.assertEqual(
                status_before,
                run_git(root, "status", "--porcelain=v1", "--untracked-files=all").stdout,
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
