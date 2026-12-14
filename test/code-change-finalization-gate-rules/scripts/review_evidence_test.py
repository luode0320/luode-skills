"""验证逐文件 OCR 应用证据的审核收口。"""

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


class ReviewEvidenceTests(unittest.TestCase):
    """通过审核入口验证覆盖、规则条款和结论。"""

    def setUp(self) -> None:
        """创建包含两类审核文件的隔离工作树。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，建立真实审核范围和证据夹具。
        """
        # 1. 使用独立 Git 配置，确保两条路径都进入未跟踪文件范围。
        self.assertTrue(REVIEW_SCRIPT.is_file(), f"审核入口不存在：{REVIEW_SCRIPT}")
        scratch = tempfile.TemporaryDirectory(prefix="review-evidence-")
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name)
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        subprocess.run(["git", "init", "-q"], cwd=self.repo, env=self.env, check=True)
        (self.repo / "工具.py").write_text("VERSION = 1\n", encoding="utf-8", newline="\n")
        (self.repo / "readme.md").write_text("# 版本 1\n", encoding="utf-8", newline="\n")

        # 2. 记录与夹具内容对应的 OCR 核对事实。
        self.python_row = {
            "path": "工具.py",
            "checks": {"python.md": {"可变默认参数和共享状态": "唯一模块级声明 VERSION 为整数"}},
            "conclusion": "整数常量不会产生意外共享可变状态",
        }
        self.doc_row = {
            "path": "readme.md",
            "checks": {"default.md": {"正确性": "标题记录的版本号与工具常量一致"}},
            "conclusion": "文档与实现版本一致",
        }

    def verify(self, rows: list[dict], options: dict | None = None) -> subprocess.CompletedProcess:
        """将逐文件记录提交给正常审核入口。

        [参数] rows 为逐文件证据，options 为审核参数和可选快照。
        [返回] 进程退出码、标准输出和标准错误。
        最近修改时间：2026-12-01，提交原始快照和逐文件证据。
        """
        options = options or {}
        args = options.get("args", ("worktree",))
        snapshot = options.get("snapshot")
        if snapshot is None:
            if args[:1] == ("--",):
                command = [sys.executable, "-X", "utf8", "-B", REVIEW_SCRIPT.with_name("load_review_rules.py").as_posix(), *args]
            else:
                command = [BASH, REVIEW_SCRIPT.as_posix(), *args]
            output = subprocess.run(command, cwd=self.repo, env=self.env, capture_output=True,
                                    encoding="utf-8", check=True, timeout=30).stdout
            snapshot = next(line.split(" ", 1)[1] for line in output.splitlines() if line.startswith("[ocr-snapshot] "))
        payload = "\n".join(json.dumps(row, ensure_ascii=False) for row in [{"snapshot": snapshot}, *rows])
        return subprocess.run(
            [BASH, REVIEW_SCRIPT.as_posix(), "verify", *args],
            cwd=self.repo,
            env=self.env,
            input=payload,
            capture_output=True,
            encoding="utf-8",
            timeout=30,
        )

    def test_complete_evidence_is_echoed(self) -> None:
        """验证工具日志包含全部路径及其规则、条款和结论。

        [参数] 无。
        [返回] 无，缺少任一完整记录即失败。
        最近修改时间：2026-12-01，核对实际通过后回显的记录。
        """
        result = self.verify([self.python_row, self.doc_row])
        self.assertEqual(result.returncode, 0, result.stderr)
        start, metadata, *rows, end = result.stdout.splitlines()
        self.assertEqual(start, "[ocr-evidence]")
        self.assertRegex(json.loads(metadata)["snapshot"], r"^sha256:[0-9a-f]{64}$")
        self.assertCountEqual([json.loads(row) for row in rows], [self.python_row, self.doc_row])
        self.assertEqual(end, "[ocr-evidence-ok] files=2")

    def test_rejects_incomplete_or_incorrect_evidence(self) -> None:
        """验证缺少记录、重复文件及错误的规则字段均阻断收口。

        [参数] 无。
        [返回] 无，每种坏输入都需返回可定位的错误。
        最近修改时间：2026-12-01，覆盖证据的完整性与匹配边界。
        """
        # 1. 构造只改变一个审核事实的负向输入。
        invalid = (
            ([self.doc_row], "缺少 1 个文件"),
            ([self.doc_row, self.doc_row, self.python_row], "证据重复"),
            ([self.doc_row, {**self.python_row, "path": "other.py"}], "不在审核范围"),
            ([self.doc_row, {"path": "工具.py", "checks": self.python_row["checks"]}], "三个字段"),
            ([self.doc_row, {**self.python_row, "conclusion": ""}], "缺少检查结论"),
            ([self.doc_row, {**self.python_row, "checks": self.doc_row["checks"]}], "未匹配"),
            (
                [self.doc_row, {**self.python_row, "checks": {"python.md": {"虚构条款": "核对版本"}}}],
                "未包含条款",
            ),
            (
                [self.doc_row, {**self.python_row, "checks": {"python.md": {"错误处理和异常": ""}}}],
                "缺少具体核对事实",
            ),
        )
        # 2. 核对各个负向输入均无成功标记。
        for rows, reason in invalid:
            with self.subTest(reason=reason):
                result = self.verify(rows)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(reason, result.stderr)
                self.assertNotIn("[ocr-evidence-ok]", result.stdout)

    def test_finalization_uses_only_confirmed_paths(self) -> None:
        """验证收口只需要为传入的当轮文件提交证据。

        [参数] 无。
        [返回] 无，通过结果仅包含一个已确认路径。
        最近修改时间：2026-12-01，保留原有的收口改动边界。
        """
        result = self.verify([self.doc_row], {"args": ("--", "readme.md")})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[ocr-evidence-ok] files=1", result.stdout)


if __name__ == "__main__":
    unittest.main()
