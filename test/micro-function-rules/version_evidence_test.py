import importlib.util
import os
import subprocess
import tempfile
import unittest
import sys
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts/version_evidence.py"
SPEC = importlib.util.spec_from_file_location("version_evidence", SCRIPT)
EVIDENCE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EVIDENCE)
sys.path.insert(0, str(SCRIPT.parent))


class VersionEvidenceTest(unittest.TestCase):
    def test_go_execution_and_mutated_assertion(self):
        """验证真实 Go 测试与变异后的失败。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 新增真实运行回归。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module local/example\n\ngo 1.20\n", encoding="utf-8")
            source = root / "value.go"
            source.write_text("package sample\nfunc Value() int { return value_v1() }\nfunc value_v1() int { return 1 }\n", encoding="utf-8")
            path = root / "value_test.go"
            path.write_text('package sample\nimport "testing"\n' + ''.join(
                f'func TestValue_v1_{kind}(t *testing.T) {{ if Value() != 1 {{ t.Fatal("wrong") }} }}\n'
                for kind in ("Main", "Boundary", "Error")), encoding="utf-8")
            cases = {category: {"package": ".", "test": f"TestValue_v1_{kind}"} for category, kind in
                     (("主路径", "Main"), ("边界", "Boundary"), ("异常", "Error"))}
            env = dict(os.environ, GOPROXY="off", GOSUMDB="off", GOTOOLCHAIN="local", GOWORK="off")
            def runner(package, name):
                """运行隔离 Go 样本测试。

                [参数] package: 测试包; name: 测试名称
                [返回] 子进程结果
                最近修改时间: 2026-11-30 执行真实样本。
                """
                return subprocess.run(["go", "test", "-json", "-count=1", "-run", "^" + name + "$", package],
                                      cwd=root, env=env, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(EVIDENCE.verify_version_tests({"internal/service.Value_v1": cases}, runner), [])
            source.write_text("package sample\nfunc Value() int { return value_v2() }\nfunc value_v2() int { return 1 }\n", encoding="utf-8")
            path.write_text(path.read_text(encoding="utf-8").replace("_v1_", "_v2_"), encoding="utf-8")
            cases_v2 = {category: {"package": ".", "test": case["test"].replace("_v1_", "_v2_")}
                        for category, case in cases.items()}
            self.assertEqual(EVIDENCE.verify_version_tests({"internal/service.Value_v2": cases_v2}, runner), [])
            path.write_text(path.read_text(encoding="utf-8").replace("Value() != 1", "Value() != 2"), encoding="utf-8")
            self.assertTrue(EVIDENCE.verify_version_tests({"internal/service.Value_v2": cases_v2}, runner))

    def test_missing_evidence_fails(self):
        """验证缺少可执行证据时拒绝通过。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 新增失败关闭回归。
        """
        self.assertTrue(EVIDENCE.verify_version_tests({}, None))
        self.assertTrue(EVIDENCE.verify_contract((None, None)))
        cases = {name: {"package": ".", "test": "TestValue_v1_" + suffix} for name, suffix in
                 (("主路径", "Main"), ("边界", "Boundary"), ("异常", "Error"))}
        self.assertTrue(EVIDENCE.verify_version_tests({"v1": cases}, lambda *_: None))
        wrong = {name: {"package": ".", "test": "TestValue_v10_" + suffix} for name, suffix in
                 (("主路径", "Main"), ("边界", "Boundary"), ("异常", "Error"))}
        self.assertTrue(EVIDENCE.verify_version_tests({"x/service.Value_v1": wrong}, lambda *_: None))

    def test_contract_compares_executed_versions(self):
        """验证旧新入口执行结果的比较。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 新增契约对照回归。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            env = dict(os.environ, GOPROXY="off", GOSUMDB="off", GOTOOLCHAIN="local", GOWORK="off")
            for name, version, value in (("old", 1, 17), ("new", 2, 17), ("wrong", 2, 18)):
                (root / f"{name}.go").write_text(
                    f'package main\nimport "fmt"\nfunc Read() int {{ return read_v{version}() }}\n'
                    f'func read_v{version}() int {{ return {value} }}\n'
                    'func main() { fmt.Println(Read()) }\n', encoding="utf-8")

            def execute(name):
                """执行隔离的 Go 版本样本。

                [参数] name: 版本文件名
                [返回] 子进程结果
                最近修改时间: 2026-11-30 执行真实版本对照。
                """
                return subprocess.run(["go", "run", str(root / f"{name}.go")], cwd=root,
                                      env=env, capture_output=True, text=True, encoding="utf-8")

            old = lambda: execute("old")
            new = lambda: execute("new")
            wrong = lambda: execute("wrong")
            self.assertEqual(EVIDENCE.verify_contract((old, new)), [])
            self.assertTrue(EVIDENCE.verify_contract((old, wrong)))
            self.assertEqual(EVIDENCE.verify_contract((old, wrong), {"old": "17\n", "new": "18\n"}), [])
            self.assertTrue(EVIDENCE.verify_contract((old, wrong), {"old": "17\n", "new": "19\n"}))

    def test_cli_executes_local_samples_and_rejects_escape(self):
        """验证证据入口实际运行样本并拒绝越界。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证命令行及路径边界。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module local/example\n\ngo 1.20\n", encoding="utf-8")
            source = root / "internal/service"
            source.mkdir(parents=True)
            (source / "value.go").write_text("package service\nfunc Value() int { return value_v1() }\nfunc value_v1() int { return 1 }\n", encoding="utf-8")
            mirror = root / "test/internal/service"
            mirror.mkdir(parents=True)
            (mirror / "value_test.go").write_text('package service_test\nimport "testing"\nimport "local/example/internal/service"\n' + ''.join(
                f'// [{tag}]\nfunc TestValue_v1_{kind}(t *testing.T) {{ if service.Value() != 1 {{ t.Fatal("wrong") }} }}\n'
                for kind, tag in (("Main", "主路径"), ("Boundary", "边界"), ("Error", "异常"))), encoding="utf-8")
            for name in ("old", "new"):
                (root / "test/internal/service/contract_samples" / name).mkdir(parents=True)
                (root / "test/internal/service/contract_samples" / name / "main.go").write_text('package main\nimport "fmt"\nfunc main() { fmt.Println(1) }\n', encoding="utf-8")
            cases = {category: {"package": "./test/internal/service", "test": f"TestValue_v1_{kind}"} for category, kind in
                     (("主路径", "Main"), ("边界", "Boundary"), ("异常", "Error"))}
            import json
            spec = root / "spec.json"
            data = {"versions": {"internal/service.value_v1": cases}, "old": "test/internal/service/contract_samples/old/main.go", "new": "test/internal/service/contract_samples/new/main.go"}
            spec.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            cli = SCRIPT.parent / "micro_evidence_cli.py"
            command = ["python", "-B", str(cli), "--root", str(root), "--spec", str(spec)]
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            data["versions"] = {"internal/service.missing_v1": cases}
            spec.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            data["versions"] = {"internal/service.value_v1": cases}
            spec.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            (root / "test/internal/service/contract_samples/new/main.go").write_text('package main\nimport "fmt"\nfunc main() { fmt.Println(2) }\n', encoding="utf-8")
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            data["old"], data["new"] = None, "test/internal/service/contract_samples/new/main.go"
            spec.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            data["new"] = None
            spec.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            (source / "value.go").write_text("package service\nfunc Value() int { return value_v2() }\nfunc value_v1() int { return 1 }\nfunc value_v2() int { return 2 }\n", encoding="utf-8")
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            data["old"] = "../outside.go"
            spec.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)

    def test_ast_proof_rejects_dead_code_and_empty_test(self):
        """验证入口断言和样本输出的受限语法证据。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 覆盖死代码及空测试。
        """
        checker = SCRIPT.parent / "evidence_ast"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "sample.go"
            (root / "go.mod").write_text("module local\n\ngo 1.20\n", encoding="utf-8")
            (root / "service").mkdir()
            (root / "service/value.go").write_text("package service\nfunc Value(...any) int { return 1 }\n", encoding="utf-8")
            env = dict(os.environ, GOPROXY="off", GOSUMDB="off", GOTOOLCHAIN="local", GOWORK="off")
            command = ["go", "run", *map(str, sorted(checker.glob("*.go"))), "-file", str(source), "-function", "main", "-import", "local/service", "-entry", "Value", "-mode", "main"]
            source.write_text('package main\nimport "fmt"\nimport "local/service"\nfunc main(){ fmt.Println(service.Value()) }\n', encoding="utf-8")
            self.assertEqual(subprocess.run(command, cwd=root, env=env, capture_output=True).returncode, 0)
            source.write_text('package main\nimport "fmt"\nimport "local/service"\nfunc main(){ fmt.Println(service.Value(-1, "abc", true, nil)) }\n', encoding="utf-8")
            import json
            evidence = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(json.loads(evidence.stdout), ["-1", '"abc"', "true", "nil"])
            source.write_text('package main\nimport "fmt"\nimport "local/service"\nfunc main(){ fmt.Println(service.Value(-2, "abc", true, nil)) }\n', encoding="utf-8")
            different = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, encoding="utf-8")
            self.assertNotEqual(json.loads(evidence.stdout), json.loads(different.stdout))
            source.write_text('package main\nimport "fmt"\nimport "local/service"\nfunc main(){ fmt.Println(service.Value(1 + 2)) }\n', encoding="utf-8")
            self.assertNotEqual(subprocess.run(command, cwd=root, env=env, capture_output=True).returncode, 0)
            source.write_text('package main\nimport "fmt"\nimport "local/service"\nfunc unused(){ service.Value() }\nfunc main(){ fmt.Println(999) }\n', encoding="utf-8")
            self.assertNotEqual(subprocess.run(command, cwd=root, env=env, capture_output=True).returncode, 0)
            test_command = command.copy()
            test_command[test_command.index("main", test_command.index("-function"))] = "TestValue_v1_Main"
            test_command[-1] = "test"
            test_command.extend(["-category", "主路径"])
            source.write_text('package x\nimport "local/service"\nimport "testing"\n// [主路径]\nfunc TestValue_v1_Main(t *testing.T) { if service.Value() != 1 { t.Fatal("bad") } }\n', encoding="utf-8")
            self.assertEqual(subprocess.run(test_command, cwd=root, env=env, capture_output=True).returncode, 0)
            source.write_text('package x\nimport "local/service"\nimport "testing"\nfunc TestValue_v1_Main(t *testing.T) { /* [主路径] */ if service.Value() != 1 { t.Fatal("bad") } }\n', encoding="utf-8")
            self.assertEqual(subprocess.run(test_command, cwd=root, env=env, capture_output=True).returncode, 0)
            source.write_text('package x\nimport "local/service"\nimport "testing"\n// [边界]\nfunc TestValue_v1_Main(t *testing.T) { if service.Value() != 1 { t.Fatal("bad") } }\n// [主路径]\nfunc TestOther(t *testing.T) {}\n', encoding="utf-8")
            self.assertNotEqual(subprocess.run(test_command, cwd=root, env=env, capture_output=True).returncode, 0)
            source.write_text('package x\nimport "local/service"\nimport "testing"\n// [主路径] [边界]\nfunc TestValue_v1_Main(t *testing.T) { if service.Value() != 1 { t.Fatal("bad") } }\n', encoding="utf-8")
            self.assertNotEqual(subprocess.run(test_command, cwd=root, env=env, capture_output=True).returncode, 0)
            source.write_text('package x\nimport "testing"\nfunc TestValue_v1_Main(t *testing.T) {}\n', encoding="utf-8")
            self.assertNotEqual(subprocess.run(test_command, cwd=root, env=env, capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
