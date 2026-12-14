"""跨会话隔离与合回的判定模型，供契约测试复用。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Baseline:
    """会话启动时记录的基线快照。

    字段：head 为基线提交号；branch 为基线分支名；workspace 为持有该分支的工作区路径；
    dirty 为基线状态快照条目集合；fingerprints 为基线脏文件的内容指纹映射。
    最近修改时间：2026-12-14 01:40:00，新增跨会话隔离判定的基线模型。
    """

    head: str = ""
    branch: str = "main"
    workspace: str = ""
    dirty: frozenset[str] = frozenset()
    fingerprints: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class CurrentState:
    """写入前闸门时刻的观测快照。

    字段：head 为当前提交号；dirty 为当前状态快照条目集合；fingerprints 为当前脏文件内容指纹；
    committed_paths 为基线到当前 HEAD 之间已提交改动的文件集；write_set 为本会话声明写集。
    最近修改时间：2026-12-14 01:40:00，新增闸门观测模型。
    """

    head: str = ""
    dirty: frozenset[str] = frozenset()
    fingerprints: dict[str, str] = field(default_factory=dict)
    committed_paths: frozenset[str] = frozenset()
    foreign_owned_paths: frozenset[str] = frozenset()
    write_set: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Decision:
    """一次写入前闸门的判定结论。

    字段：triggered 表示是否触发隔离；conflict 表示外来推进是否与本会话写集重叠；
    foreign_paths 为外来推进涉及的文件集；reason 为判定依据说明。
    最近修改时间：2026-12-14 01:40:00，新增判定结论模型。
    """

    triggered: bool = False
    conflict: bool = False
    foreign_paths: frozenset[str] = frozenset()
    reason: str = ""


def detect_foreign_changes(baseline: Baseline, current: CurrentState) -> Decision:
    """按写入前闸门口径判定是否触发跨会话隔离。

    [参数] baseline 为会话基线快照；current 为闸门时刻的观测快照。
    [返回] Decision：触发结论、与写集冲突标记、外来推进文件集与判定依据。
    最近修改时间：2026-12-14 01:40:00，覆盖 HEAD 漂移、状态增量与内容指纹三类判定。
    """
    # 1. 本会话不在主工作区产生提交，HEAD 漂移一律算他人推进。
    head_drift = current.head != baseline.head
    # 2. 他人已提交的部分由基线到当前 HEAD 的差异给出，本身就不可能是本会话产出。
    advanced = set(current.committed_paths)
    # 3. 显式标注为他人所有的路径一律算外来推进，即使它同时落在本会话写集内。
    advanced |= set(current.foreign_owned_paths)
    # 4. 状态增量中属于本会话写集的路径是本会话自身改动，不算外来推进。
    advanced |= {path for path in current.dirty - baseline.dirty if path not in current.write_set}
    # 5. 基线脏文件指纹变化且不在写集内，说明被他人再次修改，覆盖状态条目看不到的盲区。
    advanced |= {
        path
        for path, digest in baseline.fingerprints.items()
        if current.fingerprints.get(path) != digest and path not in current.write_set
    }
    foreign = frozenset(advanced)
    conflict = bool(foreign & current.write_set)
    reasons = []
    if head_drift:
        reasons.append("HEAD 偏离基线")
    if foreign:
        reasons.append("出现基线后被他人推进的路径")
    return Decision(bool(head_drift or foreign), conflict, foreign, "，".join(reasons) or "无外来改动")


def merge_back_preconditions(target: dict[str, object]) -> tuple[bool, str]:
    """按合回前置复验口径判定是否可以执行 squash 合回。

    [参数] target 为目标分支观测，含 dirty、head、requested_head、held_by_recorded_workspace 四个字段。
    [返回] tuple：是否放行与阻断原因说明；不满足任一前置项即不放行。
    最近修改时间：2026-12-14 01:40:00，覆盖工作区脏、HEAD 已推进与持有方不符三类阻断。
    """
    # 1. 目标分支工作区必须干净，脏时不 stash 他人改动而是停下。
    if target.get("dirty"):
        return False, "目标分支工作区存在未提交改动"
    # 2. 目标分支 HEAD 必须与合回请求时一致，避免合入他人再次推进的内容。
    if target.get("head") != target.get("requested_head"):
        return False, "目标分支 HEAD 已被再次推进"
    # 3. 目标分支必须仍由记录的工作区持有。
    if not target.get("held_by_recorded_workspace"):
        return False, "目标分支的持有工作区与记录不一致"
    return True, "前置复验全部通过"


def cleanup_allowed(merged: bool, user_confirmed: bool, conflict_pending: bool) -> bool:
    """判定是否允许清理 worktree 与分支。

    [参数] merged 表示成果已合回目标分支；user_confirmed 表示用户已确认合回；
    conflict_pending 表示冲突尚未裁决。
    [返回] bool：三项同时满足才允许清理。
    最近修改时间：2026-12-14 01:40:00，锁定未合回成果不得在收口时清掉。
    """
    # 1. 成果未合回、用户未确认或冲突未裁决时一律保留 worktree 与分支。
    return bool(merged and user_confirmed and not conflict_pending)

@dataclass(frozen=True)
class IsolationPrecheck:
    """创建前隔离自检的判定结论。

    字段：already_isolated 表示当前是否已处在隔离工作区；location 为位置类型；
    should_create 表示是否需要新建 worktree；detached_head 表示当前是否处于 detached HEAD；
    reason 为判定依据说明。
    最近修改时间：2026-12-14 15:20:00，新增创建前隔离自检的判定模型。
    """

    already_isolated: bool = False
    location: str = "normal"
    should_create: bool = True
    detached_head: bool = False
    reason: str = ""


def decide_isolation_precheck(
    git_dir: str,
    common_dir: str,
    superproject: str,
    detached_head: bool = False,
) -> IsolationPrecheck:
    """按隔离自检口径判定当前所处位置与是否需要新建 worktree。

    [参数] git_dir 为本工作区 git 目录的绝对路径；common_dir 为共享仓库目录的绝对路径；
    superproject 为子模块上级的仓库路径，空串表示不在子模块内；detached_head 表示是否 detached。
    [返回] IsolationPrecheck：是否已在隔离区、位置类型、是否需要新建与判定依据。
    最近修改时间：2026-12-14 15:20:00，覆盖普通检出、链接 worktree 与子模块三种位置。
    """
    # 1. 两个绝对路径不同即表示当前处在链接 worktree 中，已处于隔离区。
    if git_dir != common_dir:
        return IsolationPrecheck(
            already_isolated=True,
            location="linked_worktree",
            should_create=False,
            detached_head=detached_head,
            reason="git 目录与共享仓库目录不同，已在链接 worktree 中",
        )
    # 2. 路径相同但子模块守卫非空，说明在子模块内；子模块自带独立仓库，不算隔离区。
    if superproject:
        return IsolationPrecheck(
            already_isolated=False,
            location="submodule",
            should_create=True,
            detached_head=detached_head,
            reason="位于子模块内，按普通检出处理",
        )
    # 3. 两者相同且不在子模块内，即普通检出，未隔离。
    return IsolationPrecheck(
        already_isolated=False,
        location="normal",
        should_create=True,
        detached_head=detached_head,
        reason="普通检出，未处于隔离工作区",
    )
