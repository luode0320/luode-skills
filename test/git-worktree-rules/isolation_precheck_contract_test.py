"""隔离自检与基线准备规则的纯标准库契约测试。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


TEST_DIR = Path(__file__).resolve().parent
if str(TEST_DIR) not in sys.path:
    sys.path.insert(0, str(TEST_DIR))

from isolation_model import decide_isolation_precheck  # noqa: E402


SKILL_ROOT = Path(__file__).resolve().parents[2] / "git-worktree-rules"
SKILL = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
PRECHECK = (SKILL_ROOT / "references" / "isolation-precheck-and-baseline.md").read_text(
    encoding="utf-8"
)
WORKFLOW = (SKILL_ROOT / "references" / "isolation-and-merge-back-workflow.md").read_text(
    encoding="utf-8"
)
ISOLATION = (SKILL_ROOT / "references" / "concurrent-branch-isolation.md").read_text(
    encoding="utf-8"
)
TROUBLESHOOTING = (SKILL_ROOT / "references" / "isolation-troubleshooting.md").read_text(
    encoding="utf-8"
)
PROMPT = (SKILL_ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")


class IsolationPrecheckContractTests(unittest.TestCase):
    """验证隔离自检、子模块守卫与失败处置的规则口径。"""

    def test_skill_declares_isolation_self_check(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:15:00，锁定创建前的隔离自检动作。"""
        self.assertIn("### 1.2 隔离自检", SKILL)
        self.assertIn("git rev-parse --path-format=absolute --git-dir", SKILL)
        self.assertIn("git rev-parse --path-format=absolute --git-common-dir", SKILL)
        self.assertIn("git rev-parse --show-superproject-working-tree", SKILL)

    def test_precheck_reference_covers_submodule_guard(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:15:00，锁定子模块守卫与判定口径。"""
        for phrase in ("子模块守卫", "已在链接 worktree 中", "按普通检出处理", "绝对路径"):
            self.assertIn(phrase, PRECHECK)

    def test_precheck_forbids_in_place_fallback_on_permission_failure(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:15:00，锁定权限失败不得就地继续。"""
        self.assertIn("不得因为创建失败就改为在当前主工作区就地继续", PRECHECK)
        self.assertIn("停下并向用户报告", PRECHECK)
        self.assertIn("不降级为在主工作区就地继续", SKILL)

    def test_precheck_covers_dependency_and_baseline(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:15:00，锁定依赖准备与基线验证义务。"""
        for phrase in ("不共享依赖目录与构建产物", "按锁文件选包管理器", "编译通过不等于基线可用"):
            self.assertIn(phrase, PRECHECK)
        self.assertIn("### 1.5 依赖准备与基线验证", SKILL)

    def test_reuse_requires_ownership_confirmation(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 16:40:00，锁定复用隔离区前须确认归属。"""
        self.assertIn("复用前先确认归属", PRECHECK)
        self.assertIn("不得直接写入他人的隔离区", PRECHECK)
        self.assertIn("确认归属后复用当前隔离区", SKILL)

    def test_baseline_verification_precedes_migration(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 16:40:00，锁定基线验证前置到迁移之前。"""
        self.assertIn("先准备依赖并验证基线，再迁移本会话改动", WORKFLOW)
        self.assertIn("无法区分既有失败与迁移引入", WORKFLOW)

    def test_isolation_troubleshooting_covered(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 16:40:00，锁定隔离专项排查覆盖。"""
        for phrase in ("落点不对", "隔离判定与实际位置不符", "基线验证失败分不清归属"):
            self.assertIn(phrase, TROUBLESHOOTING)
        self.assertIn("references/isolation-troubleshooting.md", SKILL)

    def test_native_tool_does_not_exempt_constraints(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:15:00，锁定原生能力不豁免落点与分支前缀。"""
        self.assertIn("原生能力不满足这两条时", PRECHECK)
        self.assertIn("落点仍是当前项目根的 `worktree/` 子目录", PRECHECK)
        self.assertIn("分支名仍用 `worktree/` 前缀", PRECHECK)

    def test_prompt_covers_isolation_self_check(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:15:00，锁定默认提示词同步。"""
        for phrase in ("隔离工作区", "停下报告", "不降级为就地继续"):
            self.assertIn(phrase, PROMPT)

    def test_baseline_order_is_consistent_across_owners(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 17:20:00，锁定基线顺序在各 owner 间口径一致。"""
        # 正向：三处 owner 都要求基线验证在迁移之前完成。
        self.assertIn("先准备依赖并验证基线，再迁移本会话改动", WORKFLOW)
        self.assertIn("基线验证必须在迁移本会话改动**之前**完成", TROUBLESHOOTING)
        self.assertIn("迁移前必须先完成依赖准备与基线验证", ISOLATION)
        # 反向：禁止出现把顺序说反的表述。
        for doc in (WORKFLOW, TROUBLESHOOTING, ISOLATION):
            self.assertNotIn("迁移本会话改动之前不做基线验证", doc)
            self.assertNotIn("基线验证必须在迁移本会话改动**之后**", doc)

    def test_migration_protocol_has_single_owner(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 17:20:00，锁定迁移命令只在流程文件维护。"""
        # 并发隔离文件只留前置事实口径，不重复维护迁移命令表。
        self.assertIn("迁移的执行顺序、命令与双侧校验见", ISOLATION)
        self.assertNotIn("### 8.2 逐文件迁移本会话写集", ISOLATION)
        self.assertNotIn("### 8.3 迁移后双侧校验", ISOLATION)
        # 流程文件是迁移命令的唯一 owner。
        self.assertIn("**5.1 已跟踪文件**", WORKFLOW)
        self.assertIn("**5.2 未跟踪新文件**", WORKFLOW)

    def test_workflow_does_not_duplicate_merge_back_detail(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 17:20:00，锁定流程文件不重复维护合回细则。"""
        self.assertNotIn("拟用提交标题", WORKFLOW)
        self.assertNotIn("用户的一次主动确认只授权", WORKFLOW)
        self.assertIn("按 `merge-back-protocol.md` 第 1 节执行", WORKFLOW)

    def test_prompt_covers_ownership_and_baseline(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:05:00，锁定提示词覆盖归属确认与基线验证。"""
        for phrase in ("先确认归属再复用", "准备依赖", "验证基线", "编译通过不等于基线可用"):
            self.assertIn(phrase, PROMPT)
        # 依赖准备与基线验证由独立会话在 worktree 内完成。
        self.assertIn("依赖准备与基线验证由承载该 worktree 的独立会话在 worktree 内完成", PROMPT)


class IsolationDecisionTests(unittest.TestCase):
    """验证隔离位置判定模型覆盖三种真实位置。"""

    def test_normal_checkout_is_not_isolated(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:15:00，覆盖普通检出需继续创建。"""
        decision = decide_isolation_precheck(
            git_dir="/repo/.git",
            common_dir="/repo/.git",
            superproject="",
        )

        self.assertFalse(decision.already_isolated)
        self.assertEqual(decision.location, "normal")
        self.assertTrue(decision.should_create)

    def test_linked_worktree_is_already_isolated(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:15:00，覆盖链接 worktree 不重复创建。"""
        decision = decide_isolation_precheck(
            git_dir="/repo/.git/worktrees/wt",
            common_dir="/repo/.git",
            superproject="",
        )

        self.assertTrue(decision.already_isolated)
        self.assertEqual(decision.location, "linked_worktree")
        self.assertFalse(decision.should_create)

    def test_submodule_is_treated_as_normal_checkout(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:15:00，覆盖子模块不算隔离区。"""
        decision = decide_isolation_precheck(
            git_dir="/repo/.git/modules/sub",
            common_dir="/repo/.git/modules/sub",
            superproject="/repo",
        )

        self.assertFalse(decision.already_isolated)
        self.assertEqual(decision.location, "submodule")
        self.assertTrue(decision.should_create)

    def test_detached_head_in_linked_worktree_stays_isolated(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 15:15:00，覆盖 detached HEAD 不影响隔离判定。"""
        decision = decide_isolation_precheck(
            git_dir="/repo/.git/worktrees/wt",
            common_dir="/repo/.git",
            superproject="",
            detached_head=True,
        )

        self.assertTrue(decision.already_isolated)
        self.assertTrue(decision.detached_head)


if __name__ == "__main__":
    unittest.main()