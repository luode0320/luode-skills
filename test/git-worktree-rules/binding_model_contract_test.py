"""独立会话绑定判定模型的契约测试。

最近修改时间：2026-12-14 17:45:00，从契约测试拆出模型判定用例，保持单文件 200 行内。
"""

from __future__ import annotations

import sys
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


class SessionBindingVerificationTests(unittest.TestCase):
    """验证独立会话绑定核对的判定模型。"""

    def test_matching_binding_is_bound_and_isolated(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，覆盖完全绑定的正常情形。"""
        verdict = verify_session_binding(
            SessionBinding(
                session_workspace="/repo/worktree/feature",
                session_git_root="/repo/worktree/feature",
                worktree_path="/repo/worktree/feature",
                worktree_branch="worktree/feature",
                actual_branch="worktree/feature",
            )
        )

        self.assertTrue(verdict.bound)
        self.assertTrue(verdict.isolated)

    def test_path_argument_only_is_not_bound(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，覆盖只用路径参数访问不算绑定。"""
        verdict = verify_session_binding(
            SessionBinding(
                session_workspace="/repo",
                session_git_root="/repo/.git",
                worktree_path="/repo/worktree/feature",
                worktree_branch="worktree/feature",
                actual_branch="worktree/feature",
            )
        )

        self.assertFalse(verdict.bound)
        self.assertIn("只是以路径参数访问", verdict.reason)

    def test_shared_git_root_is_not_isolated(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，覆盖 Git 根目录仍是主仓库的情形。"""
        verdict = verify_session_binding(
            SessionBinding(
                session_workspace="/repo/worktree/feature",
                session_git_root="/repo/.git",
                worktree_path="/repo/worktree/feature",
                worktree_branch="worktree/feature",
                actual_branch="worktree/feature",
            )
        )

        self.assertFalse(verdict.bound)
        self.assertFalse(verdict.isolated)
        self.assertIn("会话层面未隔离", verdict.reason)

    def test_wrong_branch_is_not_bound(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，覆盖分支不一致的情形。"""
        verdict = verify_session_binding(
            SessionBinding(
                session_workspace="/repo/worktree/feature",
                session_git_root="/repo/worktree/feature",
                worktree_path="/repo/worktree/feature",
                worktree_branch="worktree/feature",
                actual_branch="main",
            )
        )

        self.assertFalse(verdict.bound)
        self.assertIn("分支不一致", verdict.reason)

    def test_new_worktree_requires_independent_session(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，覆盖原会话需交出 worktree。"""
        self.assertTrue(
            requires_independent_session("/repo", "/repo/worktree/feature")
        )

    def test_missing_observation_is_not_bound(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:05:00，覆盖观测值缺失时不得判为已绑定。"""
        # 空路径与空路径相等，若不守卫会把「没核验」误判成「已绑定」。
        verdict = verify_session_binding(
            SessionBinding(
                session_workspace="",
                session_git_root="",
                worktree_path="",
                worktree_branch="worktree/feature",
                actual_branch="worktree/feature",
            )
        )

        self.assertFalse(verdict.bound)
        self.assertIn("路径缺失", verdict.reason)

    def test_missing_path_requires_independent_session(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:05:00，覆盖路径缺失时按需独立会话处理。"""
        self.assertTrue(requires_independent_session("", ""))

    def test_session_inside_worktree_needs_no_new_session(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，覆盖已在 worktree 内时不重复建会话。"""
        self.assertFalse(
            requires_independent_session(
                "/repo/worktree/feature", "/repo/worktree/feature"
            )
        )


if __name__ == "__main__":
    unittest.main()
