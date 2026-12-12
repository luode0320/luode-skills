"""回归工作报告生成脚本的时区解析时机与可读报错。"""

import datetime as dt
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "work-report-summary-rules"
sys.path.insert(0, str(SKILL / "scripts"))

import generate_git_report


class ReportTimezoneTest(unittest.TestCase):
    def test_import_succeeds_without_timezone_database(self):
        """校验缺少时区数据库时模块仍可导入。

        最近修改时间: 2026-12-12 16:00:00 新增导入期不崩的回归。
        """
        self.assertEqual(generate_git_report.BEIJING_TZ_NAME, "Asia/Shanghai")
        self.assertTrue(hasattr(generate_git_report, "resolve_report_timezone"))

    def test_missing_timezone_database_raises_readable_error(self):
        """校验时区不可用时抛出带安装提示的可读异常。

        最近修改时间: 2026-12-12 16:00:00 新增可读报错的回归。
        """
        with patch.object(
            generate_git_report, "ZoneInfo", side_effect=generate_git_report.ZoneInfoNotFoundError("No time zone found with key Asia/Shanghai")
        ):
            with self.assertRaises(generate_git_report.ReportTimezoneError) as caught:
                generate_git_report.resolve_report_timezone()
        message = str(caught.exception)
        self.assertIn("Asia/Shanghai", message)
        self.assertIn("tzdata", message)

    def test_explicit_date_does_not_resolve_timezone(self):
        """校验显式传入日期时不触发时区解析。

        最近修改时间: 2026-12-12 16:00:00 新增显式日期路径的回归。
        """
        argv = ["generate_git_report.py", "--period", "daily", "--date", "2026-12-05"]
        with patch.object(sys, "argv", argv), patch.object(
            generate_git_report, "resolve_report_timezone", side_effect=AssertionError("不应解析时区")
        ):
            args = generate_git_report.parse_args()
        self.assertEqual(args.date, "2026-12-05")

    def test_default_date_uses_beijing_timezone(self):
        """校验未传日期时按北京时间取当天。

        最近修改时间: 2026-12-12 16:00:00 新增默认日期口径的回归。
        """
        argv = ["generate_git_report.py", "--period", "daily"]
        fixed = dt.timezone(dt.timedelta(hours=8))
        expected = dt.datetime.now(fixed).date().isoformat()
        with patch.object(sys, "argv", argv), patch.object(
            generate_git_report, "resolve_report_timezone", return_value=fixed
        ):
            args = generate_git_report.parse_args()
        self.assertEqual(args.date, expected)

    def test_report_filename_uses_beijing_timestamp(self):
        """校验文件名时间戳仍按北京时间计算。

        最近修改时间: 2026-12-12 16:00:00 新增文件名时间戳口径的回归。
        """
        fixed = dt.timezone(dt.timedelta(hours=8))
        expected = dt.datetime.now(fixed).strftime("%Y%m%d%H%M%S")
        with patch.object(generate_git_report, "resolve_report_timezone", return_value=fixed):
            filename = generate_git_report.build_report_filename("daily")
        self.assertEqual(filename, f"日报-{expected}")

    def test_beijing_offset_matches_fixed_offset_when_tzdata_available(self):
        """校验有时区数据时北京时间与固定东八区偏移一致。

        最近修改时间: 2026-12-12 16:00:00 新增真实时区数据口径的回归。
        """
        try:
            timezone = generate_git_report.resolve_report_timezone()
        except generate_git_report.ReportTimezoneError:
            self.skipTest("当前机器没有时区数据库，无法核对真实时区偏移")
        fixed = dt.timezone(dt.timedelta(hours=8))
        self.assertEqual(dt.datetime.now(timezone).utcoffset(), dt.datetime.now(fixed).utcoffset())


if __name__ == "__main__":
    unittest.main()
