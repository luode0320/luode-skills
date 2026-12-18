"""Git 提交 pre gate 的代码规则子门禁回归测试。

覆盖第 8 步 `code_rules_gate.py` 的阻断语义：
- 门禁脚本缺失必须阻断，不得因「找不到脚本」静默放行。
- 子门禁判定失败必须阻断，退出码为 20。
- 子门禁放行时整体提交门禁正常通过。
"""

from __future__ import annotations

import unittest

from pre_commit_gate_fixture import GateTestCase


class CodeRulesGateTests(GateTestCase):
    """验证代码规则子门禁接入后的阻断语义。"""

    def test_code_rules_gate_pass_allows_commit(self) -> None:
        """验证代码规则子门禁通过时提交放行。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 00:10:00；覆盖子门禁放行分支。
        """

        # 1. 构造最小可提交仓库，代码规则门禁桩默认放行。
        result = self.run_gate(
            title="feat: [订单创建] 新增订单创建能力",
            files={"src/order/create_order.py": "def create_order():\n    return True\n"},
        )

        # 2. 子门禁通过后整体门禁必须正常放行。
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS: pre-commit gate", result.stdout + result.stderr)

    def test_code_rules_gate_failure_blocks_commit(self) -> None:
        """验证代码规则子门禁判定失败时提交被阻断。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 00:10:00；覆盖子门禁失败分支。
        """

        # 1. 构造代码规则门禁桩判定失败的仓库。
        result = self.run_gate(
            title="feat: [订单创建] 新增订单创建能力",
            files={"src/order/create_order.py": "def create_order():\n    return True\n"},
            code_rules_gate="fail",
        )

        # 2. 子门禁失败必须以退出码 20 阻断提交。
        self.assertEqual(result.returncode, 20, result.stdout + result.stderr)
        self.assertIn("BLOCK: code rules gate failed", result.stderr)

    def test_missing_code_rules_gate_blocks_commit(self) -> None:
        """验证代码规则门禁脚本缺失时提交被阻断。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 00:10:00；覆盖门禁脚本缺失时不得静默放行。
        """

        # 1. 构造没有代码规则门禁脚本的仓库。
        result = self.run_gate(
            title="feat: [订单创建] 新增订单创建能力",
            files={"src/order/create_order.py": "def create_order():\n    return True\n"},
            code_rules_gate=None,
        )

        # 2. 脚本缺失必须阻断，不得因「找不到脚本」而放行。
        self.assertEqual(result.returncode, 20, result.stdout + result.stderr)
        self.assertIn("BLOCK: code rules gate script missing", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
