from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "context-recovery-rules" / "scripts" / "bootstrap_agents.sh"
BASH = next(
    (
        str(candidate)
        for candidate in (
            Path(r"C:\\Program Files\\Git\\bin\\bash.exe"),
            Path(r"C:\\Program Files\\Git\\usr\\bin\\bash.exe"),
        )
        if candidate.exists()
    ),
    shutil.which("bash") or "bash",
)
SKIP_MANAGED_SECTIONS_MARKER = "<!-- bootstrap-agents:skip-managed-sections -->"


def git_bash_path(path: Path) -> str:
    """把 Windows 路径转换成 Git Bash 盘符路径。

    [参数] path: 待转换的路径。
    [返回] str：Git Bash 盘符路径。
    最近修改时间：2027-01-01 02:09:14 兼容 Linux 原生路径返回。
    """
    resolved = path.resolve()
    if os.name != "nt" or not resolved.drive:
        return resolved.as_posix()
    return f"/{resolved.drive[0].lower()}{resolved.as_posix()[2:]}"


class BootstrapAgentsTests(unittest.TestCase):
    # 墓碑措辞黑名单：删除即干净，不留历史说明。
    TOMBSTONE_WORDS = ("不再维护", "已删除", "已移除", "已退役", "已下线", "不再提供")

    def test_agents_preface_has_no_tombstone_wording(self) -> None:
        """仓库根 AGENTS.md 前言与生成的 AGENTS.md 均不得出现墓碑式历史说明。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-20 19:00:00 删除即干净：守住 AGENTS.md 前言不再出现「不再维护 CLAUDE.md」。
        """
        # 1. 仓库自带的 AGENTS.md 第 3 行应只表达正向现状
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()
        self.assertIn("> 所有 AI 工具统一读取本文件。", agents)
        for word in self.TOMBSTONE_WORDS:
            self.assertNotIn(word, agents[2], f"AGENTS.md 前言出现墓碑措辞：{word}")

        # 2. 自举脚本新建的 AGENTS.md 前言同样不含墓碑措辞
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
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
            preface = "\n".join((root / "AGENTS.md").read_text(encoding="utf-8").splitlines()[:3])
            for word in self.TOMBSTONE_WORDS:
                self.assertNotIn(word, preface, f"生成的 AGENTS.md 前言出现墓碑措辞：{word}")

    def test_generated_rules_allow_persistence_and_forbid_output_echo(self) -> None:
        """验证生成规则允许持久化且禁止过程性输出凭据。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-09 14:30:00 补齐规则生成测试注释。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "project.godot").write_text("[application]\nconfig/name=\"fixture\"\n", encoding="utf-8")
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
            agents = (root / "AGENTS.md").read_text(encoding="utf-8")
            self.assertFalse((root / "CLAUDE.md").exists(), "自举不应再创建 CLAUDE.md")
            self.assertIn("自行控制", agents)
            self.assertIn("备份", agents)
            self.assertIn("60-Secrets", agents)
            self.assertIn("有意持久化", agents)
            self.assertIn("过程性输出中回显", agents)
            self.assertIn("没有就备份", agents)
            self.assertIn("有变化就更新", agents)
            self.assertIn("值没有变化时不重复写", agents)
            self.assertNotIn("凭据与服务器信息默认存知识库", agents)
            self.assertNotIn("默认落点", agents)
            self.assertNotIn("只作回退", agents)
            self.assertNotIn("禁止将真实 API key、token、密码、私钥、连接串原值或其他敏感配置写入代码、文档、日志、输出或 Git 提交", agents)

    def test_bootstrap_ignores_retired_project_documents(self) -> None:
        """验证自举不生成、不校验、不修改退役的项目文档。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-17 16:12:00 覆盖缺失与存量退役文档。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            retired = {
                "PROJECT_CURRENT.md": b"x" * 51201,
                "PROJECT_HISTORY.md": b"\xff",
            }
            for with_existing_documents in (False, True):
                if with_existing_documents:
                    for name, data in retired.items():
                        (root / name).write_bytes(data)

                result = subprocess.run(
                    [BASH, git_bash_path(SCRIPT), "--repo", git_bash_path(root), "--target", "default"],
                    capture_output=True, check=False, cwd=ROOT, text=True, encoding="utf-8", env=os.environ.copy(),
                )
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertTrue((root / "PROJECT_MEMORY.md").is_file())
                self.assertFalse((root / "CLAUDE.md").exists(), "自举不应再创建 CLAUDE.md")
                for name, data in retired.items():
                    self.assertNotIn(name, result.stdout)
                    self.assertNotIn(name, (root / "AGENTS.md").read_text(encoding="utf-8"))
                    if with_existing_documents:
                        self.assertEqual(data, (root / name).read_bytes())
                    else:
                        self.assertFalse((root / name).exists())

    def test_existing_environment_rule_is_replaced_and_remains_idempotent(self) -> None:
        """验证旧项目环境规则替换、手写内容保留及同步幂等。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-29 11:45:00 补断言 MySQL 写操作环境选择顺序与用户指定优先。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = "# 项目规则\n\n## 本地连接调试测试红线（最高优先级，强制）\n\n- 所有服务只能使用 local。\n\n## 项目手写规则\n\n请保留这条内容。\n"
            (root / "AGENTS.md").write_text(original, encoding="utf-8")
            snapshots = []
            for _ in range(2):
                result = subprocess.run(
                    [BASH, git_bash_path(SCRIPT), "--repo", git_bash_path(root), "--target", "default"],
                    capture_output=True, check=False, cwd=ROOT, text=True, encoding="utf-8", env=os.environ.copy(),
                )
                self.assertEqual(0, result.returncode, result.stderr)
                snapshots.append((root / "AGENTS.md").read_bytes())
            self.assertEqual(snapshots[0], snapshots[1])
            agents = snapshots[0].decode("utf-8")
            self.assertIn("环境隔离只针对 MySQL", agents)
            self.assertIn("默认允许使用项目已有的 local、apifox、tmp 环境配置", agents)
            self.assertIn("由用户授权提供的数据库环境", agents)
            self.assertIn("MySQL 写操作环境选择顺序为 `local` → `apifox` → `tmp` 环境配置 → 由用户授权提供的数据库环境", agents)
            self.assertIn("用户明确指定环境时优先使用用户指定的环境", agents)
            self.assertIn("MySQL 读操作不受环境隔离限制", agents)
            self.assertIn("该数据库同时用于测试或生产", agents)
            self.assertIn("其他数据库、缓存、消息队列", agents)
            self.assertIn("请保留这条内容。", agents)
            self.assertNotIn("所有服务只能使用 local。", agents)
            self.assertFalse((root / "CLAUDE.md").exists(), "自举不应再创建 CLAUDE.md")

    def test_goal_blocker_readonly_exception_is_scoped_and_synced(self) -> None:
        """验证 Goal 阻塞自解决只读例外的生成内容、幂等与两份文件一致。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-15 19:35:00 新增 Goal 只读例外自举同步回归。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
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
            self.assertEqual(snapshots[0], snapshots[1])
            self.assertFalse((root / "CLAUDE.md").exists(), "自举不应再创建 CLAUDE.md")
            agents = snapshots[0].decode("utf-8")
            required = [
                "goal-blocker-self-resolution-rules",
                "仅当用户显式开启",
                "MySQL、Redis、MongoDB 的 local、test、prod 数据",
                "只读身份",
                "事前已有用户明确授权或已登记的范围限定只读授权",
                "发现凭据本身不构成使用许可",
                "不得将其他项目配置中的凭据用于写操作、范围外访问或回显",
                "会话级跨项目写入授权",
                "个人文件安全与删除保护",
            ]
            for token in required:
                self.assertIn(token, agents)
            self.assertNotIn("不得用其配置连接数据库、缓存、消息队列或上下游服务", agents)

    def test_commit_implies_push_extra_is_scoped_to_owner_repo(self) -> None:
        """验证「提交即推送」只注入归属仓库。

        判据防止通用自举把单仓库授权默认值扩散到其他项目。
        副作用：只在临时目录内运行自举脚本，用例结束后目录自动删除。
        最近修改时间：2026-10-29 02:04:56 恢复项目授权归属回归
        """
        extra = "本项目（luode-skills）默认「提交即推送」"
        for repo_name, expected in (("luode-skills", True), ("some-other-project", False)):
            with self.subTest(repo_name=repo_name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / repo_name
                root.mkdir()
                subprocess.run(
                    [BASH, git_bash_path(SCRIPT), "--repo", git_bash_path(root), "--target", "default"],
                    capture_output=True,
                    check=True,
                    cwd=ROOT,
                    text=True,
                    encoding="utf-8",
                    env=os.environ.copy(),
                )
                agents = (root / "AGENTS.md").read_text(encoding="utf-8")
                self.assertEqual(expected, extra in agents)
                self.assertIn("严禁自动提交 Git", agents)

    def test_subdirectory_skip_marker_keeps_isolated_rules_untouched(self) -> None:
        """子目录规则文件含跳过标记时逐文件打印跳过原因且字节不变，无标记子目录与根目录照常同步，重跑幂等。

        判据防止跳过标记失效后精简规则文件被补全成根规则副本、跳过时静默无输出，以及根目录误认标记而停止同步。
        副作用：只在临时目录内运行自举脚本，用例结束后目录自动删除。
        最近修改时间: 2026-10-08 11:19:43 新增, 覆盖子目录跳过标记的跳过提示、字节不变与幂等
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # 1. 构造带标记的根目录文件、带标记的隔离子目录文件（LF 与带首尾空白的 CRLF 各一份）和无标记的普通子目录文件
            (root / "isolated").mkdir()
            (root / "isolated-crlf").mkdir()
            (root / "plain").mkdir()
            (root / "AGENTS.md").write_bytes(f"# 根规则\n{SKIP_MANAGED_SECTIONS_MARKER}\n".encode("utf-8"))
            (root / "plain" / "AGENTS.md").write_bytes("# 普通子目录规则\n".encode("utf-8"))
            skipped = {
                root / "isolated" / "AGENTS.md": f"# 隔离规则\n{SKIP_MANAGED_SECTIONS_MARKER}\n\n## 本文件的定位\n".encode("utf-8"),
                root / "isolated-crlf" / "AGENTS.md": f"# 隔离规则\r\n  {SKIP_MANAGED_SECTIONS_MARKER}\t\r\n\r\n## 本文件的定位\r\n".encode("utf-8"),
            }
            for path, content in skipped.items():
                path.write_bytes(content)

            # 2. 连续运行两次自举脚本
            runs = []
            for _ in range(2):
                # 2.1 运行一次自举脚本
                result = subprocess.run(
                    [BASH, git_bash_path(SCRIPT), "--repo", git_bash_path(root), "--target", "default"],
                    capture_output=True,
                    check=False,
                    cwd=ROOT,
                    text=True,
                    encoding="utf-8",
                    env=os.environ.copy(),
                )
                # 2.2 记录本次运行后全部文件的字节快照
                runs.append((result, {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}))

            # 3. 每次运行都只对两份隔离文件逐个打印跳过原因，且两次快照一致
            for result, _ in runs:
                self.assertEqual(0, result.returncode, result.stderr)
                skip_lines = [line for line in result.stdout.splitlines() if line.startswith("[INFO] 已跳过: ")]
                self.assertEqual(len(skipped), len(skip_lines), result.stdout)
                for path in skipped:
                    self.assertTrue(any(f"/{path.parent.name}/AGENTS.md（" in line for line in skip_lines), result.stdout)
            self.assertEqual(runs[0][1], runs[1][1])

            # 4. 隔离文件字节不变；普通子目录与根目录同步出相同的受管章节，且不再创建 CLAUDE.md
            for path, content in skipped.items():
                self.assertEqual(content, path.read_bytes())
            headings = {
                path: [line for line in path.read_text(encoding="utf-8").splitlines() if line.startswith("## ")]
                for path in (root / "AGENTS.md", root / "plain" / "AGENTS.md")
            }
            self.assertTrue(headings[root / "AGENTS.md"])
            self.assertEqual(headings[root / "AGENTS.md"], headings[root / "plain" / "AGENTS.md"])
            self.assertFalse((root / "CLAUDE.md").exists(), "自举不应再创建 CLAUDE.md")

    def test_blocker_stop_visible_handoff_rule_is_synced(self) -> None:
        """验证阻塞停止收口硬规则同步到生成的 AGENTS.md 且幂等。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-30 16:30:00 新增阻塞停止用户可见说明与后续方案自举回归。
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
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
            self.assertEqual(snapshots[0], snapshots[1])
            agents = snapshots[0].decode("utf-8")
            for token in (
                "阻塞停止收口（最高优先级，强制）",
                "禁止只调用工具、只写状态参数或只回「阻塞 / 无法继续 / 需要确认」就结束",
                "面向用户的回复",
                "需要用户补充或裁定的最小事项",
                "具体可执行的后续方案、推荐项与理由",
                "A/B 选项",
                "④ 恢复重入点",
                "根因未确认",
            ):
                self.assertIn(token, agents)


if __name__ == "__main__":
    unittest.main()
