"""回归构建产物取证命令的可执行口径：命令失败不得当成检查通过。

本测试把「git ls-files 必须退出码为 0 且输出为空」「没有可运行的占用检查
命令时判定无法成立」「取证失败不构成删除依据」固化为常驻断言，防止后续改动
把命令失败降级成检查通过，从而绕过「不确定时默认保留」的默认动作。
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
    最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增取证命令可执行口径回归测试。
    """
    return path.read_text(encoding="utf-8")


class BuildOutputVerificationCommandTest(unittest.TestCase):
    """取证命令组：命令本身必须可运行，失败与缺失都不构成删除依据。"""

    def test_verification_requires_successful_command(self) -> None:
        """取证命令失败不得被当成检查通过，缺命令时判定无法成立。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增命令失败口径断言。
        """
        text = read_asset(VERIFICATION_MD)
        self.assertIn(
            "必须同时满足退出码为 0 且输出为空",
            text,
            "缺少 git ls-files 退出码口径",
        )
        self.assertIn(
            "不得把命令失败当作检查通过",
            text,
            "缺少命令失败即证据不足的口径",
        )
        self.assertIn(
            "改用重命名探测；探测也做不到时判定为证据不足",
            text,
            "缺少占用检查无法执行时的判定口径",
        )
        self.assertIn(
            "重命名探测是删除前的最后一道占用确认",
            text,
            "缺少重命名探测的执行口径",
        )
        self.assertIn(
            "探测只改条目名、不删任何数据",
            text,
            "缺少重命名探测的不破坏数据约束",
        )

    def test_verification_file_carries_four_commands(self) -> None:
        """取证命令文件必须给出四项判定的命令原文与通过判据。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增取证命令内容断言。
        """
        text = read_asset(VERIFICATION_MD)
        for phrase in (
            "handle.exe -accepteula",
            "git ls-files --",
            "构建已完成",
            "无进程正在占用",
            "不是本会话交付物",
            "不被版本控制跟踪",
        ):
            self.assertIn(phrase, text, f"取证命令文件缺少：{phrase}")
        self.assertIn("取证失败不构成删除依据", text, "缺少取证失败的降级口径")

    def test_verification_referenced_from_entry_and_contract(self) -> None:
        """主入口与细则必须双向引用取证命令文件，避免出现孤立细则。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间: 2026-12-13 CHG-CLEANUP-002 新增取证命令引用断言。
        """
        self.assertIn(
            "[build-output-verification.md](references/build-output-verification.md)",
            read_asset(SKILL_MD),
            "主入口缺少取证命令文件引用",
        )
        self.assertIn(
            "[build-output-verification.md](build-output-verification.md)",
            read_asset(CONTRACT_MD),
            "细则缺少取证命令文件引用",
        )


if __name__ == "__main__":
    unittest.main()
