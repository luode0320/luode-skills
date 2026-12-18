#!/usr/bin/env python3
"""五个入口的 --latest / --staged 参数契约测试。

覆盖来源互斥、缺省仍要求显式目标、零候选显式跳过这三条统一语义，
以及各入口按 profile 或目录定位到正确文档域的行为。
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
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

# 实施周期夹具：同时满足 implementation_cycle 质量 profile 与 full 档计划就绪校验。
IMPLEMENTATION_CYCLE_FIXTURE = """---
schema_version: 1
doc_id: CYCLE-DEMO-001
doc_type: implementation_cycle
source_ids: [SRC-DEMO-001]
status: in_progress
version: v1.0
current_slice: TASK-DEMO-001
updated_at: 2026-12-17
complexity: S1
baseline_commit: 0000000
template_version: 1
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---
# 实施周期夹具文档
结论：本夹具验证入口定位；影响：仅用于临时仓库校验；范围：当前临时仓库；非范围：不修改真实项目文档；变化：新增最小合法文档；完成标准：校验返回通过；术语说明：无；验证状态：本地校验通过。

## 当前代码/文档基线
基线文档见 基线文档.md，当前周期来源为 REQ-DEMO-001。

| 项 | 内容 |
| --- | --- |
| 基线 | 临时仓库 |
| 来源 | REQ-DEMO-001 |

## 当前周期目标、边界与进入条件
目标覆盖 CYCLE-DEMO-001 与 AC-001，边界限定在临时仓库内，进入条件为基线文档已就绪。

## 进入条件与收口条件
进入条件为基线存在；收口条件为真实测试运行通过。

## 周期内最小任务执行顺序
最小任务顺序如下：

| 顺序 | 任务 |
| --- | --- |
| 1 | TASK-DEMO-001 |
| 2 | TASK-DEMO-002 |

## 最小任务闭环
文件/符号 范围为夹具脚本自身，任务 TASK-DEMO-001 闭环完成。

| 任务 | 状态 |
| --- | --- |
| TASK-DEMO-001 | 完成 |
| TASK-DEMO-002 | 完成 |

## 当前周期验证矩阵
真实测试对应 TEST-DEMO-001，验证点为命令退出码为零。

图形目的：说明任务执行顺序；关联 ID：CYCLE-DEMO-001。
```mermaid
flowchart TD
    A["开始"] --> B["执行任务"]
    B --> C["完成"]
```

图形目的：说明验证交互顺序；关联 ID：TEST-DEMO-001。
```mermaid
sequenceDiagram
    A->>B: 运行测试
    B-->>A: 返回结果
```

| 验证项 | 证据 |
| --- | --- |
| 真实测试 | EVIDENCE-DEMO-001 |

## 回滚与停止条件
停止条件为验证失败即停止；回滚方式为还原临时改动，回滚记录为 ROLLBACK-DEMO-001。

## 反方批判
反方批判结论：夹具仅验证定位与结构，不替代真实项目测试。

## 自审结论
自审确认 FEAS-DEMO-001 方向假设已通过现有测试验证，交接说明完整。

图片资产决策：N/A + 原因 + 证据：本夹具不涉及图片。
"""

# 测试记录夹具：满足 test profile 的白话契约、章节组与 N/A 短语要求。
TEST_RECORD_FIXTURE = """---
schema_version: 1
doc_id: TEST-DOC-001
doc_type: test
source_ids: [SRC-DEMO-001]
status: accepted
version: v1.0
current_slice: TEST-DEMO-001
updated_at: 2026-12-17
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---
# 测试记录夹具文档
结论：本夹具验证测试域定位；影响：仅用于临时仓库校验；范围：当前临时仓库；非范围：不修改真实项目文档；变化：新增最小合法记录；完成标准：校验返回通过；术语说明：无；验证状态：本地校验通过。

## 文档信息
本记录说明临时仓库内的验证范围。

## 结论
验证通过，关联 TEST-DEMO-001。

## 完成标准
验证命令运行通过即满足完成标准。

图片资产决策：N/A + 原因 + 证据：本记录不涉及图片。
"""

# 基线文档夹具：为计划来源落盘校验提供同目录真实存在的 Markdown 文件。
BASELINE_FIXTURE = """# 基线文档

基线说明。
"""


def write_fixture(root: Path, relative: str, content: str, mtime: float | None = None) -> Path:
    """在临时仓库中写入夹具文档。

    [参数] root: 临时仓库根目录；relative: 仓库相对路径；content: 文档正文；mtime: 可选修改时间戳。
    [返回] Path：写入后的文档路径。
    最近修改时间：2026-12-17 21:10:00；新增隔离夹具写入辅助，替代对真实 doc/ 文档的依赖。
    """
    # 1. 创建父目录并写入 UTF-8 正文，保证入口脚本能在临时根目录定位到目标。
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    # 2. 显式设置修改时间，避免同目录多个候选落入同一秒精度造成假歧义。
    if mtime is not None:
        os.utime(path, (mtime, mtime))
    return path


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


def run_entry_in_root(name: str, root: Path, *args: str) -> subprocess.CompletedProcess:
    """在指定临时仓库根目录中运行校验脚本。

    [参数] name: 入口键名；root: 临时仓库根目录；args: 追加的命令行参数。
    [返回] CompletedProcess：含 returncode 与 stdout 的进程结果。
    最近修改时间：2026-12-17 18:50:00；新增隔离根目录执行入口，供空目录语义验证使用。
    """
    # 1. 把入口脚本复制进临时仓库，使脚本按临时根目录解析资产目录。
    source = ENTRY_SCRIPTS[name]
    relative = source.relative_to(REPO_ROOT)
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    # 2. 定位器模块同样需要复制过去，否则导入会落到主仓库的模块上。
    locator_source = REPO_ROOT / "git-collaboration-rules" / "scripts" / "target_locator.py"
    locator_target = root / "git-collaboration-rules" / "scripts" / "target_locator.py"
    locator_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(locator_source, locator_target)
    # 3. 入口脚本的同目录依赖模块也必须一并复制，缺一个就会在导入阶段失败而不是走到定位逻辑。
    for dependency in source.parent.glob("*.py"):
        if dependency.name == source.name:
            continue
        shutil.copy2(dependency, target.parent / dependency.name)
    # 4. 入口脚本所属 skill 的 references 目录也要复制，否则默认质量 profile 仍会指向主仓库。
    references_source = source.parents[1] / "references"
    if references_source.is_dir():
        shutil.copytree(references_source, target.parents[1] / "references", dirs_exist_ok=True)
    return subprocess.run(
        [sys.executable, "-B", str(target), *args],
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
        """目标资产目录为空时输出跳过并返回零退出码。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 18:50:00；改为在隔离临时仓库中验证，不再依赖主仓库当前是否恰好缺少该类资产。
        """
        # 1. 交接包、测试用例表与工作流资产的定位目录互不相同，需逐类在空目录的临时仓库中验证。
        for name, relative in (
            ("memory", "doc/3-实施"),
            ("testing", "doc/5-tests"),
            ("ops", ".github/workflows"),
        ):
            with self.subTest(entry=name):
                with tempfile.TemporaryDirectory() as workspace:
                    root = Path(workspace)
                    (root / relative).mkdir(parents=True, exist_ok=True)
                    result = run_entry_in_root(name, root, "--latest")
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
        最近修改时间：2026-12-17 21:10:00；改为隔离临时仓库夹具，不再依赖已退役的 doc/ 文档。
        """
        # 1. 在临时仓库的实施区写入唯一夹具文档，避免依赖仓库当前是否残留 doc/。
        with tempfile.TemporaryDirectory() as workspace:
            root = Path(workspace)
            write_fixture(root, "doc/3-实施/2026-12-17_210000_DEMO_实施周期.md", IMPLEMENTATION_CYCLE_FIXTURE)
            result = run_entry_in_root(
                "delivery", root, "--profile", "implementation_cycle", "--latest"
            )
            self.assertEqual(result.returncode, 0, result.stdout)
            payload = json.loads(result.stdout)
            self.assertTrue(payload["valid"], result.stdout)
            self.assertIn("doc/3-实施", payload["document"].replace("\\", "/"))

    def test_delivery_latest_for_test_profile_finds_test_document(self) -> None:
        """测试档 profile 定位到测试证据区，不落到实施区。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 21:10:00；改为隔离临时仓库夹具，不再依赖已退役的 doc/ 文档。
        """
        # 1. 同时放置实施区与测试区夹具，验证 test profile 只落在测试证据区。
        with tempfile.TemporaryDirectory() as workspace:
            root = Path(workspace)
            write_fixture(root, "doc/3-实施/2026-12-17_210000_DEMO_实施周期.md", IMPLEMENTATION_CYCLE_FIXTURE)
            write_fixture(root, "doc/5-tests/2026-12-17_210000_TEST_DEMO_测试记录.md", TEST_RECORD_FIXTURE)
            result = run_entry_in_root("delivery", root, "--profile", "test", "--latest")
            self.assertEqual(result.returncode, 0, result.stdout)
            payload = json.loads(result.stdout)
            self.assertTrue(payload["valid"], result.stdout)
            document = payload["document"].replace("\\", "/")
            self.assertIn("doc/5-tests", document, result.stdout)

    def test_planning_latest_finds_plan_document(self) -> None:
        """计划入口定位到实施区的最新计划文档。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-17 21:10:00；改为隔离临时仓库夹具，并断言定位到的计划为 READY。
        """
        # 1. 在临时仓库写入合法计划夹具与同目录基线文档，验证 --latest 定位与 READY 结论。
        with tempfile.TemporaryDirectory() as workspace:
            root = Path(workspace)
            baseline_time = time.time() - 60
            write_fixture(root, "doc/3-实施/基线文档.md", BASELINE_FIXTURE, mtime=baseline_time)
            write_fixture(
                root,
                "doc/3-实施/2026-12-17_210000_DEMO_实施计划.md",
                IMPLEMENTATION_CYCLE_FIXTURE,
                mtime=time.time(),
            )
            result = run_entry_in_root("planning", root, "--latest", "--tier", "full")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("PLAN READINESS: READY", result.stdout)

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
        # 1. 在临时仓库写入合法实施周期夹具，验证显式 --doc 参数语义保持不变。
        with tempfile.TemporaryDirectory() as workspace:
            root = Path(workspace)
            document = write_fixture(
                root, "doc/3-实施/2026-12-17_210000_DEMO_实施周期.md", IMPLEMENTATION_CYCLE_FIXTURE
            )
            result = run_entry_in_root(
                "delivery", root, "--profile", "implementation_cycle", "--doc", str(document)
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
        # 1. 在临时仓库写入合法计划夹具，验证显式位置参数语义保持不变。
        with tempfile.TemporaryDirectory() as workspace:
            root = Path(workspace)
            write_fixture(
                root, "doc/3-实施/基线文档.md", BASELINE_FIXTURE, mtime=time.time() - 60
            )
            document = write_fixture(
                root,
                "doc/3-实施/2026-12-17_210000_DEMO_实施计划.md",
                IMPLEMENTATION_CYCLE_FIXTURE,
                mtime=time.time(),
            )
            result = run_entry_in_root("planning", root, str(document), "--tier", "full")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("PLAN READINESS: READY", result.stdout)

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
