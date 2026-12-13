"""装载器的写入、幂等与失败保原文件行为验证。

用例在临时目录内运行，不触碰真实的目标环境配置文件。
"""

from __future__ import annotations

import json
import unittest

from loader_fixture import LoaderFixture, RequestOptions, build_third_party
from host_document import count_handlers
from hook_loader import sync
from sync_contract import SyncRequest


class LoaderWriteTest(unittest.TestCase):
    """装载器写入行为验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-13 21:38:00；新增装载器写入用例集。
    """

    def setUp(self) -> None:
        """准备夹具。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增用例前置准备。
        """
        self.fixture = LoaderFixture()
        self.profile = self.fixture.profile
        self.target = self.fixture.target

    def tearDown(self) -> None:
        """清理夹具。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增用例收尾清理。
        """
        self.fixture.cleanup()

    def test_apply_then_skip_is_stable(self) -> None:
        """写入后再次执行必须字节一致且不重复叠加条目。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增重复写入不叠加用例。
        """
        self.target.parent.mkdir(parents=True, exist_ok=True)
        self.target.write_bytes(self.serialize_third_party())
        self.assertEqual(0, sync(self.fixture.build_request(RequestOptions(scope="project", apply=True))))
        after_first = self.target.read_bytes()
        self.assertEqual(0, sync(self.fixture.build_request(RequestOptions(scope="project", apply=True))))
        self.assertEqual(after_first, self.target.read_bytes())
        document = json.loads(self.target.read_text(encoding="utf-8"))
        self.assertEqual(2, count_handlers(document, self.profile))

    def test_check_mode_does_not_write(self) -> None:
        """校验模式不得写盘。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增校验模式不写盘用例。
        """
        self.assertEqual(0, sync(self.fixture.build_request(RequestOptions(scope="project", apply=False))))
        self.assertFalse(self.target.exists())

    def test_invalid_existing_config_keeps_original(self) -> None:
        """已有配置不是合法 JSON 时必须保留原文件。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增失败保原文件用例。
        """
        self.target.parent.mkdir(parents=True, exist_ok=True)
        original = "{ this is not json"
        self.target.write_text(original, encoding="utf-8")
        self.assertEqual(1, sync(self.fixture.build_request(RequestOptions(scope="project", apply=True))))
        self.assertEqual(original, self.target.read_text(encoding="utf-8"))

    def test_handler_limit_exceeded_rejected(self) -> None:
        """处理器数量超限时必须拒绝写入并保留原文件。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增上限预检用例。
        """
        profile = json.loads(json.dumps(self.profile))
        profile["limits"]["max_handlers"] = 1
        group_key = profile["document"]["group_key"]
        native_event = profile["events"]["session_start"]
        existing = {
            profile["document"]["root_key"]: {native_event: [{group_key: [{"command": "a"}, {"command": "b"}]}]},
        }
        self.target.parent.mkdir(parents=True, exist_ok=True)
        self.target.write_text(json.dumps(existing, indent=2) + chr(10), encoding="utf-8")
        original = self.target.read_bytes()
        profile_path = self.fixture.workdir / "limited.profile.json"
        profile_path.write_text(json.dumps(profile), encoding="utf-8")
        request = SyncRequest(
            spec_paths=self.fixture.build_request(RequestOptions(scope="project", apply=True)).spec_paths,
            profile_path=profile_path,
            scope="project",
            workspace=self.fixture.workdir,
            apply=True,
        )
        self.assertEqual(1, sync(request))
        self.assertEqual(original, self.target.read_bytes())

    def test_no_temporary_file_left_behind(self) -> None:
        """写入完成后不得残留临时文件。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增临时文件清理用例。
        """
        sync(self.fixture.build_request(RequestOptions(scope="project", apply=True)))
        leftovers = [item.name for item in self.target.parent.iterdir() if ".tmp" in item.name]
        self.assertEqual([], leftovers)

    def serialize_third_party(self) -> bytes:
        """按档案序列化第三方配置文档。

        [参数] 无。
        [返回] bytes：序列化结果。
        最近修改时间：2026-12-13 21:38:00；新增第三方样本序列化入口。
        """
        from host_document import serialize

        return serialize(build_third_party(self.profile), self.profile)
