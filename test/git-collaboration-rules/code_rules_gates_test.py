"""代码规则子门禁集合定义的回归测试。

覆盖 `code_rules_gates.collect_gates` 的子门禁编排语义：
- 落点门禁在非代码项目仓库也必须显式出现在集合中，并带 SKIP 原因，
  不得因「不是代码项目」而从报告里消失（静默放行）。
- 基础子门禁（注释头）恒定参与，凭据落点门禁已随旧口径退役。
- 瘦身已删除微函数门禁与 micro-function-rules 脚本，对应旧用例同步移除。
"""

from __future__ import annotations

unittest = __import__("unittest")

import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "git-collaboration-rules" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from code_rules_gates import PLACEMENT_SKIP_REASON, collect_gates  # noqa: E402
from gate_context import GateContext  # noqa: E402

# 门禁上下文：被检仓库根与规则资产根分离，规则资产固定为当前仓库。
GATE_CONTEXT = GateContext(target_root=REPO_ROOT, rules_root=REPO_ROOT)


class CollectGatesTests(unittest.TestCase):
    """验证子门禁集合的编排口径。"""

    def test_placement_gate_always_present_with_skip_reason(self) -> None:
        """验证落点门禁在非代码项目仓库仍显式出现并带 SKIP 原因。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 01:30:00；覆盖落点门禁静默缺席场景。
        """

        # 1. 本仓库是规则资产仓库，不是代码项目，落点门禁应判定为不适用。
        gates = collect_gates(GATE_CONTEXT)
        placement = [item for item in gates if item["label"] == "PLACEMENT"]
        self.assertEqual(len(placement), 1, "落点门禁必须始终出现在子门禁集合中")

        # 2. 不适用时必须带 SKIP 原因，不允许无理由消失。
        self.assertEqual(placement[0].get("skip_reason"), PLACEMENT_SKIP_REASON)

    def test_placement_gate_uses_diff_only_for_code_project(self) -> None:
        """验证代码项目的落点门禁显式只检查当前改动路径。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-16 11:45:00；覆盖 PLACEMENT 增量门禁参数。
        """

        # 1. 临时目录中的 go.mod 让项目形态判定为独立后端代码项目。
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            (target / "go.mod").write_text("module example.com/demo\n\ngo 1.22\n", encoding="utf-8")
            context = GateContext(target_root=target, rules_root=REPO_ROOT)
            gates = collect_gates(context)
            placement = [item for item in gates if item["label"] == "PLACEMENT"]
            self.assertEqual(1, len(placement), "落点门禁必须始终出现在子门禁集合中")

            # 2. 代码项目不得带 SKIP 原因，参数必须包含增量范围开关与预期项目形态。
            self.assertNotIn("skip_reason", placement[0])
            self.assertIn("--diff-only", placement[0]["args"])
            self.assertEqual("check", placement[0]["args"][0])
            project_kind_index = placement[0]["args"].index("--project-kind")
            self.assertEqual("backend", placement[0]["args"][project_kind_index + 1])

    def test_base_gates_always_included(self) -> None:
        """验证注释头基础子门禁恒定参与，凭据落点门禁已退役。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 01:30:00；覆盖基础子门禁存在性。
        """

        # 1. 基础子门禁必须在任何仓库形态下都参与。
        labels = {item["label"] for item in collect_gates(GATE_CONTEXT)}
        self.assertIn("HEADER", labels)
        self.assertNotIn("CREDENTIAL", labels)

    def test_no_reinvent_gate_registered_as_hint_only(self) -> None:
        """验证反 demo 充数子门禁以提示级登记且脚本位于规则资产根。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-22 01:00:00；新增 NO-REINVENT 提示级子门禁登记断言。
        """

        # 1. 子门禁集合内必须有 NO-REINVENT，且标记 hint_only 并指向规则资产内脚本。
        gates = collect_gates(GATE_CONTEXT)
        matched = [item for item in gates if item["label"] == "NO-REINVENT"]
        self.assertEqual(1, len(matched), "NO-REINVENT 必须出现在子门禁集合中")
        self.assertTrue(matched[0].get("hint_only"))
        self.assertEqual("no-reinvent-rules/scripts/check_no_reinvent.py", matched[0]["script"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
