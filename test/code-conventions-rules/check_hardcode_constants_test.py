"""业务字面量硬编码门禁的本地契约测试。

覆盖四条判定路径：重复业务字面量检出、技术词不误判、单次出现不误判、
测试资产与门禁脚本自身被排除。测试只使用临时目录，不写仓库工作区。

用例只调用真实门禁脚本，不复制其判据，保证测试与生产实现同源。
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "code-conventions-rules" / "scripts" / "check_hardcode_constants.py"

# 同一业务字面量在两处出现，应被判为重复硬编码。
DUPLICATE_CASE = """STATUS_PENDING = "待审核"


def first():
    return "待审核"
"""

# 纯英文技术词重复，不属于业务枚举。
TECHNICAL_CASE = """def first():
    return "content-type"


def second():
    return "content-type"
"""

# 单次出现的业务字面量不构成重复硬编码。
SINGLE_CASE = """def only_once():
    return "订单已完成"
"""

# 测试资产内的中文串是断言样本，不应判为业务枚举。
TEST_ASSET_CASE = """def check():
    return "待审核"
"""


class CheckHardcodeConstantsTests(unittest.TestCase):
    """业务字面量硬编码门禁的契约用例集合。

    [参数] 无。
    [返回] 无：本类为用例容器。
    最近修改时间：2026-12-14 10:10:00；新增硬编码门禁本地契约测试。
    """

    def _run(self, files: dict[str, str], target: str) -> subprocess.CompletedProcess:
        """在临时仓库写入样例并执行硬编码门禁。

        [参数] files: 相对路径到源码文本的映射；target: 本次要送检的相对路径。
        [返回] subprocess.CompletedProcess: 门禁脚本的完整执行结果。
        最近修改时间：2026-12-14 10:40:00；修正送检路径误用循环残留变量导致的假通过。
        """
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            for relative, source in files.items():
                item = base / relative
                item.parent.mkdir(parents=True, exist_ok=True)
                item.write_text(source, encoding="utf-8")
            return subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--root", str(base), "--path", target],
                capture_output=True,
                text=True,
                encoding="utf-8",
                cwd=ROOT,
            )

    def test_duplicate_business_literal_blocks(self) -> None:
        """验证重复业务字面量被检出且退出码为 1。

        [参数] 无：使用模块级 DUPLICATE_CASE 样例。
        [返回] None: 断言违例明细与失败退出码。
        最近修改时间：2026-12-14 10:10:00；新增重复字面量检出用例。
        """
        result = self._run({"sample.py": DUPLICATE_CASE}, "sample.py")
        self.assertEqual(1, result.returncode, result.stdout)
        self.assertIn("[重复业务字面量]", result.stdout)
        self.assertIn("HARDCODE: FAIL", result.stdout)

    def test_technical_literal_not_reported(self) -> None:
        """验证纯英文技术词重复不会被误判为业务字面量。

        [参数] 无：使用模块级 TECHNICAL_CASE 样例。
        [返回] None: 断言通过结论。
        最近修改时间：2026-12-14 10:10:00；新增技术词不误判用例。
        """
        result = self._run({"sample.py": TECHNICAL_CASE}, "sample.py")
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("HARDCODE: PASS", result.stdout)

    def test_single_occurrence_passes(self) -> None:
        """验证单次出现的业务字面量不构成违规。

        [参数] 无：使用模块级 SINGLE_CASE 样例。
        [返回] None: 断言通过结论。
        最近修改时间：2026-12-14 10:10:00；新增单次出现不误判用例。
        """
        result = self._run({"sample.py": SINGLE_CASE}, "sample.py")
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("HARDCODE: PASS", result.stdout)

    def test_test_asset_excluded(self) -> None:
        """验证测试资产目录内的中文串不参与业务字面量判定。

        [参数] 无：使用模块级 TEST_ASSET_CASE 样例。
        [返回] None: 断言测试资产被排除。
        最近修改时间：2026-12-14 10:10:00；新增测试资产排除用例。
        """
        result = self._run({"tests/sample.py": TEST_ASSET_CASE}, "tests/sample.py")
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("HARDCODE: PASS", result.stdout)

    def test_map_key_line_filter_applies(self) -> None:
        """验证 map 硬编码解析按增量行过滤，存量日志前缀不阻断无关改动。

        [参数] 无：使用内联 Go 样例。
        [返回] None: 断言仅变更行内的 map 位点被报告。
        最近修改时间：2026-12-17 18:12:27；新增 map 增量行过滤用例。
        """
        sample_source = """package sample

var values = map[string]interface{}{}

func logValue() {
\tprintln("[NEAR报价] 获取汇率")
}
"""
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            sample = base / "sample.go"
            sample.write_text(sample_source, encoding="utf-8")
            sys.path.insert(0, str(ROOT / "code-conventions-rules" / "scripts"))
            from hardcode_findings import check_files

            untouched = check_files([sample], base, {sample.resolve(): {1}})
            self.assertFalse(any(item["kind"] == "map 硬编码解析" for item in untouched))
            changed = check_files([sample], base, {sample.resolve(): {6}})
            self.assertTrue(any(item["kind"] == "map 硬编码解析" and item["line"] == 6 for item in changed))

    def test_self_script_excluded(self) -> None:
        """验证门禁脚本自身的中文字面量不参与业务字面量判定。

        [参数] 无：使用模块级 DUPLICATE_CASE 样例并落在门禁脚本名下。
        [返回] None: 断言门禁脚本自身被排除。
        最近修改时间：2026-12-14 10:10:00；新增门禁脚本自身排除用例。
        """
        result = self._run(
            {"check_hardcode_constants.py": DUPLICATE_CASE}, "check_hardcode_constants.py"
        )
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertIn("HARDCODE: PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
