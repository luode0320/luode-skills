"""回归构建产物台账契约：构建产物必须按登记的产物根目录整体处置。

本测试把「按产物根目录整体登记与整体删除」「四项可核验判定」「判定不确定默认保留」
「禁止按目录名扫删」「删除后回读」固化成常驻断言，防止后续任何 skill 资产把构建产物
改回按目录名批量扫删，或把不可证伪的「不再使用」交回主观意图判断。
"""

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL_DIR = ROOT / "runtime-process-cleanup-rules"
SKILL_MD = SKILL_DIR / "SKILL.md"
CONTRACT_MD = SKILL_DIR / "references" / "session-ledger-contract.md"
VERIFICATION_MD = SKILL_DIR / "references" / "build-output-verification.md"


def read_asset(path: Path) -> str:
    """读取规则资产文本。

    [参数] path: 规则资产文件路径。
    [返回] str：UTF-8 文本内容。
    最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增构建产物契约回归测试。
    """
    return path.read_text(encoding="utf-8")


class BuildOutputContractTest(unittest.TestCase):
    """构建产物契约组：登记口径、四项判定、默认保留与回读必须同时成立。"""

    def test_build_output_registered_in_skill(self) -> None:
        """主入口必须登记构建产物，并写明按产物根目录整体登记。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增构建产物登记断言。
        """
        text = read_asset(SKILL_MD)
        self.assertIn("构建命令完成、产出构建产物时", text, "缺少构建产物登记环节")
        self.assertIn("产物根目录绝对路径", text, "缺少构建产物登记字段")
        self.assertIn("构建产物按产物根目录整体登记，不逐文件登记", text, "缺少整体登记口径")

    def test_build_output_boundary_in_skill(self) -> None:
        """主入口必须把构建产物整体删除写为独立安全边界。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增构建产物边界断言。
        """
        text = read_asset(SKILL_MD)
        self.assertIn("构建产物按登记的产物根目录整体删除", text, "缺少构建产物整体删除的边界")
        self.assertIn("未满足时只报告不删除", text, "缺少判定不通过时的只报告口径")

    def test_build_output_four_checks_in_contract(self) -> None:
        """细则必须把「构建完成且后续不再使用」拆成四项可核验判定。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增四项判定断言。
        """
        text = read_asset(CONTRACT_MD)
        self.assertIn("## 二之二、构建产物对象", text, "细则缺少构建产物对象章节")
        for phrase in (
            "构建已完成",
            "无进程正在占用",
            "不是本会话交付物",
            "不被版本控制跟踪",
        ):
            self.assertIn(phrase, text, f"缺少构建产物判定项：{phrase}")
        self.assertIn("四项判定", text, "缺少四项判定口径")
        self.assertIn("退出码为 0", text, "缺少构建成功判据")

    def test_build_output_default_is_keep_not_delete(self) -> None:
        """判定不确定时的默认动作必须是保留并报告，禁止主观意图判定。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增默认保留断言。
        """
        text = read_asset(CONTRACT_MD)
        self.assertIn("不确定时的默认动作是保留并报告，不是删除", text, "缺少不确定时默认保留口径")
        self.assertIn("不按执行者主观意图解释", text, "缺少禁止主观意图判定的口径")

    def test_build_output_forbids_name_based_sweep(self) -> None:
        """构建产物禁止按 dist、build、target 等目录名批量扫删。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增禁止目录名扫删断言。
        """
        text = read_asset(CONTRACT_MD)
        tick = chr(96)
        self.assertIn(
            "禁止按 " + tick + "dist" + tick + "、" + tick + "build" + tick + "、" + tick + "target" + tick + " 等目录名批量删除",
            text,
            "缺少按目录名扫删禁令",
        )
        self.assertIn("通用目录名本身不是删除依据，登记的绝对路径才是", text, "缺少绝对路径唯一依据口径")

    def test_build_output_readback_row(self) -> None:
        """清理回读表必须包含构建产物层及其回读方式。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增构建产物回读断言。
        """
        text = read_asset(CONTRACT_MD)
        self.assertIn("| 构建产物 |", text, "清理表缺少构建产物层")
        self.assertIn("确认目录已不存在", text, "缺少构建产物回读口径")

    def test_ledger_boundary_count_matches_body(self) -> None:
        """主入口声明的边界条数必须与实际列出的条数一致，避免文案与正文脱节。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 补边界条数一致性断言。
        """
        text = read_asset(SKILL_MD)
        self.assertIn("五条安全边界", text, "主入口边界条数声明缺失")
        section = text.split("## 六之二、跨轮资源台账", 1)[1].split("## 七、", 1)[0]
        numbered = [
            line for line in section.splitlines()
            if line.strip()[:2] in {"1.", "2.", "3.", "4.", "5."}
        ]
        self.assertEqual(len(numbered), 5, f"主入口实际列出 {len(numbered)} 条边界，与声明的五条不一致")

    def test_skill_line_count_within_limit(self) -> None:
        """主入口行数不得超过 200 行，细则必须下沉到 references。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 迁移行数上限断言到本模块。
        """
        lines = len(SKILL_MD.read_text(encoding="utf-8").splitlines())
        self.assertLessEqual(lines, 200, f"主入口超过 200 行：{lines}")

    def test_contract_line_count_within_limit(self) -> None:
        """细则行数不得超过 200 行，超限内容必须继续下沉到 references。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增细则行数上限断言。
        """
        lines = len(CONTRACT_MD.read_text(encoding="utf-8").splitlines())
        self.assertLessEqual(lines, 200, f"细则超过 200 行：{lines}")


if __name__ == "__main__":
    unittest.main()
