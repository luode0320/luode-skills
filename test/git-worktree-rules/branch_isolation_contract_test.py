"""跨会话分支隔离规则的纯标准库契约测试。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


TEST_DIR = Path(__file__).resolve().parent
if str(TEST_DIR) not in sys.path:
    sys.path.insert(0, str(TEST_DIR))

from isolation_model import Baseline, CurrentState, detect_foreign_changes  # noqa: E402


SKILL_ROOT = Path(__file__).resolve().parents[2] / "git-worktree-rules"
SKILL = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
ISOLATION = (SKILL_ROOT / "references" / "concurrent-branch-isolation.md").read_text(encoding="utf-8")
TROUBLESHOOTING = (SKILL_ROOT / "references" / "troubleshooting.md").read_text(encoding="utf-8")
WORKFLOW = (SKILL_ROOT / "references" / "isolation-and-merge-back-workflow.md").read_text(
    encoding="utf-8"
)
PROMPT = (SKILL_ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
FORBIDDEN_COMMANDS = ("git stash", "git reset --hard", "git clean")


class BranchIsolationContractTests(unittest.TestCase):
    """验证跨会话隔离的触发口径、归属矩阵与迁移协议。"""

    def test_skill_declares_hard_rules(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:20:00，锁定硬规则数量与前两条小节。"""
        self.assertIn("## 0. 七条硬规则", SKILL)
        self.assertIn("## 5. 跨会话隔离与合回", SKILL)
        self.assertNotIn("## 0. 六条硬规则", SKILL)
        self.assertNotIn("## 0. 五条硬规则", SKILL)
        self.assertNotIn("## 0. 四条硬规则", SKILL)
        self.assertIn("| 6 | 隔离自检与失败处置 |", SKILL)
        self.assertIn("| 7 | 独立会话承载 |", SKILL)
        self.assertIn("### 1.2 隔离自检", SKILL)

    def test_description_covers_isolation_and_merge_back(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，锁定触发语义。"""
        for phrase in ("已被另一个会话推进", "squash", "用户主动确认", "禁止用 `git stash` 搬运"):
            self.assertIn(phrase, SKILL)

    def test_baseline_has_four_elements_and_fingerprint(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，锁定基线四要素与指纹补偿。"""
        for phrase in (
            "git rev-parse HEAD",
            "git rev-parse --abbrev-ref HEAD",
            "git rev-parse --show-toplevel",
            "git status --porcelain",
            "git hash-object",
        ):
            self.assertIn(phrase, ISOLATION)

    def test_attribution_matrix_is_documented(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，锁定归属判定矩阵。"""
        for phrase in ("触发隔离", "触发隔离 + 写集冲突", "本会话自身改动", "正常继续"):
            self.assertIn(phrase, SKILL)
            self.assertIn(phrase, ISOLATION)

    def test_forbidden_commands_are_declared(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 02:40:00，锁定禁止命令与基线恢复来源。"""
        for command in FORBIDDEN_COMMANDS:
            self.assertIn(command, ISOLATION)
            self.assertIn(command, SKILL)
        self.assertIn("restore --source=<基线提交号> --worktree -- <path>", ISOLATION)
        self.assertIn("git checkout -- <path>", ISOLATION)

    def test_worktree_base_point_is_baseline_commit(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:35:00，锁定隔离 worktree 的基点。"""
        # 迁移命令的唯一 owner 是流程文件，并发隔离文件只留前置事实口径。
        self.assertIn('git worktree add -b worktree/<名> "worktree/<名>" <基线提交号>', WORKFLOW)
        self.assertIn("基点用基线提交号，不是当前 HEAD", ISOLATION)
        self.assertIn("<基线提交号>", WORKFLOW)
        self.assertIn("基线提交号", SKILL)

    def test_migration_intersection_hard_stop_is_declared(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，锁定迁移交集硬停口径。"""
        self.assertIn("交集非空", ISOLATION)
        self.assertIn("硬停", ISOLATION)

    def test_subagent_writes_belong_to_current_session(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，覆盖子代理豁免口径。"""
        self.assertIn("子代理", SKILL)
        self.assertIn("子代理", ISOLATION)

    def test_startup_dirty_files_do_not_trigger_isolation(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，覆盖基线存量口径。"""
        self.assertIn("基线存量", ISOLATION)
        self.assertIn("不触发", ISOLATION)

    def test_session_enumeration_is_only_corroboration(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，覆盖旁证不得单独触发。"""
        self.assertIn("旁证", SKILL)
        self.assertIn("不得单独触发隔离", ISOLATION)

    def test_prompt_covers_isolation_and_merge_back(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，锁定默认提示词同步。"""
        for phrase in ("已被另一个会话推进", "squash", "请求确认"):
            self.assertIn(phrase, PROMPT)

    def test_troubleshooting_covers_isolation_failures(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，锁定排查条目覆盖。"""
        for phrase in ("迁移被硬停", "合回时主分支工作区脏", "合回冲突", "再次推进"):
            self.assertIn(phrase, TROUBLESHOOTING)

    def test_stash_guidance_conflicts_with_isolation_rule(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 02:25:00，锁定 stash 口径不冲突。"""
        self.assertIn("处理外来改动**禁止**使用 `git stash`", SKILL)


class IsolationDetectorTests(unittest.TestCase):
    """验证写入前闸门的判定模型覆盖归属矩阵各分支。"""

    def test_no_foreign_change_is_not_triggered(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，覆盖检测真阴性。"""
        decision = detect_foreign_changes(
            Baseline(head="abc"),
            CurrentState(head="abc", dirty=frozenset({"mine.md"}), write_set=frozenset({"mine.md"})),
        )

        self.assertFalse(decision.triggered)
        self.assertFalse(decision.conflict)

    def test_head_drift_triggers_isolation(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，覆盖检测真阳性。"""
        decision = detect_foreign_changes(
            Baseline(head="abc"),
            CurrentState(head="def", write_set=frozenset({"mine.md"})),
        )

        self.assertTrue(decision.triggered)
        self.assertIn("HEAD 偏离基线", decision.reason)

    def test_foreign_committed_file_triggers_isolation(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，覆盖他人已提交的外来改动。"""
        decision = detect_foreign_changes(
            Baseline(head="abc"),
            CurrentState(head="def", committed_paths=frozenset({"other.md"}), write_set=frozenset({"mine.md"})),
        )

        self.assertTrue(decision.triggered)
        self.assertFalse(decision.conflict)
        self.assertIn("other.md", decision.foreign_paths)

    def test_foreign_uncommitted_file_triggers_isolation(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，覆盖他人未提交的外来改动。"""
        decision = detect_foreign_changes(
            Baseline(head="abc"),
            CurrentState(head="abc", dirty=frozenset({"other.md"}), write_set=frozenset({"mine.md"})),
        )

        self.assertTrue(decision.triggered)
        self.assertFalse(decision.conflict)
        self.assertIn("other.md", decision.foreign_paths)

    def test_overlap_with_write_set_reports_conflict(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，覆盖写集重叠判定。"""
        decision = detect_foreign_changes(
            Baseline(head="abc"),
            CurrentState(head="def", committed_paths=frozenset({"shared.md"}), write_set=frozenset({"shared.md"})),
        )

        self.assertTrue(decision.triggered)
        self.assertTrue(decision.conflict)
        self.assertIn("shared.md", decision.foreign_paths)

    def test_uncommitted_overlap_reports_conflict(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 02:20:00，覆盖未提交写集重叠。"""
        decision = detect_foreign_changes(
            Baseline(head="abc"),
            CurrentState(
                head="abc",
                dirty=frozenset({"shared.md"}),
                foreign_owned_paths=frozenset({"shared.md"}),
                write_set=frozenset({"shared.md"}),
            ),
        )

        self.assertTrue(decision.triggered)
        self.assertTrue(decision.conflict)
        self.assertIn("shared.md", decision.foreign_paths)

    def test_changed_fingerprint_is_detected_as_foreign(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，覆盖状态条目集合看不到的盲区。"""
        decision = detect_foreign_changes(
            Baseline(head="abc", dirty=frozenset({"dirty.md"}), fingerprints={"dirty.md": "h1"}),
            CurrentState(head="abc", dirty=frozenset({"dirty.md"}), fingerprints={"dirty.md": "h2"}),
        )

        self.assertTrue(decision.triggered)
        self.assertIn("dirty.md", decision.foreign_paths)

    def test_unchanged_fingerprint_is_not_foreign(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 01:45:00，覆盖基线存量未变不算外来增量。"""
        decision = detect_foreign_changes(
            Baseline(head="abc", dirty=frozenset({"dirty.md"}), fingerprints={"dirty.md": "h1"}),
            CurrentState(head="abc", dirty=frozenset({"dirty.md"}), fingerprints={"dirty.md": "h1"}),
        )

        self.assertFalse(decision.triggered)
        self.assertEqual(decision.foreign_paths, frozenset())


if __name__ == "__main__":
    unittest.main()
