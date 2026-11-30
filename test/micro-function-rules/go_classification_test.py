import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"
sys.path.insert(0, str(SCRIPTS))
from micro_symbols import SymbolOptions, check_symbols


class GoClassificationTest(unittest.TestCase):
    def test_business_entry_must_be_exported(self):
        """验证业务入口遵守导出命名约束。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证业务入口导出。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module example.local/check\n\ngo 1.20\n", encoding="utf-8")
            folder = root / "internal/service"
            folder.mkdir(parents=True)
            source = folder / "read.go"
            source.write_text("package service\nfunc read() int { return read_v1() }\nfunc read_v1() int { return 1 }\n", encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([source]))
            self.assertTrue(any("入口必须导出" in error for error in errors), errors)

    def test_archived_and_evidence_callers(self):
        """验证历史版本和已确认样本不计入生产调用方。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证引用分类。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module example.local/check\n\ngo 1.20\n", encoding="utf-8")
            folder = root / "internal/account/service"
            folder.mkdir(parents=True)
            shared = folder / "shared.go"
            shared.write_text("package service\nfunc Shared() int { return shared_v1() }\nfunc shared_v1() int { return 1 }\n", encoding="utf-8")
            caller = folder / "caller.go"
            caller.write_text("package service\nfunc Caller() int { return caller_v2() }\n// deprecated-by: caller_v2\nfunc caller_v1() int { return Shared() }\nfunc caller_v2() int { return Shared() }\n", encoding="utf-8")
            sample = root / "sample/main.go"
            sample.parent.mkdir()
            sample.write_text('package main\nimport s "example.local/check/internal/account/service"\nfunc main(){ _ = s.Shared() }\n', encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([shared, caller]))
            self.assertTrue(any("多个生产函数" in error for error in errors), errors)
            _, errors = check_symbols(root, SymbolOptions([shared, caller], ["sample/main.go"]))
            self.assertFalse(errors, errors)
            sample.unlink()
            caller.write_text(caller.read_text(encoding="utf-8").replace("deprecated-by: caller_v2", "deprecated-by: caller_v1"), encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([shared, caller]))
            self.assertTrue(any("过期链必须递增" in error for error in errors), errors)

    def test_utility_classification_requires_explicit_decision(self):
        """验证工具函数和待分类函数的处理。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证工具分类。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module example.local/check\n\ngo 1.20\n", encoding="utf-8")
            folder = root / "internal/service"
            folder.mkdir(parents=True)
            source = folder / "utility.go"
            source.write_text("package service\nfunc Convert(x int) int { return x + 1 }\n", encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([source]))
            self.assertTrue(any("分类待核" in error for error in errors), errors)
            source.write_text("package service\n// micro-function: utility 纯数字转换\nfunc Convert(x int) int { return x + 1 }\n", encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([source]))
            self.assertFalse(errors, errors)
            source.write_text("package service\n// micro-function: utility 数字转换\nfunc Convert(x int) int { println(x); return x }\n", encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([source]))
            self.assertTrue(any("分类待核" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
