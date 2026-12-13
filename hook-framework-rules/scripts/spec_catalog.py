"""中立声明目录的发现与排序。

目录内以固定后缀结尾的文件视为声明，其余文件忽略；发现结果按文件名排序，
保证同一目录在不同机器与不同枚举顺序下得到相同的装载次序。
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Tuple

SCRIPTS_DIR = Path(__file__).resolve().parent
ADAPTER_DIR = SCRIPTS_DIR / "adapters"
for _module_dir in (SCRIPTS_DIR, ADAPTER_DIR):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

from validate_hook_spec import SpecError  # noqa: E402

SPEC_SUFFIX = ".hook.json"


def discover_specs(directory: Path) -> Tuple[Path, ...]:
    """发现目录内的全部声明文件并按文件名排序。

    [参数] directory: 声明目录路径。
    [返回] tuple[Path]：按文件名排序的声明文件路径。
    最近修改时间：2026-12-13 21:35:00；新增声明目录发现。
    """
    # 1. 目录不可用时立即报错，避免把「没有声明」误判成「装载成功」。
    if not directory.is_dir():
        raise SpecError(f"声明目录不存在或不是目录：{directory}")
    # 2. 只认固定后缀，按文件名排序，保证重复执行得到相同装载次序。
    paths = sorted(
        (path for path in directory.iterdir() if path.is_file() and path.name.endswith(SPEC_SUFFIX)),
        key=lambda path: path.name,
    )
    if not paths:
        raise SpecError(f"声明目录内没有声明文件：{directory}")
    return tuple(paths)
