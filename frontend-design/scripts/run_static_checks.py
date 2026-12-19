#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""[用途] 前端静态检查聚合入口：按工作区变更调用十一个支持组件根的静态检查脚本。
[边界] 只负责变更范围判定、脚本调度与退出码汇总，各脚本自身的检查判据不变。
[用法] python scripts/run_static_checks.py --root <仓库根> [--component-root <路径>]
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import component_root  # noqa: E402

DEFAULT_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIRECTORY = Path(__file__).resolve().parent
FRONTEND_PREFIX = "frontend-design/"
GIT_EXECUTABLE = "git"
GIT_STATUS_ARGS = ("-c", "core.quotepath=false", "status", "--porcelain", "--untracked-files=all")
GIT_TIMEOUT_SECONDS = 3
CHILD_TIMEOUT_SECONDS = 5
MAX_CHILD_OUTPUT_CHARS = 300
STATIC_CHECK_SCRIPTS = (
    "check_a11y_wiring.py",
    "check_arco_component_parity.py",
    "check_arco_parity.py",
    "check_component_contracts.py",
    "check_contrast.py",
    "check_demo_style.py",
    "check_form_vocabulary.py",
    "check_merged_claims.py",
    "check_motion_language.py",
    "check_overlay_motion.py",
    "check_state_wiring.py",
)
SKIP_MESSAGE = "FRONTEND_STATIC: SKIP（未触及 frontend-design 目录）"
PASS_TEMPLATE = "FRONTEND_STATIC: PASS（{passed}/{total} 项通过）"
FAIL_TEMPLATE = "FRONTEND_STATIC: FAIL（{failed}/{total} 项未通过）"
INVALID_ROOT_TEMPLATE = "FRONTEND_STATIC: FAIL（{reason}）"
GIT_FAIL_TEMPLATE = "FRONTEND_STATIC: FAIL（读取 git 变更失败：{detail}）"
CHILD_FAIL_LINE = "  - {name}（退出码 {code}）：{detail}"
EMPTY_DETAIL_TEXT = "无输出"


def collect_git_changed_paths(root: Path) -> tuple[list[str], str]:
    """从 git 工作区收集变更路径。

    [参数] root：仓库根目录。
    [返回] (paths, error)：相对路径列表与错误描述，error 为空表示读取成功。
    最近修改时间：2026-12-19 23:45:00；新建聚合入口，按工作区变更决定是否运行静态检查。
    """

    try:
        completed = subprocess.run(
            [GIT_EXECUTABLE, *GIT_STATUS_ARGS],
            cwd=str(root),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=GIT_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as error:
        return [], GIT_FAIL_TEMPLATE.format(detail=error)
    if completed.returncode != 0:
        detail = completed.stderr.decode("utf-8", errors="replace").strip() or str(completed.returncode)
        return [], GIT_FAIL_TEMPLATE.format(detail=detail)
    paths: list[str] = []
    for raw in completed.stdout.decode("utf-8", errors="replace").splitlines():
        if len(raw) < 4:
            continue
        path = raw[3:]
        if " -> " in path:
            path = path.rsplit(" -> ", 1)[1]
        if path.startswith('"') and path.endswith('"'):
            path = path[1:-1].replace('\\"', '"').replace("\\\\", "\\")
        if path and path not in paths:
            paths.append(path)
    return paths, ""


def touches_frontend_design(paths: list[str]) -> bool:
    """判断变更路径中是否存在 frontend-design 目录内的改动。

    [参数] paths：仓库相对路径列表。
    [返回] bool：任一改动落在 frontend-design 前缀下时为 True。
    最近修改时间：2026-12-19 23:45:00；新建变更范围判定。
    """

    return any(path.startswith(FRONTEND_PREFIX) for path in paths)


def run_static_script(script: Path, component_root_path: Path) -> tuple[int, str]:
    """执行单个静态检查脚本并捕获合并输出。

    [参数] script：待执行脚本路径；component_root_path：组件库根目录。
    [返回] (code, output)：退出码与合并后的截断输出。
    最近修改时间：2026-12-19 23:45:00；新建子脚本执行与输出截断。
    """

    environment = os.environ.copy()
    environment.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        completed = subprocess.run(
            [sys.executable, "-B", str(script), component_root.COMPONENT_ROOT_FLAG, str(component_root_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=CHILD_TIMEOUT_SECONDS,
            check=False,
            env=environment,
        )
    except (OSError, subprocess.SubprocessError) as error:
        return 124, str(error)
    output = completed.stdout.decode("utf-8", errors="replace").strip()
    if len(output) > MAX_CHILD_OUTPUT_CHARS:
        output = output[:MAX_CHILD_OUTPUT_CHARS]
    return completed.returncode, output or EMPTY_DETAIL_TEXT


def main(argv: list[str] | None = None) -> int:
    """命令行入口：按工作区变更决定是否运行全部前端静态检查。

    [参数] argv：命令行参数列表，缺省取 sys.argv 去掉脚本名后的部分。
    [返回] int：0 表示跳过或全部通过，1 表示存在未通过项，2 表示组件根或 git 读取失败。
    最近修改时间：2026-12-19 23:45:00；新建聚合入口，接入 Stop 门禁的子检查。
    """

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="前端静态检查聚合入口")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="仓库根目录")
    parser.add_argument(component_root.COMPONENT_ROOT_FLAG, default=None, help="组件库根目录，缺省使用自带组件库")
    parser.add_argument("--changed", action="append", default=None, help="直接指定变更路径，可重复或逗号分隔")
    args = parser.parse_args(argv)

    root = Path(args.root).expanduser().resolve()
    component_path, reason, _ = component_root.resolve_component_root(args.component_root)
    if component_path is None:
        print(INVALID_ROOT_TEMPLATE.format(reason=reason), file=sys.stderr)
        return 2

    if args.changed is None:
        changed, error = collect_git_changed_paths(root)
        if error:
            print(error, file=sys.stderr)
            return 2
    else:
        changed = []
        for item in args.changed:
            changed.extend(part.strip() for part in item.split(",") if part.strip())

    if not touches_frontend_design(changed):
        print(SKIP_MESSAGE)
        return 0

    failed: list[str] = []
    for name in STATIC_CHECK_SCRIPTS:
        code, output = run_static_script(SCRIPTS_DIRECTORY / name, component_path)
        if code != 0:
            failed.append(CHILD_FAIL_LINE.format(name=name, code=code, detail=output))
    if failed:
        print(FAIL_TEMPLATE.format(failed=len(failed), total=len(STATIC_CHECK_SCRIPTS)))
        for line in failed:
            print(line)
        return 1
    print(PASS_TEMPLATE.format(passed=len(STATIC_CHECK_SCRIPTS), total=len(STATIC_CHECK_SCRIPTS)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
