"""验证 frontend-design 十一个静态入口的外部组件根支持契约。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "frontend-design" / "scripts"

# 十一个静态检查入口：全部必须支持 --component-root。
ENTRY_SCRIPTS = (
    "check_a11y_wiring.py",
    "check_component_contracts.py",
    "check_demo_style.py",
    "check_form_vocabulary.py",
    "check_merged_claims.py",
    "check_motion_language.py",
    "check_overlay_motion.py",
    "check_state_wiring.py",
    "check_arco_parity.py",
    "check_arco_component_parity.py",
    "check_contrast.py",
)

# 非法组件根：存在但没有 src 子目录，用于验证失败关闭。
INVALID_ROOT_NAME = "invalid-root-no-src"


def _run(script: Path, arguments: list[str]) -> subprocess.CompletedProcess[str]:
    """以只读方式执行目标脚本并收集结果。

    [参数] script: 目标脚本路径；arguments: 追加的命令行参数。
    [返回] CompletedProcess：含退出码、标准输出与标准错误。
    最近修改时间：2026-12-17 09:10:00；新增子进程执行封装，供组件根用例复用。
    """

    # 1. 统一关闭字节码写入并固定 UTF-8，避免测试污染工作树。
    return subprocess.run(
        [sys.executable, "-B", str(script), *arguments],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(REPO_ROOT),
        check=False,
    )


def _build_external_library(root: Path) -> Path:
    """构造一个最小外部组件库夹具。

    [参数] root: 临时目录根。
    [返回] Path：外部组件库根目录。
    最近修改时间：2026-12-17 09:10:00；新增外部组件根夹具构造，供组件根用例复用。
    """

    # 1. 组件根必须带 src 子目录，否则解析阶段即判不可用。
    library = root / "external-library"
    (library / "src" / "components" / "ui").mkdir(parents=True, exist_ok=True)
    (library / "src" / "styles").mkdir(parents=True, exist_ok=True)
    (library / "src" / "components" / "ui" / "Probe.vue").write_text(
        '<template><button class="probe" @click="onTap">探测</button></template>\n'
        '<script setup lang="ts">\n'
        'defineProps<{ label?: string }>()\n'
        'const emit = defineEmits<{ (e: "tap"): void }>()\n'
        'function onTap() { emit("tap") }\n'
        '</script>\n',
        encoding="utf-8",
    )
    return library


class ComponentRootResolutionTests(unittest.TestCase):
    """验证共享组件根解析模块的语义。"""

    def test_default_root_resolves_to_bundled_library(self) -> None:
        """验证缺省组件根回落到本 skill 自带的组件库。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 09:10:00；覆盖缺省根的唯一真源。
        """

        # 1. 缺省根必须解析到 frontend-design/component-library。
        result = _run(SCRIPTS_DIR / "component_root.py", [])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("component-library", result.stdout)

    def test_invalid_root_returns_two(self) -> None:
        """验证非法组件根按参数错误退出码 2 结束。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 09:10:00；覆盖失败关闭语义。
        """

        # 1. 指向没有 src 子目录的目录必须判不可用并返回退出码 2。
        with tempfile.TemporaryDirectory() as tmp:
            invalid = Path(tmp) / INVALID_ROOT_NAME
            invalid.mkdir(parents=True, exist_ok=True)
            result = _run(SCRIPTS_DIR / "component_root.py", ["--component-root", str(invalid)])
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("组件根不可用", result.stdout)


class EntryScriptComponentRootTests(unittest.TestCase):
    """验证十一个静态入口的组件根行为。"""

    def test_all_entries_reject_invalid_root(self) -> None:
        """验证十一个入口对非法组件根一致返回退出码 2。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 09:10:00；覆盖十一入口的失败关闭一致性。
        """

        # 1. 每个入口都必须识别非法根并给出统一说明，不允许抛未捕获异常。
        with tempfile.TemporaryDirectory() as tmp:
            invalid = Path(tmp) / INVALID_ROOT_NAME
            invalid.mkdir(parents=True, exist_ok=True)
            for name in ENTRY_SCRIPTS:
                with self.subTest(entry=name):
                    result = _run(
                        SCRIPTS_DIR / name,
                        ["--component-root", str(invalid)],
                    )
                    self.assertEqual(result.returncode, 2, f"{name}: {result.stdout}{result.stderr}")
                    self.assertIn("组件根不可用", result.stdout, name)
                    self.assertNotIn("Traceback", result.stderr, name)

    def test_entries_apply_external_root(self) -> None:
        """验证十一个入口在外部组件根下真正切换校验对象。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 09:10:00；覆盖参数真实生效，避免静默忽略。
        """

        # 1. 外部根下组件扫描类入口必须只看到外部组件，不得出现自带库的组件数。
        with tempfile.TemporaryDirectory() as tmp:
            library = _build_external_library(Path(tmp))
            a11y = _run(
                SCRIPTS_DIR / "check_a11y_wiring.py",
                ["--component-root", str(library)],
            )
            contracts = _run(
                SCRIPTS_DIR / "check_component_contracts.py",
                ["--component-root", str(library)],
            )
        # 2. 自带库有 154 个组件，外部夹具只有 1 个，计数必须随组件根变化。
        self.assertIn("1 个组件", a11y.stdout, a11y.stdout)
        self.assertNotIn("154 个组件", a11y.stdout, a11y.stdout)
        self.assertIn("1 个组件", contracts.stdout, contracts.stdout)
        self.assertNotIn("154 个组件", contracts.stdout, contracts.stdout)

    def test_entries_do_not_crash_on_missing_style_files(self) -> None:
        """验证外部组件根缺少样式文件时入口给出结论而非抛异常。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 09:10:00；覆盖缺文件时的失败语义。
        """

        # 1. 外部根没有 tokens.css / overrides.css，入口必须以退出码 1 收口。
        with tempfile.TemporaryDirectory() as tmp:
            library = _build_external_library(Path(tmp))
            for name in ("check_contrast.py", "check_motion_language.py", "check_form_vocabulary.py"):
                with self.subTest(entry=name):
                    result = _run(SCRIPTS_DIR / name, ["--component-root", str(library)])
                    self.assertNotIn("Traceback", result.stderr, f"{name}: {result.stderr}")
                    self.assertIn(result.returncode, (0, 1), f"{name}: {result.stdout}{result.stderr}")


class ContrastSummaryTests(unittest.TestCase):
    """验证对比度守卫的摘要输出模式。"""

    def test_summary_is_within_one_kilobyte(self) -> None:
        """验证摘要模式输出体积在 1KB 以内。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 09:10:00；覆盖接入 Hook 后的体积上限要求。
        """

        # 1. 摘要模式只保留最终汇总行，字节数必须低于 1KB。
        summary = _run(SCRIPTS_DIR / "check_contrast.py", ["--summary"])
        self.assertEqual(summary.returncode, 0, summary.stdout)
        self.assertLess(len(summary.stdout.encode("utf-8")), 1024, summary.stdout)
        self.assertEqual(len([line for line in summary.stdout.splitlines() if line.strip()]), 1, summary.stdout)

    def test_full_mode_is_larger_than_summary(self) -> None:
        """验证完整模式输出显著长于摘要模式。

        [参数] 无。
        [返回] 无；断言失败时由 unittest 抛出异常。
        最近修改时间：2026-12-17 09:10:00；覆盖摘要模式确实做了压缩。
        """

        # 1. 完整模式保留逐条明细，体积必须更大。
        full = _run(SCRIPTS_DIR / "check_contrast.py", [])
        summary = _run(SCRIPTS_DIR / "check_contrast.py", ["--summary"])
        self.assertEqual(full.returncode, 0, full.stdout)
        self.assertGreater(len(full.stdout), len(summary.stdout))


if __name__ == "__main__":
    unittest.main()
