"""检查 Bug 侦察阶段的重构提示契约。"""

from pathlib import Path
import unittest


class BugIntakeRuleTests(unittest.TestCase):
    """验证侦察阶段的规则没有丢失。"""

    def test_refactor_warning_is_recorded_during_discovery(self) -> None:
        """校验侦察、立即提示和主文档记录属于同一条规则。

        [参数] 无。
        [返回] 无，缺失关键要求时断言失败。
        最近修改时间：2026-12-01，校验重构提示流程。
        """
        path = Path(__file__).resolve().parents[2] / "bug-intake-rules" / "SKILL.md"
        source = path.read_text(encoding="utf-8")
        section = source.split("## 进入后先做什么", 1)[1].split("## 默认执行流程", 1)[0]
        rule = next((line for line in section.splitlines() if "预判" in line and "重构" in line), "")
        self.assertRegex(rule, r"侦察.*预判.*重构.*立即.*提示用户.*Bug 主文档")
        self.assertIn("禁止以打补丁绕过根因", rule)


if __name__ == "__main__":
    unittest.main()
