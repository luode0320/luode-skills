"""批量同步的合并、跳过与幂等行为验证。

用例覆盖多声明合并、非法条目跳过不阻断、第三方条目保留、连续执行字节一致
与全部跳过时不写盘且退出码非成功。目标路径由档案解析到临时目录，不触碰真实配置。
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = ROOT / "hook-framework-rules" / "scripts"
for _module_dir in (SCRIPTS_DIR, SCRIPTS_DIR / "adapters"):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

from hook_loader import sync, sync_to_stream  # noqa: E402
from host_document import count_handlers, serialize  # noqa: E402
from loader_fixture import THIRD_PARTY_NAME, LoaderFixture, NameScan, build_third_party  # noqa: E402
from spec_catalog import discover_specs  # noqa: E402
from sync_contract import SyncRequest  # noqa: E402


class BatchSyncTest(unittest.TestCase):
    """批量同步行为验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-13 21:38:00；新增批量同步用例集。
    """

    def setUp(self) -> None:
        """准备夹具、临时声明目录与目标文件所在目录。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增用例前置准备。
        """
        self.fixture = LoaderFixture()
        self.addCleanup(self.fixture.cleanup)
        self.profile = self.fixture.profile
        self.target = self.fixture.target
        self.target.parent.mkdir(parents=True, exist_ok=True)
        self.specs_dir = self.fixture.workdir / "specs"
        self.specs_dir.mkdir()

    def write_spec(self, name: str, hooks: list) -> Path:
        """在临时声明目录内写入一份声明文件。

        [参数] name: 文件名；hooks: 声明条目数组。
        [返回] Path：写入的文件路径。
        最近修改时间：2026-12-13 21:38:00；新增声明样本写入辅助。
        """
        path = self.specs_dir / name
        payload = {"spec_version": "1.0", "hooks": hooks}
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def declaration(self, identifier: str, event: str = "session_start") -> dict:
        """构造一条中立声明。

        [参数] identifier: 声明标识；event: 事件别名。
        [返回] dict：声明条目。
        最近修改时间：2026-12-13 21:38:00；新增声明构造辅助。
        """
        return {"id": identifier, "event": event, "handler": {"command": f"echo {identifier}"}}

    def build_request(self, apply: bool = True) -> SyncRequest:
        """按临时声明目录构造一次同步请求。

        [参数] apply: 是否真正写入。
        [返回] SyncRequest：同步请求。
        最近修改时间：2026-12-13 21:38:00；新增请求构造辅助。
        """
        return SyncRequest(
            spec_paths=discover_specs(self.specs_dir),
            profile_path=self.fixture.profile_path,
            scope="project",
            workspace=self.fixture.workdir,
            apply=apply,
        )

    def read_target(self) -> dict:
        """读取目标配置文档。

        [参数] 无。
        [返回] dict：目标配置内容。
        最近修改时间：2026-12-13 21:38:00；新增目标读取辅助。
        """
        return json.loads(self.target.read_text(encoding="utf-8"))

    def test_three_specs_merge_into_one_config(self) -> None:
        """三份合法声明必须一次合并出三个托管处理器。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增多声明合并用例。
        """
        for name in ("a", "b", "c"):
            self.write_spec(f"{name}.hook.json", [self.declaration(name)])
        self.assertEqual(0, sync(self.build_request()))
        self.assertEqual(3, count_handlers(self.read_target(), self.profile))

    def test_invalid_entry_skipped_without_blocking(self) -> None:
        """一条非法声明只跳过自身，其余照常写入并在报告里列明。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增跳过不阻断用例。
        """
        self.write_spec("a.hook.json", [self.declaration("one"), self.declaration("two")])
        self.write_spec("b.hook.json", [self.declaration("bad", event="not_a_real_event")])
        report = io.StringIO()
        self.assertEqual(0, sync_to_stream(self.build_request(), report))
        self.assertEqual(2, count_handlers(self.read_target(), self.profile))
        text = report.getvalue()
        self.assertIn("跳过 1 条声明", text)
        self.assertIn("bad", text)

    def test_third_party_handler_preserved(self) -> None:
        """批量装载后预置的第三方处理器必须原样保留。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增第三方保留用例。
        """
        self.target.write_bytes(serialize(build_third_party(self.profile), self.profile))
        self.write_spec("a.hook.json", [self.declaration("one")])
        self.assertEqual(0, sync(self.build_request()))
        names = self.fixture.collect_names(NameScan(document=self.read_target()))
        self.assertIn(THIRD_PARTY_NAME, names)
        self.assertIn("hook-framework:one", names)

    def test_repeat_batch_is_byte_identical(self) -> None:
        """同一批声明连续装载两次必须产出完全一致的字节。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增批量幂等用例。
        """
        self.write_spec("a.hook.json", [self.declaration("one")])
        self.write_spec("b.hook.json", [self.declaration("two")])
        self.assertEqual(0, sync(self.build_request()))
        first = self.target.read_bytes()
        self.assertEqual(0, sync(self.build_request()))
        self.assertEqual(first, self.target.read_bytes())

    def test_all_skipped_rejected_without_write(self) -> None:
        """全部声明都被跳过时必须不写盘且退出码非 0。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增全跳过出口用例。
        """
        self.write_spec("a.hook.json", [self.declaration("bad", event="not_a_real_event")])
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            code = sync_to_stream(self.build_request(), io.StringIO())
        self.assertEqual(1, code)
        self.assertFalse(self.target.exists())
        self.assertIn("全部声明均被跳过", stderr.getvalue())
