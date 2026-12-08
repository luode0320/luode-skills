"""验证同轮新增多个版本时的证据范围。"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"
sys.path.insert(0, str(SCRIPTS))

from micro_evidence_scope import required_versions
from micro_gate import EvidenceOptions, check_evidence
from micro_history import Baseline
from micro_symbols import SymbolOptions, check_symbols, cleanup_analyzer


class VersionScopeTest(unittest.TestCase):
    def test_intermediate_version_has_no_active_evidence_requirement(self):
        """验证有效过期链仅要求活跃版本，但契约对照不可省略。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-01 覆盖同轮新增多个版本。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "go.mod").write_text("module example.local/scope\n\ngo 1.20\n", encoding="utf-8")
            source = root / "internal/service/read.go"
            source.parent.mkdir(parents=True)
            source.write_text("package service\nfunc Read() int { return read_v1() }\n"
                              "func read_v1() int { return 1 }\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            tree = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            source.write_text("package service\nfunc Read() int { return read_v3() }\n"
                              "// deprecated-by: read_v2\nfunc read_v1() int { return 1 }\n"
                              "// deprecated-by: read_v3\nfunc read_v2() int { return 2 }\n"
                              "func read_v3() int { return 3 }\n", encoding="utf-8")
            baseline = Baseline(root, tree)
            required, contracts = required_versions(baseline, {})
            self.assertEqual(required, {"internal/service.read_v3"})
            self.assertEqual(contracts, required)
            self.assertTrue(check_evidence(baseline, EvidenceOptions({}, [], False)))
            _, errors = check_symbols(root, SymbolOptions([source]))
            self.assertFalse(errors, errors)
            source.write_text(source.read_text(encoding="utf-8").replace("deprecated-by: read_v3", "deprecated-by: read_v2"), encoding="utf-8")
            required, _ = required_versions(baseline, {})
            self.assertIn("internal/service.read_v2", required)
            _, errors = check_symbols(root, SymbolOptions([source]))
            self.assertTrue(any("过期链必须递增" in error for error in errors), errors)

    @classmethod
    def tearDownClass(cls):
        """清理测试中编译的检查器。

        [参数] cls: 测试类
        [返回] 无
        最近修改时间: 2026-12-01 清理临时分析器。
        """
        cleanup_analyzer()


if __name__ == "__main__":
    unittest.main()
