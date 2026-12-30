#!/usr/bin/env python3
"""统一解析知识库根目录，仅支持 Windows 原生与 Linux 原生运行环境。"""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import Path


KB_ROOT_ENV = "KNOWLEDGE_VAULT_ROOT"
KB_ROOT_WINDOWS = Path("D:/谷歌云盘/知识库")
KB_ROOT_LINUX = Path("/usr/local/src/谷歌云盘/知识库")


def default_kb_root(platform_name: str | None = None) -> Path:
    """按运行环境返回默认知识库根目录。

    [参数] platform_name: str | None，省略时取 os.name，供测试注入平台标识。
    [返回] Path：Windows 原生返回 D:/谷歌云盘/知识库，Linux 原生返回 /usr/local/src/谷歌云盘/知识库。
    最近修改时间：2026-12-30 11:53:00；收敛知识库双平台根目录解析。
    """
    name = os.name if platform_name is None else platform_name
    if name == "nt":
        return KB_ROOT_WINDOWS
    return KB_ROOT_LINUX


def resolve_kb_root(
    platform_name: str | None = None,
    environ: Mapping[str, str] | None = None,
) -> Path:
    """按环境变量与运行环境解析知识库根目录。

    [参数] platform_name: str | None，省略时取 os.name；environ: Mapping[str, str] | None，省略时取 os.environ。
    [返回] Path：环境变量显式指定时返回其指向路径，否则按平台返回默认知识库根目录。
    最近修改时间：2026-12-30 11:53:00；新增统一根目录解析入口。
    """
    override = (os.environ if environ is None else environ).get(KB_ROOT_ENV)
    if override:
        return Path(override)
    return default_kb_root(platform_name)
