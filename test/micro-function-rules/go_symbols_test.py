import sys
import subprocess
import tempfile
import unittest
import json
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"
sys.path.insert(0, str(SCRIPTS))
from micro_symbols import check_symbols, source_declarations, SymbolOptions
from micro_history import Baseline
from micro_gate import EvidenceOptions, check_evidence
from micro_evidence_scope import required_versions
from micro_contract_identity import ContractIdentity, check_contract_identity


class GoSymbolsTest(unittest.TestCase):
    def test_type_identity_and_caller_count(self):
        """验证跨包同名和同文件多调用方。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证 Go 类型身份。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module example.local/sample\n\ngo 1.20\n", encoding="utf-8")
            files = []
            for name in ("alpha", "beta"):
                parent = root / "internal" / name / "service"
                parent.mkdir(parents=True)
                unit = parent / "read.go"
                unit.write_text("package service\nfunc Read() int { return read_v1() }\nfunc read_v1() int { return 1 }\n", encoding="utf-8")
                (parent / "use.go").write_text("package service\nfunc Caller() int { return Read() }\n", encoding="utf-8")
                files.append(unit)
            shared, errors = check_symbols(root, SymbolOptions(files))
            self.assertFalse(shared, errors)
            self.assertFalse(errors, errors)
            caller = files[0].parent / "use.go"
            caller.write_text(caller.read_text(encoding="utf-8") + "func Second() int { return Read() }\n", encoding="utf-8")
            shared, errors = check_symbols(root, SymbolOptions(files))
            self.assertIn("Read", shared)
            self.assertTrue(any("alpha" in error and "多个" in error for error in errors), errors)
            renamed = files[1].with_name("wrong.go")
            files[1].rename(renamed)
            _, errors = check_symbols(root, SymbolOptions([renamed]))
            self.assertTrue(any("文件名与入口" in error for error in errors), errors)

    def test_version_tokens_preserve_string_literals(self):
        """验证网址中的双斜线被纳入版本比较。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证词法对比。
        """
        before = source_declarations('package sample\nfunc read_v1() string { return "http://a" }\n')
        after = source_declarations('package sample\nfunc read_v1() string { return "http://b" }\n')
        self.assertNotEqual(before[0]["tokens"], after[0]["tokens"])

    def test_dynamic_dispatch_is_not_reported_as_verified(self):
        """验证接口调用不能静默判定为完整检查。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证动态调用失败关闭。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module example.local/dynamic\n\ngo 1.20\n", encoding="utf-8")
            parent = root / "internal/service"
            parent.mkdir(parents=True)
            source = parent / "unit.go"
            source.write_text("package service\ntype Source interface { Read() int }\n"
                              "func Fetch(s Source) int { return s.Read() }\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "接口动态分派"):
                check_symbols(root, SymbolOptions([source]))
            source.write_text('package service\nimport "reflect"\nfunc Fetch() int64 { return reflect.ValueOf(1).Int() }\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "反射"):
                check_symbols(root, SymbolOptions([source]))

    def test_shared_package_variable_is_rejected(self):
        """验证通过类型身份发现共享包级状态。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证状态共享限制。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module example.local/state\n\ngo 1.20\n", encoding="utf-8")
            parent = root / "internal/service"
            parent.mkdir(parents=True)
            source = parent / "unit.go"
            source.write_text("package service\nvar shared int\nfunc First() int { return shared }\n"
                              "func Second() int { return shared }\n", encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([source]))
            self.assertTrue(any("包级变量" in error for error in errors), errors)

    def test_changed_version_requires_executed_evidence(self):
        """验证版本切换与实际证据范围对账。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证无证据失败关闭。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "go.mod").write_text("module example.local/scope\n\ngo 1.20\n", encoding="utf-8")
            parent = root / "internal/service"
            parent.mkdir(parents=True)
            source = parent / "read.go"
            source.write_text("package service\nfunc Read() int { return read_v1() }\nfunc read_v1() int { return 1 }\n", encoding="utf-8")
            production = root / "production/main.go"
            production.parent.mkdir()
            production.write_text('package main\nimport s "example.local/scope/internal/service"\nfunc main() { _ = s.Read() }\n', encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            base = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            source.write_text("package service\nfunc Read() int { return read_v2() }\n"
                              "// deprecated-by: read_v2\nfunc read_v1() int { return 1 }\n"
                              "func read_v2() int { return 1 }\n", encoding="utf-8")
            baseline = Baseline(root, base)
            required, contracts = required_versions(baseline, {})
            self.assertEqual(required, {"internal/service.read_v2"})
            self.assertEqual(contracts, required)
            self.assertTrue(check_evidence(baseline, EvidenceOptions({}, [], False)))
            for name in ("old", "new"):
                sample = root / "testdata" / name
                sample.mkdir(parents=True)
                (sample / "main.go").write_text('package main\nimport ("fmt"; s "example.local/scope/internal/service")\n'
                                                'func main() { fmt.Println(s.Read()) }\n', encoding="utf-8")
            spec = {"versions": {"internal/service.read_v2": {}}, "old": "testdata/old/main.go", "new": "testdata/new/main.go"}
            self.assertEqual(check_contract_identity(baseline, ContractIdentity({}, spec)), [])
            tests = root / "test/internal/service"
            tests.mkdir(parents=True)
            (tests / "read_test.go").write_text('package service_test\nimport ("testing"; s "example.local/scope/internal/service")\n'
                + ''.join(f'// [{tag}]\nfunc TestRead_v2_{part}(t *testing.T) {{ if s.Read()!=1 {{ t.Fatal("wrong") }} }}\n'
                          for part, tag in (("Main", "主路径"), ("Boundary", "边界"), ("Error", "异常"))), encoding="utf-8")
            spec["versions"]["internal/service.read_v2"] = {
                category: {"package": "./test/internal/service", "test": f"TestRead_v2_{part}"}
                for category, part in (("主路径", "Main"), ("边界", "Boundary"), ("异常", "Error"))}
            manifest = root / "evidence.json"
            manifest.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
            command = [sys.executable, "-B", str(SCRIPTS / "micro_function.py"), "check", "--root", str(root),
                       "--base", base, "--local-verified", "--evidence", str(manifest),
                       "--nonbusiness-path", "testdata"]
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            _, errors = check_symbols(root, SymbolOptions([source], ["testdata/old/main.go", "testdata/new/main.go"]))
            self.assertFalse(errors, errors)
            production.write_text(production.read_text(encoding="utf-8") + "func another() { _ = s.Read() }\n", encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([source], ["testdata/old/main.go", "testdata/new/main.go"]))
            self.assertTrue(any("多个生产函数" in error for error in errors), errors)
            production.write_text('package main\nimport s "example.local/scope/internal/service"\nfunc main() { _ = s.Read() }\n', encoding="utf-8")
            (root / "testdata/new/main.go").write_text('package main\nimport "fmt"\nfunc main() { fmt.Println(1) }\n', encoding="utf-8")
            self.assertTrue(check_contract_identity(baseline, ContractIdentity({}, spec)))
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            self.assertNotEqual(result.returncode, 0)




if __name__ == "__main__":
    unittest.main()
