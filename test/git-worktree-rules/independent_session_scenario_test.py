"""独立会话绑定核对在真实 Git 仓库中的场景测试。

最近修改时间：2026-12-14 18:50:00，新增绑定核对的真实 Git 场景测试。
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


TEST_DIR = Path(__file__).resolve().parent
if str(TEST_DIR) not in sys.path:
    sys.path.insert(0, str(TEST_DIR))

from independent_session_model import (  # noqa: E402
    SessionBinding,
    requires_independent_session,
    verify_session_binding,
)


def _git(cwd: Path, *args: str) -> str:
    """在指定目录执行 git 命令并返回去尾换行的标准输出。

    [参数] cwd 为工作目录；args 为 git 子命令与参数。
    [返回] str：命令标准输出；失败时抛出 AssertionError。
    最近修改时间：2026-12-14 18:50:00，新增场景测试的 git 执行封装。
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



def _remove_tree(path: Path) -> None:
    """删除临时目录，放开只读权限后重试，失败则抛出。

    [参数] path 为待删除的目录路径。
    [返回] None；删除失败时抛出 OSError。
    最近修改时间：2026-12-14 17:30:00，新增只读文件可清理的删除封装。
    """

    def _force_remove(func, target, exc_info) -> None:
        """[参数] func 为待重试的删除函数；target 为路径；exc_info 为异常信息。
        [返回] None；删除仍失败时抛出原异常。
        最近修改时间：2026-12-14 17:30:00，新增只读项的放开权限重试。
        """
        os.chmod(target, stat.S_IWRITE | stat.S_IREAD)
        func(target)

    shutil.rmtree(path, onexc=_force_remove)

class SessionBindingScenarioTests(unittest.TestCase):
    """在真实 Git 仓库中验证绑定核对的判定结果。"""

    def setUp(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 17:30:00，准备临时仓库与 worktree。"""
        self.root = Path(tempfile.mkdtemp(prefix="wt_binding_"))
        # Git 的 .git 目录里有只读文件，Windows 下直接删会失败；
        # 用 onexc 逐个放开权限后重试，删不掉就报错，不静默留下垃圾目录。
        self.addCleanup(_remove_tree, self.root)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        _git(self.repo, "init", "-b", "main")
        _git(self.repo, "config", "user.email", "probe@example.com")
        _git(self.repo, "config", "user.name", "probe")
        (self.repo / "a.txt").write_text("hello\n", encoding="utf-8")
        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-m", "init")
        self.worktree = self.repo / "worktree" / "feature"
        _git(
            self.repo,
            "worktree",
            "add",
            "-b",
            "worktree/feature",
            str(self.worktree),
            "HEAD",
        )

    def _observe(self, cwd: Path, worktree_path: str) -> SessionBinding:
        """采集某目录的绑定观测值。

        [参数] cwd 为待观测目录；worktree_path 为目标 worktree 绝对路径。
        [返回] SessionBinding：工作目录、Git 检出根目录与当前分支。
        最近修改时间：2026-12-14 18:50:00，新增绑定观测封装。
        """
        return SessionBinding(
            session_workspace=str(cwd),
            session_git_root=_git(cwd, "rev-parse", "--show-toplevel"),
            worktree_path=worktree_path,
            worktree_branch="worktree/feature",
            actual_branch=_git(cwd, "branch", "--show-current"),
        )

    def test_bound_session_inside_worktree_passes(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:50:00，覆盖独立会话落在 worktree 内的情形。"""
        obs = self._observe(self.worktree, str(self.worktree))

        verdict = verify_session_binding(obs)

        self.assertTrue(verdict.bound)
        self.assertTrue(verdict.isolated)

    def test_main_workspace_session_does_not_pass(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:50:00，覆盖原会话仍在主工作区的情形。"""
        obs = self._observe(self.repo, str(self.worktree))

        verdict = verify_session_binding(obs)

        self.assertFalse(verdict.bound)
        self.assertFalse(verdict.isolated)

    def test_git_dir_is_not_the_worktree_path(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:50:00，覆盖 --git-dir 不等于 worktree 路径。"""
        git_dir = _git(self.worktree, "rev-parse", "--path-format=absolute", "--git-dir")
        toplevel = _git(self.worktree, "rev-parse", "--show-toplevel")

        # 实测结论：--git-dir 指向主仓库下的 worktrees 注册目录，不是 worktree 自身路径。
        self.assertNotEqual(git_dir.replace("\\", "/"), str(self.worktree).replace("\\", "/"))
        self.assertEqual(toplevel.replace("\\", "/"), str(self.worktree).replace("\\", "/"))
        # 因此绑定判定必须用 --show-toplevel，用 --git-dir 会误判。
        self.assertIn("worktrees", git_dir.replace("\\", "/"))

    def test_main_workspace_toplevel_is_repo_not_worktree(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:50:00，覆盖主工作区的检出根目录是主仓库。"""
        toplevel = _git(self.repo, "rev-parse", "--show-toplevel")

        self.assertNotEqual(toplevel.replace("\\", "/"), str(self.worktree).replace("\\", "/"))

    def test_new_worktree_requires_independent_session(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:50:00，覆盖主工作区会话需交出 worktree。"""
        self.assertTrue(
            requires_independent_session(str(self.repo), str(self.worktree))
        )

    def test_session_inside_worktree_needs_no_new_session(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:50:00，覆盖已在 worktree 内时不重复建会话。"""
        self.assertFalse(
            requires_independent_session(str(self.worktree), str(self.worktree))
        )

    def test_same_directory_in_different_path_forms_is_same(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 16:55:00，覆盖同一目录多种写法仍判为已绑定。"""
        # 实测：映射盘符写法、Git 物理解析、尾分隔符差异会让同一目录字符串不相等。
        worktree = str(self.worktree)
        equivalent = str(self.worktree) + os.sep

        verdict = verify_session_binding(
            SessionBinding(
                session_workspace=equivalent,
                session_git_root=_git(self.worktree, "rev-parse", "--show-toplevel"),
                worktree_path=worktree,
                worktree_branch="worktree/feature",
                actual_branch=_git(self.worktree, "branch", "--show-current"),
            )
        )

        self.assertTrue(verdict.bound, verdict.reason)

    def test_git_dir_matches_only_for_same_worktree(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 16:55:00，覆盖 git-dir 作为隔离身份凭据。"""
        # 实测：链接 worktree 内 --git-dir 指向主仓库下的 worktrees 注册目录，
        # 主工作区的 --git-dir 指向主仓库 .git，两者不可能相同。
        worktree_git_dir = _git(
            self.worktree, "rev-parse", "--path-format=absolute", "--git-dir"
        )
        repo_git_dir = _git(
            self.repo, "rev-parse", "--path-format=absolute", "--git-dir"
        )

        self.assertNotEqual(
            worktree_git_dir.replace("\\", "/"), repo_git_dir.replace("\\", "/")
        )


if __name__ == "__main__":
    unittest.main()
