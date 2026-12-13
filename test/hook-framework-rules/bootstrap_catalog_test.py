"""自举脚本声明来源整目录扫描的行为验证。

用例覆盖真实目录被完整覆盖、新增声明无需改代码即生效、声明目录不可用时的失败出口。
写盘目标由隔离夹具限制在临时主目录内，不触碰真实用户配置。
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
from host_document import count_handlers  # noqa: E402
from spec_fixture import load_profile_path  # noqa: E402


class BootstrapCatalogTest(unittest.TestCase):
    """自举声明来源整目录扫描行为验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-14 00:30:00；新增自举目录扫描用例集。
    """

    def setUp(self) -> None:
        """准备档案内容。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-14 00:30:00；新增用例前置准备。
        """
        self.profile_path = load_profile_path()
        self.profile = load_profile(self.profile_path)

    def build_context(self):
        """构造一次自举上下文。

        [参数] 无。
        [返回] BootstrapContext：自举上下文。
        最近修改时间：2026-12-14 00:30:00；新增上下文构造辅助。
        """
        return bootstrap_sync.BootstrapContext(
            profile_path=self.profile_path,
            profile=self.profile,
            workspace=ROOT,
        )

    def stage_real_specs(self, directory: Path) -> int:
        """把框架真实声明复制到临时目录并返回其条目总数。

        [参数] directory: 临时声明目录。
        [返回] int：复制过来的声明条目总数。
        最近修改时间：2026-12-14 00:30:00；新增真实声明搬运辅助。
        """
        # 1. 声明文件名与条目数当场从真实目录推导，测试不写死任何声明标识。
        total = 0
        for path in sorted(bootstrap_sync.SPEC_DIR.glob("*.hook.json")):
            (directory / path.name).write_bytes(path.read_bytes())
            total += len(json.loads(path.read_text(encoding="utf-8"))["hooks"])
        return total

    def write_extra_spec(self, directory: Path) -> None:
        """在临时声明目录内写入一份新增声明。

        [参数] directory: 临时声明目录。
        [返回] None。
        最近修改时间：2026-12-14 00:30:00；新增声明写入辅助。
        """
        entry = {"id": "extra", "event": "session_start", "handler": {"command": "echo extra"}}
        payload = {"spec_version": "1.0", "hooks": [entry]}
        (directory / "extra.hook.json").write_text(json.dumps(payload), encoding="utf-8")

    def run_bootstrap(self) -> int:
        """在标准输出隔离的条件下执行一次自举入口。

        [参数] 无。
        [返回] int：自举入口返回码。
        最近修改时间：2026-12-14 00:30:00；新增入口执行辅助。
        """
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return bootstrap_sync.main()

    def test_real_directory_fully_covered(self) -> None:
        """自举请求必须覆盖声明目录内的每一份声明文件。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-14 00:30:00；新增真实目录覆盖用例。
        """
        # 1. 先确认来源目录就是框架声明目录，避免扫描点漂移后用例静默通过。
        self.assertEqual(FRAMEWORK_DIR / "references" / "hooks", bootstrap_sync.SPEC_DIR)
        declared = sorted(path.name for path in bootstrap_sync.SPEC_DIR.glob("*.hook.json"))
        self.assertTrue(declared)
        request = bootstrap_sync.build_request(self.build_context())
        self.assertEqual(declared, sorted(path.name for path in request.spec_paths))

    def test_new_spec_file_loaded_without_code_change(self) -> None:
        """目录内新增一份声明后自举必须把它一并写入配置。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-14 00:30:00；新增新增声明自动生效用例。
        """
        isolated = IsolatedHome(self.profile, ROOT)
        self.addCleanup(isolated.cleanup)
        original = bootstrap_sync.SPEC_DIR
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            staged = self.stage_real_specs(directory)
            self.write_extra_spec(directory)
            bootstrap_sync.SPEC_DIR = directory
            try:
                code = self.run_bootstrap()
            finally:
                bootstrap_sync.SPEC_DIR = original
        self.assertEqual(0, code)
        document = json.loads(isolated.isolated_target.read_text(encoding="utf-8"))
        self.assertEqual(staged + 1, count_handlers(document, self.profile))

    def test_missing_directory_fails_without_write(self) -> None:
        """声明目录不可用必须非 0 退出且不写入目标配置。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-14 00:30:00；新增来源不可用用例。
        """
        isolated = IsolatedHome(self.profile, ROOT)
        self.addCleanup(isolated.cleanup)
        original = bootstrap_sync.SPEC_DIR
        with tempfile.TemporaryDirectory() as temp:
            bootstrap_sync.SPEC_DIR = Path(temp) / "absent"
            try:
                code = self.run_bootstrap()
            finally:
                bootstrap_sync.SPEC_DIR = original
        self.assertEqual(1, code)
        self.assertFalse(isolated.isolated_target.exists())
