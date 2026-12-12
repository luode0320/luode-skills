"""回放 2026-12-05 状态变更前已脱敏的 TAPD 查询快照。"""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import datetime as dt
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "work-report-summary-rules"
sys.path.insert(0, str(SKILL / "scripts"))

import generate_git_report
import weekly_tapd_progress


WORKSPACES = {"62459836": "1162459836001000077", "36150079": "1136150079001000081"}
# 回放用例只关心报告内容与文件名规则，固定东八区偏移可让用例不依赖本机时区数据库。
BEIJING_FIXED_TZ = dt.timezone(dt.timedelta(hours=8))
TYPES = {"stories": "Story", "bugs": "Bug", "tasks": "Task"}
TASK_CODES = {"已完成": "done", "进行中": "progressing", "未开始": "open"}


class SnapshotTapd:
    def __init__(self, fixture):
        """初始化脱敏快照与计数检查标记。

        [参数] fixture: 快照工作项清单。
        [返回] 无。
        最近修改时间: 2026-12-05 新增周报快照回放入口。
        """
        self.fixture = fixture
        self.bad_count = False

    def request(self, method, endpoint, params=None, timeout=None):
        """模拟生产客户端的只读请求契约。

        [参数] method: HTTP 方法。endpoint: 接口。params: 参数。timeout: 超时。
        [返回] TAPD 结构的脱敏快照响应。
        最近修改时间: 2026-12-05 新增分页、迭代及身份模拟。
        """
        # exemption: 请求参数遵循既有 TAPD 客户端调用契约。
        assert method == "GET" and timeout
        if endpoint == "users/info":
            return {"status": 1, "data": {"name": "快照本人", "nick": "snapshot-owner"}}
        w = params["workspace_id"]
        assert w in WORKSPACES, f"查询了未授权统计的工作区 {w}"
        data = self.data(endpoint, params)
        return {"status": 1, "data": data}

    def data(self, endpoint, params):
        """根据脱敏快照返回迭代、状态或被筛选的工作项。

        [参数] endpoint: 接口。params: 查询参数。
        [返回] 索引或工作项分页结果。
        最近修改时间: 2026-12-05 新增仓库范围和责任人回放。
        """
        workspace = params["workspace_id"]
        iteration = WORKSPACES[workspace]
        if endpoint == "iterations":
            if params["page"] != 1:
                return []
            return [{"Iteration": {"id": iteration, "name": f"快照-{workspace}", "status": "open",
                                   "startdate": "2026-11-06", "enddate": "2026-12-08"}}]
        if endpoint == "workflows/status_map":
            entity = params["system"].capitalize()
            return {r["status"]: r["status"] for r in self.fixture if r["type"] == entity}
        assert params["iteration_id"] == iteration
        kind = TYPES[endpoint.split("/")[0]]
        entries = [r for r in self.fixture if r["type"] == kind and r["workspace_id"] == workspace]
        if kind == "Task" and workspace == "62459836":
            entries = entries + [
                {"id": "另一个人的任务", "workspace_id": workspace, "iteration_id": iteration,
                 "status": "未开始", "parent_id": "0"},
            ]
        if endpoint.endswith("/count"):
            return {"count": len(entries) + int(self.bad_count)}
        offset = (params["page"] - 1) * params["limit"]
        result = []
        for row in entries[offset:offset + params["limit"]]:
            item = dict(row, name=row["id"], title=row["id"], story_id=row["parent_id"],
                        owner="快照本人;协作者", current_owner="快照本人")
            if kind == "Task":
                item["status"] = TASK_CODES[item["status"]]
            if row["id"] == "另一个人的任务":
                item["owner"] = "快照本人同名"
            result.append({kind: item})
        return result


class WeeklyTapdReportTest(unittest.TestCase):
    def run_report(self, bad_count=False):
        """使用脱敏快照走生成器的实际入口。

        [参数] bad_count: 是否注入计数不一致。
        [返回] 退出码、生成内容及错误信息。
        最近修改时间: 2026-12-05 新增隔离的周报入口回归。
        """
        snapshot = json.loads((Path(__file__).parent / "fixtures/tapd_week_2026-12-05.json").read_text(encoding="utf-8"))
        tapd = SnapshotTapd(snapshot)
        tapd.bad_count = bad_count
        cfg = json.loads((SKILL / "references/projects.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cfg["report_output_dir"] = str(root)
            for project in cfg["projects"]:
                project["path"] = str(root / Path(project["path"]).name)
            path = root / "projects.json"
            path.write_text(json.dumps(cfg), encoding="utf-8", newline="\n")
            argv = ["generate_git_report.py", "--period", "weekly", "--date", "2026-12-05", "--config", str(path)]
            with patch.object(sys, "argv", argv), patch.object(weekly_tapd_progress, "read_tapd_request", return_value=tapd.request):
                with patch.object(generate_git_report, "resolve_report_timezone", return_value=BEIJING_FIXED_TZ):
                    with redirect_stdout(StringIO()) as stdout, redirect_stderr(StringIO()) as stderr:
                        code = generate_git_report.main()
            result = [p.read_text(encoding="utf-8") for p in root.glob("周报-*")]
            if result:
                self.assertEqual([stdout.getvalue().rstrip()], result)
            return code, result, stderr.getvalue()

    def test_confirmed_week_progress(self):
        """校验本期历史快照的总数、项目归集及待办 ID。

        最近修改时间: 2026-12-05 新增对账回归，保留 34 项和 4 项未完成口径。
        """
        code, reports, error = self.run_report()
        self.assertEqual(code, 0, error)
        self.assertEqual(len(reports), 1)
        body = reports[0].split("各项目明细:", 1)[0]
        self.assertIn("本人当前迭代共 34 项，研发侧完成 30 项，未完成 4 项", body)
        self.assertIn("原始 44 项，父子去重 10 项", body)
        self.assertIn("| 兑换 | EllipalFinance-go | 11 | 9 | 2 | 81.82% |", body)
        self.assertEqual(
            {line.split("/detail/")[-1].split(")")[0] for line in body.splitlines() if line.startswith("- [")},
            {"1162459836001003917", "1162459836001003595", "1162459836001004502", "1162459836001004189"},
        )

    def test_count_mismatch_does_not_save_partial_report(self):
        """校验分页与总数不一致时拒绝输出不完整报告。

        最近修改时间: 2026-12-05 新增分页不完整的失败回归。
        """
        code, reports, error = self.run_report(bad_count=True)
        self.assertEqual(code, 1)
        self.assertEqual(reports, [])
        self.assertIn("分页数量与总数不一致", error)
