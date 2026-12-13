"""装载同步的输入输出契约。

本模块只承载同步请求与同步结果的结构定义，不执行任何读写动作。
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
sys.dont_write_bytecode = True

from spec_context import SkipRecord  # noqa: E402

WHOLE_FILE_LABEL = "整份文件"


@dataclass(frozen=True)
class SyncRequest:
    """一次同步的输入参数。

    [参数] spec_paths: 声明文件路径序列；profile_path: 档案文件路径；scope: 目标作用域；workspace: 项目根目录；apply: 是否真正写入。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 21:58:00；声明入口改为承载多份声明路径。
    """

    spec_paths: Tuple[Path, ...]
    profile_path: Path
    scope: str
    workspace: Path
    apply: bool = False


@dataclass(frozen=True)
class SyncOutcome:
    """一次同步的结果快照。

    [参数] target: 目标配置文件路径；before_count: 合并前处理器数量；after_count: 合并后处理器数量；payload: 待写入字节；changed: 字节是否与目标不同；written: 是否已写盘；skips: 被跳过声明的记录。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-13 21:58:00；新增跳过记录字段。
    """

    target: Path
    before_count: int
    after_count: int
    payload: bytes
    changed: bool
    written: bool
    skips: Tuple[SkipRecord, ...] = ()
