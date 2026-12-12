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
        # 章节标题已按 skill 职责去同构改名，按语义定位该条规则所在小节而非硬编码标题。
        section = next(
            block for block in source.split("## ")[1:]
            if "预判" in block and "重构" in block and "打补丁绕过根因" in block
        )
        rule = next((line for line in section.splitlines() if "预判" in line and "重构" in line), "")
        self.assertRegex(rule, r"侦察.*预判.*重构.*立即.*提示用户.*Bug 主文档")
        self.assertIn("禁止以打补丁绕过根因", rule)


if __name__ == "__main__":
    unittest.main()
