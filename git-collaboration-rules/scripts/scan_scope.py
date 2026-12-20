"""增量改动文件枚举与跳过口径。

硬编码检查按「本轮工作树改动过的文件」判定增量；
本模块统一维护枚举与跳过规则，供增量门禁共用，避免同一仓库出现多套扫描口径。

本模块只负责枚举与跳过，不做规则判定；判定口径仍归各自 Owner。
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

SKIP_DIR_MARKERS = (
    "__skillhub",
    ".system",
    "node_modules",
    ".git",
    ".legacy-primary-runtime-doc",
)

# 测试资产口径：测试目录与测试文件命名，其中的断言样本（中文业务串、夹具串）
# 不是生产业务枚举。共享这一份判定，避免各门禁口径漂移。
TEST_ASSET_PATTERN = re.compile(
    r"(^|/)(test|tests|__tests__)(/|$)|(_test|\.test|\.spec|_spec)\.[a-z0-9]+$"
)

# 业务源码后缀口径：与注释头、硬编码等增量门禁的源码集合保持一致，
# 供需要区分「业务代码」与「测试资产」的检查共用，避免各自维护一份后缀清单。
CODE_SOURCE_SUFFIXES = frozenset(
    {".py", ".go", ".js", ".ts", ".tsx", ".jsx", ".vue", ".java"}
)


def is_test_asset(relative: str) -> bool:
    """判断仓库相对路径是否属于测试资产。

    [参数] relative: 仓库相对路径（posix 风格）。
    [返回] bool: 命中测试目录或测试文件命名时为 True。
    最近修改时间：2026-12-14 11:20:00；抽出共享测试资产判定，供增量门禁统一使用。
    """

    # 1. 只看路径形态：测试目录、测试文件命名两类。
    return bool(TEST_ASSET_PATTERN.search(relative))


def is_code_source(relative: str) -> bool:
    """判断仓库相对路径是否属于业务源码文件。

    [参数] relative: 仓库相对路径（posix 风格）。
    [返回] bool: 后缀属于业务源码集合时为 True。
    最近修改时间：2026-12-20 16:40:00；新增共享业务源码判定，供测试伴随提示门禁复用。
    """

    # 1. 只按后缀判定；测试资产与跳过目录由调用方另行判定，保持单一职责。
    return Path(relative).suffix.lower() in CODE_SOURCE_SUFFIXES


def should_skip(path: Path, root: Path) -> bool:
    """判断目标文件是否属于不参与扫描的范围。

    [参数] path: 待判断文件；root: 仓库根目录。
    [返回] bool: 命中第三方种子、系统目录或本机残留目录时为 True。
    最近修改时间：2026-12-13 17:30:00；新增共享扫描跳过口径。
    """

    # 1. 只按仓库相对路径判定，仓库外路径返回 True 由调用方拒绝。
    try:
        rel = path.relative_to(root).as_posix()
    except ValueError:
        return True
    return any(marker in rel for marker in SKIP_DIR_MARKERS)


def changed_files(root: Path) -> list[Path]:
    """列出本轮工作树中改动过的文件。

    [参数] root: 仓库根目录。
    [返回] list[Path]：存在的改动文件列表，含未跟踪目录下的新增文件。
    最近修改时间：2026-12-13 17:30:00；新增共享增量枚举。
    """

    # 1. 读取 porcelain 状态，未跟踪目录需要展开成实际文件。
    result = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=normal"],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    files: list[Path] = []
    for line in result.stdout.splitlines():
        rel = line[3:].strip().strip(chr(34))
        if not rel:
            continue
        candidate = root / rel.rstrip("/")
        if candidate.is_dir():
            files.extend(item for item in candidate.rglob("*") if item.is_file())
        elif candidate.is_file():
            files.append(candidate)
    return [item for item in files if item.is_file()]


__all__ = [
    "CODE_SOURCE_SUFFIXES",
    "SKIP_DIR_MARKERS",
    "changed_files",
    "is_code_source",
    "is_test_asset",
    "should_skip",
]
