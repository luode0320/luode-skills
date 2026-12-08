import subprocess
import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"))


class VersionSnapshotTest(unittest.TestCase):
    def test_cli_attempts_both_cleanups_on_failure(self):
        """验证任一清理失败都不影响另一项执行。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 检查独立命令清理失败。
        """
        import contextlib
        import io
        from unittest.mock import patch
        import micro_evidence_cli
        with tempfile.TemporaryDirectory() as directory:
            spec = Path(directory) / "spec.json"
            spec.write_text("{}", encoding="utf-8")
            for failed in ("cleanup_ast_cache", "cleanup_analyzer"):
                with patch.object(sys, "argv", ["evidence", "--root", directory, "--spec", str(spec)]), \
                     patch.object(micro_evidence_cli, "run_evidence", return_value=[]), \
                     patch.object(micro_evidence_cli, "cleanup_ast_cache") as first, \
                     patch.object(micro_evidence_cli, "cleanup_analyzer") as second, \
                     contextlib.redirect_stdout(io.StringIO()):
                    (first if failed == "cleanup_ast_cache" else second).side_effect = OSError("blocked")
                    self.assertEqual(micro_evidence_cli.main(), 1)
                    first.assert_called_once()
                    second.assert_called_once()

    def test_ast_binary_reused_and_cleaned(self):
        """验证进程内复用和进程退出清理。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 验证语法检查器临时二进制生命周期。
        """
        script = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"
        code = ("import sys,hashlib; from pathlib import Path; sys.path.insert(0,sys.argv[1]); "
                "from micro_evidence_ast import ast_binary,cleanup_ast_cache; "
                "s=Path(sys.argv[1])/'evidence_ast/main.go'; h=hashlib.sha256(s.read_bytes()).hexdigest(); "
                "a=ast_binary(Path(sys.argv[2]),h); b=ast_binary(Path(sys.argv[2]),h); "
                "assert a==b and a.is_file(); cleanup_ast_cache(); assert not a.exists(); print(a)")
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(["python", "-B", "-c", code, str(script), directory], capture_output=True,
                                    text=True, encoding="utf-8", timeout=120)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(Path(result.stdout.strip()).exists())

    def test_ast_cleanup_failure_is_reported(self):
        """验证清理失败不会被忽略。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 覆盖临时目录清理失败。
        """
        from unittest.mock import Mock
        import micro_evidence_ast
        directory = Mock()
        directory.cleanup.side_effect = OSError("blocked")
        micro_evidence_ast._directories.append(directory)
        try:
            with self.assertRaises(OSError):
                micro_evidence_ast.cleanup_ast_cache()
        finally:
            micro_evidence_ast._directories.remove(directory)

    def test_historical_dependency_uses_git_snapshot(self):
        """验证旧版使用 Git 基线中的依赖。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-11-30 覆盖历史依赖漂移。
        """
        from micro_contract_identity import ContractIdentity, check_contract_identity
        from micro_history import Baseline
        from micro_evidence_cli import EvidenceRequest, run_evidence
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / "go.mod").write_text("module local/example\n\ngo 1.20\n", encoding="utf-8")
            production = root / "internal/service"
            production.mkdir(parents=True)
            old = "func Value() int { return value_v1() }\nfunc value_v1() int { return helper() }\nfunc helper() int { return 1 }\n"
            (production / "value.go").write_text("package service\n" + old, encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            base = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
            current = old.replace("return value_v1()", "return value_v2()").replace("return 1", "return 77") + "func value_v2() int { return 2 }\n"
            (production / "value.go").write_text("package service\n" + current, encoding="utf-8")
            for name in ("old", "new"):
                folder = root / "test/internal/service/contract_samples" / name
                folder.mkdir(parents=True)
                (folder / "main.go").write_text('package main\nimport "fmt"\nimport x "local/example/internal/service"\nfunc main() { fmt.Println(x.Value()) }\n', encoding="utf-8")
            mirror = root / "test/internal/service"
            mirror.mkdir(parents=True, exist_ok=True)
            (mirror / "value_test.go").write_text('package service_test\nimport "testing"\nimport "local/example/internal/service"\n' + ''.join(
                f'// [{tag}]\nfunc TestValue_v2_{kind}(t *testing.T) {{ if service.Value() != 2 {{ t.Fatal("wrong") }} }}\n'
                for kind, tag in (("Main", "主路径"), ("Boundary", "边界"), ("Error", "异常"))), encoding="utf-8")
            cases = {category: {"package": "./test/internal/service", "test": f"TestValue_v2_{kind}"} for category, kind in
                     (("主路径", "Main"), ("边界", "Boundary"), ("异常", "Error"))}
            data = {"versions": {"internal/service.value_v2": cases}, "old": "test/internal/service/contract_samples/old/main.go", "new": "test/internal/service/contract_samples/new/main.go", "expect": {"old": "1\n", "new": "2\n"}}
            baseline = Baseline(root, base)
            self.assertEqual(check_contract_identity(baseline, ContractIdentity({}, data)), [])
            old_sample = root / "test/internal/service/contract_samples/old/main.go"
            original = old_sample.read_text(encoding="utf-8")
            old_sample.write_text(original.replace("func main() { fmt.Println(x.Value()) }", "func unused() { _ = x.Value() }\nfunc main() { fmt.Println(999) }"), encoding="utf-8")
            self.assertTrue(check_contract_identity(baseline, ContractIdentity({}, data)))
            old_sample.write_text(original.replace("x.Value()", "x.Value(1)"), encoding="utf-8")
            self.assertTrue(check_contract_identity(baseline, ContractIdentity({}, data)))
            old_sample.write_text(original, encoding="utf-8")
            self.assertEqual(run_evidence(root, EvidenceRequest(data, True, baseline)), [])
            data["expect"]["old"] = "77\n"
            self.assertTrue(run_evidence(root, EvidenceRequest(data, True, baseline)))



if __name__ == "__main__":
    unittest.main()
