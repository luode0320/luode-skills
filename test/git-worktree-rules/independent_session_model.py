"""独立会话承载 worktree 的判定模型，供契约测试复用。

最近修改时间：2026-12-14 18:10:00，新增规则 7 的承载方式判定模型。
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass


_MSYS_ROOT_PATTERN = re.compile(r"^/([a-zA-Z])(/.*)?$")


def _normalize_path(value: str) -> str:
    """规范化路径用于等值比较。

    [参数] value 为待规范化的路径字符串。
    [返回] str：统一分隔符、去掉尾部分隔符的路径；Windows 下额外转小写。
    最近修改时间：2026-12-14 17:05:00，改为按平台判定大小写，避免 POSIX 大小写敏感目录被误判为同一目录。
    """
    if not value:
        return ""
    normalized = value.strip().replace("\\", "/")
    normalized = re.sub(r"/+$", "", normalized)
    # 只在大小写不敏感的系统上折叠大小写；POSIX 上 WorkDir 与 workdir 是两个目录。
    return normalized.lower() if os.name == "nt" else normalized


def _expand_msys_path(value: str) -> str:
    """把 MSYS 逻辑路径展开成 Windows 路径。

    [参数] value 为待展开的路径字符串。
    [返回] str：展开后的 Windows 路径；不构成 MSYS 盘符映射或目标不存在时原样返回。
    最近修改时间：2026-12-14 18:00:00，新增 MSYS 逻辑路径展开，应对 /g/... 这类写法。
    """
    if os.name != "nt":
        return value
    match = _MSYS_ROOT_PATTERN.match(value.strip())
    if not match:
        return value
    candidate = f"{match.group(1).upper()}:{match.group(2) or '/'}"
    # 展开结果必须真实存在，否则说明不是盘符映射，保留原值避免臆造路径。
    return candidate if os.path.exists(candidate) else value


def _resolve_identity(value: str) -> str:
    """解析路径的物理身份，用于跨形态比较同一目录。

    [参数] value 为待解析的路径字符串。
    [返回] str：解析后的物理路径；路径不存在时退回规范化字符串。
    最近修改时间：2026-12-14 18:00:00，补 MSYS 逻辑路径展开后再解析物理身份。
    """
    normalized = _normalize_path(value)
    if not normalized:
        return ""
    expanded = _expand_msys_path(value)
    try:
        resolved = os.path.realpath(os.path.abspath(expanded))
    except (OSError, ValueError):
        return normalized
    return _normalize_path(resolved)


@dataclass(frozen=True)
class SessionBinding:
    """一个会话与 worktree 的绑定关系观测。

    字段：session_workspace 为会话的工作目录；session_git_root 为会话的 Git 根目录
    （取 `git rev-parse --show-toplevel` 的输出，即该会话检出的工作树根目录）；
    worktree_path 为目标 worktree 绝对路径；worktree_branch 为目标 worktree 分支名；
    actual_branch 为会话当前所在分支。
    最近修改时间：2026-12-14 18:10:00，新增绑定观测模型。
    """

    session_workspace: str = ""
    session_git_root: str = ""
    worktree_path: str = ""
    worktree_branch: str = ""
    actual_branch: str = ""


@dataclass(frozen=True)
class BindingVerdict:
    """独立会话承载的核对结论。

    字段：bound 表示会话是否真正绑定到该 worktree；isolated 表示会话层面是否隔离；
    reason 为判定依据说明。
    最近修改时间：2026-12-14 18:10:00，新增承载核对结论模型。
    """

    bound: bool = False
    isolated: bool = False
    reason: str = ""


def verify_session_binding(obs: SessionBinding) -> BindingVerdict:
    """判定会话是否真正绑定到目标 worktree。

    [参数] obs 为绑定关系观测，含会话工作目录、Git 根目录、worktree 路径与分支。
    [返回] BindingVerdict：是否绑定、是否隔离与判定依据。
    最近修改时间：2026-12-14 18:00:00，路径比较改用物理身份并补缺失观测值的拒绝判定。
    """
    # 0. 观测值缺失时不能判为已绑定：空路径会与空路径相等，等于默认放行。
    if not _normalize_path(obs.session_workspace) or not _normalize_path(
        obs.worktree_path
    ):
        return BindingVerdict(
            bound=False,
            isolated=False,
            reason="会话工作目录或目标 worktree 路径缺失，无法核对绑定",
        )
    # 1. 会话工作目录必须就是目标 worktree 路径，否则只是用路径参数访问，不是切换。
    #    比较物理身份而非字符串：同一目录可能有映射盘符、junction、MSYS 逻辑形态等多种写法。
    if _resolve_identity(obs.session_workspace) != _resolve_identity(obs.worktree_path):
        return BindingVerdict(
            bound=False,
            isolated=False,
            reason="会话工作目录不是目标 worktree，只是以路径参数访问",
        )
    # 2. 会话的 Git 检出根目录必须也是该 worktree。实测：链接 worktree 内
    #    `git rev-parse --show-toplevel` 输出 worktree 自身路径，普通检出输出主仓库路径。
    if _resolve_identity(obs.session_git_root) != _resolve_identity(obs.worktree_path):
        return BindingVerdict(
            bound=False,
            isolated=False,
            reason="会话 Git 检出根目录仍是主工作区，会话层面未隔离",
        )
    # 3. 分支必须落在目标 worktree 分支上，否则任务会写错分支。
    if obs.actual_branch != obs.worktree_branch:
        return BindingVerdict(
            bound=False,
            isolated=True,
            reason="会话分支与目标 worktree 分支不一致",
        )
    return BindingVerdict(
        bound=True,
        isolated=True,
        reason="会话工作目录与 Git 根目录均为目标 worktree，分支一致",
    )


def requires_independent_session(session_workspace: str, worktree_path: str) -> bool:
    """判定某个 worktree 是否必须由独立新会话承载。

    [参数] session_workspace 为当前会话的工作目录；worktree_path 为目标 worktree 绝对路径。
    [返回] bool：当前会话不在该 worktree 内时为 True，需要独立新会话承载。
    最近修改时间：2026-12-14 18:10:00，覆盖原会话不得继续操作新 worktree 的判定。
    """
    # 1. 当前会话已经在该 worktree 内时，已满足规则 7，无需再新建会话。
    #    路径缺失时按「需要独立会话」处理，不因比较结果相等而误判为已在 worktree 内。
    if not _normalize_path(session_workspace) or not _normalize_path(worktree_path):
        return True
    return _resolve_identity(session_workspace) != _resolve_identity(worktree_path)
