"""独立会话承载 worktree 规则的纯标准库契约测试。

最近修改时间：2026-12-14 18:15:00，新增规则 7 的契约测试。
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


SKILL_ROOT = Path(__file__).resolve().parents[2] / "git-worktree-rules"
SKILL = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
BINDING = (SKILL_ROOT / "references" / "independent-session-binding.md").read_text(
    encoding="utf-8"
)
WORKFLOW = (SKILL_ROOT / "references" / "isolation-and-merge-back-workflow.md").read_text(
    encoding="utf-8"
)
PRECHECK = (SKILL_ROOT / "references" / "isolation-precheck-and-baseline.md").read_text(
    encoding="utf-8"
)
ISOLATION = (SKILL_ROOT / "references" / "concurrent-branch-isolation.md").read_text(
    encoding="utf-8"
)
TROUBLESHOOTING = (SKILL_ROOT / "references" / "troubleshooting.md").read_text(
    encoding="utf-8"
)
PROMPT = (SKILL_ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")


class IndependentSessionRuleTests(unittest.TestCase):
    """验证第 7 条硬规则在各 owner 处的口径一致。"""

    def test_seventh_hard_rule_is_declared(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，锁定第七条硬规则存在。"""
        self.assertIn("## 0. 七条硬规则", SKILL)
        self.assertNotIn("## 0. 六条硬规则", SKILL)
        self.assertIn("| 7 | 独立会话承载 |", SKILL)

    def test_rule_forbids_continuing_in_original_session(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，锁定禁止原会话继续操作。"""
        for phrase in ("独立新会话", "禁止在原会话里继续操作新 worktree"):
            self.assertIn(phrase, SKILL)
        self.assertIn("独立新会话", BINDING)

    def test_rule_states_workspace_and_git_root(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，锁定工作目录与 Git 根目录双条件。"""
        self.assertIn("工作目录与 Git 根目录均为这个 worktree", SKILL)
        for phrase in ("工作目录", "Git 根目录"):
            self.assertIn(phrase, BINDING)

    def test_binding_reference_documents_dispatch_shape(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，锁定派发参数形态与绑定核对。"""
        for phrase in ("existing_worktree", "worktree_dir", "workspace_dir"):
            self.assertIn(phrase, BINDING)
        for command in (
            "git rev-parse --show-toplevel",
            "git rev-parse --path-format=absolute --git-dir",
            "git rev-parse --path-format=absolute --git-common-dir",
            "git branch --show-current",
        ):
            self.assertIn(command, BINDING)

    def test_binding_reference_states_missing_capability_stops(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，锁定缺少会话能力时停下。"""
        self.assertIn("停下向用户报告", BINDING)
        self.assertIn("宿主没有会话派发能力", BINDING)

    def test_binding_reference_keeps_isolation_scope_accurate(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，锁定隔离不等于权限沙箱。"""
        self.assertIn("共享同一个 `.git` 仓库", BINDING)
        self.assertIn("不是权限沙箱", BINDING)

    def test_workflow_delegates_to_independent_session(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 17:35:00，锁定流程文件含派发与移交步骤。"""
        self.assertIn("independent-session-binding.md", WORKFLOW)
        self.assertIn("原会话在派发后**不向 worktree 写入任何文件**", WORKFLOW)

    def test_workflow_migration_is_done_by_independent_session(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:05:00，锁定迁移动作归独立会话。"""
        # 规则 7 禁止原会话操作新 worktree，迁移写文件的动作同样归独立会话。
        self.assertIn("迁移由独立会话执行", WORKFLOW)
        # 原会话只提供基线事实，不得自己写 worktree。
        self.assertIn("不向 worktree 写入", WORKFLOW)
        self.assertNotIn("迁移由原会话执行", WORKFLOW)

    def test_workflow_dispatches_before_any_worktree_write(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:05:00，锁定派发早于对 worktree 的任何写入。"""
        # 执行顺序必须是：建 worktree → 派发独立会话 → 独立会话内准备依赖与基线 → 迁移。
        dispatch = WORKFLOW.index("派发独立会话：")
        prepare = WORKFLOW.index("先准备依赖并验证基线")
        migrate = WORKFLOW.index("迁移由独立会话执行")
        self.assertLess(dispatch, prepare, "派发必须早于依赖准备与基线验证")
        self.assertLess(prepare, migrate, "依赖准备与基线验证必须早于迁移")
        self.assertIn("派发必须早于任何对 worktree 的写入", WORKFLOW)

    def test_other_owners_point_to_single_owner(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，锁定下游只留指针。"""
        self.assertIn("independent-session-binding.md", PRECHECK)
        self.assertIn("independent-session-binding.md", ISOLATION)
        self.assertIn("independent-session-binding.md", TROUBLESHOOTING)
        self.assertIn("references/independent-session-binding.md", SKILL)

    def test_troubleshooting_covers_path_argument_confusion(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，锁定路径参数不等于切换目录的排查。"""
        for phrase in ("以为已经切换工作目录", "新建会话后仍落在主工作区"):
            self.assertIn(phrase, TROUBLESHOOTING)

    def test_prompt_covers_independent_session(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，锁定默认提示词同步。"""
        for phrase in (
            "独立新会话",
            "工作目录与 Git 根目录均为这个 worktree",
            "禁止在原会话里继续操作新 worktree",
        ):
            self.assertIn(phrase, PROMPT)
        # 提示词后半段的隔离流程也必须体现规则 7，不得只在前半段提及。
        self.assertIn("按规则 7 把该 worktree 交给独立新会话", PROMPT)
        # 迁移动作归独立会话，原会话只提供基线事实与文件清单。
        self.assertIn("由该独立会话在 worktree 内准备依赖、验证基线、迁移改动", PROMPT)
        self.assertIn("不向 worktree 写入任何文件", PROMPT)

    def test_reuse_path_is_not_blocked(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，锁定已有专属会话的 worktree 不重复建会话。"""
        self.assertIn("确认归属后复用", PRECHECK)
        self.assertIn("不重复建会话", BINDING)

    def test_git_root_uses_toplevel_not_git_dir(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:45:00，锁定 Git 根目录取 --show-toplevel。"""
        # 实测：链接 worktree 内 --git-dir 输出的是 <主仓库>/.git/worktrees/<名>，
        # 只有 --show-toplevel 输出 worktree 自身路径，用 --git-dir 做等值比较会误判。
        self.assertIn("不是 `--git-dir`", BINDING)
        self.assertIn("git rev-parse --show-toplevel", BINDING)
        self.assertIn("才输出 worktree 自身路径", BINDING)

    def test_no_duplicate_rule_owner(self) -> None:
        """[参数] 无；[返回] None；最近修改时间：2026-12-14 18:15:00，锁定执行细则只在绑定文件维护。"""
        # 派发参数形态只在绑定 reference 出现，其他文件只留指针。
        self.assertNotIn("existing_worktree", WORKFLOW)
        self.assertNotIn("existing_worktree", PRECHECK)
        self.assertNotIn("existing_worktree", TROUBLESHOOTING)



if __name__ == "__main__":
    unittest.main()
