"""档案结构校验：检查运行环境档案的必需项是否齐全。

档案校验与路径解析分开：本模块只回答"这份档案能不能用"，不回答"目标文件在哪里"。
所有字段名由档案自身给出，缺项一律显式报错，框架不猜默认值。
中立别名表与处理器字段闭集是框架级契约，档案必须逐项覆盖。
"""
from __future__ import annotations

from typing import Any, Dict

NEUTRAL_EVENTS = (
    "session_start",
    "session_end",
    "user_prompt_submit",
    "pre_tool_use",
    "permission_request",
    "post_tool_use",
    "subagent_start",
    "subagent_stop",
    "stop",
    "pre_compact",
    "post_compact",
)

PROFILE_TOP_FIELDS = (
    "profile_version",
    "profile_id",
    "events",
    "load_points",
    "handler_fields",
    "limits",
    "matcher",
    "document",
)

LIMIT_FIELDS = (
    "max_handlers",
    "max_config_bytes",
    "max_name_length",
    "min_timeout_seconds",
    "max_timeout_seconds",
)

LOAD_POINT_FIELDS = ("scope", "config_path", "base")

NEUTRAL_HANDLER_FIELDS = ("command", "name", "command_windows", "timeout_seconds")

DOCUMENT_FIELDS = (
    "root_key",
    "group_key",
    "group_matcher_key",
    "indent",
    "trailing_newline",
)

DATA_DIR_BASE = "data_dir"

DATA_DIR_RELATIVE_MISSING = "档案使用 data_dir 基准但缺少 data_dir_relative"


class ProfileError(Exception):
    """档案缺项或结构非法时抛出的错误。

    [参数] 无。
    [返回] 无：异常类只承载失败原因。
    最近修改时间：2026-12-13 21:35:00；新增档案错误类型。
    """


def validate_profile(profile: Dict[str, Any]) -> None:
    """校验档案必需项齐全。

    [参数] profile: 档案内容。
    [返回] None：校验通过时无返回，缺项时抛出 ProfileError。
    最近修改时间：2026-12-13 21:38:00；补充嵌套字段缺项校验，缺项一律显式报错而非后续取值崩溃。
    """
    # 1. 顶层字段缺失即报错，框架不猜测任何缺省值。
    missing = [field for field in PROFILE_TOP_FIELDS if field not in profile]
    if missing:
        raise ProfileError(f"档案缺少必需字段：{missing}")
    if not isinstance(profile["events"], dict):
        raise ProfileError("档案 events 必须是对象")
    absent_events = [event for event in NEUTRAL_EVENTS if event not in profile["events"]]
    if absent_events:
        raise ProfileError(f"档案缺少事件映射：{absent_events}")
    _validate_load_points(profile)
    _validate_handler_fields(profile)
    _validate_limits(profile)
    _validate_matcher(profile)
    _validate_document(profile)
    # 2. 数据目录基准必须给出相对位置声明，否则加载点无法解析。
    if not _has_data_dir_base(profile):
        return
    relative = profile.get("data_dir_relative")
    if not isinstance(relative, str) or not relative.strip():
        raise ProfileError(DATA_DIR_RELATIVE_MISSING)


def _validate_load_points(profile: Dict[str, Any]) -> None:
    """校验加载点声明。

    [参数] profile: 档案内容。
    [返回] None：校验通过时无返回，缺项时抛出 ProfileError。
    最近修改时间：2026-12-13 21:38:00；新增加载点结构校验。
    """
    # 1. 加载点必须是非空数组，每一项都要给出作用域、配置路径与基准来源。
    points = profile["load_points"]
    if not isinstance(points, list) or not points:
        raise ProfileError("档案 load_points 必须是非空数组")
    for point in points:
        if not isinstance(point, dict):
            raise ProfileError("档案加载点必须是对象")
        absent = [field for field in LOAD_POINT_FIELDS if field not in point]
        if absent:
            raise ProfileError(f"档案加载点缺少字段：{absent}")


def _validate_handler_fields(profile: Dict[str, Any]) -> None:
    """校验原生处理器字段映射。

    [参数] profile: 档案内容。
    [返回] None：校验通过时无返回，缺项时抛出 ProfileError。
    最近修改时间：2026-12-13 21:38:00；新增处理器字段映射校验。
    """
    # 1. 映射表必须覆盖中立处理器字段闭集，缺项即拒绝写入。
    fields = profile["handler_fields"]
    if not isinstance(fields, dict):
        raise ProfileError("档案 handler_fields 必须是对象")
    absent_fields = [key for key in NEUTRAL_HANDLER_FIELDS if key not in fields]
    if absent_fields:
        raise ProfileError(f"档案缺少处理器字段映射：{absent_fields}")


def _validate_limits(profile: Dict[str, Any]) -> None:
    """校验上限参数。

    [参数] profile: 档案内容。
    [返回] None：校验通过时无返回，缺项时抛出 ProfileError。
    最近修改时间：2026-12-13 21:38:00；新增上限参数校验。
    """
    # 1. 上限参数全部必填，框架不提供兜底数值。
    limits = profile["limits"]
    if not isinstance(limits, dict):
        raise ProfileError("档案 limits 必须是对象")
    absent_limits = [field for field in LIMIT_FIELDS if field not in limits]
    if absent_limits:
        raise ProfileError(f"档案缺少上限参数：{absent_limits}")


def _validate_matcher(profile: Dict[str, Any]) -> None:
    """校验匹配表达式支持情况。

    [参数] profile: 档案内容。
    [返回] None：校验通过时无返回，缺项时抛出 ProfileError。
    最近修改时间：2026-12-13 21:38:00；新增匹配表达式配置校验。
    """
    # 1. 匹配表达式段必须是对象，内部字段由各环节按需读取。
    if not isinstance(profile["matcher"], dict):
        raise ProfileError("档案 matcher 必须是对象")


def _validate_document(profile: Dict[str, Any]) -> None:
    """校验目标文件顶层结构约定。

    [参数] profile: 档案内容。
    [返回] None：校验通过时无返回，缺项时抛出 ProfileError。
    最近修改时间：2026-12-13 21:38:00；新增目标文件结构校验。
    """
    # 1. 顶层结构必需字段缺项即报错，避免装载阶段取值崩溃。
    document = profile["document"]
    if not isinstance(document, dict):
        raise ProfileError("档案 document 必须是对象")
    absent = [field for field in DOCUMENT_FIELDS if field not in document]
    if absent:
        raise ProfileError(f"档案缺少目标文件结构字段：{absent}")


def _has_data_dir_base(profile: Dict[str, Any]) -> bool:
    """判断档案是否声明了数据目录基准的加载点。

    [参数] profile: 档案内容。
    [返回] bool：存在使用数据目录基准的加载点时为 True。
    最近修改时间：2026-12-13 21:35:00；新增数据目录基准探测。
    """
    # 1. 只看加载点声明的基准来源，不猜测其他字段。
    for point in profile.get("load_points", []):
        if isinstance(point, dict) and point.get("base") == DATA_DIR_BASE:
            return True
    return False
