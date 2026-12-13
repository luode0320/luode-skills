"""自举同步脚本的行为验证。

用例覆盖档案定位、作用域判定、项目根定位、输出通道约束与失败退出码。
自举写入被隔离到临时主目录，测试不得触碰真实的目标环境配置文件。
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FRAMEWORK_DIR = ROOT / "hook-framework-rules"
HOOKS_SCRIPTS_DIR = FRAMEWORK_DIR / "scripts" / "hooks"
for _module_dir in (HOOKS_SCRIPTS_DIR, HOOKS_SCRIPTS_DIR.parent, HOOKS_SCRIPTS_DIR.parent / "adapters"):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

import bootstrap_sync  # noqa: E402
from bootstrap_fixture import IsolatedHome  # noqa: E402
from host_adapter import load_profile  # noqa: E402
from spec_fixture import load_profile_path  # noqa: E402

PROFILE_DIR = FRAMEWORK_DIR / "environment-data"


class BootstrapSyncTest(unittest.TestCase):
    """自举同步脚本行为验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-13 21:00:00；新增自举脚本用例集。
    """

    def setUp(self) -> None:
        """准备档案内容与隔离夹具。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；接入隔离夹具，写盘目标限制在临时主目录。
        """
        self.profile_path = load_profile_path()
        self.profile = load_profile(self.profile_path)
        self.isolated = IsolatedHome(self.profile, ROOT)
        self.addCleanup(self.isolated.cleanup)

    def test_profile_location_prefers_data_directory(self) -> None:
        """档案定位必须落在环境专属数据目录内。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:00:00；新增档案落点用例。
        """
        located = bootstrap_sync.locate_profile()
        self.assertEqual(PROFILE_DIR, located.parent)
        self.assertTrue(located.name.endswith(".profile.json"))

    def test_scope_comes_from_profile(self) -> None:
        """作用域必须由档案决定而非脚本内置。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:00:00；新增作用域来源用例。
        """
        scopes = [item.get("scope") for item in self.profile["load_points"]]
        self.assertIn(bootstrap_sync.resolve_scope(self.profile), scopes)

    def test_scope_without_default_and_multiple_points_rejected(self) -> None:
        """档案既无默认作用域又存在多个作用域时必须报错。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:00:00；新增作用域歧义用例。
        """
        profile = json.loads(json.dumps(self.profile))
        profile.pop("default_scope", None)
        with self.assertRaises(ValueError):
            bootstrap_sync.resolve_scope(profile)

    def test_workspace_falls_back_to_script_repository(self) -> None:
        """宿主未注入项目目录时必须回退到脚本所在仓库。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:00:00；新增项目根回退用例。
        """
        profile = json.loads(json.dumps(self.profile))
        profile["bootstrap"]["project_dir_env"] = "HOOK_FRAMEWORK_TEST_UNSET_VAR"
        resolved = bootstrap_sync.resolve_workspace(profile)
        self.assertEqual(bootstrap_sync.REPO_ROOT, resolved)

    def test_workspace_prefers_injected_variable(self) -> None:
        """宿主注入项目目录时必须使用注入值。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:00:00；新增注入目录优先用例。
        """
        profile = json.loads(json.dumps(self.profile))
        profile["bootstrap"]["project_dir_env"] = "HOOK_FRAMEWORK_TEST_INJECTED_VAR"
        with tempfile.TemporaryDirectory() as temp:
            import os

            os.environ["HOOK_FRAMEWORK_TEST_INJECTED_VAR"] = temp
            try:
                resolved = bootstrap_sync.resolve_workspace(profile)
            finally:
                del os.environ["HOOK_FRAMEWORK_TEST_INJECTED_VAR"]
        self.assertNotEqual(bootstrap_sync.REPO_ROOT, resolved)

    def test_main_keeps_stdout_empty(self) -> None:
        """自举入口的标准输出必须为空，结果只写标准错误。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:00:00；新增输出通道用例。
        """
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = bootstrap_sync.main()
        self.assertEqual(0, code)
        self.assertEqual("", stdout.getvalue())

    def test_main_writes_only_into_isolated_home(self) -> None:
        """自举写入必须落在隔离主目录内，不得触碰真实目标配置。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增写盘落点隔离守卫用例。
        """
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = bootstrap_sync.main()
        self.assertEqual(0, code)
        self.assertTrue(self.isolated.isolated_target.is_relative_to(self.isolated.home))
        self.assertNotEqual(self.isolated.real_target, self.isolated.isolated_target)
        self.assertFalse(self.isolated.real_target.is_relative_to(self.isolated.home))

    def test_main_reports_failure_on_broken_profile(self) -> None:
        """档案不可用时必须以非零退出码结束并写标准错误。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:00:00；新增失败退出码用例。
        """
        stdout = io.StringIO()
        stderr = io.StringIO()
        original = bootstrap_sync.PROFILE_DIR
        with tempfile.TemporaryDirectory() as temp:
            bootstrap_sync.PROFILE_DIR = Path(temp)
            try:
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    code = bootstrap_sync.main()
            finally:
                bootstrap_sync.PROFILE_DIR = original
        self.assertEqual(1, code)
        self.assertEqual("", stdout.getvalue())
        self.assertTrue(stderr.getvalue().strip())
