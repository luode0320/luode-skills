"""目标配置文件的原子写入实现。

本模块只负责把字节安全落盘，不参与合并判定与上限预检。
"""
from __future__ import annotations

import os
from pathlib import Path


def write_atomically(target: Path, payload: bytes) -> None:
    """把内容写入目标文件，使用同目录临时文件加原子替换。

    [参数] target: 目标文件路径；payload: 待写入字节。
    [返回] None：写入成功时无返回，失败时抛出异常。
    最近修改时间：2026-12-13 21:38:00；新增原子写入实现。
    """
    # 1. 临时文件与目标同目录，保证替换在同一文件系统内原子完成。
    temporary = target.with_name(f"{target.name}.tmp{os.getpid()}")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(temporary, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, target)
    except OSError:
        if temporary.exists():
            temporary.unlink()
        raise
