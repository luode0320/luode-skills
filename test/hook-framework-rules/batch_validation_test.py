"""批量校验与跳过分流的行为验证。

用例覆盖跨文件聚合、单条跳过、标识冲突、文件级失败与全部非法的出口。
所有样本在临时目录内构造，不读取真实用户配置。
"""

from __future__ import annotations

import json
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

from host_adapter import load_profile  # noqa: E402
from spec_catalog import discover_specs  # noqa: E402
from spec_fixture import load_profile_path  # noqa: E402
from validate_hook_spec import validate_specs  # noqa: E402


class BatchValidationTest(unittest.TestCase):
    """批量校验与分流行为验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-13 21:38:00；新增批量校验用例集。
    """

    def setUp(self) -> None:
        """准备临时声明目录与档案内容。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增用例前置准备。
        """
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.profile = load_profile(load_profile_path())

    def write_spec(self, name: str, hooks: list) -> Path:
        """在临时目录内写入一份声明文件。

        [参数] name: 文件名；hooks: 声明条目数组。
        [返回] Path：写入的文件路径。
        最近修改时间：2026-12-13 21:38:00；新增声明样本写入辅助。
        """
        path = self.directory / name
        payload = {"spec_version": "1.0", "hooks": hooks}
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def declaration(self, identifier: str, event: str = "session_start") -> dict:
        """构造一条中立声明。

        [参数] identifier: 声明标识；event: 事件别名。
        [返回] dict：声明条目。
        最近修改时间：2026-12-13 21:38:00；新增声明构造辅助。
        """
        return {"id": identifier, "event": event, "handler": {"command": "echo sample"}}

    def test_two_valid_files_all_accepted(self) -> None:
        """两个文件各一条合法声明时必须全部进入合法集合。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增跨文件聚合用例。
        """
        self.write_spec("a.hook.json", [self.declaration("one")])
        self.write_spec("b.hook.json", [self.declaration("two")])
        batch = validate_specs(discover_specs(self.directory), self.profile)
        self.assertEqual(["one", "two"], [entry["id"] for entry in batch.entries])
        self.assertEqual((), batch.skips)

    def test_invalid_entry_skipped_others_kept(self) -> None:
        """单条事件别名非法时只跳过该条，同文件其余条目保留。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增单条跳过用例。
        """
        self.write_spec(
            "a.hook.json",
            [self.declaration("kept"), self.declaration("dropped", event="not_a_real_event")],
        )
        batch = validate_specs(discover_specs(self.directory), self.profile)
        self.assertEqual(["kept"], [entry["id"] for entry in batch.entries])
        self.assertEqual(1, len(batch.skips))
        self.assertEqual("dropped", batch.skips[0].identifier)
        self.assertIn("别名", batch.skips[0].reason)

    def test_duplicate_id_across_files_keeps_first(self) -> None:
        """跨文件标识重复时必须保留先出现的条目并记录来源文件。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增标识冲突用例。
        """
        self.write_spec("a.hook.json", [self.declaration("same")])
        self.write_spec("b.hook.json", [self.declaration("same")])
        batch = validate_specs(discover_specs(self.directory), self.profile)
        self.assertEqual(["same"], [entry["id"] for entry in batch.entries])
        self.assertEqual(1, len(batch.skips))
        self.assertIn("a.hook.json", batch.skips[0].reason)

    def test_unreadable_file_skipped_others_kept(self) -> None:
        """文件不是合法 JSON 时整份跳过，其余文件照常进入合法集合。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增文件级失败用例。
        """
        self.write_spec("a.hook.json", [self.declaration("one")])
        broken = self.directory / "b.hook.json"
        broken.write_text("{ not json", encoding="utf-8")
        batch = validate_specs(discover_specs(self.directory), self.profile)
        self.assertEqual(["one"], [entry["id"] for entry in batch.entries])
        self.assertEqual(1, len(batch.skips))
        self.assertEqual(broken, batch.skips[0].source)
        self.assertEqual("", batch.skips[0].identifier)

    def test_all_invalid_yields_empty_entries(self) -> None:
        """全部条目不合法时合法集合必须为空且跳过记录覆盖每一条。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增全非法出口用例。
        """
        self.write_spec("a.hook.json", [self.declaration("bad", event="not_a_real_event")])
        self.write_spec("b.hook.json", [{"id": "incomplete"}])
        batch = validate_specs(discover_specs(self.directory), self.profile)
        self.assertEqual((), batch.entries)
        self.assertEqual(2, len(batch.skips))
