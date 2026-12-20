#!/usr/bin/env python3
"""提示级子门禁：本轮有业务源码改动但未新增或修改任何测试文件时给出提示。

本脚本只做路径级判定，不执行测试也不评价改动质量；结论恒为提示级，
不参与阻断，避免误伤纯重构、配置调整或文档为主的改动。

源码与测试资产口径统一取自 `scan_scope`：业务源码按后缀判定，
测试资产按目录与文件命名判定，与注释头、硬编码门禁共用同一份口径。

用法：
    python git-collaboration-rules/scripts/check_test_companion.py --root . --diff-only

退出码：0 无需提示；1 需要提示（提示级，不阻断）；2 参数或范围异常。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
sys.dont_write_bytecode = True

from scan_scope import changed_files, is_code_source, is_test_asset, should_skip  # noqa: E402

VERDICT_HINT = "TEST-COMPANION: HINT"

VERDICT_PASS = "TEST-COMPANION: PASS"

# 提示里最多列出的源码文件数，避免报告过长淹没其它子门禁输出。
HINT_FILE_LIMIT = 10


def classify(root: Path, paths: list[Path]) -> tuple[list[str], list[str]]:
    """按共享口径把改动文件分成业务源码与测试资产两组。

    [参数] root: 仓库根目录；paths: 本轮改动文件列表。
    [返回] tuple: 业务源码相对路径列表与测试资产相对路径列表。
    最近修改时间：2026-12-20 16:45:00；新增改动文件分组原语，供提示级门禁使用。
    """

    # 1. 跳过目录与测试资产先排除，剩余后缀命中源码集合的才算业务源码。
    sources: list[str] = []
    tests: list[str] = []
    for path in paths:
        if should_skip(path, root):
            continue
        relative = path.relative_to(root).as_posix()
        if is_test_asset(relative):
            tests.append(relative)
        elif is_code_source(relative):
            sources.append(relative)
    return sources, tests


def main() -> int:
    """解析命令行参数并输出提示级结论。

    [参数] 无：全部参数来自命令行。
    [返回] int: 无需提示返回 0，需要提示返回 1。
    最近修改时间：2026-12-20 16:45:00；新增提示级子门禁入口。
    """

    parser = argparse.ArgumentParser(description="提示级子门禁：检查业务源码改动是否伴随测试文件改动")
    parser.add_argument("--root", default=".")
    parser.add_argument("--diff-only", action="store_true", default=True)
    args = parser.parse_args()

    root = Path(args.root).resolve()
    sources, tests = classify(root, changed_files(root))
    # 1. 无业务源码改动时不提示，文档与纯测试改动不触发。
    if not sources:
        print(f"{VERDICT_PASS}：本轮改动不含业务源码文件")
        return 0
    # 2. 已同时改动测试资产时视为满足伴随要求，直接放行。
    if tests:
        print(f"{VERDICT_PASS}：业务源码 {len(sources)} 个，测试资产 {len(tests)} 个")
        return 0
    # 3. 只改业务源码未动测试资产时给出提示级结论，退出码 1 由聚合器映射为提示。
    print(f"{VERDICT_HINT}：本轮修改业务源码 {len(sources)} 个，但未新增或修改任何测试文件")
    for item in sources[:HINT_FILE_LIMIT]:
        print(f"  - {item}")
    if len(sources) > HINT_FILE_LIMIT:
        print(f"  ... 另有 {len(sources) - HINT_FILE_LIMIT} 个文件未列出")
    print("提示级结论：纯重构、配置或文档改动可忽略；功能改动请补单元测试，并在收口结论写明测试文件与真实运行结果。")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
