#!/usr/bin/env python3
"""组件定位：把组件名或点号路径解析为组件库内的实现文件。

[用途] parity 守卫与 merged 声明守卫都要跨六层找实现，定位口径必须唯一；
       各写一份会在层集合变化时静默分叉，故抽出为同目录共享模块（先例见 fidelity_upstream.py）。
[边界] 只做名字到路径的解析，不读内容、不判断实现质量。
最近修改时间：2026-12-10 14:05:00；新建：从 check_arco_component_parity 抽出共享定位。
"""
from __future__ import annotations

from pathlib import Path

# 组件层目录：顺序即查找优先级，顶层 src/components 根下的组件先于各层命中。
LAYERS = ("ui", "business", "workspace", "extend", "charts", "layout")


def locate(name: str, lib: Path) -> Path | None:
    """按组件名或点号路径定位实现文件。

    [参数] name 组件名（PascalCase）或点号路径（如 composables/appearance.ts）, lib 组件库根目录
    [返回] 命中的实现文件路径；顶层与六层均不存在时返回 None
    最近修改时间：2026-12-10 14:05:00；新建：统一跨层定位口径。
    """
    if "." in name:
        candidate = lib / "src" / name
        return candidate if candidate.exists() else None
    roots = [lib / "src" / "components"] + [lib / "src" / "components" / layer for layer in LAYERS]
    for root in roots:
        candidate = root / f"{name}.vue"
        if candidate.exists():
            return candidate
    return None
