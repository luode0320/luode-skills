"""运行环境档案缺项行为验证。

用例覆盖档案顶层字段、事件映射、上限参数、字段映射、加载点与基准目录声明的缺项拒绝。
"""

from __future__ import annotations

import unittest

from spec_fixture import load_profile_path
from host_adapter import ProfileError, load_profile, validate_profile


class ProfileValidationTest(unittest.TestCase):
    """运行环境档案缺项行为验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-13 21:38:00；拆分为独立档案校验用例集。
    """

    def test_missing_event_mapping_rejected(self) -> None:
        """档案缺少事件映射必须报错。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:50:00；新增档案缺项用例。
        """
        profile = load_profile(load_profile_path())
        del profile["events"]["pre_compact"]
        with self.assertRaises(ProfileError):
            validate_profile(profile)

    def test_missing_limit_rejected(self) -> None:
        """档案缺少上限参数必须报错。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:50:00；新增上限缺项用例。
        """
        profile = load_profile(load_profile_path())
        del profile["limits"]["max_handlers"]
        with self.assertRaises(ProfileError):
            validate_profile(profile)

    def test_missing_document_field_rejected(self) -> None:
        """档案缺少目标文件结构字段时必须显式报错而不是后续取值崩溃。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增嵌套字段缺项用例。
        """
        profile = load_profile(load_profile_path())
        del profile["document"]["root_key"]
        with self.assertRaises(ProfileError):
            validate_profile(profile)

    def test_missing_handler_field_mapping_rejected(self) -> None:
        """档案缺少处理器字段映射时必须显式报错。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增字段映射缺项用例。
        """
        profile = load_profile(load_profile_path())
        del profile["handler_fields"]["command"]
        with self.assertRaises(ProfileError):
            validate_profile(profile)

    def test_load_point_missing_field_rejected(self) -> None:
        """档案加载点缺少基准来源时必须显式报错。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增加载点缺项用例。
        """
        profile = load_profile(load_profile_path())
        del profile["load_points"][0]["base"]
        with self.assertRaises(ProfileError):
            validate_profile(profile)

    def test_data_dir_base_requires_relative(self) -> None:
        """档案使用数据目录基准却缺少相对路径声明时必须报错。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 20:50:00；新增基准目录缺项用例。
        """
        profile = load_profile(load_profile_path())
        del profile["data_dir_relative"]
        with self.assertRaises(ProfileError):
            validate_profile(profile)
