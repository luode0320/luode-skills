"""验证审核范围脚本在隔离 Git 仓库中的行为。"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REVIEW_SCRIPT = (
    Path(__file__).resolve().parents[3]
    / "code-change-finalization-gate-rules"
    / "scripts"
    / "review.sh"
)
OCR_DIRECTORY = REVIEW_SCRIPT.parents[1] / "references" / "ocr-review"

# Windows 上裸 "bash" 可能解析到 System32 的 WSL stub 导致脚本不执行，
# 优先使用真实 Git Bash 绝对路径（与 bootstrap_agents_test 同一解析口径）。
BASH = next(
    (
        str(candidate)
        for candidate in (
            Path(r"C:\Program Files\Git\bin\bash.exe"),
            Path(r"C:\Program Files\Git\usr\bin\bash.exe"),
        )
        if candidate.exists()
    ),
    shutil.which("bash") or "bash",
)


class ReviewScopeFixture(unittest.TestCase):
    """为审核范围测试提供隔离 Git 仓库。"""

    def setUp(self) -> None:
        """初始化每个用例自己的 Git 工作树。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，建立隔离审核夹具。
        """
        # 1. 准备临时仓库，并隔离运行机器的 Git 配置。
        self.assertTrue(REVIEW_SCRIPT.is_file(), f"审核脚本不存在：{REVIEW_SCRIPT}")
        scratch = tempfile.TemporaryDirectory(prefix="review-scope-")
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name)
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.run_command(["git", "init", "--quiet", "-b", "main"])
        self.run_command(["git", "config", "user.name", "Review Fixture"])
        self.run_command(["git", "config", "user.email", "fixture@example.invalid"])

        # 2. 建立在仓库根和子目录均有文件的首提交。
        (self.repo / "src").mkdir()
        (self.repo / "src" / "中文 文件.txt").write_text("initial\n", encoding="utf-8", newline="\n")
        (self.repo / "root.txt").write_text("root\n", encoding="utf-8", newline="\n")
        (self.repo / ".gitignore").write_text("ignored.txt\n", encoding="utf-8", newline="\n")
        self.run_command(["git", "add", "--all"])
        self.run_command(["git", "commit", "--quiet", "-m", "fixture"])

    def run_command(self, command: list[str], cwd: Path | None = None) -> str:
        """在用例工作树中执行 Git 或审核脚本。

        [参数] command 为命令及参数，cwd 为可选工作目录。
        [返回] 按 UTF-8 解码的标准输出。
        最近修改时间：2026-12-01，统一测试进程的编码和环境。
        """
        return subprocess.run(
            command,
            cwd=cwd or self.repo,
            env=self.env,
            capture_output=True,
            encoding="utf-8",
            check=True,
            timeout=30,
        ).stdout


class ReviewScopeTests(ReviewScopeFixture):
    """覆盖分层差异与子目录执行的漏审回归。"""

    def test_preserves_staged_and_unstaged_layers(self) -> None:
        """验证同一文件两层改动抵消后仍分别进入审核范围。

        [参数] 无。
        [返回] 无，断言失败时报告实际范围。
        最近修改时间：2026-12-01，覆盖丢失暂存差异的回归。
        """
        # 1. 暂存一处改动，再将工作树内容恢复成提交版本。
        source = self.repo / "src" / "中文 文件.txt"
        source.write_text("staged only\n", encoding="utf-8", newline="\n")
        self.run_command(["git", "add", "--", "src/中文 文件.txt"])
        source.write_text("initial\n", encoding="utf-8", newline="\n")
        (self.repo / "untracked.txt").touch()
        (self.repo / "ignored.txt").touch()

        # 2. 两层差异同时可见，Git 忽略文件保持排除。
        result = self.run_command([BASH, REVIEW_SCRIPT.as_posix(), "worktree"])
        scope, separator, evidence = result.partition("[ocr-files]\n")
        self.assertTrue(separator)
        self.assertEqual(
            scope,
            "[staged]\nM\tsrc/中文 文件.txt\n[unstaged]\nM\tsrc/中文 文件.txt\n"
            "[untracked]\nuntracked.txt\n",
        )
        self.assertEqual(evidence.count('"src/中文 文件.txt"\tdefault.md\n'), 1)
        self.assertIn("[ocr-ready] files=2 rules=1\n", evidence)

    def test_commit_keeps_root_scope_from_subdirectory(self) -> None:
        """验证子目录执行时仍获取根提交的完整差异。

        [参数] 无。
        [返回] 无，断言失败时报告实际范围。
        最近修改时间：2026-12-01，覆盖 diff.relative 导致的漏审。
        """
        # 1. 模拟用户默认只显示当前目录差异的 Git 配置。
        self.run_command(["git", "config", "diff.relative", "true"])
        # 2. 从子目录审核首提交，仓库根和子目录文件均应保留。
        result = self.run_command([BASH, REVIEW_SCRIPT.as_posix(), "commit", "HEAD"], self.repo / "src")
        self.assertIn("[base]\n(empty tree)\n", result)
        self.assertIn("A\troot.txt\n", result)
        self.assertIn("A\tsrc/中文 文件.txt\n", result)
        self.assertIn("[ocr-ready] files=3 rules=1\n", result)

    def test_loads_specialized_ocr_rules_and_their_bodies(self) -> None:
        """验证专用规则优先、相同正文去重及全文输出。

        [参数] 无。
        [返回] 无，断言用于核对实际匹配与规则正文。
        最近修改时间：2026-12-01，覆盖逐文件 OCR 规则证据。
        """
        expected = {
            "root.py": "python.md",
            "src/辅助.pyi": "python.md",
            "package.json": "package_json.md",
            "composer.json": "composer_json.md",
            ".github/workflows/check.yaml": "github_workflows.md",
            ".github/config.yml": "github_config.md",
            "app.yml": "yaml.md",
            "src/legacy.m": "matlab.md, objc.md",
            "src/UserMapper.xml": "mapper_dao_xml.md",
            "src/UserDAO.xml": "mapper_dao_xml.md",
            "src/order_mapper.xml": "mapper_dao_xml.md",
        }

        # 1. 在隔离仓库创建名称相近、规则不同的待审核文件。
        for name in expected:
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        result = self.run_command([BASH, REVIEW_SCRIPT.as_posix(), "worktree"])

        # 2. 核对文件级映射及每份命中规则的完整正文。
        for path, rule_names in expected.items():
            self.assertIn(f"{json.dumps(path, ensure_ascii=False)}\t{rule_names}\n", result)
        unique_rules = {rule for names in expected.values() for rule in names.split(", ")}
        for name in unique_rules:
            path = OCR_DIRECTORY / "rule_docs" / name
            self.assertTrue(path.is_file(), f"预期规则不存在：{path}")
            body = path.read_text(encoding="utf-8").rstrip()
            self.assertEqual(result.count(f"[ocr-rule {name}]\n{body}\n[/ocr-rule {name}]\n"), 1)
        self.assertIn(f"[ocr-ready] files={len(expected)} rules={len(unique_rules)}\n", result)

    def test_missing_rule_does_not_mark_audit_ready(self) -> None:
        """验证规则文件缺失时保留报错和未完成状态。

        [参数] 无。
        [返回] 无，断言进程失败且未输出审核就绪标记。
        最近修改时间：2026-12-01，禁止加载失败后继续审核。
        """
        # 1. 在隔离目录复制加载器和实际映射，故意省略规则正文。
        skill = self.repo / "incomplete-skill"
        scripts = skill / "scripts"
        rules = skill / "references" / "ocr-review"
        scripts.mkdir(parents=True)
        rules.mkdir(parents=True)
        loader = scripts / "load_review_rules.py"
        shutil.copyfile(REVIEW_SCRIPT.with_name(loader.name), loader)
        shutil.copyfile(OCR_DIRECTORY / "rule-path-map.md", rules / "rule-path-map.md")

        # 2. 核对失败指向实际规则且没有就绪标记。
        with self.assertRaises(subprocess.CalledProcessError) as failure:
            self.run_command([sys.executable, "-X", "utf8", "-B", str(loader), "--", "sample.py"])
        self.assertEqual(failure.exception.returncode, 2)
        self.assertIn("python.md", failure.exception.stderr)
        self.assertNotIn("[ocr-ready]", failure.exception.stdout)


if __name__ == "__main__":
    unittest.main()
