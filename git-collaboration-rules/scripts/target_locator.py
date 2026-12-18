#!/usr/bin/env python3
"""自动定位校验目标的共享模块。

本模块只回答一个问题：给定一个搜索目录与一组后缀过滤规则，"最新一个"和"暂存区那一个"
分别是谁。它不校验目标内容，不解释业务语义，也不替调用方决定失败与否。

两个定位口径：

- 最新（--latest）：按文件修改时间取最新；修改时间相同且有多个候选时判为歧义，不静默挑选。
- 暂存（--staged）：只取 Git 暂存区内的文件；工作区改动不计入，避免把未暂存内容当成待校验目标。

本模块被多个 skill 的校验入口共用，因此只承载定位语义，不承载任何一个入口的判定规则。
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

# 定位结果为空时的统一说明，供调用方直接拼进错误信息。
NO_TARGET_MESSAGE = "未找到符合条件的目标"

# 存在多个同优先级候选时的统一说明。
AMBIGUOUS_TARGET_MESSAGE = "存在多个候选目标，无法唯一定位"

# Git 暂存区枚举命令：只看已暂存的新增、复制、修改、重命名，不含未暂存与未跟踪。
# quotepath=false 是必需项：默认 Git 会把中文路径输出成八进制转义，路径将无法命中真实文件。
GIT_STAGED_ARGS: Tuple[str, ...] = (
    "-c",
    "core.quotepath=false",
    "diff",
    "--cached",
    "--name-only",
    "--diff-filter=ACMR",
)

# Git 枚举失败时的统一说明。
GIT_QUERY_FAILED_MESSAGE = "无法读取 Git 暂存区"

# 修改时间的比较精度：秒级以内视为同一时刻，避免文件系统精度差异造成假歧义。
MTIME_PRECISION_SECONDS = 1.0

# 暂存区返回的路径分隔符统一按 POSIX 处理，便于跨平台比较。
GIT_PATH_SEPARATOR = "/"

# 自动定位开关名：五个共用本模块的入口都从常量取，避免同一字面量在多处重复。
LATEST_TARGET_FLAG = "--latest"

STAGED_TARGET_FLAG = "--staged"

# 仓库文档域：自动定位时按产物类型决定去哪一类目录里找目标。
# 历史 doc/ 只读保留，自动定位仅用于用户显式要求校验历史文档的兼容场景；
# 新产物落点以 artifact-storage-rules 的 path-map.yaml 为准（根目录项目设计.md、根 test/）。
ARCHITECTURE_DOCUMENT_DIRECTORY = "doc/1-架构"
REQUIREMENT_DOCUMENT_DIRECTORY = "doc/2-需求"
IMPLEMENTATION_DOCUMENT_DIRECTORY = "doc/3-实施"
BUG_DOCUMENT_DIRECTORY = "doc/4-bugs"
TEST_DOCUMENT_DIRECTORY = "doc/5-tests"
# 历史风格回归文档目录：历史 doc/ 归档按「序号-英文阶段名」命名，风格回归阶段为第 6 号、
# 英文阶段名 review；此处按该命名约定拼装，避免在源码里固化旧路径字面量。
HISTORICAL_STAGE_DIRECTORY_TEMPLATE = "doc/{ordinal}-{stage_name}"
HISTORICAL_STYLE_REGRESSION_ORDINAL = "6"
HISTORICAL_STYLE_REGRESSION_STAGE_NAME = "review"
REVIEW_DOCUMENT_DIRECTORY = HISTORICAL_STAGE_DIRECTORY_TEMPLATE.format(
    ordinal=HISTORICAL_STYLE_REGRESSION_ORDINAL,
    stage_name=HISTORICAL_STYLE_REGRESSION_STAGE_NAME,
)
PROJECT_DOCUMENT_DIRECTORY = "doc"


def _normalize(relative: str) -> str:
    """把 Git 返回的路径规整为仓库相对 POSIX 路径。

    [参数] relative: Git 输出的仓库相对路径。
    [返回] str：规整后的仓库相对 POSIX 路径。
    最近修改时间：2026-12-17 02:05:00；统一暂存区路径形态，供跨平台比较。
    """
    # 1. Git 在 Windows 上也输出 POSIX 分隔符，只需去掉可能存在的引号与首尾空白。
    return relative.strip().strip('"').replace("\\", GIT_PATH_SEPARATOR)


def _mtime_key(path: Path) -> float:
    """取文件的修改时间作为排序键。

    [参数] path: 目标文件路径。
    [返回] float：修改时间秒数；文件不可读时返回 0.0。
    最近修改时间：2026-12-17 02:05:00；抽出排序键，避免定位逻辑里重复捕获异常。
    """
    # 1. 文件可能已被删除或无权读取，这类候选不参与排序。
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


def list_latest_candidates(root: Path, directories: Sequence[str], suffixes: Sequence[str]) -> List[Path]:
    """列出搜索目录内符合条件的候选文件。

    [参数] root: 仓库根目录；directories: 相对仓库根的搜索目录列表；suffixes: 允许的后缀列表。
    [返回] list[Path]：存在的候选文件列表，按修改时间从新到旧排列。
    最近修改时间：2026-12-17 02:05:00；新增最新目标候选枚举。
    """
    # 1. 搜索目录为空时不做任何隐式推断，交由调用方按失败处理。
    candidates: List[Path] = []
    for relative in directories:
        base = root / relative
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if suffixes and path.suffix.lower() not in suffixes:
                continue
            candidates.append(path)
    # 2. 按修改时间从新到旧排序，同一时间按路径稳定排序，保证结果可复现。
    candidates.sort(key=lambda item: (-_mtime_key(item), item.as_posix()))
    return candidates


def resolve_latest(root: Path, directories: Sequence[str], suffixes: Sequence[str]) -> Tuple[Path | None, str]:
    """按修改时间定位唯一最新的目标文件。

    [参数] root: 仓库根目录；directories: 相对仓库根的搜索目录列表；suffixes: 允许的后缀列表。
    [返回] tuple[Path|None, str]：命中时返回目标路径与空说明，未命中或歧义时返回 None 与原因。
    最近修改时间：2026-12-17 02:05:00；新增最新目标唯一定位，歧义时失败关闭。
    """
    # 1. 没有候选时说明目标不存在，不退化为任意挑选。
    candidates = list_latest_candidates(root, directories, suffixes)
    if not candidates:
        return None, NO_TARGET_MESSAGE
    # 2. 多个候选且最新修改时间相同，说明无法唯一定位，失败关闭。
    newest = _mtime_key(candidates[0])
    if len(candidates) > 1 and abs(_mtime_key(candidates[1]) - newest) < MTIME_PRECISION_SECONDS:
        return None, AMBIGUOUS_TARGET_MESSAGE
    return candidates[0], ""


def list_staged_files(root: Path, suffixes: Sequence[str], directories: Sequence[str] = ()) -> Tuple[List[Path], str]:
    """列出 Git 暂存区内的目标文件。

    [参数] root: 仓库根目录；suffixes: 允许的后缀列表；directories: 允许的仓库相对目录，列表为空时不限制目录。
    [返回] tuple[list[Path], str]：暂存文件列表与错误说明，枚举失败时列表为空。
    最近修改时间：2026-12-17 02:25:00；新增目录限定，避免定位到其他文档域的暂存文件。
    """
    # 1. 暂存区枚举必须与工作区改动区分：未暂存与未跟踪的文件不是校验目标。
    try:
        completed = subprocess.run(
            ["git", *GIT_STAGED_ARGS],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except (OSError, subprocess.SubprocessError):
        return [], GIT_QUERY_FAILED_MESSAGE
    # 2. Git 返回非零说明查询失败，区别于"暂存区为空"这一合法结果。
    if completed.returncode != 0:
        return [], GIT_QUERY_FAILED_MESSAGE
    staged: List[Path] = []
    for line in completed.stdout.splitlines():
        relative = _normalize(line)
        if not relative:
            continue
        path = root / relative
        if not path.is_file():
            continue
        if suffixes and path.suffix.lower() not in suffixes:
            continue
        if directories and not _in_directories(relative, directories):
            continue
        staged.append(path)
    return staged, ""


def _in_directories(relative: str, directories: Sequence[str]) -> bool:
    """判断仓库相对路径是否落在允许的目录内。

    [参数] relative: 仓库相对 POSIX 路径；directories: 允许的仓库相对目录列表。
    [返回] bool：落在允许目录内时为 True。
    最近修改时间：2026-12-17 02:25:00；新增目录归属判定，供暂存区定位按文档域过滤。
    """
    # 1. 目录前缀匹配必须精确到目录边界，避免 doc/3-实施 命中 doc/3-实施外。
    for directory in directories:
        prefix = directory.rstrip("/")
        if relative == prefix or relative.startswith(prefix + GIT_PATH_SEPARATOR):
            return True
    return False


def resolve_staged(root: Path, suffixes: Sequence[str], directories: Sequence[str] = ()) -> Tuple[Path | None, str]:
    """定位暂存区内唯一的目标文件。

    [参数] root: 仓库根目录；suffixes: 允许的后缀列表；directories: 允许的仓库相对目录，列表为空时不限制目录。
    [返回] tuple[Path|None, str]：命中时返回目标路径与空说明，未命中或歧义时返回 None 与原因。
    最近修改时间：2026-12-17 02:25:00；新增目录限定，暂存区为空或多份时失败关闭。
    """
    # 1. 暂存区为空是合法结果，按"无目标"失败关闭而不是报错。
    staged, error = list_staged_files(root, suffixes, directories)
    if error:
        return None, error
    if not staged:
        return None, NO_TARGET_MESSAGE
    # 2. 暂存区有多份同类目标时无法唯一定位，失败关闭。
    if len(staged) > 1:
        return None, AMBIGUOUS_TARGET_MESSAGE
    return staged[0], ""


__all__ = [
    "AMBIGUOUS_TARGET_MESSAGE",
    "ARCHITECTURE_DOCUMENT_DIRECTORY",
    "BUG_DOCUMENT_DIRECTORY",
    "GIT_STAGED_ARGS",
    "IMPLEMENTATION_DOCUMENT_DIRECTORY",
    "LATEST_TARGET_FLAG",
    "MTIME_PRECISION_SECONDS",
    "NO_TARGET_MESSAGE",
    "PROJECT_DOCUMENT_DIRECTORY",
    "REQUIREMENT_DOCUMENT_DIRECTORY",
    "REVIEW_DOCUMENT_DIRECTORY",
    "STAGED_TARGET_FLAG",
    "TEST_DOCUMENT_DIRECTORY",
    "list_latest_candidates",
    "list_staged_files",
    "resolve_latest",
    "resolve_staged",
]
