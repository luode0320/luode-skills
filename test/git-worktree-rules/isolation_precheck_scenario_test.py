"""隔离自检在真实 Git 仓库中的场景测试。"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


TEST_DIR = Path(__file__).resolve().parent
if str(TEST_DIR) not in sys.path:
    sys.path.insert(0, str(TEST_DIR))

from isolation_model import decide_isolation_precheck  # noqa: E402


def _git(cwd: Path, *args: str) -> str:
    """在指定目录执行 git 命令并返回去尾换行的标准输出。

    [参数] cwd 为工作目录；args 为 git 子命令与参数。
    [返回] str：命令标准输出；失败时抛出 CalledProcessError。
    最近修改时间：2026-12-14 15:25:00，新增场景测试的 git 执行封装。
    """
    result = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} 失败: {result.stderr.strip()}")
    return result.stdout.strip()


def _observe(cwd: Path) -> tuple[str, str, str, bool]:
    """采集当前位置的隔离判定所需观测值。

    [参数] cwd 为待观测的工作目录。
    [返回] tuple：git 目录绝对路径、共享仓库目录绝对路径、子模块上级路径与 detached 标记。
    最近修改时间：2026-12-14 15:25:00，新增隔离观测封装。
    """
    git_dir = _git(cwd, "rev-parse", "--path-format=absolute", "--git-dir")
    common_dir = _git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    superproject = _git(cwd, "rev-parse", "--show-superproject-working-tree")
    detached = not bool(_git(cwd, "branch", "--show-current"))
    return git_dir, common_dir, superproject, detached


class IsolationPrecheckScenarioTests(unittest.TestCase):
    """在真实 Git 仓库中验证隔离自检的判定结果。"""

    def setUp(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:25:00，准备临时仓库与子模块源。"""
        self.root = Path(tempfile.mkdtemp(prefix="wt_precheck_"))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        _git(self.repo, "init", "-b", "main")
        _git(self.repo, "config", "user.email", "probe@example.com")
        _git(self.repo, "config", "user.name", "probe")
        (self.repo / "a.txt").write_text("hello\n", encoding="utf-8")
        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-m", "init")

    def _make_submodule_source(self) -> Path:
        """构造一个可被加为子模块的独立仓库。

        [参数] 无。
        [返回] Path：子模块源仓库路径。
        最近修改时间：2026-12-14 15:25:00，新增子模块源构造。
        """
        source = self.root / "sub_source"
        source.mkdir()
        _git(source, "init", "-b", "main")
        _git(source, "config", "user.email", "probe@example.com")
        _git(source, "config", "user.name", "probe")
        (source / "s.txt").write_text("sub\n", encoding="utf-8")
        _git(source, "add", ".")
        _git(source, "commit", "-m", "sub")
        return source

    def test_normal_checkout_requires_creation(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:25:00，覆盖普通检出需要新建 worktree。"""
        decision = decide_isolation_precheck(*_observe(self.repo))

        self.assertFalse(decision.already_isolated)
        self.assertEqual(decision.location, "normal")
        self.assertTrue(decision.should_create)

    def test_linked_worktree_reuses_isolation(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:25:00，覆盖链接 worktree 不重复创建。"""
        worktree = self.root / "wt"
        _git(self.repo, "worktree", "add", "-b", "worktree/feature", str(worktree), "HEAD")

        decision = decide_isolation_precheck(*_observe(worktree))

        self.assertTrue(decision.already_isolated)
        self.assertEqual(decision.location, "linked_worktree")
        self.assertFalse(decision.should_create)

    def test_nested_creation_would_nest_worktrees(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:25:00，覆盖在链接 worktree 内再建会嵌套。"""
        worktree = self.root / "wt"
        _git(self.repo, "worktree", "add", "-b", "worktree/feature", str(worktree), "HEAD")

        nested = worktree / "worktree" / "nested"
        _git(worktree, "worktree", "add", "-b", "worktree/nested", str(nested), "HEAD")

        outer = decide_isolation_precheck(*_observe(worktree))
        inner = decide_isolation_precheck(*_observe(nested))

        self.assertTrue(outer.already_isolated)
        self.assertTrue(inner.already_isolated)
        # 两层隔离区的 git 目录不同，说明确实产生了嵌套而非复用同一隔离区。
        self.assertNotEqual(
            _observe(worktree)[0],
            _observe(nested)[0],
        )

    def test_submodule_is_not_isolated(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:25:00，覆盖子模块不算隔离区。"""
        source = self._make_submodule_source()
        _git(
            self.repo,
            "-c",
            "protocol.file.allow=always",
            "submodule",
            "add",
            str(source),
            "submod",
        )

        decision = decide_isolation_precheck(*_observe(self.repo / "submod"))

        self.assertFalse(decision.already_isolated)
        self.assertEqual(decision.location, "submodule")
        self.assertTrue(decision.should_create)

    def test_detached_head_in_linked_worktree_stays_isolated(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:25:00，覆盖 detached HEAD 不改变隔离结论。"""
        worktree = self.root / "wt"
        _git(self.repo, "worktree", "add", "--detach", str(worktree), "HEAD")

        decision = decide_isolation_precheck(*_observe(worktree))

        self.assertTrue(decision.already_isolated)
        self.assertTrue(decision.detached_head)


if __name__ == "__main__":
    unittest.main()