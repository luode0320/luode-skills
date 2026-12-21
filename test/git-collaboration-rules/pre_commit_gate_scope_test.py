"""Git 提交 pre gate 的提交边界回归测试。"""

from __future__ import annotations

import unittest

from pre_commit_gate_fixture import GateTestCase


# 历史风格回归阶段目录：按「序号-英文阶段名」命名约定拼装，夹具目录名随约定一致。
HISTORICAL_REVIEW_ORDINAL = "6"
HISTORICAL_REVIEW_STAGE_NAME = "review"
HISTORICAL_REVIEW_DIRECTORY = f"doc/{HISTORICAL_REVIEW_ORDINAL}-{HISTORICAL_REVIEW_STAGE_NAME}"


class CommitScopeGateTests(GateTestCase):
    """验证提交范围与落点边界。"""

    def test_business_scope_can_commit_together(self) -> None:
        """验证同一业务目标的实现、测试、文档与项目记忆可同笔提交。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-09-10 17:20:00；覆盖按业务合并提交正例。
        """
        # 1. 构造同一业务目标的实现、可执行测试、流程文档与项目状态同步文件。
        result = self.run_gate(
            title="feat: [订单创建规则] 新增订单创建能力并同步流程文档",
            files={
                "src/order/create_order.py": "def create_order():\n    return True\n",
                "test/order/create_order_test.py": "import unittest\n",
                "doc/2-需求/2026-08-02_订单创建规则.md": "需求",
                "doc/3-实施/2026-08-02_订单创建规则_实施总览.md": "实施",
                "doc/5-tests/2026-08-02_订单创建规则/README.md": "测试说明",
                f"{HISTORICAL_REVIEW_DIRECTORY}/2026-08-02_订单创建规则_review.md": "STYLE: PASS",
                "PROJECT_MEMORY.md": "# 项目记忆\n",
                "PROJECT_STYLE.md": "# 项目风格记忆\n",
            },
        )

        # 2. 按业务合并提交必须通过门禁，不再因跨域混提阻断。
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS: pre-commit gate", result.stdout + result.stderr)

    def test_docs_and_executable_test_no_longer_blocked(self) -> None:
        """验证文档与可执行测试同笔提交不再被提交域门禁阻断。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-09-10 17:20:00；覆盖原提交域阻断规则被移除后的行为。
        """
        # 1. 构造流程文档和根 test 目录中的可执行测试。
        result = self.run_gate(
            title="docs: [订单创建规则] 更新需求实施记录并补充回归用例",
            files={
                "doc/2-需求/2026-08-02_订单创建规则.md": "需求",
                "test/order/create_order_test.py": "import unittest\n",
            },
        )

        # 2. 同一业务目标的文档与测试合并提交必须通过，且不再出现提交域阻断文案。
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("commit domains", result.stdout + result.stderr)

    def test_persisted_sentinel_does_not_block_or_echo(self) -> None:
        """验证测试标记写入代码、配置和普通文档后不会被门禁阻断或回显。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 报告。
        最近修改时间：2026-12-17 16:23:21 补齐持久化边界回归测试的函数头。
        """
        sentinel = "fixture-secret"
        result = self.run_gate(
            title="feat: [凭据边界] 更新持久化规则",
            files={
                "config/local.yaml": f"token: {sentinel}\\n",
                "src/config.py": f"TOKEN = '{sentinel}'\\n",
                "docs/config.md": f"token: {sentinel}\\n",
            },
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(sentinel, result.stdout + result.stderr)

    def test_repo_without_readme_passes_gate(self) -> None:
        """验证仓库没有 README.md 时门禁仍放行。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-18 11:49:00；新增 README 改动日志规则退役后的回归覆盖。
        """
        # 1. 构造没有任何 README.md 的业务仓库。
        result = self.run_gate(
            title="feat: [订单创建] 新增订单创建能力",
            files={"src/order/create_order.py": "def create_order():\n    return True\n"},
        )

        # 2. 缺少 README.md 不得阻断，README 改动日志规则已退役。
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS: pre-commit gate", result.stdout + result.stderr)

    def test_readme_without_change_log_section_passes_gate(self) -> None:
        """验证 README 缺少改动日志段时门禁仍放行。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-18 11:49:00；新增 README 改动日志规则退役后的回归覆盖。
        """
        # 1. 构造带普通 README（无改动日志段）的业务仓库。
        result = self.run_gate(
            title="feat: [订单创建] 新增订单创建能力",
            files={
                "README.md": "# fixture\n\n项目说明\n",
                "src/order/create_order.py": "def create_order():\n    return True\n",
            },
        )

        # 2. README 缺少改动日志段不得阻断。
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_stale_change_log_entry_does_not_block(self) -> None:
        """验证 README 改动日志条目陈旧时门禁仍放行。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-18 11:49:00；新增 README 改动日志规则退役后的回归覆盖。
        """
        # 1. 构造带陈旧改动日志条目（末条与本次标题不一致）的业务仓库。
        result = self.run_gate(
            title="feat: [订单创建] 新增订单创建能力",
            files={
                "README.md": (
                    "# fixture\n\n## 改动日志\n"
                    "2026-08-02 16:35:00 feat: [历史条目] 与本次提交无关\n"
                ),
                "src/order/create_order.py": "def create_order():\n    return True\n",
            },
        )

        # 2. 日志末条与本次标题不一致不得阻断，README 日志已不参与门禁。
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS: pre-commit gate", result.stdout + result.stderr)

    def test_invalid_title_still_blocked_without_readme(self) -> None:
        """验证标题格式校验在取消 README 规则后仍然生效。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-18 11:49:00；新增 README 改动日志规则退役后的回归覆盖。
        """
        # 1. 构造标题不符合格式的提交。
        result = self.run_gate(
            title="fix 订单创建",
            files={"src/order/create_order.py": "def create_order():\n    return True\n"},
        )

        # 2. 标题闸门必须继续阻断，退出码 12 保持不变。
        self.assertEqual(result.returncode, 12, result.stdout + result.stderr)
        self.assertIn("BLOCK: invalid title format", result.stderr)

    def test_go_test_outside_root_test_still_blocked(self) -> None:
        """验证 Go 项目的测试落点约束未因合并提交而放宽。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-21 12:00:00；补齐仓库根 go.mod，使 Go 测试落点扫描按 Go 项目触发。
        """
        # 1. 构造仓库根带 go.mod 的 Go 项目，并新增根 test/ 之外的测试文件。
        result = self.run_gate(
            title="feat: [订单创建] 新增订单创建能力",
            files={
                "go.mod": "module example.com/fixture\n\ngo 1.22\n",
                "internal/order/create_order_test.go": "package order\n",
            },
        )

        # 2. 落点违规必须继续阻断，退出码与原文案保持不变。
        self.assertEqual(result.returncode, 15, result.stdout + result.stderr)
        self.assertIn("BLOCK: staged *_test.go must be under root test/", result.stderr)

    def test_non_go_project_allows_fixture_go_tests_outside_root_test(self) -> None:
        """验证非 Go 项目中的示例与夹具项目不受根 test/ 落点扫描约束。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-21 12:00:00；覆盖无 go.mod 仓库放行夹具 Go 测试的回归。
        """
        # 1. 构造仓库根无 go.mod、只在示例夹具中带嵌套 go.mod 与 *_test.go 的仓库。
        result = self.run_gate(
            title="feat: [GitIDEA 改名] 统一示例夹具中的品牌标识",
            files={
                "fixtures/go-app/go.mod": "module example.com/gitidea/notes\n\ngo 1.22\n",
                "fixtures/go-app/internal/store/store_test.go": "package store\n",
                "fixtures/polyglot/api/main_test.go": "package api\n",
            },
        )

        # 2. 仓库根没有 go.mod 时不套用 Go 测试落点扫描，夹具测试文件可正常提交。
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS: pre-commit gate", result.stdout + result.stderr)

    def test_service_layer_root_file_still_blocked(self) -> None:
        """验证服务层根目录直落约束未因合并提交而放宽。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-09-10 17:20:00；覆盖服务层落点阻断仍生效。
        """
        # 1. 构造 internal/service 根目录直落的实现文件。
        result = self.run_gate(
            title="feat: [订单创建] 新增订单创建能力",
            files={
                "internal/service/create_order.go": "package service\n",
            },
        )

        # 2. 落点违规必须继续阻断，退出码与原文案保持不变。
        self.assertEqual(result.returncode, 16, result.stdout + result.stderr)
        self.assertIn("BLOCK: staged file in internal/service/*.go root", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
