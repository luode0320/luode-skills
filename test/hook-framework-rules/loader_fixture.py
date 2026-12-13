"""装载器测试的共享夹具。

夹具按档案构造目标结构与第三方条目，测试自身不出现任何环境专属标识。
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = ROOT / "hook-framework-rules" / "scripts"
ADAPTER_DIR = SCRIPTS_DIR / "adapters"
for _module_dir in (SCRIPTS_DIR, ADAPTER_DIR):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

from host_adapter import load_profile, resolve_load_point  # noqa: E402
from host_context import LoadPointQuery  # noqa: E402
from sync_contract import SyncRequest  # noqa: E402

PROFILE_DIR = ROOT / "hook-framework-rules" / "environment-data"

SPEC_PATH = ROOT / "hook-framework-rules" / "references" / "hooks" / "bootstrap-sync.hook.json"

THIRD_PARTY_NAME = "third-party-tool"

MANAGED_NAME = "hook-framework:bootstrap-sync"


@dataclass(frozen=True)
class RequestOptions:
    """同步请求选项。

    [参数] scope: 作用域标识；apply: 是否真正写入。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 20:40:00；新增同步请求选项容器。
    """

    scope: str
    apply: bool


@dataclass(frozen=True)
class NameScan:
    """处理器名扫描请求。

    [参数] document: 配置文档；profile: 档案内容，缺省用当前夹具档案。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 20:40:00；新增名称扫描请求容器。
    """

    document: dict
    profile: dict = None


def load_profile_path() -> Path:
    """定位运行环境档案。

    [参数] 无。
    [返回] Path：档案文件路径。
    最近修改时间：2026-12-13 21:38:00；新增档案定位辅助。
    """
    # 1. 档案按名称排序取首个，目录为空时报错，避免测试空跑假绿。
    candidates = sorted(PROFILE_DIR.glob("*.profile.json"))
    if not candidates:
        raise FileNotFoundError(f"环境专属数据目录内没有可用档案：{PROFILE_DIR}")
    return candidates[0]


def build_third_party(profile: dict) -> dict:
    """按档案构造一份第三方配置文档。

    [参数] profile: 档案内容。
    [返回] dict：只含第三方条目的配置文档。
    最近修改时间：2026-12-13 21:38:00；新增第三方样本构造。
    """
    # 1. 事件名、顶层键名与处理器字段全部查档案，测试不写死任何目标环境结构。
    root_key = profile["document"]["root_key"]
    group_key = profile["document"]["group_key"]
    native_event = profile["events"]["session_start"]
    handler = {profile["handler_fields"]["command"]: "echo third-party"}
    if "type" in profile["handler_fields"]:
        handler[profile["handler_fields"]["type"]] = profile["handler_fields"]["type_value"]
    if "name" in profile["handler_fields"]:
        handler[profile["handler_fields"]["name"]] = THIRD_PARTY_NAME
    return {root_key: {native_event: [{group_key: [handler]}]}}


class LoaderFixture:
    """装载器测试的公共夹具。

    [参数] 无。
    [返回] 无：本类只承载测试前置数据。
    最近修改时间：2026-12-13 21:38:00；新增装载器测试夹具。
    """

    def __init__(self) -> None:
        """准备档案、声明与临时目录。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增夹具初始化。
        """
        import tempfile

        self.profile_path = load_profile_path()
        self.profile = load_profile(self.profile_path)
        self.spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
        self.temp = tempfile.TemporaryDirectory()
        self.workdir = Path(self.temp.name)
        self.target = self.resolve_target("project")

    def cleanup(self) -> None:
        """清理临时目录。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-13 21:38:00；新增夹具清理。
        """
        self.temp.cleanup()

    def resolve_target(self, scope: str) -> Path:
        """按档案解析指定作用域的目标配置路径。

        [参数] scope: 作用域标识。
        [返回] Path：目标配置文件路径。
        最近修改时间：2026-12-13 21:38:00；新增目标路径解析辅助。
        """
        # 1. 目标路径必须经档案解析得出，测试不得自行拼装目标环境目录结构。
        query = LoadPointQuery(scope=scope, workspace=self.workdir)
        return resolve_load_point(self.profile, query)

    def build_request(self, request: RequestOptions) -> SyncRequest:
        """构造一次同步请求。

        [参数] request: 同步请求选项，携带作用域与是否真正写入。
        [返回] SyncRequest：同步请求。
        最近修改时间：2026-12-13 20:40:00；收敛参数为单个选项对象。
        """
        return SyncRequest(
            spec_paths=(SPEC_PATH,),
            profile_path=self.profile_path,
            scope=request.scope,
            workspace=self.workdir,
            apply=request.apply,
        )

    def collect_names(self, request: NameScan) -> list:
        """收集文档内全部处理器名。

        [参数] request: 名称扫描请求，携带配置文档与档案内容。
        [返回] list：处理器名列表。
        最近修改时间：2026-12-13 20:40:00；收敛参数为单个请求对象。
        """
        # 1. 结构按键查档案，遍历全部事件分组的处理器数组。
        document = request.document
        active = request.profile if request.profile is not None else self.profile
        root_key = active["document"]["root_key"]
        group_key = active["document"]["group_key"]
        name_key = active["handler_fields"].get("name")
        names: list = []
        for groups in (document.get(root_key) or {}).values():
            for group in groups:
                for handler in group.get(group_key, []):
                    names.append(handler.get(name_key))
        return names
