"""共享 Skill 门禁的跨仓库兼容性回归测试。

覆盖「规则资产随 Skill 分发、被检仓库不含规则目录」场景：
- 门禁脚本按自身目录定位，不要求业务仓库根目录存在 `git-collaboration-rules/`。
- 被检仓库内的同名误导脚本不得被加载。
- 子门禁脚本缺失、Owner 路由缺失均属基础设施失败，必须阻断而非静默放行。
"""
from __future__ import annotations

from contextlib import contextmanager
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "git-collaboration-rules" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from gate_context import GateContext  # noqa: E402


class CrossRepositoryGateTests(unittest.TestCase):
    """验证门禁在业务仓库不含规则目录时仍能正确加载规则资产。"""

    def _make_target_repo(self, directory: str) -> Path:
        """构造一个不含任何规则目录的业务仓库。

        [参数] directory: 临时目录路径。
        [返回] Path: 业务仓库根目录。
        最近修改时间：2026-12-14 14:30:00；新增跨仓库目标仓构造原语。
        """

        # 1. 只建 Git 仓库，不建任何规则目录，模拟真实业务仓库。
        root = Path(directory)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=root, check=True)
        subprocess.run(["git", "config", "user.name", "Gate Test"], cwd=root, check=True)
        return root

    def test_gate_context_separates_rules_root_from_target_root(self) -> None:
        """验证规则资产根与被检仓库根是两个独立目录。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 14:30:00；覆盖两套根目录被混用的场景。
        """

        # 1. 被检仓库根与规则资产根必须不同，否则说明分离没生效。
        with tempfile.TemporaryDirectory() as directory:
            target = self._make_target_repo(directory)
            context = GateContext.for_target(target)

            self.assertEqual(context.target_root, target.resolve())
            self.assertEqual(context.rules_root, REPO_ROOT)
            self.assertNotEqual(context.rules_root, context.target_root)

    def test_aggregator_loads_rules_from_rules_root(self) -> None:
        """验证聚合器从规则资产根加载子门禁，不依赖被检仓库目录结构。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 14:30:00；覆盖跨仓库加载子门禁的场景。
        """

        # 1. 被检仓库里放一个同名但内容错误的误导脚本，验证它不被加载。
        with tempfile.TemporaryDirectory() as directory:
            target = self._make_target_repo(directory)
            misleading = target / "git-collaboration-rules" / "scripts"
            misleading.mkdir(parents=True)
            (misleading / "code_rules_gate.py").write_text(
                "import sys\nprint('misleading gate loaded')\nsys.exit(1)\n",
                encoding="utf-8",
            )
            (target / "README.md").write_text("# fixture\n", encoding="utf-8")

            # 2. 真实聚合器从规则资产根运行时，不得命中被检仓库里的误导脚本。
            result = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(REPO_ROOT / "git-collaboration-rules" / "scripts" / "code_rules_gate.py"),
                    "--root",
                    str(target),
                    "--diff-only",
                ],
                cwd=target,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )

            # 3. 误导脚本必须没有被执行。
            self.assertNotIn("misleading gate loaded", result.stdout + result.stderr)

    def _reloaded_modules(self, scripts_dir: Path):
        """在指定规则资产目录下重新导入门禁模块，避免跨测试的模块缓存污染。

        [参数] scripts_dir: 规则资产的 scripts 目录。
        [返回] contextmanager：进入时切换导入路径并清空模块缓存，退出时恢复。
        最近修改时间：2026-12-14 14:30:00；新增模块重载上下文管理器。
        """

        # 1. 清理上一轮导入的门禁模块，保证本轮从当前规则资产目录加载。
        @contextmanager
        def _switcher():
            """切换导入路径并清空门禁模块缓存。

            [参数] 无。
            [返回] 无：上下文管理器，退出时恢复原模块缓存。
            最近修改时间：2026-12-14 14:30:00；新增模块重载上下文管理器。
            """
            saved_modules = {
                name: module
                for name, module in sys.modules.items()
                if name in {"code_rules_gates", "code_rules_gate_exec", "code_rules_gates_run"}
            }
            for name in saved_modules:
                del sys.modules[name]
            sys.path.insert(0, str(scripts_dir))
            try:
                yield
            finally:
                sys.path.remove(str(scripts_dir))
                for name in ("code_rules_gates", "code_rules_gate_exec", "code_rules_gates_run"):
                    sys.modules.pop(name, None)
                sys.modules.update(saved_modules)

        return _switcher()

    def test_missing_subgate_script_blocks_instead_of_skip(self) -> None:
        """验证子门禁脚本缺失时按失败阻断，不得静默 SKIP。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 14:30:00；覆盖脚本缺失被当成不适用放行的场景。
        """

        # 1. 构造只缺注释头子门禁的规则资产根，共享 Owner 路由保持可用。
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
            ):
                shutil.copy2(REPO_ROOT / "git-collaboration-rules" / "scripts" / name, partial / name)
            shutil.copytree(
                REPO_ROOT / "code-style-consistency-rules",
                rules_root / "code-style-consistency-rules",
            )

            # 2. 规则资产根缺注释头子门禁时，聚合器必须判为失败而不是放行。
            context = GateContext(
                target_root=Path(directory) / "target",
                rules_root=rules_root,
            )
            with self._reloaded_modules(partial):
                from code_rules_gates import collect_gates  # noqa: E402
                from code_rules_gates_run import run_gates  # noqa: E402

                gates = collect_gates(context)
                results = run_gates(context, gates)
                by_label = {item["label"]: item for item in results}

            # 3. 缺失脚本必须判为 FAIL，且给出明确原因。
            self.assertEqual(by_label["HEADER"]["status"], "FAIL")
            self.assertIn("门禁脚本不存在", by_label["HEADER"]["output"])

    def test_missing_router_blocks_instead_of_shrinking_gates(self) -> None:
        """验证 Owner 路由缺失时按失败阻断，不得退回最小子门禁集合放行。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 14:30:00；覆盖路由缺失导致门禁静默消失的场景。
        """

        # 1. 构造缺少共享 Owner 路由模块的规则资产根。
        with tempfile.TemporaryDirectory() as directory:
            rules_root = Path(directory) / "rules"
            scripts = rules_root / "git-collaboration-rules" / "scripts"
            scripts.mkdir(parents=True)
            for name in (
                "code_rules_gate.py",
                "code_rules_gates.py",
                "code_rules_gate_exec.py",
                "code_rules_gates_run.py",
                "code_project_shape.py",
                "gate_context.py",
            ):
                shutil.copy2(REPO_ROOT / "git-collaboration-rules" / "scripts" / name, scripts / name)

            context = GateContext(
                target_root=Path(directory) / "target",
                rules_root=rules_root,
            )
            sys.path.insert(0, str(scripts))
            try:
                for module in ("code_rules_gates", "code_rules_gate_exec", "code_rules_gates_run"):
                    sys.modules.pop(module, None)
                from code_rules_gates import collect_gates  # noqa: E402
                from code_rules_gates_run import run_gates  # noqa: E402
            finally:
                sys.path.remove(str(scripts))

            results = run_gates(context, collect_gates(context))
            by_label = {item["label"]: item for item in results}

            # 2. 路由缺失时全部子门禁必须判为失败，不得出现 PASS。
            self.assertIn("HEADER", by_label)
            self.assertEqual(by_label["HEADER"]["status"], "FAIL")
            self.assertIn("Owner 路由模块不可用", by_label["HEADER"]["output"])

    def test_unexpected_exit_code_fails_closed(self) -> None:
        """验证子门禁返回非预期退出码时按失败关闭处理。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-14 14:30:00；覆盖异常退出码被当成不适用放行的场景。
        """

        # 1. 直接验证退出码归一化原语的判定结果。
        sys.path.insert(0, str(SCRIPTS_DIR))
        from code_rules_gate_exec import _normalize_exit  # noqa: E402

        self.assertEqual(_normalize_exit(0, False), "PASS")
        self.assertEqual(_normalize_exit(1, False), "FAIL")
        self.assertEqual(_normalize_exit(2, False), "SKIP")
        self.assertEqual(_normalize_exit(2, True), "FAIL")
        # 2. 3 及以上属基础设施异常，必须失败关闭。
        self.assertEqual(_normalize_exit(3, False), "FAIL")
        self.assertEqual(_normalize_exit(127, False), "FAIL")


if __name__ == "__main__":
    unittest.main(verbosity=2)
