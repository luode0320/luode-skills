"""按本人当前迭代的独立工作项计算周报研发完成度。"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path
import re

from weekly_tapd_source import Iteration, TapdProgressError, TapdSource, WorkItem, read_tapd_request


UNFINISHED = {"规划中", "实现中", "重新打开", "未开始", "新", "进行中"}
MAPPING_KEYS = {"story_ids": "story", "bug_ids": "bug", "task_ids": "task"}


@dataclass(frozen=True)
class WeeklyProgress:
    iterations: list[Iteration]
    items: list[WorkItem]
    duplicates: int
    projects: list[tuple[str, str, list[WorkItem]]]
    unassigned: list[WorkItem]


def identities(value: str) -> set[str]:
    """拆分 TAPD 处理人字段，按完整账号或姓名比较。

    [参数] value: 处理人字段。
    [返回] 规范化后的独立身份集合。
    最近修改时间: 2026-12-05 新增。
    """
    return {part.strip().casefold() for part in re.split(r"[;；,，、\r\n]+", value) if part.strip()}


def work_item_projects(projects: list[dict]) -> dict[tuple[str, str], str]:
    """读取代码项目与工作项类型、ID 的唯一归属。

    [参数] projects: 报告配置的项目列表。
    [返回] 以工作项类型和 ID 为键、项目名为值的映射。
    最近修改时间: 2026-12-05 新增。
    """
    mapped = {}
    for project in projects:
        for group in project.get("tapd_work_items", []):
            for field, kind in MAPPING_KEYS.items():
                for item_id in group.get(field, []):
                    key = (kind, str(item_id))
                    if key in mapped:
                        raise TapdProgressError(f"配置中的工作项 {item_id} 被重复映射")
                    mapped[key] = project["name"]
    return mapped


def collect_weekly_progress(config: dict, day: date) -> WeeklyProgress:
    """查全本人的当前迭代工作项，再去重并关联代码项目。

    [参数] config: 周报配置。day: 北京时间统计日期。
    [返回] 总体、项目及未归属工作项。
    最近修改时间: 2026-12-05 新增。
    """
    # 1. 冻结工作区范围和 TAPD 本人身份。
    excluded = set(map(str, config.get("tapd_progress_excluded_workspace_ids", [])))
    workspaces = [
        workspace for workspace in dict.fromkeys(map(str, config["tapd_progress_workspace_ids"]))
        if workspace not in excluded
    ]
    if not workspaces:
        raise TapdProgressError("排除后没有可统计的 TAPD 工作区")
    mapped = work_item_projects(config["projects"])
    source = TapdSource(read_tapd_request())
    user = source.get("users/info")
    user = user.get("User", user) if isinstance(user, dict) else {}
    if not isinstance(user, dict):
        raise TapdProgressError("无法核实 TAPD 当前身份")
    me = identities(";".join(str(user[k]) for k in ("name", "nick") if user.get(k)))
    if not me:
        raise TapdProgressError("无法核实 TAPD 当前身份")

    # 2. 读取迭代工作项，只保留本人并按统计范围内的父需求去重。
    iterations = []
    owned = []
    for workspace in workspaces:
        iteration = source.current_iteration(workspace, day)
        if iteration is None:
            continue
        iterations.append(iteration)
        owned.extend(item for item in source.work_items(iteration) if me & identities(item.owner))
    parents = {(item.workspace_id, item.item_id) for item in owned if item.kind == "story"}
    items = [
        item for item in owned
        if item.kind == "bug" or (item.workspace_id, item.parent_id) not in parents
    ]
    if any(not item.status for item in items):
        raise TapdProgressError("存在无法映射状态的本人工作项")

    # 3. 对独立工作项做仓库归集，未归属的工作项仍计入总体。
    by_project = defaultdict(list)
    for item in items:
        by_project[mapped.get((item.kind, item.item_id))].append(item)
    projects = [
        (project["name"], Path(project["path"]).name, by_project[project["name"]])
        for project in config["projects"] if project["name"] in by_project
    ]
    return WeeklyProgress(iterations, items, len(owned) - len(items), projects, by_project[None])


def render_weekly_progress(progress: WeeklyProgress) -> list[str]:
    """渲染总体、项目完成率和当前未完成清单。

    [参数] progress: 查询并归集后的迭代进度。
    [返回] 周报标题后第一节的 Markdown 行。
    最近修改时间: 2026-12-05 新增。
    """
    # 1. 总体与仓库表使用同一研发状态口径。
    total = len(progress.items)
    pending = [item for item in progress.items if item.status in UNFINISHED]
    done = total - len(pending)
    lines = ["当前开发迭代进度", ""]
    if not total:
        return lines + ["当前迭代无符合统计范围的本人工作项。"]
    lines.extend([
        f"**本人当前迭代共 {total} 项，研发侧完成 {done} 项，未完成 {len(pending)} 项，完成率 {done / total:.2%}。**",
        "",
        "| 代码项目 | 仓库 | 总数 | 完成 | 未完成 | 已归属工作项完成率 |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ])
    for name, repo, items in progress.projects:
        n = len(items)
        remaining = sum(item.status in UNFINISHED for item in items)
        lines.append(f"| {name} | {repo} | {n} | {n - remaining} | {remaining} | {(n - remaining) / n:.2%} |")
    if progress.unassigned:
        lines.extend(["", f"另有 {len(progress.unassigned)} 项暂未归到单一仓库，已计入总数。"])

    # 2. 展示待办及可与 TAPD 对账的原始记录数。
    lines.extend(["", "当前迭代未完成清单", ""])
    if not pending:
        lines.append("没有未完成工作项。")
    for item in pending:
        label = item.title.replace("[", "［").replace("]", "］").replace("\n", " ")
        url = f"https://www.tapd.cn/tapd_fe/{item.workspace_id}/{item.kind}/detail/{item.item_id}"
        lines.append(f"- [{label}]({url})：{item.status}。")
    sources = "、".join(f"{item.name}（{item.iteration_id}）" for item in progress.iterations)
    lines.extend(["", f"统计来源：{sources}。原始 {total + progress.duplicates} 项，父子去重 {progress.duplicates} 项。"])
    return lines
