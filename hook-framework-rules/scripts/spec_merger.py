"""中立声明集合的合并入口。

本模块负责把一组中立声明逐条合并进已有配置文档，不写盘。
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict

SCRIPTS_DIR = Path(__file__).resolve().parent
ADAPTER_DIR = SCRIPTS_DIR / "adapters"
for _module_dir in (SCRIPTS_DIR, ADAPTER_DIR):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

from host_context import ManagedEntry, MergeContext  # noqa: E402
from host_document import MANAGED_NAME_PREFIX, merge_declaration  # noqa: E402

REPO_ROOT = SCRIPTS_DIR.parents[1]

REPO_ROOT_TOKEN = "{repo_root}"

COMMAND_FIELDS = ("command", "command_windows")


def managed_name(entry: Dict[str, Any]) -> str:
    """生成托管条目的处理器名。

    [参数] entry: 中立声明条目。
    [返回] str：带框架前缀的处理器名。
    最近修改时间：2026-12-13 21:38:00；新增托管名生成。
    """
    # 1. 托管前缀加声明标识，保证标识变更即视为新条目而不覆盖旧条目。
    return f"{MANAGED_NAME_PREFIX}{entry['id']}"


def replace_repo_root(text: str, repo_root: Path) -> str:
    """把命令中的仓库根占位符替换为绝对路径。

    [参数] text: 命令文本；repo_root: 仓库根目录。
    [返回] str：替换后的命令文本。
    最近修改时间：2026-12-13 21:38:00；新增仓库根占位符替换。
    """
    # 1. 占位符只做整体替换；路径分隔符跟随命令中占位符前后的既有风格。
    replaced = text.replace(REPO_ROOT_TOKEN, str(repo_root))
    if "/" in text and "\\" not in text:
        replaced = replaced.replace("\\", "/")
    return replaced


def apply_placeholder(entry: Dict[str, Any], repo_root: Path) -> Dict[str, Any]:
    """把声明中的仓库根占位符替换到命令字段。

    [参数] entry: 中立声明条目；repo_root: 仓库根目录。
    [返回] dict：占位符已替换的声明条目。
    最近修改时间：2026-12-13 21:38:00；新增声明级占位符替换。
    """
    # 1. 只替换命令类字段，其余字段保持原样。
    updated = dict(entry)
    handler = dict(entry["handler"])
    for field in COMMAND_FIELDS:
        if handler.get(field):
            handler[field] = replace_repo_root(handler[field], repo_root)
    updated["handler"] = handler
    return updated


def build_document(context: MergeContext) -> Dict[str, Any]:
    """把全部中立声明条目合并进已有配置。

    [参数] context: 合并上下文，携带已有配置、档案与声明条目元组。
    [返回] dict：合并后的配置文档。
    最近修改时间：2026-12-13 21:38:00；改为遍历条目元组，支持批量装载。
    """
    # 1. 逐条合并，任一条失败即整体失败，不产出半成品。
    document = context.existing
    for entry in context.entries:
        managed = ManagedEntry(
            profile=context.profile,
            entry=apply_placeholder(entry, REPO_ROOT),
            name=managed_name(entry),
        )
        document = merge_declaration(document, managed)
    return document
