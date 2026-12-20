from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from bootstrap_agents_test import BASH, ROOT, SCRIPT, git_bash_path


class BootstrapAgentsWindowsTempTests(unittest.TestCase):
    def test_unmanaged_windows_temp_section_is_not_injected_and_preface_leads(self) -> None:
        """验证未受管的 Windows 临时目录清理章节不被注入，且前言小节稳定置顶。

        以 AGENTS.md 为唯一权威源：真实规则文件中不存在「Windows 临时目录清理」章节，
        脚本不得把它补进规则文件，也不得覆盖用户手写内容。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-12 18:20:00 改为校验未受管章节不被注入、前言小节置顶。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = (
                "# 项目规则\n\n"
                "## 语言\n\n旧语言规则。\n\n"
                "## Windows 临时目录清理\n\n"
                "- 需用户手动清理。\n\n"
                "## 项目手写规则\n\n请保留这条内容。\n"
            )
            (root / "AGENTS.md").write_text(original, encoding="utf-8")

            # 1. 连续运行两次，记录根规则文件字节快照
            snapshots = []
            for _ in range(2):
                result = subprocess.run(
                    [BASH, git_bash_path(SCRIPT), "--repo", git_bash_path(root), "--target", "default"],
                    capture_output=True,
                    check=False,
                    cwd=ROOT,
                    text=True,
                    encoding="utf-8",
                    env=os.environ.copy(),
                )
                self.assertEqual(0, result.returncode, result.stderr)
                snapshots.append((root / "AGENTS.md").read_bytes())

            # 2. 校验同步幂等
            self.assertEqual(snapshots[0], snapshots[1])
            agents = snapshots[0].decode("utf-8")
            headings = [line for line in agents.splitlines() if line.startswith("## ")]

            # 3. 受管首章「用户托付与 PUA 施压规则」置顶，语言紧随且唯一，未被 Windows 临时目录清理章节挤占。
            self.assertEqual("## 用户托付与 PUA 施压规则（最高优先级）", headings[0])
            self.assertEqual("## 语言", headings[1])
            self.assertEqual(1, headings.count("## 语言"))
            self.assertIn("用户托付与 PUA 施压规则", agents)

            # 4. 未受管章节不被脚本改写：用户既有正文原样保留
            self.assertIn("- 需用户手动清理。", agents)
            self.assertNotIn("cleanup-temp-targets", agents)

            # 5. 其它受管章节照常同步，用户手写内容保留，且不再创建 CLAUDE.md
            self.assertIn("请保留这条内容。", agents)
            self.assertFalse((root / "CLAUDE.md").exists(), "自举不应再创建 CLAUDE.md")


if __name__ == "__main__":
    unittest.main()
