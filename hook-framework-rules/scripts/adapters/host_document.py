"""目标环境配置文档的合并与序列化。

本模块负责读合并保留、托管条目替换、上限预检与字节级幂等比较，不写盘。
所有环境相关的键名与结构都来自运行环境档案。
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Tuple

from host_context import ManagedEntry, ManagedLookup

MANAGED_NAME_PREFIX = "hook-framework:"

HANDLER_TYPE_KEY = "type"

HANDLER_TYPE_VALUE = "type_value"


class MergeError(Exception):
    """合并或预检阶段失败时抛出的错误。

    [参数] 无。
    [返回] 无：异常类只承载失败原因。
    最近修改时间：2026-12-13 21:38:00；新增合并错误类型。
    """


def read_existing(target) -> Dict[str, Any]:
    """读取已有目标配置，文件不存在时返回空文档。

    [参数] target: 目标配置文件路径。
    [返回] dict：已有配置内容。
    最近修改时间：2026-12-13 21:38:00；新增已有配置读取。
    """
    # 1. 文件不存在视为空文档，存在但不是合法 JSON 时拒绝继续。
    if not target.exists():
        return {}
    raw = target.read_text(encoding="utf-8")
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as error:
        raise MergeError(f"已有配置不是合法 JSON：{target}：{error}") from error
    if not isinstance(value, dict):
        raise MergeError(f"已有配置顶层必须是对象：{target}")
    return value


def count_handlers(document: Dict[str, Any], profile: Dict[str, Any]) -> int:
    """统计文档内全部事件分组的处理器数量。

    [参数] document: 配置文档；profile: 档案。
    [返回] int：处理器总数。
    最近修改时间：2026-12-13 21:38:00；新增处理器数量统计。
    """
    # 1. 上限按整份文档统计，不按单个事件分组统计。
    settings = profile["document"]
    root_key = settings["root_key"]
    group_key = settings["group_key"]
    total = 0
    for groups in (document.get(root_key) or {}).values():
        if not isinstance(groups, list):
            continue
        for group in groups:
            if isinstance(group, dict) and isinstance(group.get(group_key), list):
                total += len(group[group_key])
    return total


def find_managed(request: ManagedLookup) -> List[Tuple[str, int, int]]:
    """查找本框架托管条目的位置。

    [参数] request: 托管查找请求，携带配置文档、档案与托管条目名。
    [返回] list[tuple]：命中的事件名与分组序号、处理器序号。
    最近修改时间：2026-12-13 20:30:00；托管标识改由档案字段映射承载，收敛参数为单个上下文对象。
    """
    # 1. 只按处理器名识别归属，不按位置识别，避免误伤第三方条目。
    document = request.document
    profile = request.profile
    name = request.name
    settings = profile["document"]
    root_key = settings["root_key"]
    group_key = settings["group_key"]
    name_key = profile["handler_fields"].get("name")
    found: List[Tuple[str, int, int]] = []
    if not name_key:
        return found
    for event, groups in (document.get(root_key) or {}).items():
        if not isinstance(groups, list):
            continue
        for group_index, group in enumerate(groups):
            if not isinstance(group, dict) or not isinstance(group.get(group_key), list):
                continue
            for handler_index, handler in enumerate(group[group_key]):
                if isinstance(handler, dict) and handler.get(name_key) == name:
                    found.append((event, group_index, handler_index))
    return found


def merge_declaration(document: Dict[str, Any], managed: ManagedEntry) -> Dict[str, Any]:
    """把一条中立声明合并进配置文档。

    [参数] document: 已有配置文档；managed: 待写入的托管条目上下文。
    [返回] dict：合并后的配置文档。
    最近修改时间：2026-12-13 21:38:00；新增单条声明合并。
    """
    # 1. 命中已有托管条目时原地替换，否则新建分组插入。
    profile = managed.profile
    merged = json.loads(json.dumps(document))
    native_event = profile["events"][managed.entry["event"]]
    settings = profile["document"]
    enabled_key = settings.get("enabled_key")
    if enabled_key:
        merged[enabled_key] = settings.get("enabled_value", True)
    handler = build_native_handler(managed.entry["handler"], managed)
    existing = find_managed(ManagedLookup(document=merged, profile=profile, name=managed.name))
    if len(existing) > 1:
        raise MergeError(f"托管条目重复，无法确定唯一归属：{managed.name}，命中 {existing}")
    if existing:
        event, group_index, handler_index = existing[0]
        group = merged[settings["root_key"]][event][group_index]
        group[settings["group_key"]][handler_index] = handler
        return merged
    root_key = settings["root_key"]
    group_key = settings["group_key"]
    matcher_key = settings["group_matcher_key"]
    groups = merged.setdefault(root_key, {}).setdefault(native_event, [])
    matcher = managed.entry.get("matcher")
    group = {group_key: [handler]}
    if matcher is not None:
        group[matcher_key] = matcher
    groups.append(group)
    return merged


def build_native_handler(handler: Dict[str, Any], managed: ManagedEntry) -> Dict[str, Any]:
    """把中立处理器字段翻译成目标环境字段。

    [参数] handler: 中立处理器定义；managed: 待写入的托管条目上下文。
    [返回] dict：目标环境处理器对象。
    最近修改时间：2026-12-13 21:38:00；收敛参数为托管条目上下文，字段名一律查档案映射。
    """
    # 1. 字段名一律查档案映射，档案没有的字段不写入。
    fields = managed.profile["handler_fields"]
    native: Dict[str, Any] = {}
    if HANDLER_TYPE_KEY in fields and HANDLER_TYPE_VALUE in fields:
        native[fields[HANDLER_TYPE_KEY]] = fields[HANDLER_TYPE_VALUE]
    if "name" in fields:
        native[fields["name"]] = managed.name
    native[fields["command"]] = handler["command"]
    if "command_windows" in fields and handler.get("command_windows"):
        native[fields["command_windows"]] = handler["command_windows"]
    if "timeout_seconds" in fields and handler.get("timeout_seconds") is not None:
        native[fields["timeout_seconds"]] = handler["timeout_seconds"]
    return native


def serialize(document: Dict[str, Any], profile: Dict[str, Any]) -> bytes:
    """按档案约定的格式序列化配置文档。

    [参数] document: 配置文档；profile: 档案。
    [返回] bytes：序列化结果。
    最近修改时间：2026-12-13 21:38:00；新增文档序列化。
    """
    # 1. 不做键名排序，保持插入顺序以获得稳定字节结果。
    settings = profile["document"]
    text = json.dumps(document, ensure_ascii=False, indent=settings.get("indent", 2))
    if settings.get("trailing_newline", True):
        text += "\n"
    return text.encode("utf-8")
