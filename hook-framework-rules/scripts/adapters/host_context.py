"""档案驱动适配层的共享上下文结构体。

本模块只承载跨模块传递的上下文数据，不含任何具体环境的字段名或取值。
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Tuple


@dataclass(frozen=True)
class LoadPointQuery:
    """加载点解析请求。

    [参数] scope: 作用域标识；workspace: 项目根目录。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 21:30:00；新增加载点解析上下文。
    """

    scope: str
    workspace: Path


@dataclass(frozen=True)
class BaseQuery:
    """基准目录解析请求。

    [参数] profile: 档案内容；base: 基准来源标识；query: 加载点解析请求。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 21:38:00；新增基准目录解析上下文，承载参数收敛后的全部输入。
    """

    profile: Dict[str, Any]
    base: str
    query: LoadPointQuery


@dataclass(frozen=True)
class ManagedEntry:
    """待写入的托管声明条目上下文。

    [参数] profile: 档案内容；entry: 中立声明条目；name: 托管处理器名。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 21:30:00；新增托管条目上下文。
    """

    profile: Dict[str, Any]
    entry: Dict[str, Any]
    name: str


@dataclass(frozen=True)
class MergeContext:
    """声明条目集合合并的输入上下文。

    [参数] existing: 已有配置文档；profile: 档案内容；entries: 通过校验的中立声明条目元组。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 21:38:00；字段由单份声明改为条目元组，承载批量装载。
    """

    existing: Dict[str, Any]
    profile: Dict[str, Any]
    entries: Tuple[Dict[str, Any], ...]


@dataclass(frozen=True)
class ManagedLookup:
    """托管条目查找请求。

    [参数] document: 配置文档；profile: 档案内容；name: 托管条目的处理器名。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 20:30:00；新增托管查找上下文，承载参数收敛后的全部输入。
    """

    document: Dict[str, Any]
    profile: Dict[str, Any]
    name: str
