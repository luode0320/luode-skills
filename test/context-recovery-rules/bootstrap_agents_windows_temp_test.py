from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from bootstrap_agents_test import BASH, ROOT, SCRIPT, git_bash_path


class BootstrapAgentsWindowsTempTests(unittest.TestCase):
    def test_windows_temp_cleanup_section_is_promoted_and_replaced(self) -> None:
        """验证 Windows 临时目录清理章节置顶、替换旧策略并保持幂等。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-10 14:56:04 增加固定清理通道自举回归。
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
                    [BASH, git_bash_path(SCRIPT), "--repo", git_bash_path(root), "--target", "both"],
                    capture_output=True,
                    check=False,
                    cwd=ROOT,
                    text=True,
                    encoding="utf-8",
                    env=os.environ.copy(),
                )
                self.assertEqual(0, result.returncode, result.stderr)
                snapshots.append((root / "AGENTS.md").read_bytes())

            # 2. 校验同步幂等、章节唯一置顶、旧策略被替换且用户内容保留
            self.assertEqual(snapshots[0], snapshots[1])
            agents = snapshots[0].decode("utf-8")
            headings = [line for line in agents.splitlines() if line.startswith("## ")]
            self.assertEqual("## Windows 临时目录清理", headings[0])
            self.assertEqual(1, headings.count("## Windows 临时目录清理"))
            self.assertIn(r"C:\Users\Luode\.codex\scripts\cleanup-temp-targets.json", agents)
            self.assertIn(r"C:\Users\Luode\.codex\scripts\cleanup-temp-targets.ps1", agents)
            self.assertIn("没有 30 分钟写入时间门槛", agents)
            self.assertNotIn("- 需用户手动清理。", agents)
            self.assertIn("请保留这条内容。", agents)
            self.assertEqual(snapshots[0], (root / "CLAUDE.md").read_bytes())


if __name__ == "__main__":
    unittest.main()
