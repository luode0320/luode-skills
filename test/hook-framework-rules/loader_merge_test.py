"""装载器的读合并保留与幂等行为验证。

用例在临时目录内运行，不触碰真实的目标环境配置文件。
"""

from __future__ import annotations

import unittest
from dataclasses import dataclass

from loader_fixture import MANAGED_NAME, THIRD_PARTY_NAME, LoaderFixture, NameScan
from host_context import MergeContext
from host_document import MergeError, count_handlers, serialize
from spec_merger import build_document


@dataclass(frozen=True)
class MergeOptions:
    """合并选项。

    [参数] existing: 已有配置文档；profile: 档案内容，缺省用当前夹具档案。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 20:40:00；新增合并选项容器。
    """

    existing: dict
    profile: dict = None


class LoaderMergeTest(unittest.TestCase):
    """装载器合并与幂等行为验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-13 21:38:00；新增装载器合并用例集。
    """

    def setUp(self) -> None:
        """准备夹具。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增用例前置准备。
        """
        self.fixture = LoaderFixture()
        self.profile = self.fixture.profile
        self.spec = self.fixture.spec

    def tearDown(self) -> None:
        """清理夹具。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增用例收尾清理。
        """
        self.fixture.cleanup()

    def test_third_party_entries_preserved(self) -> None:
        """合并后第三方条目必须原样保留。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增读合并保留用例。
        """
        document = build_document(self.merge_context(MergeOptions(existing=self.third_party())))
        names = self.fixture.collect_names(NameScan(document=document))
        self.assertIn(THIRD_PARTY_NAME, names)
        self.assertIn(MANAGED_NAME, names)

    def test_managed_entry_replaced_in_place(self) -> None:
        """已存在的托管条目必须原地替换而不是新增副本。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增托管条目替换用例。
        """
        document = build_document(self.merge_context(MergeOptions(existing=self.third_party())))
        merged = build_document(self.merge_context(MergeOptions(existing=document)))
        self.assertEqual(count_handlers(document, self.profile), count_handlers(merged, self.profile))

    def test_byte_level_idempotency(self) -> None:
        """连续两次合并必须产出完全一致的字节。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增字节级幂等用例。
        """
        first = serialize(build_document(self.merge_context(MergeOptions(existing=self.third_party()))), self.profile)
        merged = build_document(self.merge_context(MergeOptions(existing=self.third_party())))
        second = serialize(merged, self.profile)
        self.assertEqual(first, second)
        third = serialize(build_document(self.merge_context(MergeOptions(existing=merged))), self.profile)
        self.assertEqual(second, third)

    def test_managed_entry_conflict_rejected(self) -> None:
        """托管条目重复出现时必须拒绝写入。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增托管条目冲突用例。
        """
        group_key = self.profile["document"]["group_key"]
        native_event = self.profile["events"]["session_start"]
        name_key = self.profile["handler_fields"]["name"]
        managed = {group_key: [{name_key: MANAGED_NAME, "command": "a"}]}
        duplicated = {
            self.profile["document"]["root_key"]: {native_event: [managed, dict(managed)]},
        }
        with self.assertRaises(MergeError):
            build_document(self.merge_context(MergeOptions(existing=duplicated)))

    def test_managed_lookup_follows_profile_field_mapping(self) -> None:
        """托管条目查找必须跟随档案字段映射而不是写死字段名。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增字段映射改名用例。
        """
        profile = self.renamed_name_profile()
        group_key = profile["document"]["group_key"]
        native_event = profile["events"]["session_start"]
        renamed_key = profile["handler_fields"]["name"]
        existing = {
            profile["document"]["root_key"]: {
                native_event: [{group_key: [{renamed_key: MANAGED_NAME}]}],
            },
        }
        merged = build_document(self.merge_context(MergeOptions(existing=existing, profile=profile)))
        names = self.fixture.collect_names(NameScan(document=merged, profile=profile))
        self.assertEqual([MANAGED_NAME], names)

    def merge_context(self, request: MergeOptions) -> MergeContext:
        """构造合并上下文。

        [参数] request: 合并选项，携带已有配置文档与档案内容。
        [返回] MergeContext：合并上下文。
        最近修改时间：2026-12-13 20:40:00；收敛参数为单个选项对象。
        """
        return MergeContext(
            existing=request.existing,
            profile=request.profile if request.profile is not None else self.profile,
            entries=tuple(self.spec["hooks"]),
        )

    def renamed_name_profile(self) -> dict:
        """构造一份把处理器名字段改了名的档案。

        [参数] 无。
        [返回] dict：改名后的档案内容。
        最近修改时间：2026-12-13 21:38:00；新增字段映射改名档案构造入口。
        """
        import json

        profile = json.loads(json.dumps(self.profile))
        profile["handler_fields"]["name"] = "handlerLabel"
        return profile

    def third_party(self) -> dict:
        """构造第三方配置文档。

        [参数] 无。
        [返回] dict：只含第三方条目的配置文档。
        最近修改时间：2026-12-13 21:38:00；新增第三方样本构造入口。
        """
        from loader_fixture import build_third_party

        return build_third_party(self.profile)
