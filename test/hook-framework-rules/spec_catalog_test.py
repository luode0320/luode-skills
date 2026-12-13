"""声明目录发现的行为验证。

用例覆盖排序稳定性、非声明文件忽略、空目录与目录缺失两种拒绝路径。
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = ROOT / "hook-framework-rules" / "scripts"
for _module_dir in (SCRIPTS_DIR, SCRIPTS_DIR / "adapters"):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

from spec_catalog import discover_specs  # noqa: E402
from validate_hook_spec import SpecError  # noqa: E402


class SpecCatalogTest(unittest.TestCase):
    """声明目录发现行为验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-13 21:35:00；新增声明目录发现用例集。
    """

    def setUp(self) -> None:
        """准备临时声明目录。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:35:00；新增用例前置准备。
        """
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)

    def write_file(self, name: str) -> Path:
        """在临时声明目录内写入一个文件。

        [参数] name: 文件名。
        [返回] Path：写入的文件路径。
        最近修改时间：2026-12-13 21:35:00；新增样本写入辅助。
        """
        path = self.directory / name
        path.write_text('{"spec_version": "1.0", "hooks": []}', encoding="utf-8")
        return path

    def test_specs_sorted_by_name(self) -> None:
        """三份声明必须按文件名升序返回。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:35:00；新增排序稳定性用例。
        """
        for name in ("c.hook.json", "a.hook.json", "b.hook.json"):
            self.write_file(name)
        self.assertEqual(
            ["a.hook.json", "b.hook.json", "c.hook.json"],
            [path.name for path in discover_specs(self.directory)],
        )

    def test_non_spec_suffix_ignored(self) -> None:
        """非声明后缀的文件不得进入发现结果。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:35:00；新增后缀过滤用例。
        """
        self.write_file("a.hook.json")
        self.write_file("notes.txt")
        self.write_file("plain.json")
        self.assertEqual(["a.hook.json"], [path.name for path in discover_specs(self.directory)])

    def test_empty_directory_rejected(self) -> None:
        """目录内没有声明文件时必须报错。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:35:00；新增空目录拒绝用例。
        """
        with self.assertRaises(SpecError):
            discover_specs(self.directory)

    def test_missing_directory_rejected(self) -> None:
        """目录不存在时必须报错。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:35:00；新增目录缺失拒绝用例。
        """
        with self.assertRaises(SpecError):
            discover_specs(self.directory / "missing")
