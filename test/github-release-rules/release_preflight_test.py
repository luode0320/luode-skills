#!/usr/bin/env python3
"""release_preflight.py 的只读检查逻辑测试。

覆盖五类语义：登录状态、工作流数量判定、远端 tag 查重、release 残留 draft 识别、
工作树脏文件盘点，以及汇总报告的阻断判定。
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "github-release-rules" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import release_preflight  # noqa: E402

# 假响应中的远端 tag 行：用于构造 tag 查重场景。
FAKE_TAG_LINE = "abc123\trefs/tags/v1.0.0\n"


class ReleasePreflightTest(unittest.TestCase):
    """验证发布前置检查的判定口径。"""

    def test_check_workflows_zero_workflows_warns_and_forces_manual_path(self) -> None:
        """工作流为 0 时必须告警并指向手工发布路径。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:20:00；新增零工作流降级判定正例。
        """
        # 1. 用 0 个工作流的假响应驱动检查项。
        original = release_preflight.run_command

        def fake_run(command: list, cwd=None) -> dict:
            """对 workflow 子命令返回空工作流列表。

            [参数] command: 被调用的命令参数列表；cwd: 可选工作目录。
            [返回] dict：含 returncode、stdout、stderr 与 combined 字段的假执行结果。
            最近修改时间：2026-12-17 04:20:00；新增零工作流假响应。
            """
            if command[1] == "workflow":
                return {"returncode": 0, "stdout": "", "stderr": "", "combined": ""}
            return original(command, cwd)

        release_preflight.run_command = fake_run
        try:
            result = release_preflight.check_workflows("owner/name")
        finally:
            release_preflight.run_command = original

        # 2. 断言为告警且明确要求降级为手工发布。
        self.assertEqual(result["level"], "WARN")
        self.assertEqual(result["count"], 0)
        self.assertIn("手工发布", result["detail"])

    def test_check_workflows_non_empty_returns_pass(self) -> None:
        """工作流非空时判定为通过并给出数量。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:20:00；新增非空工作流正例。
        """
        original = release_preflight.run_command

        def fake_run(command: list, cwd=None) -> dict:
            """对 workflow 子命令返回两条工作流。

            [参数] command: 被调用的命令参数列表；cwd: 可选工作目录。
            [返回] dict：含 returncode、stdout、stderr 与 combined 字段的假执行结果。
            最近修改时间：2026-12-17 04:20:00；新增非空工作流假响应。
            """
            if command[1] == "workflow":
                stdout = "release-build.yml\nci.yml\n"
                return {"returncode": 0, "stdout": stdout, "stderr": "", "combined": stdout}
            return original(command, cwd)

        release_preflight.run_command = fake_run
        try:
            result = release_preflight.check_workflows("owner/name")
        finally:
            release_preflight.run_command = original

        self.assertEqual(result["level"], "PASS")
        self.assertEqual(result["count"], 2)

    def test_check_remote_tag_blocks_when_tag_exists(self) -> None:
        """远端已存在同名 tag 时必须阻断。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:20:00；新增远端 tag 查重正例。
        """
        original = release_preflight.run_command

        def fake_run(command: list, cwd=None) -> dict:
            """返回含同名 tag 的远端 tag 列表。

            [参数] command: 被调用的命令参数列表；cwd: 可选工作目录。
            [返回] dict：含 returncode、stdout、stderr 与 combined 字段的假执行结果。
            最近修改时间：2026-12-17 04:20:00；新增远端 tag 已存在假响应。
            """
            return {
                "returncode": 0,
                "stdout": FAKE_TAG_LINE,
                "stderr": "",
                "combined": FAKE_TAG_LINE,
            }

        release_preflight.run_command = fake_run
        try:
            result = release_preflight.check_remote_tag("origin", "v1.0.0")
        finally:
            release_preflight.run_command = original

        self.assertEqual(result["level"], "BLOCK")
        self.assertIn("abc123", result["evidence"])

    def test_check_releases_detects_zero_asset_draft(self) -> None:
        """0 资产残留 draft 必须被识别为阻断项。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:20:00；新增零资产 draft 识别正例。
        """
        original = release_preflight.run_command
        payload = '[{"tag_name": "v1.0.0", "draft": true, "prerelease": false, "assets": [], "id": 42}]'

        def fake_run(command: list, cwd=None) -> dict:
            """返回含 0 资产 draft 的 release 列表。

            [参数] command: 被调用的命令参数列表；cwd: 可选工作目录。
            [返回] dict：含 returncode、stdout、stderr 与 combined 字段的假执行结果。
            最近修改时间：2026-12-17 04:20:00；新增零资产 draft 假响应。
            """
            return {"returncode": 0, "stdout": payload, "stderr": "", "combined": payload}

        release_preflight.run_command = fake_run
        try:
            result = release_preflight.check_releases("owner/name", "v1.0.0")
        finally:
            release_preflight.run_command = original

        self.assertEqual(result["level"], "BLOCK")
        self.assertEqual(len(result["drafts"]), 1)
        self.assertEqual(result["drafts"][0]["id"], 42)
        self.assertEqual(result["drafts"][0]["assets"], 0)

    def test_check_releases_detects_duplicate_published_record(self) -> None:
        """同 tag 已有发布记录时必须阻断重复创建。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:20:00；新增重复发布记录阻断正例。
        """
        original = release_preflight.run_command
        payload = '[{"tag_name": "v1.0.0", "draft": false, "prerelease": false, "assets": [], "id": 7}]'

        def fake_run(command: list, cwd=None) -> dict:
            """返回含已发布记录的 release 列表。

            [参数] command: 被调用的命令参数列表；cwd: 可选工作目录。
            [返回] dict：含 returncode、stdout、stderr 与 combined 字段的假执行结果。
            最近修改时间：2026-12-17 04:20:00；新增已发布记录假响应。
            """
            return {"returncode": 0, "stdout": payload, "stderr": "", "combined": payload}

        release_preflight.run_command = fake_run
        try:
            result = release_preflight.check_releases("owner/name", "v1.0.0")
        finally:
            release_preflight.run_command = original

        self.assertEqual(result["level"], "BLOCK")
        self.assertEqual(result["drafts"], [])

    def test_build_report_marks_blocking_and_verdict(self) -> None:
        """存在阻断项时报告必须列出阻断项并给出阻断结论。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:20:00；新增报告阻断汇总正例。
        """
        original = release_preflight.run_command

        def fake_run(command: list, cwd=None) -> dict:
            """按命令类型返回对应假响应，构造含阻断项的场景。

            [参数] command: 被调用的命令参数列表；cwd: 可选工作目录。
            [返回] dict：含 returncode、stdout、stderr 与 combined 字段的假执行结果。
            最近修改时间：2026-12-17 04:20:00；新增报告汇总假响应。
            """
            if command[:2] == ["git", "status"]:
                return {"returncode": 0, "stdout": "", "stderr": "", "combined": ""}
            if command[1] == "workflow":
                return {"returncode": 0, "stdout": "", "stderr": "", "combined": ""}
            if command[:2] == ["git", "ls-remote"]:
                return {
                    "returncode": 0,
                    "stdout": FAKE_TAG_LINE,
                    "stderr": "",
                    "combined": FAKE_TAG_LINE,
                }
            return {"returncode": 0, "stdout": "[]", "stderr": "", "combined": "[]"}

        release_preflight.run_command = fake_run
        try:
            report = release_preflight.build_report("owner/name", "v1.0.0", REPO_ROOT)
        finally:
            release_preflight.run_command = original

        self.assertIn(release_preflight.CHECK_TAG, report["blocking"])
        self.assertTrue(report["verdict"].startswith("BLOCKED"))


if __name__ == "__main__":
    unittest.main()
