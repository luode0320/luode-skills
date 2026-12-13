import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"
sys.path.insert(0, str(SCRIPTS))
from micro_history import Baseline, HistoryCheck, check_append_only, is_business_path, resolve_git_tree
from micro_scope import ScopeOptions, collect_scope, normalize_paths


class ScopeTest(unittest.TestCase):
    def test_migration_and_unclassified_changes(self):
        """验证迁移业务和未知变更不会被忽略。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 覆盖扫描范围。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "go.mod").write_text("module example.local/scope\n\ngo 1.20\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            base = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            migration = root / "database/migrate/write.go"
            migration.parent.mkdir(parents=True)
            migration.write_text("package migrate\nfunc Write() {}\n", encoding="utf-8")
            other = root / "orders/confirm.go"
            other.parent.mkdir()
            other.write_text("package orders\nfunc Confirm() {}\n", encoding="utf-8")
            baseline = Baseline(root, base)
            files, unknown, manual_review = collect_scope(baseline, ScopeOptions(".", [], set()))
            self.assertIn(migration, files)
            self.assertEqual(unknown, ["orders/confirm.go"])
            self.assertEqual(manual_review, [])
            baseline = Baseline(root, base, normalize_paths(root, ["orders"]))
            files, unknown, manual_review = collect_scope(baseline, ScopeOptions(".", [], set()))
            self.assertIn(other, files)
            self.assertEqual(unknown, [])
            self.assertEqual(manual_review, [])
            result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "micro_function.py"), "check",
                                     "--root", str(root), "--base", base, "--business-dir", ".",
                                     "--nonbusiness-path", "orders"], capture_output=True, text=True, encoding="utf-8")
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn("分类待核", result.stdout)

    def test_test_helpers_do_not_enter_history_check(self):
        """验证测试目录中的版本后缀不是生产版本。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 覆盖非生产路径。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            path = root / "test/service/helper.go"
            path.parent.mkdir(parents=True)
            path.write_text("package helper\nfunc helper_v1() int { return 1 }\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            base = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            path.write_text("package helper\nfunc helper_v1() int { return 2 }\n", encoding="utf-8")
            baseline = Baseline(root, base)
            self.assertFalse(is_business_path("test/service/helper.go", baseline))
            errors = []
            check_append_only(baseline, HistoryCheck(errors, {}))
            self.assertFalse(errors, errors)

    def test_baseline_tree_is_fixed_and_option_is_rejected(self):
        """验证基线固定并拒绝把选项当作引用。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 覆盖基线漂移和参数边界。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "go.mod").write_text("module example.local/fixed\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            tree = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            self.assertEqual(resolve_git_tree(root, tree), tree)
            with self.assertRaises(ValueError):
                resolve_git_tree(root, "--remote=invalid")

    def test_non_go_business_change_is_not_silently_skipped(self):
        """验证其他语言的业务变更不会获得 Go 检查通过。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 覆盖跨语言扫描边界。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "go.mod").write_text("module example.local/scope\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            base = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            source = root / "internal/service/handler.py"
            source.parent.mkdir(parents=True)
            source.write_text("def handle():\n    return 1\n", encoding="utf-8")
            _, unknown, manual_review = collect_scope(Baseline(root, base), ScopeOptions("internal", [], set()))
            # 1. 非 Go 业务变更不得被静默跳过，必须进入待人工核验列表。
            self.assertTrue(any("非 Go" in item for item in manual_review), manual_review)
            # 2. 它不属于「无法分类」，不该按扫描范围问题阻断整个仓库提交。
            self.assertEqual(unknown, [])
            # 3. CLI 层必须显式提示需人工核验，而不是报「未分类」阻断。
            result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "micro_function.py"), "check",
                                     "--root", str(root), "--base", base, "--business-dir", "internal"],
                                    capture_output=True, text=True, encoding="utf-8")
            self.assertIn("需人工核验", result.stdout)
            self.assertNotIn("未分类或不受支持的源码变更", result.stdout)


if __name__ == "__main__":
    unittest.main()
