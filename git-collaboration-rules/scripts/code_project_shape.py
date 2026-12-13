"""仓库代码项目形态判定。

落点门禁 `package-structure-rules/scripts/placement_catalog.py check` 在 strict 策略下
要求显式声明项目类型与源码语言。本仓库是 skill 规则资产仓库，没有业务项目形态，
直接对全仓扫描会产生大量与业务无关的落点噪音。因此先判定「本仓库是否为代码项目」，
不是则把落点检查标记为不适用，而不是阻断提交。

本模块只做形态判定，不复制 Catalog 的落点判据；落点判据仍由 `package-structure-rules` 拥有。
"""
from __future__ import annotations

import json
from pathlib import Path

GO_MARKER = "go.mod"
PYTHON_MARKERS = ("pyproject.toml", "setup.py")
NODE_MARKERS = ("tsconfig.json",)
PACKAGE_MARKER = "package.json"


def has_node_build_script(root: Path) -> bool:
    """判断 package.json 是否声明了 build 脚本。

    [参数] root: 仓库根目录。
    [返回] bool: 存在可解析且声明 build 脚本的 package.json 时为 True。
    最近修改时间：2026-12-13 16:40:00；新增 Node 代码项目形态判定。
    """

    # 1. 只认可解析的 build 脚本，避免把无构建入口的纯文档仓库误判为代码项目。
    path = root / PACKAGE_MARKER
    if not path.is_file():
        return False
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    scripts = document.get("scripts")
    return isinstance(scripts, dict) and bool(scripts.get("build"))


def detect_code_project(root: Path) -> dict | None:
    """按仓库根构建标记判定代码项目形态与落点检查参数。

    [参数] root: 仓库根目录。
    [返回] dict|None: 含 project_kind 与 language 的参数；非代码项目返回 None。
    最近修改时间：2026-12-13 16:40:00；新增代码项目形态判定入口。
    """

    # 1. 逐个构建标记收集源码语言，与编译闸门共用同一套仓库根标记口径。
    languages: list[str] = []
    if (root / GO_MARKER).is_file():
        languages.append("go")
    if any((root / marker).is_file() for marker in PYTHON_MARKERS):
        languages.append("python")
    if any((root / marker).is_file() for marker in NODE_MARKERS) or has_node_build_script(root):
        languages.append("node")
    if not languages:
        return None

    # 2. 多语言共存按 fullstack 判定，单语言按后端或前端归类。
    unique = list(dict.fromkeys(languages))
    if len(unique) > 1:
        return {"project_kind": "fullstack", "language": None}
    if unique[0] == "node":
        return {"project_kind": "frontend", "language": None}
    return {"project_kind": "backend", "language": unique[0]}


def micro_function_applicable(root: Path) -> str | None:
    """判断微函数门禁在本仓库是否适用。

    [参数] root: 仓库根目录。
    [返回] str|None: 不适用原因；适用时返回 None。
    最近修改时间：2026-12-13 23:40:00；新增微函数门禁适用范围判定。
    """

    # 1. 微函数门禁的机器检查只覆盖 Go，且需要 go.mod 才能确定模块与构建范围。
    if not (root / GO_MARKER).is_file():
        return "仓库无 go.mod，微函数门禁的 Go 符号分析不适用"
    # 2. 存在 Go 模块但没有业务目录时同样不适用，避免把「无业务」误判成违规。
    business_root = root / "internal"
    if not business_root.is_dir():
        return "仓库无 internal 业务目录，微函数门禁无扫描范围"
    return None


__all__ = ["detect_code_project", "has_node_build_script", "micro_function_applicable"]
