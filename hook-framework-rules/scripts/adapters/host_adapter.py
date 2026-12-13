"""档案驱动的通用适配层：把中立声明翻译为目标环境格式。

本模块只做翻译与合并准备，不写盘、不做幂等判断。
所有环境知识来自档案，模块内不内置任何具体环境的字段名、事件名或上限数值。
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from host_context import BaseQuery, LoadPointQuery
from host_profile import (
    DATA_DIR_BASE,
    DATA_DIR_RELATIVE_MISSING,
    ProfileError,
    validate_profile,
)

def load_profile(path: Path) -> Dict[str, Any]:
    """读取并校验运行环境档案。

    [参数] path: 档案文件路径。
    [返回] dict：校验通过的档案内容。
    最近修改时间：2026-12-13 21:35:00；新增档案读取入口。
    """
    # 1. 读取失败统一归入档案读取阶段，缺项归入档案校验阶段。
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as error:
        raise ProfileError(f"档案读取失败：{path}：{error}") from error
    try:
        profile = json.loads(raw)
    except json.JSONDecodeError as error:
        raise ProfileError(f"档案不是合法 JSON：{path}：{error}") from error
    validate_profile(profile)
    return profile



def resolve_load_point(profile: Dict[str, Any], query: LoadPointQuery) -> Path:
    """按档案解析加载点对应的目标配置绝对路径。

    [参数] profile: 档案内容；query: 加载点解析请求。
    [返回] Path：目标配置文件绝对路径。
    最近修改时间：2026-12-13 21:35:00；新增加载点路径解析。
    """
    # 1. 只允许档案声明过的作用域，未声明即报错。
    point = next((item for item in profile["load_points"] if item.get("scope") == query.scope), None)
    if point is None:
        available = [item.get("scope") for item in profile["load_points"]]
        raise ProfileError(f"档案未声明作用域：{query.scope}，可用作用域：{available}")
    base = resolve_base(BaseQuery(profile=profile, base=point["base"], query=query))
    relative = point.get("base_relative")
    if relative:
        base = base / relative
    return base / point["config_path"]


def resolve_base(request: BaseQuery) -> Path:
    """解析基准目录。

    [参数] request: 基准目录解析请求，携带档案、基准来源与加载点上下文。
    [返回] Path：基准目录绝对路径。
    最近修改时间：2026-12-13 21:38:00；收敛参数为单个上下文对象，行为不变。
    """
    # 1. 基准来源只认档案约定的三种，缺失即报错不猜测。
    profile = request.profile
    if request.base == "user_home":
        return Path.home()
    if request.base == DATA_DIR_BASE:
        relative = profile.get("data_dir_relative")
        if not isinstance(relative, str) or not relative.strip():
            raise ProfileError(DATA_DIR_RELATIVE_MISSING)
        return Path.home() / relative
    if request.base == "project_root":
        return request.query.workspace
    raise ProfileError(f"档案声明了未知的基准来源：{request.base}")
