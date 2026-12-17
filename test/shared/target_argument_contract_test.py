#!/usr/bin/env python3
"""五个入口的 --latest / --staged 参数契约测试。

覆盖来源互斥、缺省仍要求显式目标、零候选显式跳过这三条统一语义，
以及各入口按 profile 或目录定位到正确文档域的行为。
"""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]

# 五个入口的脚本路径，与审计轮判定表的第 9、21、22、25、33 行一一对应。
ENTRY_SCRIPTS = {
    "delivery": REPO_ROOT / "delivery-rules" / "scripts" / "validate_engineering_docs.py",
    "planning": REPO_ROOT / "planning-rules" / "scripts" / "check_plan_readiness.py",
    "memory": REPO_ROOT / "memory-rules" / "scripts" / "validate_handoff_packet.py",
    "testing": REPO_ROOT / "testing-rules" / "scripts" / "check_testcase_echo.py",
    "ops": REPO_ROOT / "ops-rules" / "scripts" / "validate_workflow_secrets.py",
}

# 参数非法时的统一退出码，沿用 argparse 的参数错误语义。
EXIT_ARGUMENT_ERROR = 2

# 零候选显式跳过时的退出码。
EXIT_SKIP = 0


def run_entry(name: str, *args: str) -> subprocess.CompletedProcess:
    """按入口名运行校验脚本。

    [参数] name: 入口键名；args: 追加的命令行参数。
    [返回] CompletedProcess：含 returncode 与 stdout 的进程结果。
    最近修改时间：2026-12-17 04:10:00；抽出统一入口执行入口，供各用例复用。
    """
    # 1. 统一走子进程，验证的是真实命令行行为而不是内部函数调用。
    return subprocess.run(
        [sys.executable, "-B", str(ENTRY_SCRIPTS[name]), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


class SourceExclusionTests(unittest.TestCase):
    """验证来源互斥与缺省要求。"""

    def test_missing_source_is_argument_error(self) -> None:
        """不给任何来源时报参数错误，不做隐式推断。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:10:00；新增缺省来源反例。
        """
        cases = {
            "delivery": ("--profile", "implementation_cycle"),
            "planning": (),
            "memory": (),
            "testing": (),
            "ops": (),
        }
        for name, extra in cases.items():
            with self.subTest(entry=name):
                result = run_entry(name, *extra)
                self.assertEqual(result.returncode, EXIT_ARGUMENT_ERROR, result.stdout)

    def test_conflicting_sources_are_rejected(self) -> None:
        """同时给多个来源时报参数错误。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:10:00；新增来源互斥反例。
        """
        cases = {
            "delivery": ("--profile", "implementation_cycle", "--latest", "--staged"),
            "planning": ("--latest", "--staged"),
            "memory": ("--latest", "--staged"),
            "testing": ("--latest", "--staged"),
            "ops": ("--latest", "--staged"),
        }
        for name, extra in cases.items():
            with self.subTest(entry=name):
                result = run_entry(name, *extra)
                self.assertEqual(result.returncode, EXIT_ARGUMENT_ERROR, result.stdout)


class ZeroCandidateTests(unittest.TestCase):
    """验证零候选时显式跳过而不是报错。"""

    def test_empty_asset_directories_report_skip(self) -> None:
        """本仓库没有对应资产时输出跳过并返回零退出码。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:10:00；新增零候选跳过正例。
        """
        # 1. 本仓库不存在交接包、用例表与工作流目录，这三类入口应显式跳过。
        for name in ("memory", "testing", "ops"):
            with self.subTest(entry=name):
                result = run_entry(name, "--latest")
                self.assertEqual(result.returncode, EXIT_SKIP, result.stdout)
                self.assertIn("SKIP", result.stdout)

    def test_staged_without_staged_file_reports_skip(self) -> None:
        """暂存区没有目标文件时输出跳过并返回零退出码。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:10:00；新增暂存区为空正例。
        """
        for name in ("planning", "memory", "testing", "ops"):
            with self.subTest(entry=name):
                result = run_entry(name, "--staged")
                self.assertEqual(result.returncode, EXIT_SKIP, result.stdout)
                self.assertIn("SKIP", result.stdout)


class LatestLocationTests(unittest.TestCase):
    """验证最新定位按文档域生效。"""

    def test_delivery_latest_finds_implementation_document(self) -> None:
        """实施周期 profile 定位到实施区的最新文档。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:10:00；新增实施域定位正例。
        """
        result = run_entry("delivery", "--profile", "implementation_cycle", "--latest")
        self.assertEqual(result.returncode, 0, result.stdout)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["valid"], result.stdout)
        self.assertIn("doc", payload["document"].replace("\\", "/"))

    def test_delivery_latest_for_test_profile_finds_test_document(self) -> None:
        """测试档 profile 定位到测试证据区，不落到实施区。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:10:00；新增文档域隔离正例。
        """
        result = run_entry("delivery", "--profile", "test", "--latest")
        self.assertEqual(result.returncode, 0, result.stdout)
        payload = json.loads(result.stdout)
        document = payload["document"].replace("\\", "/")
        self.assertIn("5-tests", document, result.stdout)

    def test_planning_latest_finds_plan_document(self) -> None:
        """计划入口定位到实施区的最新计划文档。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:10:00；新增计划定位正例。
        """
        result = run_entry("planning", "--latest", "--tier", "full")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("PLAN READINESS:", result.stdout)

    def test_unknown_profile_cannot_auto_locate(self) -> None:
        """未知 profile 不做自动定位猜测。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:10:00；新增未知 profile 反例。
        """
        result = run_entry("delivery", "--profile", "no_such_profile", "--latest")
        self.assertEqual(result.returncode, EXIT_ARGUMENT_ERROR, result.stdout)


class ExplicitArgumentTests(unittest.TestCase):
    """验证显式参数行为未被破坏。"""

    def test_delivery_explicit_doc_still_works(self) -> None:
        """显式 --doc 仍然可用且参数名不变。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:10:00；新增显式参数回归正例。
        """
        document = (
            REPO_ROOT
            / "doc"
            / "3-实施"
            / "2026-12-16_231119_SKILL-HOOK-AUDIT-003_全量skill-Hook适用性判定.md"
        )
        result = run_entry(
            "delivery", "--profile", "implementation_cycle", "--doc", str(document)
        )
        self.assertEqual(result.returncode, 0, result.stdout)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["valid"], result.stdout)

    def test_planning_explicit_plan_still_works(self) -> None:
        """显式位置参数仍然可用。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:10:00；新增显式位置参数回归正例。
        """
        document = (
            REPO_ROOT
            / "doc"
            / "3-实施"
            / "2026-12-16_231119_SKILL-HOOK-AUDIT-003_全量skill-Hook适用性判定.md"
        )
        result = run_entry("planning", str(document), "--tier", "full")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("PLAN READINESS:", result.stdout)

    def test_testing_explicit_path_still_works(self) -> None:
        """显式用例表路径仍然可用。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 04:10:00；新增显式用例表回归正例。
        """
        sample = REPO_ROOT / "test" / "testing-rules" / "samples" / "clean.csv"
        result = run_entry("testing", str(sample))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("ECHO: PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
