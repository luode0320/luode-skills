import sys
import subprocess
import tempfile
import unittest
import json
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"
sys.path.insert(0, str(SCRIPTS))
from micro_symbols import analyze_symbols, check_symbols, source_declarations, SymbolOptions, unverifiable_symbols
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

    def test_dynamic_dispatch_is_narrowed_not_fatal(self):
        """验证接口与反射只收窄受影响符号，不作废整轮检查。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-09 接口信号保留但影响面收窄到符号级。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module example.local/dynamic\n\ngo 1.20\n", encoding="utf-8")
            parent = root / "internal/service"
            parent.mkdir(parents=True)
            source = parent / "unit.go"
            source.write_text("package service\ntype Source interface { Read() int }\n"
                              "func Fetch(s Source) int { return s.Read() }\n", encoding="utf-8")
            data = analyze_symbols(root)
            self.assertTrue(data.get("interface_uses"), "接口分派信号必须仍被采集，不得静默放过")
            self.assertNotIn("internal/service.Fetch", unverifiable_symbols(data),
                             "接口分派不得波及包级自由函数")
            source.write_text("package service\nimport \"reflect\"\n"
                              "func Read() int { return read_v1() }\n"
                              "func read_v1() int { return int(reflect.ValueOf(1).Int()) }\n", encoding="utf-8")
            data = analyze_symbols(root)
            self.assertTrue(data.get("reflection"), "反射信号必须仍被采集，不得静默放过")
            self.assertIn("internal/service.Read", unverifiable_symbols(data))
            _, errors = check_symbols(root, SymbolOptions([source]))
            self.assertTrue(any("不可核验" in error for error in errors), errors)
            source.write_text("package service\nimport \"reflect\"\n"
                              "// exemption: single-caller 反射取值需运行时核对\n"
                              "func Read() int { return read_v1() }\n"
                              "func read_v1() int { return int(reflect.ValueOf(1).Int()) }\n", encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([source]))
            self.assertFalse(any("不可核验" in error for error in errors), errors)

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
            source.write_text("// exemption: single-file 验证共享变量\npackage service\nvar shared int\n"
                              "func First() int { return first_v1() }\nfunc first_v1() int { shared++; return shared }\n"
                              "func Second() int { return second_v1() }\nfunc second_v1() int { return shared }\n", encoding="utf-8")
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
            source.write_text("package service\nfunc Read() int { return read_v3() }\n"
                              "// deprecated-by: read_v2\nfunc read_v1() int { return 1 }\n"
                              "// deprecated-by: read_v3\nfunc read_v2() int { return 1 }\n"
                              "func read_v3() int { return 1 }\n", encoding="utf-8")
            baseline = Baseline(root, base)
            required, contracts = required_versions(baseline, {})
            self.assertEqual(required, {"internal/service.read_v3"})
            self.assertEqual(contracts, required)
            self.assertTrue(check_evidence(baseline, EvidenceOptions({}, [], False)))
            for name in ("old", "new"):
                sample = root / "test/internal/service/contract_samples" / name
                sample.mkdir(parents=True)
                (sample / "main.go").write_text('package main\nimport ("fmt"; s "example.local/scope/internal/service")\n'
                                                'func main() { fmt.Println(s.Read()) }\n', encoding="utf-8")
            spec = {"versions": {"internal/service.read_v3": {}}, "old": "test/internal/service/contract_samples/old/main.go", "new": "test/internal/service/contract_samples/new/main.go"}
            self.assertEqual(check_contract_identity(baseline, ContractIdentity({}, spec)), [])
            tests = root / "test/internal/service"
            tests.mkdir(parents=True, exist_ok=True)
            (tests / "read_test.go").write_text('package service_test\nimport ("testing"; s "example.local/scope/internal/service")\n'
                + ''.join(f'// [{tag}]\nfunc TestRead_v3_{part}(t *testing.T) {{ if s.Read()!=1 {{ t.Fatal("wrong") }} }}\n'
                          for part, tag in (("Main", "主路径"), ("Boundary", "边界"), ("Error", "异常"))), encoding="utf-8")
            spec["versions"]["internal/service.read_v3"] = {
                category: {"package": "./test/internal/service", "test": f"TestRead_v3_{part}"}
                for category, part in (("主路径", "Main"), ("边界", "Boundary"), ("异常", "Error"))}
            manifest = root / "evidence.json"
            manifest.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
            command = [sys.executable, "-B", str(SCRIPTS / "micro_function.py"), "check", "--root", str(root),
                       "--base", base, "--local-verified", "--evidence", str(manifest),
                       "--nonbusiness-path", "test/internal/service/contract_samples"]
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            _, errors = check_symbols(root, SymbolOptions([source], ["test/internal/service/contract_samples/old/main.go", "test/internal/service/contract_samples/new/main.go"]))
            self.assertFalse(errors, errors)
            production.write_text(production.read_text(encoding="utf-8") + "func another() { _ = s.Read() }\n", encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([source], ["test/internal/service/contract_samples/old/main.go", "test/internal/service/contract_samples/new/main.go"]))
            self.assertTrue(any("多个生产函数" in error for error in errors), errors)
            production.write_text('package main\nimport s "example.local/scope/internal/service"\nfunc main() { _ = s.Read() }\n', encoding="utf-8")
            (root / "test/internal/service/contract_samples/new/main.go").write_text('package main\nimport "fmt"\nfunc main() { fmt.Println(1) }\n', encoding="utf-8")
            self.assertTrue(check_contract_identity(baseline, ContractIdentity({}, spec)))
            result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            self.assertNotEqual(result.returncode, 0)




    def test_helper_assist_functions_are_legal_in_unit_file(self):
        """验证 helper 辅助函数可在业务文件内合法存在且必须文件私有。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-09 缺口 A 修补：新增 helper 类别。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module example.local/helper\n\ngo 1.20\n", encoding="utf-8")
            parent = root / "internal/service"
            parent.mkdir(parents=True)
            unit = parent / "create_order.go"
            body = ("package service\n\n"
                    "func CreateOrder() int { return createOrder_v1() }\n\n"
                    "func createOrder_v1() int { return buildOrderItems() }\n\n"
                    "// micro-function: helper 订单明细子步骤\n"
                    "func buildOrderItems() int { return 1 }\n")
            unit.write_text(body, encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([unit]))
            self.assertFalse(errors, errors)
            (parent / "outside.go").write_text(
                "package service\nfunc Outside() int { return buildOrderItems() }\n", encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([unit]))
            self.assertTrue(any("helper 边界" in error for error in errors), errors)
            unit.write_text(body.replace("// micro-function: helper 订单明细子步骤\n", ""), encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([unit]))
            self.assertTrue(any("分类待核" in error for error in errors), errors)


    def test_helper_change_requires_evidence_for_calling_version(self):
        """验证改 helper 等价于改调用它的版本，不得绕过证据门禁。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-09 缺口 F 修补：helper 变更展开到所属版本。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "go.mod").write_text("module example.local/helpergate\n\ngo 1.20\n", encoding="utf-8")
            parent = root / "internal/service"
            parent.mkdir(parents=True)
            unit = parent / "create_order.go"

            def body(value):
                return ("package service\n\n"
                        "func CreateOrder() int { return createOrder_v1() }\n\n"
                        "func createOrder_v1() int { return buildOrderItems() }\n\n"
                        "// micro-function: helper 订单明细子步骤\n"
                        f"func buildOrderItems() int {{ return {value} }}\n")

            unit.write_text(body(1), encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            base = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            self.assertEqual(required_versions(Baseline(root, base), {}), (set(), set()))
            unit.write_text(body(999), encoding="utf-8")
            required, contracts = required_versions(Baseline(root, base), {})
            self.assertEqual(required, {"internal/service.createOrder_v1"})
            self.assertEqual(contracts, required)

    def test_helper_and_utility_cannot_both_be_declared(self):
        """验证 helper 与 utility 双声明被拒绝，不得静默按 utility 放行。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-09 缺口 K 修补：双声明必须二选一。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module example.local/dual\n\ngo 1.20\n", encoding="utf-8")
            parent = root / "internal/service"
            parent.mkdir(parents=True)
            unit = parent / "double.go"
            unit.write_text("package service\n\n"
                            "// micro-function: utility 纯转换\n"
                            "// micro-function: helper 子步骤\n"
                            "func Double(value int) int { return value * 2 }\n", encoding="utf-8")
            _, errors = check_symbols(root, SymbolOptions([unit]))
            self.assertTrue(any("必须二选一" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
