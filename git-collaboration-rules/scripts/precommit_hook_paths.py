"""git hook 生效目录、路径与安装状态解析。

从 `install_precommit_hook.py` 拆出，使安装器只保留安装 / 卸载 / 状态 / 命令行入口。

解析顺序：`core.hooksPath` 优先，未设置时用 `git rev-parse --git-path hooks`；
两者都拿不到时退回 `.git/hooks`，兼容 `.git` 为目录的普通仓库。
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from precommit_hook_templates import MARKER


def _git_output(root: Path, command: list[str]) -> str:
    """执行 git 命令并返回去空白的标准输出。

    [参数] root: 仓库根目录；command: git 命令参数。
    [返回] str: 标准输出文本；命令失败或无输出时返回空串。
    最近修改时间：2026-12-13 22:40:00；新增 git 输出读取原语。
    """

    # 1. 只取标准输出，git 自身在未配置项时返回非零退出码属正常情况。
    result = subprocess.run(
        command,
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout.strip()


def hooks_dir(root: Path) -> Path:
    """解析实际生效的 hooks 目录。

    [参数] root: 仓库根目录。
    [返回] Path: 生效的 hooks 目录。
    最近修改时间：2026-12-13 19:40:00；新增 hooks 目录解析。
    """

    # 1. core.hooksPath 优先；未设置时用 git 解析真实 hooks 目录，
    #    兼容 .git 为文件的 worktree 形态（此时 .git/hooks 并不存在）。
    configured = _git_output(root, ["git", "config", "--get", "core.hooksPath"])
    if configured:
        candidate = Path(configured)
        return candidate if candidate.is_absolute() else root / candidate
    resolved = _git_output(root, ["git", "rev-parse", "--git-path", "hooks"])
    if resolved:
        candidate = Path(resolved)
        return candidate if candidate.is_absolute() else root / candidate
    return root / ".git" / "hooks"


def hook_path(root: Path, name: str) -> Path:
    """返回指定 hook 的绝对路径。

    [参数] root: 仓库根目录；name: hook 文件名。
    [返回] Path: hook 文件绝对路径。
    最近修改时间：2026-12-13 19:40:00；新增 hook 路径解析。
    """

    # 1. 统一按生效 hooks 目录拼接。
    return hooks_dir(root) / name


def is_installed(root: Path, name: str) -> bool:
    """判断指定 hook 是否已由本脚本安装。

    [参数] root: 仓库根目录；name: hook 文件名。
    [返回] bool: hook 文件存在且带本脚本标记时为 True。
    最近修改时间：2026-12-13 19:40:00；新增安装状态判定。
    """

    # 1. 只认带标记的文件，避免把用户自建钩子误判为已安装。
    path = hook_path(root, name)
    if not path.is_file():
        return False
    try:
        return MARKER in path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False


__all__ = ["hook_path", "hooks_dir", "is_installed"]
