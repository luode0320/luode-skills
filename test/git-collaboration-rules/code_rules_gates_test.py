"""代码规则子门禁集合定义的回归测试。

覆盖 `code_rules_gates.collect_gates` 的子门禁编排语义：
- 落点门禁在非代码项目仓库也必须显式出现在集合中，并带 SKIP 原因，
  不得因「不是代码项目」而从报告里消失（静默放行）。
- 微函数门禁在无 go.mod 时必须带 SKIP 原因。
- 基础子门禁（注释头、凭据落点）恒定参与。
"""

from __future__ import annotations

unittest = __import__("unittest")

import subprocess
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

    def test_micro_gate_has_skip_reason_without_go_module(self) -> None:
        """验证无 go.mod 时微函数门禁带显式 SKIP 原因。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 01:30:00；覆盖微函数门禁不适用场景。
        """

        # 1. 本仓库无 go.mod，微函数门禁应判定为不适用。
        gates = collect_gates(GATE_CONTEXT)
        micro = [item for item in gates if item["label"] == "MICRO"]
        self.assertEqual(len(micro), 1, "微函数门禁必须始终出现在子门禁集合中")

        # 2. 必须带 SKIP 原因，不允许静默放行。
        self.assertTrue(micro[0].get("skip_reason"), "微函数门禁缺少 SKIP 原因")

    def test_base_gates_always_included(self) -> None:
        """验证注释头与凭据落点两项基础子门禁恒定参与。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 01:30:00；覆盖基础子门禁存在性。
        """

        # 1. 基础子门禁必须在任何仓库形态下都参与。
        labels = {item["label"] for item in collect_gates(GATE_CONTEXT)}
        self.assertIn("HEADER", labels)
        self.assertIn("CREDENTIAL", labels)

    def test_non_go_change_not_blocked_as_unclassified(self) -> None:
        """验证非 Go 文件不再被判为「未分类」而阻断混合仓库提交。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 03:00:00；覆盖混合仓库误拦场景。
        """

        # 1. 构造含非 Go 业务文件与 Go 业务文件的临时 Git 仓库。
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "go.mod").write_text("module example.local/manual\n", encoding="utf-8")
            (root / "internal").mkdir()
            (root / "internal" / "handler.py").write_text("def handle():\n    return 1\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            base = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            (root / "internal" / "handler.py").write_text("def handle():\n    return 2\n", encoding="utf-8")

            # 2. 非 Go 业务文件必须进入待人工核验，而不是未分类阻断集。
            scope_dir = REPO_ROOT / "micro-function-rules" / "scripts"
            if str(scope_dir) not in sys.path:
                sys.path.insert(0, str(scope_dir))
            from micro_history import Baseline
            from micro_scope import ScopeOptions, collect_scope

            _, unknown, manual_review = collect_scope(Baseline(root, base), ScopeOptions("internal", [], set()))
            self.assertEqual(unknown, [], "非 Go 文件不应被判为未分类而阻断")
            self.assertTrue(any("非 Go" in item for item in manual_review), manual_review)


if __name__ == "__main__":
    unittest.main(verbosity=2)
