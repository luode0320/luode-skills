"""构造隔离 Git 仓库及审核快照测试输入。"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


REVIEW = Path(__file__).resolve().parents[3] / "code-change-finalization-gate-rules" / "scripts" / "review.sh"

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


class SnapshotFixture(unittest.TestCase):
    """为快照协议用例建立独立、可清理的 Git 仓库。"""

    def setUp(self) -> None:
        """创建首提交并隔离外部 Git 配置。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-01，建立快照回归工作树。
        """
        scratch = tempfile.TemporaryDirectory(prefix="review-snapshot-")
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name)
        self.process_directory = self.repo
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.git(["init", "-q"])
        self.git(["config", "user.name", "Snapshot Fixture"])
        self.git(["config", "user.email", "fixture@example.invalid"])
        self.write("base.py", "VERSION = 1\n")
        self.git(["add", "base.py"])
        self.git(["commit", "-qm", "base"])

    def run_process(self, command: list[str], payload: bytes = b"") -> subprocess.CompletedProcess:
        """运行隔离 Git 或审核脚本并保留原始字节输出。

        [参数] command 为命令参数，payload 为标准输入字节。
        [返回] 子进程结果。
        最近修改时间：2026-12-01，避免 Windows 文本模式转换片段。
        """
        return subprocess.run(command, cwd=self.process_directory, env=self.env, input=payload,
                              capture_output=True, timeout=30)

    def git(self, args: list[str]) -> str:
        """在隔离仓库执行 Git 命令。

        [参数] args 为 Git 子命令参数。
        [返回] UTF-8 标准输出。
        最近修改时间：2026-12-01，保留失败的原始证据。
        """
        result = self.run_process(["git", *args])
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", errors="replace"))
        return result.stdout.decode("utf-8").strip()

    def write(self, name: str, content: str) -> None:
        """向隔离仓库写入 UTF-8 样本。

        [参数] name 为相对路径，content 为内容。
        [返回] 无。
        最近修改时间：2026-12-01，固定样本编码和换行。
        """
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")

    def snapshot(self, options: dict) -> tuple[str, str]:
        """采集审核快照与完整规则输出。

        [参数] options 含 args 和可选 snippet。
        [返回] 快照令牌及标准输出。
        最近修改时间：2026-12-01，覆盖片段和已确认路径入口。
        """
        args = options["args"]
        if args[:1] == ("--",):
            command = [os.fspath(Path(os.sys.executable)), "-X", "utf8", "-B",
                       REVIEW.with_name("load_review_rules.py").as_posix(), *args]
        else:
            command = [BASH, REVIEW.as_posix(), *args]
        result = self.run_process(command, options.get("snippet", "").encode("utf-8"))
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", errors="replace"))
        output = result.stdout.decode("utf-8").replace("\r\n", "\n")
        token = next(line.split(" ", 1)[1] for line in output.splitlines() if line.startswith("[ocr-snapshot] "))
        return token, output

    def verify(self, options: dict) -> subprocess.CompletedProcess:
        """提交原始快照与逐文件证据。

        [参数] options 含 args、token、rows 和可选 snippet。
        [返回] 子进程结果。
        最近修改时间：2026-12-01，覆盖真实 JSON Lines 验证链。
        """
        metadata = {"snapshot": options["token"]}
        if options["args"][:1] == ("snippet",):
            metadata["snippet"] = options["snippet"]
        payload = "\n".join(json.dumps(row, ensure_ascii=True) for row in [metadata, *options["rows"]])
        return self.run_process([BASH, REVIEW.as_posix(), "verify", *options["args"]], payload.encode("utf-8"))

    def record(self, path: str, names: tuple[str, ...]) -> dict:
        """生成带真实条款的逐文件证据。

        [参数] path 为文件名，names 为实际使用规则。
        [返回] 符合证据协议的字典。
        最近修改时间：2026-12-01，统一可核验的规则条款。
        """
        clauses = {"python.md": "可变默认参数和共享状态", "default.md": "正确性",
                   "matlab.md": "矩阵运算的维度和大小匹配", "objc.md": "内存管理"}
        return {"path": path, "checks": {name: {clauses[name]: "已核对内容和边界"} for name in names},
                "conclusion": "已检查"}
