"""复现 description 解析引号转义的失败链路。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

# 1. 把解析实现所在目录加入模块搜索路径。
SCRIPTS = Path(__file__).resolve().parents[2] / "code-change-finalization-gate-rules" / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from description_audit_rules import read_description  # noqa: E402

# 2. 覆盖单引号与双引号两种 YAML 转义写法。
CASES = (
    ("description: 'it''s body'\n", "it's body"),
    ('description: "a\\"b"\n', 'a"b'),
)


class DescriptionParseTests(unittest.TestCase):
    """验证 description 引号转义解析保持原义。"""

    def test_quoted_escapes_are_restored(self) -> None:
        """单引号双写与双引号反斜杠转义都必须还原为原字符。

        [参数] 无。
        [返回] 无，解析结果不符时断言失败。
        最近修改时间：2026-12-15；从 test/bug-chain-verify/repro_parse.py 转正为正式测试。
        """
        for front, expected in CASES:
            with self.subTest(front=front):
                self.assertEqual(read_description(front), expected)


if __name__ == "__main__":
    unittest.main()
