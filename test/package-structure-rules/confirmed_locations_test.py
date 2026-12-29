"""项目位置确认的目录边界回归。"""

import argparse
import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "package-structure-rules/scripts/placement_catalog.py"
SPEC = importlib.util.spec_from_file_location("placement_confirmed", SCRIPT)
placement = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(placement)


class ConfirmedLocationsTests(unittest.TestCase):
    """验证批准范围、邻接路径与清单错误。"""

    def setUp(self):
        """验证项目确认清单行为。

        [参数] self：当前测试实例。
        [返回] 无；断言失败时报告错误。
        最近修改时间：2026-12-28 18:00:00；验证项目位置确认。
        """
        self.catalog = placement.load_catalog()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.file = self.root / ".placement-confirmed.json"

    def test_approved_direct_file_only(self):
        """验证项目确认清单行为。

        [参数] self：当前测试实例。
        [返回] 无；断言失败时报告错误。
        最近修改时间：2026-12-28 18:00:00；验证项目位置确认。
        """
        self.file.write_text(json.dumps({"version": 1, "locations": [{
            "path": "database/model/statdb", "extensions": [".go"], "reason": "用户确认统计模型",
        }]}), encoding="utf-8")
        entries, errors = placement.load_confirmed_locations(self.root, self.catalog)
        self.assertEqual([], errors)
        check = lambda path: placement.check_confirmed_path(self.catalog, path, True, "backend", "go", entries)
        self.assertEqual([], check("database/model/statdb/new.go"))
        self.assertTrue(check("database/model/statdb2/new.go"))
        self.assertTrue(check("database/model/statdb/new.sql"))
        self.assertTrue(check("database/model/statdb/nested/new.go"))
        self.assertTrue(check("database/scripts/sql/other.go"))

    def test_invalid_or_forbidden_approval_rejected(self):
        """验证项目确认清单行为。

        [参数] self：当前测试实例。
        [返回] 无；断言失败时报告错误。
        最近修改时间：2026-12-28 18:00:00；验证项目位置确认。
        """
        for value in ("../escape", "config/embedded", "/absolute"):
            self.file.write_text(json.dumps({"version": 1, "locations": [{
                "path": value, "extensions": [".go"], "reason": "确认",
            }]}), encoding="utf-8")
            _, errors = placement.load_confirmed_locations(self.root, self.catalog)
            self.assertTrue(errors, value)
        self.file.write_text(json.dumps({"version": True, "locations": []}), encoding="utf-8")
        self.assertTrue(placement.load_confirmed_locations(self.root, self.catalog)[1])
        self.file.write_text("{", encoding="utf-8")
        _, errors = placement.load_confirmed_locations(self.root, self.catalog)
        self.assertTrue(errors)

    def test_diff_keeps_unapproved_sibling_blocking(self):
        """验证项目确认清单行为。

        [参数] self：当前测试实例。
        [返回] 无；断言失败时报告错误。
        最近修改时间：2026-12-28 18:00:00；验证项目位置确认。
        """
        self.file.write_text(json.dumps({"version": 1, "locations": [{
            "path": "database/model/statdb", "extensions": [".go"], "reason": "确认模型",
        }]}), encoding="utf-8")
        args = argparse.Namespace(root=str(self.root), policy="strict", project_kind="backend", language="go", diff_only=True)
        changed = [("database/model/statdb/new.go", True), ("database/model/other/new.go", True)]
        with patch.object(placement, "git_changed_paths", return_value=(changed, set(), [])), contextlib.redirect_stdout(io.StringIO()) as output:
            result = placement.command_check(self.catalog, args)
        payload = json.loads(output.getvalue())
        self.assertEqual(2, result)
        self.assertTrue(any("database/model/other/new.go" in error for error in payload["errors"]))
        self.assertFalse(any("database/model/statdb/new.go" in error for error in payload["errors"]))

    def test_full_cli_respects_confirmed_locations(self):
        """验证项目确认清单行为。

        [参数] self：当前测试实例。
        [返回] 无；断言失败时报告错误。
        最近修改时间：2026-12-28 18:00:00；验证项目位置确认。
        """
        for relative in ("Dockerfile", "AGENTS.md", "database/model/statdb/item.go", "database/scripts/sql/embed.go", "database/scripts/sql/README.md"):
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("test", encoding="utf-8")
        self.file.write_text(json.dumps({"version": 1, "locations": [
            {"path": "database/model/statdb", "extensions": [".go"], "reason": "确认模型"},
            {"path": "database/scripts/sql", "extensions": [".go", ".md"], "reason": "确认资源"},
        ]}), encoding="utf-8")
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), "check", "--root", str(self.root),
            "--policy", "strict", "--project-kind", "backend", "--language", "go"],
            capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])

    def test_no_approval_does_not_modify_checks(self):
        """验证项目确认清单行为。

        [参数] self：当前测试实例。
        [返回] 无；断言失败时报告错误。
        最近修改时间：2026-12-28 18:00:00；验证项目位置确认。
        """
        entries, errors = placement.load_confirmed_locations(self.root, self.catalog)
        self.assertEqual([], errors)
        self.assertEqual([], entries)
        self.assertTrue(placement.check_confirmed_path(self.catalog, "database/model/statdb/new.go", True, "backend", "go", entries))


if __name__ == "__main__":
    unittest.main()
