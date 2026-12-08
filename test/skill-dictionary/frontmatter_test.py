from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skill-dictionary"))

from generate_dictionary import normalize_timestamp, parse_frontmatter  # noqa: E402

DATA_FILE = ROOT / "skill-dictionary" / "data.js"
MARKDOWN_FILE = ROOT / "字典.md"


class ParseFrontmatterTests(unittest.TestCase):
    def test_single_line_value_is_kept(self) -> None:
        """单行值必须原样保留。"""
        text = "---\nname: demo\ndescription: 一句话描述\n---\n\n# 标题\n"
        parsed = parse_frontmatter(text)
        self.assertEqual(parsed["name"], "demo")
        self.assertEqual(parsed["description"], "一句话描述")

    def test_folded_block_scalar_joins_lines_with_space(self) -> None:
        """折叠块标量 `>-` 必须拼成一行，不能只剩标记。"""
        text = "---\nname: demo\ndescription: >-\n  第一段。\n  第二段。\n---\n"
        self.assertEqual(parse_frontmatter(text)["description"], "第一段。 第二段。")

    def test_literal_block_scalar_keeps_newlines(self) -> None:
        """字面块标量 `|` 必须保留换行。"""
        text = "---\nname: demo\ndescription: |\n  第一行\n  第二行\n---\n"
        self.assertEqual(parse_frontmatter(text)["description"], "第一行\n第二行")

    def test_single_quotes_are_stripped(self) -> None:
        """单引号包裹的值不得把引号带进结果。"""
        text = "---\nname: demo\ndescription: '带引号的描述'\n---\n"
        self.assertEqual(parse_frontmatter(text)["description"], "带引号的描述")

    def test_double_quotes_are_stripped(self) -> None:
        """双引号包裹的值不得把引号带进结果。"""
        text = '---\nname: demo\ndescription: "带双引号的描述"\n---\n'
        self.assertEqual(parse_frontmatter(text)["description"], "带双引号的描述")

    def test_comment_and_indented_continuation_are_handled(self) -> None:
        """注释行跳过，缩进续行接到上一个 key 后面。"""
        text = "---\n# 注释\nname: demo\ndescription: 第一行\n  第二行\n---\n"
        self.assertEqual(parse_frontmatter(text)["description"], "第一行 第二行")

    def test_missing_frontmatter_returns_empty(self) -> None:
        """没有 frontmatter 时返回空字典。"""
        self.assertEqual(parse_frontmatter("# 只有正文\n"), {})

    def test_bom_and_crlf_are_normalized(self) -> None:
        """BOM 与 CRLF 必须先归一化再解析。"""
        text = "\ufeff---\r\nname: demo\r\ndescription: 描述\r\n---\r\n"
        self.assertEqual(parse_frontmatter(text)["description"], "描述")


class RepositoryFrontmatterTests(unittest.TestCase):
    def test_block_scalar_skills_are_not_degraded_to_marker(self) -> None:
        """仓库内使用块标量的 skill，描述不得退化成 `>-` 或 `|` 标记。"""
        for directory in ("gdrive-junction-mount", "code-style-consistency-rules"):
            text = (ROOT / directory / "SKILL.md").read_text(encoding="utf-8")
            description = parse_frontmatter(text)["description"]
            self.assertGreater(len(description), 50, directory)
            self.assertNotIn(description, {">-", "|"}, directory)


class DictionaryCheckModeTests(unittest.TestCase):
    def test_timestamp_with_space_is_fully_stripped(self) -> None:
        """`字典.md` 的时间戳含空格，归一化必须整行剥掉，否则跨分钟即假报漂移。"""
        first = normalize_timestamp("- 生成时间：2026-12-09 02:11:49\n- 其他\n")
        second = normalize_timestamp("- 生成时间：2026-12-10 23:59:01\n- 其他\n")
        self.assertEqual(first, second)

    def test_check_mode_does_not_touch_outputs(self) -> None:
        """--check 必须只读：无论是否漂移，都不能改写 data.js 与 字典.md。"""
        watchers = (DATA_FILE, MARKDOWN_FILE)
        before = {path: path.read_bytes() for path in watchers}
        subprocess.run(
            [sys.executable, str(ROOT / "skill-dictionary" / "generate_dictionary.py"), "--check"],
            cwd=str(ROOT),
            capture_output=True,
            check=False,
        )
        after = {path: path.read_bytes() for path in watchers}
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main(verbosity=2)
