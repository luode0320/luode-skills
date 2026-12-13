"""自举同步脚本：会话启动时被宿主调用，把新增声明同步到目标配置。

脚本只用自身路径、档案声明的环境变量名与宿主注入的变量定位仓库，不解析标准输入中的目录字段。
标准输出保持为空，避免被宿主当作模型上下文注入；同步结论统一写标准错误。
"""
from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

SCRIPT_PATH = Path(__file__).resolve()

FRAMEWORK_DIR = SCRIPT_PATH.parents[2]

REPO_ROOT = FRAMEWORK_DIR.parent

SPEC_DIR = FRAMEWORK_DIR / "references" / "hooks"

PROFILE_DIR = FRAMEWORK_DIR / "environment-data"


@dataclass(frozen=True)
class BootstrapContext:
    """自举同步的输入上下文。

    [参数] profile_path: 档案文件路径；profile: 档案内容；workspace: 项目根目录。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 21:38:00；新增自举上下文，承载参数收敛后的全部输入。
    """

    profile_path: Path
    profile: Dict[str, Any]
    workspace: Path


def locate_profile() -> Path:
    """定位运行环境档案。

    [参数] 无。
    [返回] Path：档案文件路径。
    最近修改时间：2026-12-13 21:38:00；新增档案定位。
    """
    # 1. 档案目录内按名称排序取首个参考档案，目录为空时报错。
    candidates = sorted(PROFILE_DIR.glob("*.profile.json"))
    if not candidates:
        raise FileNotFoundError(f"环境专属数据目录内没有可用档案：{PROFILE_DIR}")
    return candidates[0]


def read_profile(profile_path: Path) -> Dict[str, Any]:
    """读取运行环境档案内容。

    [参数] profile_path: 档案文件路径。
    [返回] dict：档案内容。
    最近修改时间：2026-12-13 21:38:00；新增档案读取。
    """
    # 1. 档案缺失或损坏时直接失败，脚本不做兜底猜测。
    return json.loads(profile_path.read_text(encoding="utf-8"))


def resolve_scope(profile: Dict[str, Any]) -> str:
    """确定要写入的作用域。

    [参数] profile: 档案内容。
    [返回] str：作用域标识。
    最近修改时间：2026-12-13 21:38:00；新增作用域判定。
    """
    # 1. 作用域由档案声明，脚本不猜测；缺项直接失败。
    scopes = [item.get("scope") for item in profile.get("load_points", [])]
    default_scope = profile.get("default_scope")
    if default_scope in scopes:
        return str(default_scope)
    if len(scopes) == 1:
        return str(scopes[0])
    raise ValueError(f"档案未声明 default_scope，且存在多个作用域：{scopes}")


def resolve_workspace(profile: Dict[str, Any]) -> Path:
    """确定项目根目录。

    [参数] profile: 档案内容。
    [返回] Path：项目根目录。
    最近修改时间：2026-12-13 21:38:00；新增项目根定位。
    """
    # 1. 宿主注入的项目目录变量名由档案声明，缺失时回退到脚本所在仓库。
    variable = profile.get("bootstrap", {}).get("project_dir_env")
    injected = os.environ.get(variable) if isinstance(variable, str) else None
    if injected and Path(injected).is_dir():
        return Path(injected).resolve()
    return REPO_ROOT


def build_request(context: BootstrapContext):
    """构造一次自举同步请求。

    [参数] context: 自举上下文，携带档案路径、档案内容与项目根目录。
    [返回] SyncRequest：同步请求。
    最近修改时间：2026-12-14 00:10:00；声明来源改为整目录扫描。
    """
    # 1. 自举场景固定真正写入，作用域与项目根由档案决定。
    from spec_catalog import discover_specs
    from sync_contract import SyncRequest

    # 2. 声明来源整目录扫描，新增声明无需改动脚本即可被装载。
    return SyncRequest(
        spec_paths=discover_specs(SPEC_DIR),
        profile_path=context.profile_path,
        scope=resolve_scope(context.profile),
        workspace=context.workspace,
        apply=True,
    )


def main() -> int:
    """执行一次自举同步。

    [参数] 无。
    [返回] int：同步成功为 0，失败为 1。
    最近修改时间：2026-12-13 21:38:00；导入装载器前先关闭字节码写入，避免污染仓库目录。
    """
    # 1. 同步结论只写标准错误，标准输出保持为空以免污染模型上下文。
    try:
        profile_path = locate_profile()
        profile = read_profile(profile_path)
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(FRAMEWORK_DIR / "scripts"))
        from hook_loader import sync_to_stream

        context = BootstrapContext(
            profile_path=profile_path,
            profile=profile,
            workspace=resolve_workspace(profile),
        )
        return sync_to_stream(build_request(context), sys.stderr)
    except Exception as error:  # noqa: BLE001 - 自举脚本必须以退出码反映任何失败
        print(f"自举同步失败：{error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
