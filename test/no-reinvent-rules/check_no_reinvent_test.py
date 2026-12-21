"""反 demo 充数提示级子门禁的契约测试。

覆盖：
- 新增行命中 demo/mock 式实现写法（假数据标识、mock 调用、TODO 占位）时给出提示（退出码 1）。
- 新增行命中明确占位交付语句时给出提示（退出码 1）。
- 文件名含 demo 但实现是真实代码时不提示（文件名不是判据）。
- 正常代码、测试资产与示例目录不提示（退出码 0）。
- 行内豁免标记与只看本轮新增行的口径生效。
- 聚合器把提示级归一化为 HINT，不参与阻断，整体退出码仍为 0。

测试只用临时仓库，不写仓库工作区。
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "no-reinvent-rules" / "scripts" / "check_no_reinvent.py"
AGGREGATOR = REPO_ROOT / "git-collaboration-rules" / "scripts" / "code_rules_gate.py"


class NoReinventHintTests(unittest.TestCase):
    """验证反 demo 充数提示级子门禁的判定与聚合器归一化语义。"""

    def _make_repo(self, directory: str, files: dict[str, str]) -> Path:
        """构造带未跟踪改动的临时 Git 仓库。

        [参数] directory: 临时目录路径；files: 相对路径到文件内容的映射。
        [返回] Path: 临时仓库根目录。
        最近修改时间：2026-12-22 01:15:00；沿用未跟踪即视作本轮改动的仓库构造。
        """

        # 1. 初始化空仓库并写入给定文件，未跟踪即视为本轮改动。
        root = Path(directory)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        for relative, content in files.items():
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        return root

    def _run_script(self, root: Path) -> subprocess.CompletedProcess:
        """在指定仓库执行反 demo 充数提示级子门禁脚本。

        [参数] root: 临时仓库根目录。
        [返回] subprocess.CompletedProcess: 脚本执行结果。
        最近修改时间：2026-12-22 01:15:00；沿用子进程执行并固定 UTF-8 解码。
        """

        # 1. 以子进程方式运行，固定 UTF-8 解码并保留原始退出码。
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--root", str(root), "--diff-only"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    def test_mock_impl_signal_hints(self) -> None:
        """验证新增行以 mock 假数据实现业务逻辑时给出提示级结论。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-22 01:15:00；新增 mock 式实现标识提示用例。
        """

        # 1. 业务源码新增行写死 mock_data 顶替真实查询，退出码 1 并指出命中行。
        with tempfile.TemporaryDirectory() as directory:
            root = self._make_repo(
                directory,
                {"src/order_service.py": "def load_orders():\n    mock_data = [{\"id\": 1}]\n    return mock_data\n"},
            )
            result = self._run_script(root)
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("NO_REINVENT: HINT", result.stdout)
        self.assertIn("src/order_service.py:2", result.stdout)

    def test_placeholder_phrase_hints(self) -> None:
        """验证新增行命中占位交付语句时给出提示级结论。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-22 01:15:00；沿用占位交付语句提示用例。
        """

        # 1. 新增行含明确占位语句，退出码 1 且指出命中行。
        with tempfile.TemporaryDirectory() as directory:
            root = self._make_repo(
                directory,
                {"src/service.py": "def create():\n    # 以后再接真实接口\n    return True\n"},
            )
            result = self._run_script(root)
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("NO_REINVENT: HINT", result.stdout)
        self.assertIn("src/service.py:2", result.stdout)

    def test_todo_placeholder_hints(self) -> None:
        """验证 TODO 注释指向真实实现或 mock 数据时给出提示级结论。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-22 01:15:00；新增 TODO 占位提示用例。
        """

        # 1. TODO 注释写待接入真实接口，退出码 1 且指出命中行。
        with tempfile.TemporaryDirectory() as directory:
            root = self._make_repo(
                directory,
                {"src/service.py": "def create():\n    # TODO: 接入真实接口\n    return True\n"},
            )
            result = self._run_script(root)
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("NO_REINVENT: HINT", result.stdout)
        self.assertIn("src/service.py:2", result.stdout)

    def test_demo_named_file_with_real_code_passes(self) -> None:
        """验证文件名带 demo 但实现是真实代码时不提示。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-22 01:15:00；新增文件名非判据的放行用例。
        """

        # 1. 文件名含 demo 但实现是正常业务逻辑，退出码 0 且输出 PASS 结论。
        with tempfile.TemporaryDirectory() as directory:
            root = self._make_repo(
                directory,
                {"src/order_demo.py": "def run():\n    return sum([1, 2, 3])\n"},
            )
            result = self._run_script(root)
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("NO_REINVENT: PASS", result.stdout)

    def test_clean_code_passes(self) -> None:
        """验证正常代码不触发提示。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-22 01:15:00；沿用正常代码放行用例。
        """

        # 1. 普通源码文件未命中任何信号，退出码 0 且输出 PASS 结论。
        with tempfile.TemporaryDirectory() as directory:
            root = self._make_repo(
                directory,
                {"src/service.py": "def create():\n    return True\n"},
            )
            result = self._run_script(root)
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("NO_REINVENT: PASS", result.stdout)

    def test_test_and_example_dirs_pass(self) -> None:
        """验证测试资产与示例目录中的演示写法不提示。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-22 01:15:00；沿用排除目录放行用例。
        """

        # 1. 测试目录与示例目录都被排除，即使含 mock 写法也不提示。
        with tempfile.TemporaryDirectory() as directory:
            root = self._make_repo(
                directory,
                {
                    "test/mock_helper.py": "mock_data = []\n# 以后再接真实接口\n",
                    "examples/demo_app.py": "demo_mode = True\n# mock implementation\n",
                },
            )
            result = self._run_script(root)
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("NO_REINVENT: PASS", result.stdout)

    def test_allow_marker_exempts(self) -> None:
        """验证行内豁免标记生效。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-22 01:15:00；改为豁免实现写法命中行的用例。
        """

        # 1. 行内 mock 标识与 TODO 占位都带豁免标记时，不产生任何提示。
        with tempfile.TemporaryDirectory() as directory:
            root = self._make_repo(
                directory,
                {
                    "src/order_service.py": "mock_data = []  # no-reinvent-allow: 合理演示数据\n",
                    "src/service.py": "# TODO: 接入真实接口 no-reinvent-allow: 示例说明\n",
                },
            )
            result = self._run_script(root)
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("NO_REINVENT: PASS", result.stdout)

    def test_only_added_lines_are_checked(self) -> None:
        """验证只看本轮新增行，存量占位语句不触发提示。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-22 01:15:00；沿用存量行不参与判定的用例。
        """

        # 1. 先提交含 mock_data 的存量文件，再只追加正常代码行。
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "Gate Test"], cwd=root, check=True)
            target = root / "src" / "legacy.py"
            target.parent.mkdir(parents=True)
            target.write_text(
                "mock_data = []\n\ndef legacy():\n    return True\n",
                encoding="utf-8",
            )
            subprocess.run(["git", "add", "src/legacy.py"], cwd=root, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=root, check=True)
            with target.open("a", encoding="utf-8") as handle:
                handle.write("\ndef feature():\n    return False\n")

            result = self._run_script(root)

        # 2. 存量 mock_data 行不在本轮新增行内，退出码 0。
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("NO_REINVENT: PASS", result.stdout)

    def test_aggregator_keeps_hint_non_blocking(self) -> None:
        """验证提示级结论不阻断聚合门禁整体退出码。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-22 01:15:00；改为 Go 文件 mock 实现标识触发的用例。
        """

        # 1. 只改一个含 mockData 的 Go 业务文件，触发提示但整体仍放行。
        with tempfile.TemporaryDirectory() as directory:
            root = self._make_repo(
                directory,
                {"order_service.go": "package main\n\nfunc main() {\n\tmockData := []string{\"demo\"}\n\t_ = mockData\n}\n"},
            )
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
        self.assertIn("NO-REINVENT: HINT", result.stdout)
        self.assertIn("提示级子门禁（不阻断）", result.stdout)
        self.assertIn("CODE RULES GATE: PASS", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
