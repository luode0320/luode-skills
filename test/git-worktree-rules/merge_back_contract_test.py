"""worktree 成果合回协议的纯标准库契约测试。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


TEST_DIR = Path(__file__).resolve().parent
if str(TEST_DIR) not in sys.path:
    sys.path.insert(0, str(TEST_DIR))

from isolation_model import cleanup_allowed, merge_back_preconditions  # noqa: E402


SKILL_ROOT = Path(__file__).resolve().parents[2] / "git-worktree-rules"
SKILL = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
MERGE_BACK = (SKILL_ROOT / "references" / "merge-back-protocol.md").read_text(
    encoding="utf-8"
)
WORKFLOW = (SKILL_ROOT / "references" / "isolation-and-merge-back-workflow.md").read_text(
    encoding="utf-8"
)


class MergeBackContractTests(unittest.TestCase):
    """验证合回的前置复验、squash 语义、冲突处理与终态口径。"""

    def test_merge_back_requires_user_confirmation(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，锁定合回须用户主动确认。"""
        for phrase in ("合回必须经用户主动确认", "未确认前不执行 merge"):
            self.assertIn(phrase, MERGE_BACK)
        self.assertIn("用户主动确认", SKILL)

    def test_confirmation_scope_excludes_push(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:35:00，锁定授权范围不含推送。"""
        self.assertIn("不含 push", MERGE_BACK)
        # 授权范围口径由 merge-back-protocol.md 单一维护，流程文件只留指针。
        self.assertIn("按 `merge-back-protocol.md` 第 1 节执行", WORKFLOW)
        self.assertIn("push 更不在规则 5 的授权范围内", SKILL)

    def test_squash_requires_following_commit(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:35:00，锁定 squash 后必须补提交。"""
        self.assertIn("merge --squash", MERGE_BACK)
        self.assertIn("必须补 commit 才落地", MERGE_BACK)
        self.assertIn("merge --squash", WORKFLOW)
        self.assertIn("squash 语义一次性合回", SKILL)

    def test_precondition_recheck_list_is_complete(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，锁定合回前置复验三项。"""
        for phrase in ("目标分支工作区干净", "目标分支 HEAD 与请求时一致", "目标分支由记录的工作区持有"):
            self.assertIn(phrase, MERGE_BACK)

    def test_conflict_is_not_auto_resolved(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，锁定冲突不自动裁决。"""
        self.assertIn("不由 agent 自动裁决", MERGE_BACK)
        self.assertIn("git checkout --ours", MERGE_BACK)

    def test_pending_merge_back_keeps_worktree(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，锁定待合回终态保留成果。"""
        self.assertIn("已完成待合回", MERGE_BACK)
        self.assertIn("未合回的成果不得在收口时清掉", SKILL)

    def test_branch_deletion_uses_force_after_squash(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，锁定 squash 后删分支用强制删除。"""
        self.assertIn("git branch -D", MERGE_BACK)
        self.assertIn("not fully merged", MERGE_BACK)

    def test_authorization_boundary_stays_with_git_collaboration(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，锁定提交与推送授权归属。"""
        self.assertIn("git-collaboration-rules", SKILL)
        self.assertIn("push 是否执行", MERGE_BACK)


class MergeBackPreconditionTests(unittest.TestCase):
    """验证合回前置复验模型对三类阻断情形的判定。"""

    def test_clean_target_is_allowed(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，覆盖前置复验全过。"""
        allowed, reason = merge_back_preconditions(
            {"dirty": (), "head": "abc", "requested_head": "abc", "held_by_recorded_workspace": True}
        )

        self.assertTrue(allowed)
        self.assertIn("前置复验全部通过", reason)

    def test_dirty_target_blocks_merge_back(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，覆盖主分支工作区脏的阻断。"""
        allowed, reason = merge_back_preconditions(
            {"dirty": ("other.md",), "head": "abc", "requested_head": "abc", "held_by_recorded_workspace": True}
        )

        self.assertFalse(allowed)
        self.assertIn("未提交改动", reason)

    def test_advanced_head_blocks_merge_back(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，覆盖目标分支被再次推进的阻断。"""
        allowed, reason = merge_back_preconditions(
            {"dirty": (), "head": "def", "requested_head": "abc", "held_by_recorded_workspace": True}
        )

        self.assertFalse(allowed)
        self.assertIn("再次推进", reason)

    def test_different_holder_blocks_merge_back(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，覆盖持有工作区不符的阻断。"""
        allowed, reason = merge_back_preconditions(
            {"dirty": (), "head": "abc", "requested_head": "abc", "held_by_recorded_workspace": False}
        )

        self.assertFalse(allowed)
        self.assertIn("持有工作区", reason)


class CleanupTerminalStateTests(unittest.TestCase):
    """验证终态清理的放行条件。"""

    def test_cleanup_requires_merge_confirmation(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，覆盖成果未合回时禁止清理。"""
        self.assertFalse(cleanup_allowed(False, True, False))
        self.assertFalse(cleanup_allowed(True, False, False))

    def test_pending_conflict_keeps_worktree(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，覆盖冲突未裁决时禁止清理。"""
        self.assertFalse(cleanup_allowed(True, True, True))

    def test_cleanup_allowed_after_confirmed_merge(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:50:00，覆盖已确认合回后的正常清理。"""
        self.assertTrue(cleanup_allowed(True, True, False))


if __name__ == "__main__":
    unittest.main()
