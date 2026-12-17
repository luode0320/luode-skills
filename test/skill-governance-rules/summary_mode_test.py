"""验证目录 Catalog 与 skill 语料扫描的摘要输出模式。"""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
CATALOG_SCRIPT = REPO_ROOT / "package-structure-rules" / "scripts" / "placement_catalog.py"
CORPUS_SCRIPT = REPO_ROOT / "skill-governance-rules" / "scripts" / "scan_skill_corpus.py"


def _run(script: Path, arguments: list[str]) -> subprocess.CompletedProcess[str]:
    """以只读方式执行目标脚本并收集结果。

    [参数] script: 目标脚本路径；arguments: 追加的命令行参数。
    [返回] CompletedProcess：含退出码与标准输出。
    最近修改时间：2026-12-17 01:40:00；新增子进程执行封装，供摘要模式用例复用。
    """

    # 1. 统一关闭字节码写入并固定 UTF-8，避免测试污染工作树。
    return subprocess.run(
        [sys.executable, "-B", str(script), *arguments],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(REPO_ROOT),
        check=False,
    )


class PlacementCatalogSummaryTests(unittest.TestCase):
    """验证 guide 子命令的摘要输出。"""

    def test_summary_outputs_single_line(self) -> None:
        """验证摘要模式只输出一行统计。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 01:40:00；覆盖摘要模式输出体积可控。
        """

        # 1. 摘要模式必须恰好一行且退出码为 0。
        result = _run(CATALOG_SCRIPT, ["guide", "--summary"])
        lines = [line for line in result.stdout.splitlines() if line.strip()]
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(len(lines), 1, result.stdout)
        self.assertIn("PLACEMENT_GUIDE: OK", lines[0])

    def test_summary_is_shorter_than_full_output(self) -> None:
        """验证摘要模式输出显著短于完整模式。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 01:40:00；覆盖接入 Hook 后的体积上限要求。
        """

        # 1. 完整模式输出 JSON 明细，摘要模式必须更短。
        full = _run(CATALOG_SCRIPT, ["guide"])
        summary = _run(CATALOG_SCRIPT, ["guide", "--summary"])
        self.assertEqual(full.returncode, 0, full.stdout)
        self.assertLess(len(summary.stdout), len(full.stdout))
        self.assertLess(len(summary.stdout.encode("utf-8")), 1024)

    def test_no_match_still_returns_two(self) -> None:
        """验证无匹配时摘要模式保持退出码 2。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 01:40:00；覆盖失败关闭语义不被摘要模式改写。
        """

        # 1. 无匹配分类必须仍以退出码 2 结束，不得被摘要模式放过。
        result = _run(CATALOG_SCRIPT, ["guide", "--category", "不存在的分类", "--summary"])
        self.assertEqual(result.returncode, 2)


class ScanSkillCorpusSummaryTests(unittest.TestCase):
    """验证 skill 语料扫描的摘要输出。"""

    def test_summary_outputs_single_line(self) -> None:
        """验证摘要模式只输出一行统计。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 01:40:00；覆盖摘要模式输出体积可控。
        """

        # 1. 摘要模式必须恰好一行且退出码为 0。
        result = _run(CORPUS_SCRIPT, ["--root", ".", "--summary"])
        lines = [line for line in result.stdout.splitlines() if line.strip()]
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(len(lines), 1, result.stdout)
        self.assertRegex(lines[0], r"^SCAN OK skills=\d+ total_desc_chars=\d+$")

    def test_summary_is_shorter_than_full_output(self) -> None:
        """验证摘要模式输出显著短于完整模式。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 01:40:00；覆盖接入 Hook 后的体积上限要求。
        """

        # 1. 完整模式打印整份 Markdown 清单，摘要模式必须更短。
        full = _run(CORPUS_SCRIPT, ["--root", "."])
        summary = _run(CORPUS_SCRIPT, ["--root", ".", "--summary"])
        self.assertEqual(full.returncode, 0, full.stdout)
        self.assertLess(len(summary.stdout), len(full.stdout))
        self.assertLess(len(summary.stdout.encode("utf-8")), 1024)

    def test_summary_matches_full_scan_numbers(self) -> None:
        """验证摘要计数与完整模式一致。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 01:40:00；覆盖两种模式不得给出互相矛盾的结论。
        """

        # 1. 完整模式末行与摘要行必须是同一份统计。
        full = _run(CORPUS_SCRIPT, ["--root", "."])
        summary = _run(CORPUS_SCRIPT, ["--root", ".", "--summary"])
        full_line = [line for line in full.stdout.splitlines() if line.startswith("SCAN OK skills=")][-1]
        summary_line = [line for line in summary.stdout.splitlines() if line.strip()][-1]
        self.assertEqual(full_line, summary_line)


if __name__ == "__main__":
    unittest.main()
