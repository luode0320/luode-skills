"""自举同步测试的隔离夹具。

夹具把用户主目录替换为临时目录，保证自举写入只落在隔离目录内。
真实目标路径在隔离生效前解析，用于核对隔离前后的落点差异。
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
HOOKS_SCRIPTS_DIR = ROOT / "hook-framework-rules" / "scripts" / "hooks"
for _module_dir in (HOOKS_SCRIPTS_DIR, HOOKS_SCRIPTS_DIR.parent, HOOKS_SCRIPTS_DIR.parent / "adapters"):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

import bootstrap_sync  # noqa: E402
from host_adapter import resolve_load_point  # noqa: E402
from host_context import LoadPointQuery  # noqa: E402


class IsolatedHome:
    """把用户主目录隔离到临时目录的夹具。

    [参数] profile: 运行环境档案内容；workspace: 项目根目录。
    [返回] 无：本类只承载测试前置数据与隔离状态。
    最近修改时间：2026-12-13 21:38:00；新增自举测试隔离夹具。
    """

    def __init__(self, profile: dict, workspace: Path) -> None:
        """准备隔离目录并接管用户主目录解析。

        [参数] profile: 运行环境档案内容；workspace: 项目根目录。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增隔离夹具初始化。
        """
        self.profile = profile
        self.workspace = workspace
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name)
        self.real_target = self.resolve_target()
        self.patcher = mock.patch.object(Path, "home", return_value=self.home)
        self.patcher.start()
        self.isolated_target = self.resolve_target()

    def cleanup(self) -> None:
        """还原用户主目录解析并清理临时目录。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增隔离夹具清理。
        """
        self.patcher.stop()
        self.temp.cleanup()

    def resolve_target(self) -> Path:
        """按档案解析当前生效主目录下的目标配置文件路径。

        [参数] 无。
        [返回] Path：目标配置文件路径。
        最近修改时间：2026-12-13 21:38:00；新增目标路径解析辅助。
        """
        # 1. 作用域与路径都走生产的档案解析入口，测试不自行拼装目标结构。
        scope = bootstrap_sync.resolve_scope(self.profile)
        query = LoadPointQuery(scope=scope, workspace=self.workspace)
        return resolve_load_point(self.profile, query)
