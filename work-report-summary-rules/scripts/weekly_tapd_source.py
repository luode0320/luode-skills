"""读取周报所需的 TAPD 当前迭代和工作项。"""

from dataclasses import dataclass
from datetime import date
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from urllib.error import HTTPError, URLError


WORK_ITEM_TYPES = (
    ("stories", "story", "name", "owner", "parent_id"),
    ("bugs", "bug", "title", "current_owner", None),
    ("tasks", "task", "name", "owner", "story_id"),
)
WRAPPERS = {"iterations": "Iteration", "stories": "Story", "bugs": "Bug", "tasks": "Task"}
TASK_STATUS = {"open": "未开始", "progressing": "进行中", "done": "已完成"}


class TapdProgressError(Exception):
    """表示 TAPD 数据不足以生成可靠的周报进度。"""


@dataclass(frozen=True)
class Iteration:
    workspace_id: str
    iteration_id: str
    name: str


@dataclass(frozen=True)
class WorkItem:
    item_id: str
    kind: str
    title: str
    owner: str
    status: str
    parent_id: str
    workspace_id: str


def read_tapd_request():
    """加载仓库的 TAPD 查询客户端。

    [参数] 无。
    [返回] TAPD 请求函数。
    最近修改时间: 2026-12-05 新增周报查询的客户端入口。
    """
    path = Path(__file__).resolve().parents[2] / "tapd-openapi/scripts/tapd_client_stdlib.py"
    spec = spec_from_file_location("tapd_client_stdlib", path)
    if spec is None or spec.loader is None or not path.is_file():
        raise TapdProgressError("本地 TAPD 客户端不可用")
    client = module_from_spec(spec)
    spec.loader.exec_module(client)
    return client.request


class TapdSource:
    def __init__(self, request):
        """保存查询所使用的客户端。

        [参数] request: TAPD 请求函数。
        [返回] 无。
        最近修改时间: 2026-12-05 新增。
        """
        self.request = request

    def get(self, endpoint: str, params: dict | None = None):
        """读取成功响应的数据，错误信息只保留接口和错误类型。

        [参数] endpoint: 接口名。params: 查询参数。
        [返回] TAPD 响应的数据字段。
        最近修改时间: 2026-12-05 新增。
        """
        try:
            result = self.request("GET", endpoint, params=params, timeout=15)
        except HTTPError as exc:
            raise TapdProgressError(f"{endpoint} 返回 HTTP {exc.code}") from None
        except (URLError, OSError, ValueError) as exc:
            raise TapdProgressError(f"{endpoint} 查询失败（{type(exc).__name__}）") from None
        if not isinstance(result, dict) or result.get("status") != 1 or "data" not in result:
            raise TapdProgressError(f"{endpoint} 未返回成功数据")
        return result["data"]

    def pages(self, endpoint: str, params: dict) -> dict[str, dict]:
        """分页读取指定类型的记录并检查 ID 唯一性。

        [参数] endpoint: 列表接口名。params: 筛选参数。
        [返回] 以工作项 ID 为键的记录。
        最近修改时间: 2026-12-05 新增。
        """
        wrapper = WRAPPERS[endpoint]
        found = {}
        for page in range(1, 101):
            batch = self.get(endpoint, dict(params, page=page, limit=100))
            if not isinstance(batch, list):
                raise TapdProgressError(f"{endpoint} 分页结果不是列表")
            for wrapped in batch:
                item = wrapped.get(wrapper) if isinstance(wrapped, dict) else None
                if not isinstance(item, dict) or not item.get("id"):
                    raise TapdProgressError(f"{endpoint} 返回无 ID 的记录")
                item_id = str(item["id"])
                if item_id in found:
                    raise TapdProgressError(f"{endpoint} 分页返回重复 ID")
                found[item_id] = item
            if not batch:
                return found
        raise TapdProgressError(f"{endpoint} 分页未读取完毕")

    def current_iteration(self, workspace_id: str, day: date) -> Iteration | None:
        """查找指定日期唯一覆盖的开放迭代。

        [参数] workspace_id: TAPD 工作区 ID。day: 北京时间统计日期。
        [返回] 唯一覆盖的开放迭代，无候选时为空。
        最近修改时间: 2026-12-05 新增。
        """
        params = {"workspace_id": workspace_id, "fields": "id,name,status,startdate,enddate"}
        iterations = self.pages("iterations", params)
        day_text = day.isoformat()
        matches = [
            (key, item) for key, item in iterations.items()
            if item.get("status") == "open" and item.get("startdate") and item.get("enddate")
            and item["startdate"][:10] <= day_text <= item["enddate"][:10]
        ]
        if len(matches) > 1:
            raise TapdProgressError(f"工作区 {workspace_id} 存在多个当前迭代")
        if not matches:
            return None
        iteration_id, item = matches[0]
        return Iteration(workspace_id, iteration_id, item.get("name") or iteration_id)

    def work_items(self, iteration: Iteration) -> list[WorkItem]:
        """读取迭代的需求、缺陷和任务，并核对分页总数和实际迭代归属。

        [参数] iteration: TAPD 当前迭代。
        [返回] 包含负责人、状态和父级关系的工作项。
        最近修改时间: 2026-12-05 新增。
        """
        items = []
        params = {"workspace_id": iteration.workspace_id, "iteration_id": iteration.iteration_id}
        # 1. 按实体类型核对分页结果与服务端总数。
        for endpoint, kind, title, owner, parent in WORK_ITEM_TYPES:
            fields = ["id", "workspace_id", "iteration_id", "status", title, owner]
            if parent:
                fields.append(parent)
            entries = self.pages(endpoint, dict(params, fields=",".join(fields)))
            count = self.get(f"{endpoint}/count", params)
            if not isinstance(count, dict) or not str(count.get("count", "")).isdigit():
                raise TapdProgressError(f"{endpoint} 未返回有效总数")
            if len(entries) != int(count["count"]):
                raise TapdProgressError(f"{endpoint} 分页数量与总数不一致")
            if not entries:
                continue
            labels = TASK_STATUS if kind == "task" else self.get(
                "workflows/status_map", {"workspace_id": iteration.workspace_id, "system": kind}
            )
            if not isinstance(labels, dict):
                raise TapdProgressError(f"{endpoint} 状态映射无效")

            # 2. 按实体自身字段保留归属、处理人和父级关系。
            for item_id, item in entries.items():
                if str(item.get("iteration_id")) != iteration.iteration_id:
                    raise TapdProgressError(f"{endpoint} 返回其他迭代的工作项")
                if str(item.get("workspace_id")) != iteration.workspace_id:
                    raise TapdProgressError(f"{endpoint} 返回其他工作区的工作项")
                items.append(WorkItem(
                    item_id, kind, item.get(title) or item_id, item.get(owner) or "",
                    labels.get(item.get("status"), ""), str(item.get(parent) or ""),
                    iteration.workspace_id,
                ))
        return items
