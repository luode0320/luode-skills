import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"
sys.path.insert(0, str(SCRIPTS))
from micro_evidence_ast import ast_probe, cleanup_ast_cache


class EvidenceIdentityTest(unittest.TestCase):
    def test_shadowed_package_is_not_business_entry(self):
        """验证真实 Go 测试中的遮蔽标识符不会冒认业务入口。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-01 覆盖包别名遮蔽与类型身份。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "go.mod").write_text("module local\n\ngo 1.20\n", encoding="utf-8")
            service = root / "service"
            service.mkdir()
            (service / "name.go").write_text('package service\nfunc Name() string { return "business" }\n', encoding="utf-8")
            test_dir = root / "test" / "service"
            test_dir.mkdir(parents=True)
            source = test_dir / "name_test.go"
            source.write_text('package service_test\nimport ("testing"; t "local/service")\n'
                              'var _ = t.Name\n// [主路径]\n'
                              'func TestName_v1_Main(t *testing.T) { '
                              'if t.Name() != "TestName_v1_Main" { t.Fatal("bad") } }\n', encoding="utf-8")
            env = dict(os.environ, GOPROXY="off", GOSUMDB="off", GOTOOLCHAIN="local", GOWORK="off")
            run = subprocess.run(["go", "test", "-count=1", "./test/service"], cwd=root, env=env,
                                 capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertEqual(run.returncode, 0, run.stderr)
            request = {"file": source, "function": "TestName_v1_Main", "import": "local/service",
                       "entry": "Name", "mode": "test", "category": "主路径"}
            try:
                self.assertFalse(ast_probe(root, request)[0])
                source.write_text('package service_test\nimport ("testing"; s "local/service")\n'
                                  '// [主路径]\nfunc TestName_v1_Main(t *testing.T) { '
                                  'if s.Name() != "business" { t.Fatal("bad") } }\n', encoding="utf-8")
                self.assertTrue(ast_probe(root, request)[0])
            finally:
                cleanup_ast_cache()
