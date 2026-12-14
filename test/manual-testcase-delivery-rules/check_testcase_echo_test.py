"""check_testcase_echo 的样本回归测试：分级判定、误报治理与退出码契约。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "manual-testcase-delivery-rules" / "scripts" / "check_testcase_echo.py"
SAMPLES = Path(__file__).resolve().parent / "samples"


def run_path(target: "Path | str", *extra: str) -> "subprocess.CompletedProcess[str]":
    """按任意路径运行自检脚本并返回进程结果。

    [参数] target: 用例文件路径；extra: 追加的命令行参数。
    [返回] CompletedProcess[str]：含 returncode 与 stdout。
    最近修改时间：2026-12-14 18:55:00；抽出通用路径入口供 xlsx 用例复用。
    """
    command = [sys.executable, str(SCRIPT), str(target), *extra]
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", check=False)


def run_sample(name: str, *extra: str) -> "subprocess.CompletedProcess[str]":
    """在 samples 目录内按文件名运行自检脚本。

    [参数] name: 样本文件名；extra: 追加的命令行参数。
    [返回] CompletedProcess[str]：含 returncode 与 stdout。
    最近修改时间：2026-12-14 18:55:00；改为委托通用路径入口。
    """
    return run_path(SAMPLES / name, *extra)


class CheckTestcaseEchoTest(unittest.TestCase):
    """验证自检脚本的判定结果。"""

    def test_clean_sample_passes(self) -> None:
        """干净样本只有中文界面描述时零命中。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-14 18:45:00；补齐函数头三要素
        """
        result = run_sample("clean.csv")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("ECHO: PASS", result.stdout)
        self.assertNotIn("E-6", result.stdout)

    def test_dirty_sample_reports_rules(self) -> None:
        """代码痕迹样本逐条命中并阻断交付。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-14 18:45:00；补齐函数头三要素
        """
        result = run_sample("dirty.csv")
        self.assertEqual(result.returncode, 1, result.stdout)
        for rule in ("E-1", "E-2", "E-3", "E-4", "E-5", "E-6", "E-8"):
            self.assertIn(rule, result.stdout, f"缺少规则 {rule}")
        self.assertIn("ECHO: FAIL", result.stdout)

    def test_warn_only_sample_exits_zero(self) -> None:
        """仅 WARN 时不阻断退出码，但明确提示人工复核。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-14 18:45:00；补齐函数头三要素
        """
        result = run_sample("warn_only.csv")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("ECHO: WARN", result.stdout)
        self.assertIn("需人工复核", result.stdout)

    def test_header_contract_mismatch(self) -> None:
        """表头与契约不一致时命中 E-7。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-14 18:45:00；补齐函数头三要素
        """
        result = run_sample("header_wrong.csv")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("E-7", result.stdout)

    def test_contract_none_skips_header_check(self) -> None:
        """--contract none 时跳过表头校验并打印 SKIP。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-14 18:45:00；补齐函数头三要素
        """
        result = run_sample("header_wrong.csv", "--contract", "none")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("E-7 SKIP", result.stdout)

    def test_missing_file_exits_two(self) -> None:
        """输入不可读时退出码为 2，不静默通过。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError。
        最近修改时间：2026-12-14 18:45:00；补齐函数头三要素
        """
        result = run_sample("not-exists.csv")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("输入不可用", result.stdout)

    def test_xlsx_input_reports_rules(self) -> None:
        """真实 xlsx 输入经 openpyxl 分支读入，脏表命中规则、净表可交付。

        [参数] 无：由 unittest 调度执行。
        [返回] None：断言失败时抛 AssertionError；环境缺 openpyxl 时跳过。
        最近修改时间：2026-12-14 19:05:00；补净表路径并改走默认列契约。
        """
        try:
            from openpyxl import Workbook
        except ImportError:
            self.skipTest("环境未安装 openpyxl，xlsx 通道无法验证")
        header = ["用例标题", "等级", "前置条件", "步骤描述类型", "步骤描述", "预期结果"]
        with tempfile.TemporaryDirectory() as workspace:
            dirty_target = Path(workspace) / "dirty.xlsx"
            dirty_book = Workbook()
            dirty_sheet = dirty_book.active
            dirty_sheet.append(header)
            dirty_sheet.append(["转账成功", "P0", "已登录", "操作步骤", "1、wallet.cType 为 XDC 时调用 fetchBalance()", "1、页面提示转账成功"])
            dirty_book.save(dirty_target)
            clean_target = Path(workspace) / "clean.xlsx"
            clean_book = Workbook()
            clean_sheet = clean_book.active
            clean_sheet.append(header)
            clean_sheet.append(["转账成功提示", "P0", "已登录钱包", "操作步骤", "1、点击转账入口\n2、输入金额并确认", "1、页面提示转账成功\n2、资产列表显示新记录"])
            clean_book.save(clean_target)
            dirty = run_path(dirty_target)
            clean = run_path(clean_target)
        self.assertEqual(dirty.returncode, 1, dirty.stdout)
        self.assertIn("ECHO: FAIL", dirty.stdout)
        self.assertIn("E-1", dirty.stdout)
        self.assertEqual(clean.returncode, 0, clean.stdout)
        self.assertIn("ECHO: PASS", clean.stdout)


if __name__ == "__main__":
    unittest.main()
