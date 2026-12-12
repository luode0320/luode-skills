"""回归跨轮资源台账契约：三条安全边界必须常驻存在，防止规则被改回按名清扫。

本测试把「只清台账内对象」「禁止按进程名杀」「宿主数据只报告」固化成常驻断言，
防止后续任何 skill 资产重新引入按名批量清扫或宿主数据删除。
"""

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL_DIR = ROOT / "runtime-process-cleanup-rules"
SKILL_MD = SKILL_DIR / "SKILL.md"
CONTRACT_MD = SKILL_DIR / "references" / "session-ledger-contract.md"


def read_asset(path: Path) -> str:
    """读取规则资产文本。

    [参数] path: 规则资产文件路径。
    [返回] str：UTF-8 文本内容。
    最近修改时间: 2026-12-13 新增台账契约回归测试。
    """
    return path.read_text(encoding="utf-8")


class SessionLedgerContractTest(unittest.TestCase):
    """台账契约组：主入口与细则必须同时守住三条安全边界。"""

    def test_contract_file_exists(self) -> None:
        """细则文件必须存在，避免主入口引用悬空路径。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 新增细则落点断言。
        """
        self.assertTrue(CONTRACT_MD.exists(), f"台账契约细则缺失：{CONTRACT_MD}")
        self.assertTrue(SKILL_MD.exists(), f"清理规则主入口缺失：{SKILL_MD}")

    def test_ledger_section_declares_three_boundaries(self) -> None:
        """主入口必须写明只清台账内、禁止按名杀、宿主只报告、禁止按目录批量删四条边界。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 新增三条安全边界断言，CHG-CLEANUP-001 补第四条。
        """
        text = read_asset(SKILL_MD)
        self.assertIn("## 六之二、跨轮资源台账", text, "主入口缺少跨轮资源台账章节")
        self.assertIn("只清台账内对象", text, "缺少只清台账内对象的边界")
        self.assertIn("禁止按进程名杀", text, "缺少禁止按进程名杀的边界")
        self.assertIn("宿主会话数据与宿主进程只读体积与实例数", text, "缺少宿主数据只报告的边界")
        self.assertIn("禁止按目录名或后缀批量删文件", text, "缺少禁止按目录批量删的边界")

    def test_ledger_section_declares_three_stages(self) -> None:
        """主入口必须覆盖登记、每轮检测、会话清扫三个环节。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 新增三环节覆盖断言。
        """
        text = read_asset(SKILL_MD)
        for stage in ("登记", "每轮检测", "会话清扫"):
            self.assertIn(stage, text, f"主入口缺少环节：{stage}")

    def test_contract_declares_dual_factor_match(self) -> None:
        """细则必须写明 PID 与创建时间双因子匹配，并禁止仅凭 PID 终止。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 新增双因子匹配断言。
        """
        text = read_asset(CONTRACT_MD)
        self.assertIn("双因子", text, "缺少双因子匹配口径")
        self.assertIn("不得仅凭 PID 相同就终止", text, "缺少禁止仅凭 PID 终止的硬约束")

    def test_contract_forbids_name_based_kill(self) -> None:
        """细则必须显式否定按进程名清扫，保留实测依据。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 新增按名清扫否定断言。
        """
        text = read_asset(CONTRACT_MD)
        self.assertIn("按进程名清扫在本机实测不可行", text, "缺少按名清扫不可行的实测依据")
        for name in ("mysqld", "GoogleDriveFS", "relay"):
            self.assertIn(name, text, f"排除清单缺少归属证据：{name}")

    def test_contract_forbids_host_data_deletion(self) -> None:
        """细则必须禁止删除或终止宿主会话数据与宿主进程。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 新增宿主数据只报告断言。
        """
        text = read_asset(CONTRACT_MD)
        self.assertIn("禁止删除、移动或终止宿主会话数据与宿主进程", text, "缺少宿主数据禁删约束")
        self.assertIn("只报告", text, "缺少宿主只报告口径")

    def test_contract_declares_readback_requirement(self) -> None:
        """没有回读证据不得宣称清理完成，必须写成硬约束。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 新增回读证据断言。
        """
        text = read_asset(CONTRACT_MD)
        self.assertIn("没有回读证据不得宣称清理完成", text, "缺少回读证据硬约束")

    def test_contract_records_hook_route_as_not_enabled(self) -> None:
        """事件自动化只作路线记录，必须写明本轮未启用且规则不依赖钩子。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 新增钩子未启用断言。
        """
        text = read_asset(CONTRACT_MD)
        self.assertIn("本轮明确不落地任何钩子配置", text, "缺少本轮不落地钩子的显式声明")
        self.assertIn("规则本体不依赖钩子即完整可用", text, "缺少规则不依赖钩子的声明")
        for event in ("Stop", "SessionEnd"):
            self.assertIn(event, text, f"缺少事件路线记录：{event}")

    def test_ledger_does_not_write_to_host_data_dir(self) -> None:
        """台账落点必须排除项目仓库、宿主数据目录与知识库目录。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 新增台账落点约束断言。
        """
        text = read_asset(CONTRACT_MD)
        self.assertIn("系统临时目录", text, "台账落点必须落在系统临时目录")
        for forbidden in ("项目仓库", "宿主数据目录", "知识库目录"):
            self.assertIn(forbidden, text, f"缺少禁止落点：{forbidden}")

    def test_skill_line_count_within_limit(self) -> None:
        """主入口行数不得超过 200 行，细则必须下沉到 references。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 新增主入口行数上限断言。
        """
        lines = len(SKILL_MD.read_text(encoding="utf-8").splitlines())
        self.assertLessEqual(lines, 200, f"主入口超过 200 行：{lines}")

    def test_temp_file_objects_in_skill(self) -> None:
        """主入口必须把临时脚本与临时数据纳入台账登记与四条安全边界。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-001 补临时脚本与临时数据范围断言。
        """
        text = read_asset(SKILL_MD)
        self.assertIn("生成临时脚本、临时报告、临时数据文件或临时输出目录时", text, "缺少临时文件登记环节")
        self.assertIn("禁止按目录名或后缀批量删文件", text, "缺少禁止按目录名批量删除的边界")
        self.assertIn("目录只删空目录", text, "缺少只删空目录的边界")

    def test_temp_file_objects_in_contract(self) -> None:
        """细则必须写明临时脚本与临时数据的字段、落点、删除前置与目录处理。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-001 补临时文件对象细则断言。
        """
        text = read_asset(CONTRACT_MD)
        self.assertIn("## 二之一、临时脚本与临时数据对象", text, "细则缺少临时文件对象章节")
        for phrase in ("绝对路径", "文件大小", "只删空目录", "按目录名、后缀或通配符批量删除"):
            self.assertIn(phrase, text, f"细则缺少文件对象口径：{phrase}")

    def test_temp_file_readback_rows(self) -> None:
        """细则清理表必须包含临时文件与临时输出目录的回读方式。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-001 补临时文件回读断言。
        """
        text = read_asset(CONTRACT_MD)
        self.assertIn("| 临时脚本与临时数据 |", text, "清理表缺少临时文件层")
        self.assertIn("| 临时输出目录 |", text, "清理表缺少临时目录层")


if __name__ == "__main__":
    unittest.main()
