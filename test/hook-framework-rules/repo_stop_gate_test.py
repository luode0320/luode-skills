"""仓库级 Stop 门禁包装脚本的行为验证。

用例只通过子进程调用包装脚本，不导入生产模块，覆盖退出码三态、静默、截断与不回显约束。
全部用例在临时目录内构造临时仓库，不触碰真实仓库文件与用户目录配置。
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]

WRAPPER_RELATIVE = Path("hook-framework-rules") / "scripts" / "hooks" / "repo_stop_gate.py"

GATE_RELATIVE: Dict[str, Path] = {
    "code-rules": Path("git-collaboration-rules") / "scripts" / "code_rules_gate.py",
    "test-pollution": Path("test-strategy-rules") / "scripts" / "scan_test_pollution.py",
}

GATE_PASS_TEXT: Dict[str, str] = {
    "code-rules": "[code-rules-gate] CODE RULES GATE: PASS",
    "test-pollution": "POLLUTION: PASS",
}

GATE_BLOCK_MARKER: Dict[str, str] = {
    "code-rules": "[code-rules-gate] 失败子门禁：HEADER",
    "test-pollution": "POLLUTION: FAIL（假污染项）",
}

FAKE_MODE_ENV = "REPO_STOP_GATE_FAKE_MODE"

MARKER_NAME = "called.marker"

STDERR_LIMIT = 1600

PROBE_TOKEN = "探针载荷不应回显"

DIRTY_FILE_NAME = "dirty.txt"

EXCLUDE_ENTRIES = ("hook-framework-rules/", "git-collaboration-rules/", "test-strategy-rules/")

CODE_RULES_ARGS: List[str] = ["--check", "code-rules"]

PUBLIC_ARGS_POLLUTION: List[str] = ["--check", "test-pollution"]

CLOSEOUT_ARGS: List[str] = ["--check", "repo-closeout"]

# 合并检查的两个子检查按各自脚本名独立控制行为，用于验证顺序执行与首个阻断判定。
SUBCHECK_MODE_ENV: Dict[str, str] = {
    "code-rules": "REPO_STOP_GATE_CODE_RULES_MODE",
    "test-pollution": "REPO_STOP_GATE_POLLUTION_MODE",
}

FAKE_TEMPLATE = """\"\"\"行为测试使用的假检查脚本。\"\"\"
import os
import sys
import time
from pathlib import Path

MODE = os.environ.get("REPO_STOP_GATE_FAKE_MODE", "pass")
# 合并检查下每个子检查读自己的专属模式变量，未设置时沿用通用模式。
MODE = os.environ.get("{mode_env}", MODE)
Path("called.marker").write_text(MODE, encoding="utf-8")
if MODE == "pass":
    print("{pass_text}")
    sys.exit(0)
if MODE == "block":
    print("{block_marker}")
    print("填充输出" * 400)
    sys.exit(1)
if MODE == "block_no_marker":
    print("无标记失败输出")
    sys.exit(1)
if MODE == "crash":
    sys.exit(3)
if MODE == "sleep":
    time.sleep(30)
    sys.exit(0)
sys.exit(0)
"""


class RepoStopGateBehaviorTest(unittest.TestCase):
    """包装脚本行为验证。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-15 23:45:00；新增包装脚本十一个行为用例。
    """

    def _make_repo(self) -> Path:
        """构造临时仓库并写入包装脚本与两个假检查脚本。

        [参数] 无。
        [返回] Path：已初始化且工作树干净的临时仓库根目录。
        最近修改时间：2026-12-15 23:45:00；新增临时仓库构造。
        """
        holder = tempfile.TemporaryDirectory(prefix="repo_stop_gate_")
        self.addCleanup(holder.cleanup)
        target = Path(holder.name) / "repo"
        wrapper_target = target / WRAPPER_RELATIVE
        wrapper_target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / WRAPPER_RELATIVE, wrapper_target)
        for check, relative in GATE_RELATIVE.items():
            script_path = target / relative
            script_path.parent.mkdir(parents=True, exist_ok=True)
            text = FAKE_TEMPLATE.format(
                pass_text=GATE_PASS_TEXT[check],
                block_marker=GATE_BLOCK_MARKER[check],
                mode_env=SUBCHECK_MODE_ENV[check],
            )
            script_path.write_text(text, encoding="utf-8", newline="\n")
        subprocess.run(
            ["git", "init", "-q"],
            cwd=str(target),
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        exclude = target / ".git" / "info" / "exclude"
        exclude.write_text("\n".join(EXCLUDE_ENTRIES) + "\n", encoding="utf-8", newline="\n")
        return target

    def _make_outside_dir(self) -> Path:
        """构造仓库之外的独立目录。

        [参数] 无。
        [返回] Path：与临时仓库无包含关系的目录。
        最近修改时间：2026-12-15 23:45:00；新增仓库外目录构造。
        """
        holder = tempfile.TemporaryDirectory(prefix="repo_stop_gate_outside_")
        self.addCleanup(holder.cleanup)
        return Path(holder.name)

    def _payload(self, cwd: Path, stop_hook_active: bool = False) -> str:
        """构造宿主上下文 JSON 文本。

        [参数] cwd: 工作目录；stop_hook_active: 续跑标志。
        [返回] str：含探针载荷字段的 JSON 文本，用于校验不回显约束。
        最近修改时间：2026-12-15 23:45:00；新增上下文构造。
        """
        return json.dumps(
            {"cwd": str(cwd), "stop_hook_active": stop_hook_active, "probe": PROBE_TOKEN},
            ensure_ascii=False,
        )

    def _run(
        self,
        repo: Path,
        args: List[str],
        stdin_text: str,
        env_mode: Optional[str] = None,
        subcheck_modes: Optional[Dict[str, str]] = None,
    ) -> subprocess.CompletedProcess:
        """以子进程方式运行包装脚本并返回完整结果。

        [参数] repo: 临时仓库根；args: 脚本参数；stdin_text: 标准输入文本；env_mode: 假脚本通用模式；
        subcheck_modes: 按检查名指定的子检查专属模式。
        [返回] subprocess.CompletedProcess：含退出码与字节形式的标准输出、标准错误。
        最近修改时间：2026-12-17 02:45:00；支持按子检查分别指定假脚本模式。
        """
        environment = os.environ.copy()
        if env_mode is not None:
            environment[FAKE_MODE_ENV] = env_mode
        else:
            environment.pop(FAKE_MODE_ENV, None)
        for check, mode in (subcheck_modes or {}).items():
            environment[SUBCHECK_MODE_ENV[check]] = mode
        return subprocess.run(
            [sys.executable, "-B", str(repo / WRAPPER_RELATIVE), *args],
            cwd=str(repo),
            input=stdin_text.encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=environment,
            timeout=60,
        )

    def test_invalid_stdin_returns_warn(self) -> None:
        """标准输入不是 JSON 对象时必须告警返回。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:45:00；新增非法输入用例。
        """
        repo = self._make_repo()
        result = self._run(repo, CODE_RULES_ARGS, "not-json")
        self.assertEqual(1, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertIn("无法解析输入上下文", result.stderr.decode("utf-8"))
        self.assertFalse((repo / MARKER_NAME).exists())

    def test_missing_cwd_returns_warn(self) -> None:
        """上下文缺少目录字段时必须告警返回。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:45:00；新增缺字段用例。
        """
        repo = self._make_repo()
        stdin_text = json.dumps({"stop_hook_active": False, "probe": PROBE_TOKEN})
        result = self._run(repo, CODE_RULES_ARGS, stdin_text)
        self.assertEqual(1, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertIn("无法解析工作目录上下文", result.stderr.decode("utf-8"))
        self.assertFalse((repo / MARKER_NAME).exists())

    def test_stop_hook_active_returns_allow(self) -> None:
        """续跑标志为真时必须静默放行。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:45:00；新增续跑放行用例。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline="\n")
        stdin_text = self._payload(repo, stop_hook_active=True)
        result = self._run(repo, CODE_RULES_ARGS, stdin_text, env_mode="block")
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)
        self.assertFalse((repo / MARKER_NAME).exists())

    def test_cwd_outside_repo_returns_allow(self) -> None:
        """仓库外目录必须静默放行且不启动检查子进程。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:45:00；新增归属守卫用例。
        """
        repo = self._make_repo()
        outside = self._make_outside_dir()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline="\n")
        stdin_text = self._payload(outside)
        result = self._run(repo, CODE_RULES_ARGS, stdin_text, env_mode="block")
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)
        self.assertFalse((repo / MARKER_NAME).exists())

    def test_clean_tree_returns_allow(self) -> None:
        """干净工作树必须静默放行且不启动检查子进程。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:45:00；新增干净树用例。
        """
        repo = self._make_repo()
        stdin_text = self._payload(repo)
        result = self._run(repo, CODE_RULES_ARGS, stdin_text, env_mode="block")
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)
        self.assertFalse((repo / MARKER_NAME).exists())

    def test_pass_mode_dirty_tree_is_silent(self) -> None:
        """脏工作树且检查通过时必须零输出放行。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:45:00；新增通过分支用例。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline="\n")
        stdin_text = self._payload(repo)
        result = self._run(repo, CODE_RULES_ARGS, stdin_text, env_mode="pass")
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)
        self.assertTrue((repo / MARKER_NAME).exists())

    def test_block_mode_dirty_tree_blocks(self) -> None:
        """脏工作树且检查输出阻断标记时必须阻断并截断输出。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:45:00；新增阻断分支用例，覆盖两条检查。
        """
        for check, args in (
            ("code-rules", CODE_RULES_ARGS),
            ("test-pollution", PUBLIC_ARGS_POLLUTION),
        ):
            with self.subTest(check=check):
                repo = self._make_repo()
                (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline="\n")
                stdin_text = self._payload(repo)
                result = self._run(repo, args, stdin_text, env_mode="block")
                text = result.stderr.decode("utf-8")
                self.assertEqual(2, result.returncode)
                self.assertEqual(b"", result.stdout)
                self.assertLessEqual(len(result.stderr), STDERR_LIMIT)
                self.assertIn("（输出已截断）", text)
                self.assertNotIn(PROBE_TOKEN, text)
                self.assertIn(GATE_BLOCK_MARKER[check], text)
                self.assertIn("[repo-stop-gate] " + check + " 检查发现阻断项", text)

    def test_block_without_marker_warns(self) -> None:
        """退出码非零但缺少阻断标记时必须告警而不是阻断。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:45:00；新增无标记告警用例。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline="\n")
        stdin_text = self._payload(repo)
        result = self._run(repo, CODE_RULES_ARGS, stdin_text, env_mode="block_no_marker")
        self.assertEqual(1, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertIn("检查未能完成", result.stderr.decode("utf-8"))
        self.assertNotIn("无标记失败输出", result.stderr.decode("utf-8"))

    def test_child_crash_warns(self) -> None:
        """子进程异常退出时必须按告警返回。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:45:00；新增异常退出用例。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline="\n")
        stdin_text = self._payload(repo)
        result = self._run(repo, CODE_RULES_ARGS, stdin_text, env_mode="crash")
        self.assertEqual(1, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertIn("检查未能完成", result.stderr.decode("utf-8"))

    def test_child_timeout_warns(self) -> None:
        """子进程超时后必须按告警返回。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:45:00；新增超时告警用例。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline="\n")
        stdin_text = self._payload(repo)
        result = self._run(repo, CODE_RULES_ARGS, stdin_text, env_mode="sleep")
        self.assertEqual(1, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertIn("检查未能完成", result.stderr.decode("utf-8"))

    def test_closeout_passes_when_both_checks_pass(self) -> None:
        """合并检查下两项子检查都通过时必须零输出放行。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-17 02:45:00；新增合并检查通过用例。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline=chr(10))
        stdin_text = self._payload(repo)
        result = self._run(
            repo,
            CLOSEOUT_ARGS,
            stdin_text,
            subcheck_modes={"code-rules": "pass", "test-pollution": "pass"},
        )
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)

    def test_closeout_blocks_on_first_check(self) -> None:
        """合并检查下首个子检查阻断时必须阻断并给出对应标记。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-17 02:45:00；新增合并检查首项阻断用例。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline=chr(10))
        stdin_text = self._payload(repo)
        result = self._run(
            repo,
            CLOSEOUT_ARGS,
            stdin_text,
            subcheck_modes={"code-rules": "block", "test-pollution": "pass"},
        )
        text = result.stderr.decode("utf-8")
        self.assertEqual(2, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertLessEqual(len(result.stderr), STDERR_LIMIT)
        self.assertIn(GATE_BLOCK_MARKER["code-rules"], text)
        self.assertIn("[repo-stop-gate] repo-closeout 检查发现阻断项", text)

    def test_closeout_blocks_on_second_check(self) -> None:
        """合并检查下第二个子检查阻断时必须阻断并给出对应标记。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-17 02:45:00；新增合并检查次项阻断用例，覆盖逐项标记判定。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline=chr(10))
        stdin_text = self._payload(repo)
        result = self._run(
            repo,
            CLOSEOUT_ARGS,
            stdin_text,
            subcheck_modes={"code-rules": "pass", "test-pollution": "block"},
        )
        text = result.stderr.decode("utf-8")
        self.assertEqual(2, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertLessEqual(len(result.stderr), STDERR_LIMIT)
        self.assertIn(GATE_BLOCK_MARKER["test-pollution"], text)
        self.assertIn("[repo-stop-gate] repo-closeout 检查发现阻断项", text)

    def test_invalid_check_argument_warns(self) -> None:
        """命令行参数不合法时必须按告警返回。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:45:00；新增参数校验用例。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline="\n")
        stdin_text = self._payload(repo)
        for args in (["--check", "unknown"], ["--check"], []):
            with self.subTest(args=args):
                result = self._run(repo, args, stdin_text, env_mode="pass")
                self.assertEqual(1, result.returncode)
                self.assertEqual(b"", result.stdout)
                self.assertIn("参数不合法", result.stderr.decode("utf-8"))
                self.assertFalse((repo / MARKER_NAME).exists())


class RepoStopGateDeclarationTest(unittest.TestCase):
    """两份 Stop 声明的合同验证与装载器只读校验。

    [参数] 无。
    [返回] 无：测试类只承载用例。
    最近修改时间：2026-12-15 23:55:00；新增声明字段、禁止词与装载校验用例。
    """

    def _declaration_paths(self) -> Dict[str, Path]:
        """给出合并收口声明与既有自举声明的路径。

        [参数] 无。
        [返回] Dict[str, Path]：声明标识到文件路径的映射。
        最近修改时间：2026-12-17 02:35:00；合并两个 Stop 声明为单一收口声明。
        """
        base = ROOT / "hook-framework-rules" / "references" / "hooks"
        return {
            "repo-closeout": base / "repo-closeout.hook.json",
            "bootstrap-sync": base / "bootstrap-sync.hook.json",
        }

    def _load_declaration(self, path: Path) -> Dict[str, Any]:
        """读取并解析一份声明文件。

        [参数] path: 声明文件路径。
        [返回] Dict[str, Any]：解析后的 JSON 对象。
        最近修改时间：2026-12-15 23:55:00；新增声明读取。
        """
        return json.loads(path.read_text(encoding="utf-8"))

    def _loader_env(self) -> Dict[str, str]:
        """构造调用装载器的子进程环境。

        [参数] 无。
        [返回] Dict[str, str]：固定 UTF-8 输出编码的环境变量副本。
        最近修改时间：2026-12-15 23:55:00；新增装载器环境构造。
        """
        environment = os.environ.copy()
        environment["PYTHONIOENCODING"] = "utf-8"
        environment["PYTHONUTF8"] = "1"
        return environment

    def _loader_command(self, workspace: Path, apply: bool) -> List[str]:
        """拼装修载器命令行。

        [参数] workspace: 临时工作区路径；apply: 是否带上真正写入开关。
        [返回] List[str]：可直接交给子进程的命令行列表。
        最近修改时间：2026-12-15 23:55:00；新增装载器命令行拼接。
        """
        framework = ROOT / "hook-framework-rules"
        command = [
            sys.executable,
            "-B",
            str(framework / "scripts" / "hook_loader.py"),
            "--spec-dir",
            str(framework / "references" / "hooks"),
            "--profile",
            str(framework / "environment-data" / "reference-agent.profile.json"),
            "--scope",
            "project",
            "--workspace",
            str(workspace),
        ]
        if apply:
            command.append("--apply")
        return command

    def _collect_handlers(self, document: Dict[str, Any]) -> List[Dict[str, Any]]:
        """从目标环境配置里收集全部处理器。

        [参数] document: 已解析的目标环境配置对象。
        [返回] List[Dict[str, Any]]：按出现顺序展开的处理器列表。
        最近修改时间：2026-12-15 23:55:00；新增处理器展开。
        """
        handlers: List[Dict[str, Any]] = []
        for entries in document.get("hooks", {}).values():
            for entry in entries:
                handlers.extend(entry.get("hooks", []))
        return handlers

    def test_declaration_fields_match_contract(self) -> None:
        """合并收口声明的字段闭集、事件别名与超时必须符合声明契约。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-17 02:35:00；声明合并为单一收口处理器，超时改为 10 秒。
        """
        paths = self._declaration_paths()
        expected = {
            "repo-closeout": ("hook-framework:repo-closeout", 10, "repo-closeout"),
        }
        for identifier, (name, timeout, flag_value) in expected.items():
            with self.subTest(identifier=identifier):
                path = paths[identifier]
                raw = path.read_bytes()
                self.assertNotEqual(b"\xef\xbb\xbf", raw[:3])
                self.assertEqual(b"\n", raw[-1:])
                document = self._load_declaration(path)
                self.assertEqual({"spec_version", "hooks"}, set(document.keys()))
                self.assertEqual("1.0", document["spec_version"])
                self.assertEqual(1, len(document["hooks"]))
                entry = document["hooks"][0]
                self.assertEqual({"id", "event", "handler"}, set(entry.keys()))
                self.assertEqual(identifier, entry["id"])
                self.assertEqual("stop", entry["event"])
                handler = entry["handler"]
                self.assertEqual(
                    {"name", "command", "command_windows", "timeout_seconds"},
                    set(handler.keys()),
                )
                self.assertEqual(name, handler["name"])
                self.assertLessEqual(len(handler["name"]), 64)
                self.assertEqual(timeout, handler["timeout_seconds"])
                self.assertIn("--check " + flag_value, handler["command"])
                self.assertIn("--check " + flag_value, handler["command_windows"])
                self.assertIn("{repo_root}", handler["command"])
                self.assertIn("{repo_root}", handler["command_windows"])
                for text in (handler["command"], handler["command_windows"]):
                    self.assertFalse(any("\u4e00" <= ch <= "\u9fff" for ch in text))

    def test_stop_timeouts_fit_shared_budget(self) -> None:
        """Stop 超时合计必须不超过同事件共享预算。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-17 02:35:00；合并后 Stop 只剩一个处理器，合计 10 秒。
        """
        paths = self._declaration_paths()
        stop_total = 0
        for identifier in ("repo-closeout",):
            handler = self._load_declaration(paths[identifier])["hooks"][0]["handler"]
            stop_total += int(handler["timeout_seconds"])
        self.assertEqual(10, stop_total)
        self.assertLessEqual(stop_total, 15)
        bootstrap = self._load_declaration(paths["bootstrap-sync"])["hooks"][0]
        self.assertEqual("session_start", bootstrap["event"])

    def test_forbidden_terms_absent(self) -> None:
        """声明、包装脚本与测试源码不得命中禁止词表。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-15 23:55:00；新增禁止词逐词扫描用例。
        """
        terms_path = ROOT / "hook-framework-rules" / "environment-data" / "forbidden-terms.txt"
        terms = [
            line.strip()
            for line in terms_path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        self.assertTrue(terms)
        targets = list(self._declaration_paths().values())
        targets.append(ROOT / WRAPPER_RELATIVE)
        targets.append(Path(__file__).resolve())
        for target in targets:
            content = target.read_text(encoding="utf-8")
            for index, term in enumerate(terms, start=1):
                self.assertNotIn(term, content, f"{target.name} 命中禁止词表第 {index} 项")

    def test_loader_readonly_sees_two_handlers(self) -> None:
        """临时工作区的只读装载必须看到两个处理器且不生成文件。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-17 02:35:00；两个 Stop 声明合并为一个处理器。
        """
        holder = tempfile.TemporaryDirectory(prefix="repo_stop_gate_decl_")
        self.addCleanup(holder.cleanup)
        workspace = Path(holder.name)
        result = subprocess.run(
            self._loader_command(workspace, apply=False),
            cwd=str(ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=self._loader_env(),
            timeout=120,
        )
        text = result.stdout.decode("utf-8", "ignore")
        self.assertEqual(0, result.returncode, result.stderr.decode("utf-8", "ignore"))
        self.assertIn("处理器数量：0 -> 2", text)
        self.assertIn("结果：校验模式，未写入", text)
        self.assertEqual([], list(workspace.rglob("*.json")))

    def test_loader_project_scope_write_drill(self) -> None:
        """项目级临时写入演练必须生成两个处理器且保留原处理器。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-17 02:35:00；写入演练改为两个处理器，超时合计 15 秒。
        """
        holder = tempfile.TemporaryDirectory(prefix="repo_stop_gate_drill_")
        self.addCleanup(holder.cleanup)
        workspace = Path(holder.name)
        result = subprocess.run(
            self._loader_command(workspace, apply=True),
            cwd=str(ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=self._loader_env(),
            timeout=120,
        )
        self.assertEqual(0, result.returncode, result.stderr.decode("utf-8", "ignore"))
        generated = list(workspace.rglob("*.json"))
        self.assertEqual(1, len(generated))
        raw = generated[0].read_bytes()
        self.assertLessEqual(len(raw), 262144)
        document = json.loads(raw.decode("utf-8"))
        self.assertTrue(document.get("enabled"))
        handlers = self._collect_handlers(document)
        names = [item.get("name") for item in handlers]
        self.assertIn("hook-framework:bootstrap-sync", names)
        self.assertIn("hook-framework:repo-closeout", names)
        self.assertEqual([5, 10], sorted(int(item.get("timeout")) for item in handlers))
        commands = {item.get("name"): item.get("command", "") for item in handlers}
        self.assertIn("--check repo-closeout", commands["hook-framework:repo-closeout"])
        for command_text in commands.values():
            self.assertNotIn("{repo_root}", command_text)


if __name__ == "__main__":
    unittest.main()
