"""验证 pua 跨文件一致性校验脚本的命令行参数与摘要输出契约。"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "pua" / "scripts" / "validate-consistency.py"


def _run_validator(arguments: list[str]) -> subprocess.CompletedProcess[str]:
    """以子进程方式执行一致性校验脚本并收集输出。

    [参数] arguments：追加到脚本后的命令行参数列表。
    [返回] CompletedProcess：含退出码、标准输出与标准错误。
    最近修改时间：2026-12-19 23:55:00；新增命令行契约测试执行封装。
    """

    # 1. 统一关闭字节码写入并固定 UTF-8，避免测试污染工作树。
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPT_PATH), *arguments],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(REPO_ROOT),
        check=False,
    )


def _copy_pua_tree(root: Path) -> Path:
    """把仓库内的 pua 目录复制到临时根目录，供失败用例注入使用。

    [参数] root：临时仓库根目录。
    [返回] Path：复制后的 pua 目录路径。
    最近修改时间：2026-12-19 23:55:00；新增隔离副本夹具，避免改动真实仓库文件。
    """

    # 1. 保持目录结构完整，使校验器在临时根上仍能跑完全部检查项。
    destination = root / "pua"
    shutil.copytree(REPO_ROOT / "pua", destination)
    return destination


class ValidateConsistencyCliTests(unittest.TestCase):
    """验证 --root 与 --summary 参数下的退出码与结论行。"""

    def test_default_mode_reports_all_checks_passed(self) -> None:
        """验证缺省参数下保持原有输出并返回 0 退出码。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖缺省兼容性回归。
        """

        # 1. 默认模式必须完整通过并保留原结尾行。
        result = _run_validator([])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("CHECKS PASSED", result.stdout)

    def test_summary_mode_reports_pass_line(self) -> None:
        """验证摘要模式输出统一的 PASS 结论行。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖门禁子检查读取的结论标记。
        """

        # 1. --root 与 --summary 组合下返回 0 并输出稳定结论行。
        result = _run_validator(["--root", str(REPO_ROOT), "--summary"])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PUA_CONSISTENCY: PASS", result.stdout)

    def test_version_drift_reports_failure_in_summary(self) -> None:
        """验证 SKILL.md 版本漂移时摘要模式返回 1 并输出 FAIL 结论。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-19 23:55:00；覆盖版本不一致必须失败关闭的路径。
        """

        # 1. 复制 pua 目录到临时根，并只改 SKILL.md 版本号制造版本漂移。
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        pua_root = _copy_pua_tree(Path(holder.name))
        skill_md = pua_root / "SKILL.md"
        original = skill_md.read_text(encoding="utf-8")
        mutated = re.sub(r'(version:\s*["\'])\d+(?:\.\d+)*(["\'])', r'\g<1>9.9.9\g<2>', original, count=1)
        self.assertNotEqual(original, mutated)
        skill_md.write_text(mutated, encoding="utf-8", newline="\n")

        # 2. 摘要模式必须返回非 0 退出码并输出对应阻断标记。
        result = _run_validator(["--root", holder.name, "--summary"])
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("PUA_CONSISTENCY: FAIL", result.stdout)


if __name__ == "__main__":
    unittest.main()
