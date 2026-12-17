#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""[用途] 组件根解析：把「校验哪个组件库」收敛成单一入口，十一个静态检查脚本共用同一套解析与失败语义。
[边界] 只解析组件根路径，不校验组件内容，也不判断实现质量；各脚本的业务判据仍归各脚本自己。
[用法] python scripts/component_root.py --component-root <路径>；不传参数时回落到本 skill 自带的 component-library。
最近修改时间：2026-12-17 06:10:00；新建：抽出共享组件根解析，供十一个静态入口统一指向外部组件库。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# 本 skill 自带组件库的相对落点：外部组件根缺省时的回退目标。
DEFAULT_COMPONENT_LIBRARY_RELATIVE = "component-library"

# 组件根必须具备的目录结构：缺 src 即说明指向的不是一个组件库根。
REQUIRED_COMPONENT_SUBDIRECTORY = "src"

# 参数名与帮助文案：十一个入口共用同一写法，避免各脚本各写一份。
COMPONENT_ROOT_FLAG = "--component-root"

# 解析失败时的统一说明。
INVALID_COMPONENT_ROOT_MESSAGE = "组件根不可用：路径不存在或缺少 src 目录"

# 外部组件根的规模下限：外部库规模不可预知，只要求确实扫到了文件。
EXTERNAL_ROOT_MIN_COMPONENTS = 1


def default_component_root() -> Path:
    """返回本 skill 自带组件库根目录。

    [参数] 无。
    [返回] Path：component-library 目录的绝对路径。
    最近修改时间：2026-12-17 06:10:00；新建：缺省组件根的单一真源。
    """
    return Path(__file__).resolve().parent.parent / DEFAULT_COMPONENT_LIBRARY_RELATIVE


def resolve_component_root(raw: str | None) -> tuple[Path | None, str, bool]:
    """把命令行给定的组件根解析成可用的绝对路径。

    [参数] raw: 命令行传入的组件根路径；None 表示使用缺省组件库。
    [返回] tuple[Path|None, str, bool]：命中时返回路径、空说明与「是否缺省根」标记，非法时返回 None 与原因。
    最近修改时间：2026-12-17 06:10:00；新建：组件根解析与失败关闭语义。
    """
    # 1. 未指定时回落到自带组件库，保证旧调用方式不变。
    is_default = raw is None
    path = default_component_root() if is_default else Path(raw).expanduser().resolve()
    # 2. 组件根必须真实存在且带 src，否则无法判定这是不是一个组件库。
    if not path.is_dir() or not (path / REQUIRED_COMPONENT_SUBDIRECTORY).is_dir():
        return None, INVALID_COMPONENT_ROOT_MESSAGE, is_default
    return path, "", is_default


def parse_component_root(argv: list[str]) -> tuple[Path | None, str, bool]:
    """从命令行参数中解析组件根。

    [参数] argv: 命令行参数列表。
    [返回] tuple[Path|None, str, bool]：命中时返回路径、空说明与「是否缺省根」标记，非法时返回 None 与原因。
    最近修改时间：2026-12-17 06:10:00；新建：统一的参数解析入口。
    """
    # 1. 只认 --component-root 一个参数，其余参数交回调用方自己处理。
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument(COMPONENT_ROOT_FLAG, default=None)
    known, _ = parser.parse_known_args(argv)
    return resolve_component_root(known.component_root)


def minimum_component_count(is_default_root: bool, default_minimum: int) -> int:
    """给出当前组件根对应的规模下限。

    [参数] is_default_root: 是否使用缺省自带组件库；default_minimum: 缺省自带库的规模基线。
    [返回] int：扫到的组件少于该值即判发现逻辑异常。
    最近修改时间：2026-12-17 06:40:00；新建：外部组件根规模不可预知，只按下限校验。
    """
    # 1. 缺省自带库沿用各入口原有基线，外部库按最小下限校验。
    return default_minimum if is_default_root else EXTERNAL_ROOT_MIN_COMPONENTS


def main(argv: list[str]) -> int:
    """输出解析出的组件根路径。

    [参数] argv: 命令行参数列表。
    [返回] int：解析成功返回 0，组件根非法返回 2。
    最近修改时间：2026-12-17 06:10:00；新建：命令行自检入口。
    """
    # 1. 组件根非法时按参数错误处理，与各入口的失败关闭退出码一致。
    path, reason, _ = parse_component_root(argv)
    if path is None:
        print(reason)
        return 2
    print(f"COMPONENT_ROOT: {path.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
