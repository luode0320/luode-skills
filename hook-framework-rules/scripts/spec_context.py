"""中立声明校验的共享上下文结构体。

本模块只承载校验过程需要传递的数据，不含任何具体环境的字段名或取值。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Tuple


@dataclass
class DeclarationContext:
    """单条声明的校验上下文。

    [参数] item: 单条声明；index: 声明序号；profile: 档案内容；seen_ids: 已见标识登记表。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 21:30:00；新增声明校验上下文。
    """

    item: Any
    index: int
    profile: Dict[str, Any]
    seen_ids: Dict[str, int] = field(default_factory=dict)


@dataclass(frozen=True)
class SkipRecord:
    """一条被跳过声明的记录。

    [参数] source: 声明文件路径；identifier: 被跳过条目的标识，整份文件失败时为空串；reason: 跳过原因。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 21:38:00；新增跳过记录，逐条携带标识便于报告列明。
    """

    source: Path
    identifier: str
    reason: str


@dataclass(frozen=True)
class ValidatedBatch:
    """一次批量校验的结果。

    [参数] entries: 通过校验的条目元组；skips: 跳过记录元组。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 21:38:00；新增批量校验结果。
    """

    entries: Tuple[Dict[str, Any], ...]
    skips: Tuple[SkipRecord, ...]


@dataclass
class BatchState:
    """批量校验的累加状态。

    [参数] profile: 档案内容；seen_ids: 已接受标识到来源文件名的登记表；entries: 已接受条目；skips: 跳过记录。
    [返回] 无：本类为可变累加容器。
    最近修改时间：2026-12-13 21:38:00；新增批量校验累加状态。
    """

    profile: Dict[str, Any]
    seen_ids: Dict[str, str] = field(default_factory=dict)
    entries: List[Dict[str, Any]] = field(default_factory=list)
    skips: List[SkipRecord] = field(default_factory=list)
