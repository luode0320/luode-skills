"""检查 Bug 域的重构提示契约。"""

from __future__ import annotations

from pathlib import Path
import unittest


def _section(source: str, title: str) -> str:
    """截取指定 H2 章节正文，标题缺失时直接失败。

    [参数] source：SKILL.md 全文；title：章节标题文本。
    [返回] 该章节正文文本。
    最近修改时间：2026-12-15；对齐 bug-rules 合并后的章节结构。
    """
    marker = f"## {title}\n"
    start = source.find(marker)
    if start == -1:
        raise AssertionError(f"缺少章节：{title}")
    body_start = start + len(marker)
    end = source.find("\n## ", body_start)
    return source[body_start:end] if end != -1 else source[body_start:]


class BugRulesContractTests(unittest.TestCase):
    """验证重构提示在入口与根因两段均未丢失。"""

    def test_refactor_warning_is_recorded_at_entry_and_root_cause(self) -> None:
        """校验入口阶段写明「需要重构」、根因阶段禁止打补丁。

        [参数] 无。
        [返回] 无，缺失关键要求时断言失败。
        最近修改时间：2026-12-15；对齐 bug-rules 入口/根因两节的现行文案。
        """
        path = Path(__file__).resolve().parents[2] / "bug-rules" / "SKILL.md"
        source = path.read_text(encoding="utf-8")

        # 1. 入口阶段判断需要重构时必须先写明，并让提示随文档流转。
        entry = _section(source, "入口")
        self.assertIn(
            "判断需要重构或重新设计时，在入口阶段就写明「需要重构」并让提示随文档流转。",
            entry,
        )

        # 2. 根因指向架构缺陷时必须明确提示重构，禁止为少改代码打补丁或双轨兼容。
        root = _section(source, "根因定位")
        self.assertIn(
            "根因指向架构缺陷时明确提示「需要重构 / 重新设计」，禁止为少改代码而打补丁或双轨兼容。",
            root,
        )


if __name__ == "__main__":
    unittest.main()
