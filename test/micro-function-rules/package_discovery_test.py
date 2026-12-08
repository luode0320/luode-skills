import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"
sys.path.insert(0, str(SCRIPTS))
from micro_symbols import SymbolOptions, check_symbols, cleanup_analyzer


class PackageDiscoveryTest(unittest.TestCase):
    def test_old_sample_is_not_compiled_with_new_production(self):
        """验证旧契约样本不参与当前生产包编译和调用方盘点。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-01 隔离旧版才存在的接口。
        """
        try:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "go.mod").write_text("module example.local/check\n\ngo 1.20\n", encoding="utf-8")
                source = root / "internal/service/read.go"
                source.parent.mkdir(parents=True)
                source.write_text("package service\nfunc Read() int { return read_v1() }\nfunc read_v1() int { return 1 }\n", encoding="utf-8")
                sample = root / "test/internal/service/old/main.go"
                sample.parent.mkdir(parents=True)
                sample.write_text('package main\nimport "example.local/check/internal/service"\nfunc main() { service.OldOnly() }\n', encoding="utf-8")
                _, errors = check_symbols(root, SymbolOptions([source]))
                self.assertFalse(errors, errors)
                sample.write_text('package main\nimport "example.local/check/internal/removed"\nfunc main() { removed.OldOnly() }\n', encoding="utf-8")
                _, errors = check_symbols(root, SymbolOptions([source]))
                self.assertFalse(errors, errors)
        finally:
            cleanup_analyzer()

    def test_production_compile_failure_is_not_ignored(self):
        """验证排除测试包后仍对生产代码和生产依赖严格失败关闭。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-01 防止发现阶段吞掉生产错误。
        """
        try:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "go.mod").write_text("module example.local/check\n\ngo 1.20\n", encoding="utf-8")
                source = root / "internal/service/read.go"
                source.parent.mkdir(parents=True)
                source.write_text("package service\nfunc Read() int { return read_v1() }\nfunc read_v1() int { return missing }\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "符号分析失败"):
                    check_symbols(root, SymbolOptions([source]))
                source.write_text('package service\nimport "example.local/check/internal/missing"\nfunc Read() int { return missing.Read() }\n', encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "符号分析失败"):
                    check_symbols(root, SymbolOptions([source]))
        finally:
            cleanup_analyzer()


if __name__ == "__main__":
    unittest.main()
