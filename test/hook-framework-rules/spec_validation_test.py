"""中立声明校验器的正例与负例。

用例覆盖别名合法性、处理器字段闭集、必填字段、取值上限与匹配表达式支持情况。
"""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from spec_fixture import EXAMPLE_PATH, load_profile_path, load_spec_content
from host_adapter import load_profile
from validate_hook_spec import validate_specs


class SpecValidationTest(unittest.TestCase):
    """中立声明校验行为验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-13 21:38:00；拆分为独立声明校验用例集。
    """

    def setUp(self) -> None:
        """准备档案与样例声明。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；改用共享夹具定位档案与样例。
        """
        self.profile = load_profile(load_profile_path())
        self.spec = load_spec_content(EXAMPLE_PATH)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.fixture = Path(self.temp.name)


    def validate(self, spec: dict) -> list:
        """用生产批量校验入口校验一份临时声明。

        [参数] spec: 待校验的声明内容。
        [返回] list：问题清单，为空表示校验通过。
        最近修改时间：2026-12-13 21:52:00；改用生产批量入口，去掉仅测试可达的单份入口。
        """
        # 1. 临时文件写盘后走生产的目录批量校验入口，测试不自造校验路径。
        path = self.fixture / 'candidate.hook.json'
        path.write_text(json.dumps(spec), encoding='utf-8')
        batch = validate_specs((path,), self.profile)
        return [item.reason for item in batch.skips]

    def test_example_spec_passes(self) -> None:
        """仓库样例声明必须通过校验。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:50:00；新增样例通过用例。
        """
        self.assertEqual([], self.validate(self.spec))

    def test_unknown_event_rejected(self) -> None:
        """未知事件别名必须被拒绝。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:50:00；新增别名越界用例。
        """
        spec = copy.deepcopy(self.spec)
        spec["hooks"][0]["event"] = "not_a_real_event"
        problems = self.validate(spec)
        self.assertTrue(any("别名" in item for item in problems))

    def test_unknown_handler_field_rejected(self) -> None:
        """处理器多余字段必须被拒绝。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:50:00；新增字段闭集用例。
        """
        spec = copy.deepcopy(self.spec)
        spec["hooks"][0]["handler"]["unexpected"] = "x"
        problems = self.validate(spec)
        self.assertTrue(any("多余字段" in item for item in problems))

    def test_missing_command_rejected(self) -> None:
        """处理器缺少命令必须被拒绝。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:50:00；新增必填字段用例。
        """
        spec = copy.deepcopy(self.spec)
        del spec["hooks"][0]["handler"]["command"]
        problems = self.validate(spec)
        self.assertTrue(any("command" in item for item in problems))

    def test_timeout_out_of_range_rejected(self) -> None:
        """超时越界必须被拒绝。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:50:00；新增超时范围用例。
        """
        spec = copy.deepcopy(self.spec)
        spec["hooks"][0]["handler"]["timeout_seconds"] = 999
        problems = self.validate(spec)
        self.assertTrue(any("timeout_seconds" in item for item in problems))

    def test_matcher_on_unsupported_event_rejected(self) -> None:
        """档案标记不支持的事件出现匹配表达式必须被拒绝。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:50:00；新增匹配表达式用例。
        """
        spec = copy.deepcopy(self.spec)
        spec["hooks"][0]["event"] = "user_prompt_submit"
        spec["hooks"][0]["matcher"] = "anything"
        problems = self.validate(spec)
        self.assertTrue(any("匹配表达式" in item for item in problems))

    def test_duplicate_id_rejected(self) -> None:
        """重复标识必须被拒绝。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:50:00；新增标识唯一性用例。
        """
        spec = copy.deepcopy(self.spec)
        spec["hooks"].append(copy.deepcopy(spec["hooks"][0]))
        problems = self.validate(spec)
        self.assertTrue(any("id 重复" in item for item in problems))
