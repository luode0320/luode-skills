"""测试伴随提示级子门禁的契约测试。

覆盖：
- 只改业务源码未动测试文件时给出提示级结论（退出码 1）。
- 同时改动测试文件、只改测试文件、只改文档时不提示（退出码 0）。
- 聚合器把提示级归一化为 HINT，不参与阻断，整体退出码仍为 0。
- 聚合器子门禁集合登记了带 hint_only 标记的 TEST-COMPANION。

测试只用临时仓库，不写仓库工作区。
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "git-collaboration-rules" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

SCRIPT = SCRIPTS_DIR / "check_test_companion.py"
AGGREGATOR = SCRIPTS_DIR / "code_rules_gate.py"


class TestCompanionHintTests(unittest.TestCase):
    """验证提示级子门禁的判定与聚合器归一化语义。"""

    def _make_repo(self, directory: str, files: dict[str, str]) -> Path:
        """构造带未跟踪改动的临时 Git 仓库。

        [参数] directory: 临时目录路径；files: 相对路径到文件内容的映射。
        [返回] Path: 临时仓库根目录。
        最近修改时间：2026-12-20 17:00:00；新增临时仓库构造原语。
        """

        # 1. 初始化空仓库并写入给定文件，未跟踪即视为本轮改动。
        root = Path(directory)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        for relative, content in files.items():
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        return root

    def _run_companion(self, files: dict[str, str]) -> subprocess.CompletedProcess:
        """在临时仓库执行提示级子门禁脚本。

        [参数] files: 相对路径到文件内容的映射。
        [返回] subprocess.CompletedProcess: 脚本执行结果。
        最近修改时间：2026-12-20 17:00:00；新增脚本执行辅助。
        """

        with tempfile.TemporaryDirectory() as directory:
            root = self._make_repo(directory, files)
            return subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--root", str(root), "--diff-only"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )

    def test_source_change_without_test_hints(self) -> None:
        """验证只改业务源码时给出提示级结论。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-20 17:00:00；新增提示触发用例。
        """

        # 1. 仅一个业务源码文件，退出码 1 且输出 HINT 结论。
        result = self._run_companion({"src/order.py": "def create():\n    return True\n"})
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("TEST-COMPANION: HINT", result.stdout)
        self.assertIn("src/order.py", result.stdout)

    def test_source_with_test_change_passes(self) -> None:
        """验证业务源码与测试文件同时改动时不提示。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-20 17:00:00；新增伴随改动放行用例。
        """

        # 1. 同时改动业务源码与镜像测试文件，退出码 0。
        result = self._run_companion(
            {
                "src/order.py": "def create():\n    return True\n",
                "test/src/order_test.py": "import unittest\n",
            }
        )
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("TEST-COMPANION: PASS", result.stdout)

    def test_test_only_change_passes(self) -> None:
        """验证只改测试文件时不提示。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-20 17:00:00；新增纯测试改动放行用例。
        """

        # 1. 无业务源码改动，不触发提示。
        result = self._run_companion({"test/src/order_test.py": "import unittest\n"})
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("TEST-COMPANION: PASS", result.stdout)

    def test_docs_only_change_passes(self) -> None:
        """验证只改文档时不提示。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-20 17:00:00；新增纯文档改动放行用例。
        """

        # 1. Markdown 文档不属于业务源码，不触发提示。
        result = self._run_companion({"README.md": "# fixture\n"})
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("TEST-COMPANION: PASS", result.stdout)

    def test_hint_does_not_block_aggregator(self) -> None:
        """验证提示级结论不阻断聚合门禁整体退出码。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-20 17:00:00；新增提示不阻断用例。
        """

        # 1. 只改 Go 源码（不含中文，注释头门禁只查 Python），触发提示但整体仍放行。
        with tempfile.TemporaryDirectory() as directory:
            root = self._make_repo(directory, {"main.go": "package main\n\nfunc main() {}\n"})
            result = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(AGGREGATOR),
                    "--root",
                    str(root),
                    "--diff-only",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=str(root),
            )

        # 2. 提示级结论出现在报告中，但不改变退出码与放行文案。
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("TEST-COMPANION: HINT", result.stdout)
        self.assertIn("提示级子门禁（不阻断）：TEST-COMPANION", result.stdout)
        self.assertIn("CODE RULES GATE: PASS", result.stdout)

    def test_collect_gates_registers_hint_only(self) -> None:
        """验证聚合器子门禁集合登记了提示级 TEST-COMPANION。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-20 17:00:00；新增子门禁登记用例。
        """

        # 1. 集合内必须有 TEST-COMPANION 且带 hint_only 标记。
        from code_rules_gates import collect_gates  # noqa: E402
        from gate_context import GateContext  # noqa: E402

        gates = collect_gates(GateContext(target_root=REPO_ROOT, rules_root=REPO_ROOT))
        companion = [item for item in gates if item["label"] == "TEST-COMPANION"]
        self.assertEqual(1, len(companion), "TEST-COMPANION 必须出现在子门禁集合中")
        self.assertTrue(companion[0].get("hint_only"))

    def test_missing_hint_script_stays_hint(self) -> None:
        """验证提示级子门禁脚本缺失时降为 HINT，不阻断整体门禁。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-20 17:10:00；新增提示级脚本缺失不阻断用例。
        """

        # 1. 构造缺少提示级子门禁脚本的规则资产根，阻断级子门禁脚本保持存在。
        import shutil

        from gate_context import GateContext  # noqa: E402

        with tempfile.TemporaryDirectory() as directory:
            rules_root = Path(directory) / "rules"
            partial = rules_root / "git-collaboration-rules" / "scripts"
            partial.mkdir(parents=True)
            for name in (
                "code_rules_gate.py",
                "code_rules_gates.py",
                "code_rules_gate_exec.py",
                "code_rules_gates_run.py",
                "code_project_shape.py",
                "gate_context.py",
                "scan_scope.py",
            ):
                shutil.copy2(SCRIPTS_DIR / name, partial / name)
            shutil.copytree(
                REPO_ROOT / "code-style-consistency-rules",
                rules_root / "code-style-consistency-rules",
            )
            shutil.copytree(
                REPO_ROOT / "code-conventions-rules" / "scripts",
                rules_root / "code-conventions-rules" / "scripts",
            )
            target = Path(directory) / "target"
            target.mkdir()
            context = GateContext(target_root=target, rules_root=rules_root)
            sys.path.insert(0, str(partial))
            try:
                for module in ("code_rules_gates", "code_rules_gate_exec", "code_rules_gates_run"):
                    sys.modules.pop(module, None)
                from code_rules_gates import collect_gates  # noqa: E402
                from code_rules_gates_run import run_gates  # noqa: E402

                results = run_gates(context, collect_gates(context))
            finally:
                sys.path.remove(str(partial))

        # 2. 提示级子门禁脚本缺失只降为 HINT，阻断级子门禁不受影响。
        by_label = {item["label"]: item for item in results}
        self.assertEqual("HINT", by_label["TEST-COMPANION"]["status"])
        self.assertIn("门禁脚本不存在", by_label["TEST-COMPANION"]["output"])
        self.assertNotEqual("FAIL", by_label["TEST-COMPANION"]["status"])
        self.assertEqual("PASS", by_label["HEADER"]["status"])

    def test_hint_only_normalization(self) -> None:
        """验证退出码 1 在提示级开关下归一化为 HINT，否则为 FAIL。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-20 17:00:00；新增提示级归一化用例。
        """

        # 1. 提示级开关只影响退出码 1；退出码 0 仍为 PASS。
        from code_rules_gate_exec import _normalize_exit  # noqa: E402

        self.assertEqual("HINT", _normalize_exit(1, False, True))
        self.assertEqual("FAIL", _normalize_exit(1, False, False))
        self.assertEqual("PASS", _normalize_exit(0, False, True))


if __name__ == "__main__":
    unittest.main(verbosity=2)
