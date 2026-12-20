"""仓库级 Stop 门禁包装脚本的行为验证。

用例只通过子进程调用包装脚本，不导入生产模块，覆盖退出码三态、静默、截断与不回显约束。
全部用例在临时目录内构造临时仓库，不触碰真实仓库文件与用户目录配置。
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[2]

WRAPPER_RELATIVE = Path("hook-framework-rules") / "scripts" / "hooks" / "repo_stop_gate.py"

GATE_RELATIVE: Dict[str, Path] = {
    "code-rules": Path("git-collaboration-rules") / "scripts" / "code_rules_gate.py",
    "test-pollution": Path("test-strategy-rules") / "scripts" / "scan_test_pollution.py",
    "skill-corpus": Path("skill-governance-rules") / "scripts" / "scan_skill_corpus.py",
    "description-audit": Path("code-change-finalization-gate-rules") / "scripts" / "description_audit.py",
    "pua-consistency": Path("pua") / "scripts" / "validate-consistency.py",
    "owner-router": Path("code-style-consistency-rules") / "scripts" / "static_owner_router.py",
    "punctuation": Path("delivery-rules") / "scripts" / "check_punctuation.py",
    "frontend-static": Path("frontend-design") / "scripts" / "run_static_checks.py",
    "markdown-links": Path("test") / "shared" / "markdown_link_integrity_test.py",
}

GATE_PASS_TEXT: Dict[str, str] = {
    "code-rules": "[code-rules-gate] CODE RULES GATE: PASS",
    "test-pollution": "POLLUTION: PASS",
    "skill-corpus": "SCAN OK skills=38 total_desc_chars=10041",
    "description-audit": "[audit] local=37 excluded=1 average=96",
    "pua-consistency": "PUA_CONSISTENCY: PASS（15 项）",
    "owner-router": "STYLE: PASS（扫描 2 个文件）",
    "punctuation": "PUNCTUATION: PASS（检查 1 个文件）",
    "frontend-static": "FRONTEND_STATIC: PASS（11/11 项通过）",
    "markdown-links": "Ran 4 tests in 1.7s",
}

GATE_BLOCK_MARKER: Dict[str, str] = {
    "code-rules": "[code-rules-gate] 失败子门禁：HEADER",
    "test-pollution": "POLLUTION: FAIL（假污染项）",
    "skill-corpus": "[FAIL] 未扫描到任何 skill 目录，扫描根不可信",
    "description-audit": "[audit] gaps=3 -> missing_description,no_boundary,no_trigger",
    "pua-consistency": "PUA_CONSISTENCY: FAIL（2/15 项失败）",
    "owner-router": "来源映射校验失败",
    "punctuation": "PUNCTUATION: FAIL（1 处违例）",
    "frontend-static": "FRONTEND_STATIC: FAIL（1/11 项未通过）",
    "markdown-links": "FAILED (failures=1)",
}

FAKE_MODE_ENV = "REPO_STOP_GATE_FAKE_MODE"

MARKER_NAME = "called.marker"


def _marker(check: str) -> Path:
    """返回单个子检查的调用标记路径。

    [参数] check: 子检查名。
    [返回] Path：仓库根下的标记文件名。
    最近修改时间：2026-12-20 01:30:00；新增按子检查区分的调用标记。
    """
    return Path(MARKER_NAME + "_" + check)

STDERR_LIMIT = 1600

PROBE_TOKEN = "探针载荷不应回显"

DIRTY_FILE_NAME = "dirty.txt"

# 覆盖全部范围谓词的样本路径集合：代码、markdown、skill 入口与 pua 目录各一份。
SCOPE_ALL_SAMPLES: Tuple[str, ...] = (
    "pkg/sample.py",
    "scope-note.md",
    "sample-skill/SKILL.md",
    "pua/README.md",
)

# 范围用例的样本路径：默认样本同时命中代码、markdown、skill 入口与 pua 范围。
SCOPE_MARKDOWN_NAME = "scope-note.md"
SCOPE_SKILL_ENTRY = "sample-skill/SKILL.md"
SCOPE_PUA_FILE = "pua/README.md"
SCOPE_CODE_FILE = "pkg/sample.py"

EXCLUDE_ENTRIES = (
    "hook-framework-rules/",
    "git-collaboration-rules/",
    "test-strategy-rules/",
    "skill-governance-rules/",
    "code-change-finalization-gate-rules/",
    "pua/",
    "code-style-consistency-rules/",
    "delivery-rules/",
    "frontend-design/",
    "test/",
)

CODE_RULES_ARGS: List[str] = ["--check", "code-rules"]

PUBLIC_ARGS_POLLUTION: List[str] = ["--check", "test-pollution"]

CLOSEOUT_ARGS: List[str] = ["--check", "repo-closeout"]

# 合并检查的八个子检查按各自脚本名独立控制行为，用于验证顺序执行与首个阻断判定。
SUBCHECK_MODE_ENV: Dict[str, str] = {
    "code-rules": "REPO_STOP_GATE_CODE_RULES_MODE",
    "test-pollution": "REPO_STOP_GATE_POLLUTION_MODE",
    "skill-corpus": "REPO_STOP_GATE_SKILL_CORPUS_MODE",
    "description-audit": "REPO_STOP_GATE_DESCRIPTION_AUDIT_MODE",
    "pua-consistency": "REPO_STOP_GATE_PUA_CONSISTENCY_MODE",
    "owner-router": "REPO_STOP_GATE_OWNER_ROUTER_MODE",
    "punctuation": "REPO_STOP_GATE_PUNCTUATION_MODE",
    "frontend-static": "REPO_STOP_GATE_FRONTEND_STATIC_MODE",
    "markdown-links": "REPO_STOP_GATE_MARKDOWN_LINKS_MODE",
}

SUBCHECK_EXTRA_ARGS: Dict[str, Tuple[str, ...]] = {
    "code-rules": ("--diff-only",),
    "test-pollution": ("--diff-only",),
    "skill-corpus": ("--summary",),
    "description-audit": (),
    "pua-consistency": ("--summary",),
    "owner-router": ("--changed-from-git",),
    "punctuation": ("--diff-only", "--summary"),
    "frontend-static": (),
    "markdown-links": (),
}

# unittest 脚本不接受 `--root`，包装脚本对这两项只传脚本路径与附加参数。
SUBCHECK_NO_ROOT: Tuple[str, ...] = ("markdown-links",)

# 根语义拆分的子检查：除被检仓库根 `--root` 外，还必须收到规则资产根 `--rules-root`。
SUBCHECK_RULES_ROOT: Tuple[str, ...] = ("owner-router",)

CLOSEOUT_TIMEOUT_PATTERN = re.compile(r"^\s*(\d+(?:\.\d+)?),\s*$", re.MULTILINE)


def _sum_internal_timeouts(block: str) -> float:
    """累加合并检查定义块中各子检查的内部超时秒数。

    [参数] block: 从 CLOSEOUT_CHECKS 起始到 CLOSEOUT_CHECK_NAME 之前的源码片段。
    [返回] float：内部超时合计秒数。
    最近修改时间：2026-12-20 14:40:00；新增内部超时合计余量用例的解析辅助。
    """
    return sum(float(value) for value in CLOSEOUT_TIMEOUT_PATTERN.findall(block))


FAKE_TEMPLATE = """\"\"\"行为测试使用的假检查脚本。\"\"\"
import os
import sys
import time
from pathlib import Path

MODE = os.environ.get("REPO_STOP_GATE_FAKE_MODE", "pass")
# 合并检查下每个子检查读自己的专属模式变量，未设置时沿用通用模式。
MODE = os.environ.get("{mode_env}", MODE)
EXPECTED_ARGS = {expected_args}
RAW_ARGS = sys.argv[1:]
ROOT_FLAGS = ("--root", "--rules-root")
# 根参数的值由调用方决定，这里只校验参数形状与顺序，并回写实际收到的根。
SHAPE = ["<root>" if index and EXPECTED_ARGS[index - 1] in ROOT_FLAGS else item for index, item in enumerate(EXPECTED_ARGS)]
ACTUAL_SHAPE = ["<root>" if index and index - 1 < len(RAW_ARGS) and RAW_ARGS[index - 1] in ROOT_FLAGS else item for index, item in enumerate(RAW_ARGS)]
if ACTUAL_SHAPE != SHAPE:
    print("[fake-args-mismatch] " + repr(RAW_ARGS))
    sys.exit(64)
for index, flag in enumerate(EXPECTED_ARGS):
    if flag in ROOT_FLAGS:
        suffix = ".root" if flag == "--root" else "." + flag.lstrip("-") + ".root"
        Path("{marker_name}_{check_name}" + suffix).write_text(RAW_ARGS[index + 1], encoding="utf-8")
Path("{marker_name}_{check_name}").write_text(MODE, encoding="utf-8")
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
if MODE == "block_two":
    print("{block_marker}")
    print("填充输出" * 400)
    sys.exit(2)
if MODE == "fail_two_no_marker":
    print("无标记失败输出")
    sys.exit(2)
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
        """构造临时仓库并写入包装脚本与八个假检查脚本。

        [参数] 无。
        [返回] Path：已初始化且工作树干净的临时仓库根目录。
        最近修改时间：2026-12-19 23:50:00；扩展为八个假检查并校验附加参数。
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
            if check in SUBCHECK_NO_ROOT:
                expected = repr(SUBCHECK_EXTRA_ARGS[check])
            elif check in SUBCHECK_RULES_ROOT:
                expected = repr(("--root", str(target), "--rules-root", str(target), *SUBCHECK_EXTRA_ARGS[check]))
            else:
                expected = repr(("--root", str(target), *SUBCHECK_EXTRA_ARGS[check]))
            text = FAKE_TEMPLATE.format(
                pass_text=GATE_PASS_TEXT[check],
                block_marker=GATE_BLOCK_MARKER[check],
                mode_env=SUBCHECK_MODE_ENV[check],
                expected_args=expected,
                marker_name=MARKER_NAME,
                check_name=check,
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

    def _make_business_repo(self) -> Path:
        """构造独立的业务项目仓库夹具，用于验证被检仓库根取自宿主工作目录。

        [参数] 无。
        [返回] Path：已初始化 git 的独立业务项目仓库根目录。
        最近修改时间：2026-12-20 15:40:00；新增业务项目仓库夹具，支撑工作根契约断言。
        """
        holder = tempfile.TemporaryDirectory(prefix="repo_stop_gate_business_")
        self.addCleanup(holder.cleanup)
        target = Path(holder.name) / "business"
        target.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "init", "-q"],
            cwd=str(target),
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        # 夹具在系统临时目录自建 .git，已是独立仓库根，不需要额外配置与基线提交。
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
        run_cwd: Optional[Path] = None,
    ) -> subprocess.CompletedProcess:
        """以子进程方式运行包装脚本并返回完整结果。

        [参数] repo: 临时仓库根；args: 脚本参数；stdin_text: 标准输入文本；env_mode: 假脚本通用模式；
        subcheck_modes: 按检查名指定的子检查专属模式。
        [返回] subprocess.CompletedProcess：含退出码与字节形式的标准输出、标准错误。
        最近修改时间：2026-12-17 02:45:00；支持按子检查分别指定假脚本模式。
        """
        environment = os.environ.copy()
        # 临时仓库必须只受本用例控制：清掉可能由其他用例或宿主注入的门禁与假脚本变量。
        for key in [FAKE_MODE_ENV, *SUBCHECK_MODE_ENV.values()]:
            environment.pop(key, None)
        if env_mode is not None:
            environment[FAKE_MODE_ENV] = env_mode
        for check, mode in (subcheck_modes or {}).items():
            environment[SUBCHECK_MODE_ENV[check]] = mode
        return subprocess.run(
            [sys.executable, "-B", str(repo / WRAPPER_RELATIVE), *args],
            cwd=str(repo if run_cwd is None else run_cwd),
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
        self.assertFalse((repo / _marker("code-rules")).exists())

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
        self.assertFalse((repo / _marker("code-rules")).exists())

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
        self.assertFalse((repo / _marker("code-rules")).exists())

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
        self.assertFalse((repo / _marker("code-rules")).exists())

    def test_business_repo_cwd_uses_project_root(self) -> None:
        """业务项目工作目录必须被检仓库根接受，并把项目根透传给子检查。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 15:40:00；新增业务项目工作根断言，锁定门禁工作根不再固定规则仓库。
        """
        repo = self._make_repo()
        business = self._make_business_repo()
        (business / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline="\n")
        stdin_text = self._payload(business)
        result = self._run(repo, CODE_RULES_ARGS, stdin_text, env_mode="pass", run_cwd=business)
        self.assertEqual(0, result.returncode)
        self.assertTrue((business / _marker("code-rules")).exists(), "业务仓库未写入检查标记")
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)
        self.assertFalse((repo / _marker("code-rules")).exists(), "规则仓库不应被写入标记")

    def test_business_repo_cwd_root_arg_matches_project(self) -> None:
        """业务项目场景下透传给子检查的 --root 必须等于项目根。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 16:10:00；新增被检仓库根透传断言，锁定门禁工作根来源。
        """
        repo = self._make_repo()
        business = self._make_business_repo()
        (business / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline="\n")
        stdin_text = self._payload(business)
        result = self._run(repo, CODE_RULES_ARGS, stdin_text, env_mode="pass", run_cwd=business)
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)
        self.assertTrue((business / _marker("code-rules")).exists())
        self.assertEqual(str(business.resolve()), str(self._marker_root(business, "code-rules").resolve()))
        self.assertFalse((repo / (MARKER_NAME + "_code-rules.root")).exists(), "根目录回写不应落在规则仓库")

    def test_business_repo_subdir_resolves_project_root(self) -> None:
        """业务项目子目录必须回溯到项目根作为被检仓库根。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 16:30:00；新增业务项目子目录工作根回溯断言。
        """
        repo = self._make_repo()
        business = self._make_business_repo()
        nested = business / "src" / "app"
        nested.mkdir(parents=True, exist_ok=True)
        (nested / "main.py").write_text("print(1)\n", encoding="utf-8", newline="\n")
        stdin_text = self._payload(nested)
        result = self._run(repo, CODE_RULES_ARGS, stdin_text, env_mode="pass", run_cwd=nested)
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)
        self.assertTrue((business / _marker("code-rules")).exists())
        self.assertEqual(str(business.resolve()), str(self._marker_root(business, "code-rules").resolve()))

    def test_business_repo_cwd_reports_own_diff(self) -> None:
        """业务项目工作目录读取的是项目自身改动，而非规则仓库改动。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 15:40:00；新增业务项目改动来源断言，防止误读规则仓库改动状态。
        """
        repo = self._make_repo()
        business = self._make_business_repo()
        stdin_text = self._payload(business)
        result = self._run(repo, CODE_RULES_ARGS, stdin_text, env_mode="block", run_cwd=business)
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)
        self.assertFalse((business / _marker("code-rules")).exists())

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
        self.assertFalse((repo / _marker("code-rules")).exists())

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
        self.assertTrue((repo / _marker("code-rules")).exists())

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

    def _called_checks(self, repo: Path) -> List[str]:
        """读取本轮被调用过的子检查名。

        [参数] repo: 临时仓库根。
        [返回] List[str]：假脚本写入的标记文件对应的检查名列表。
        最近修改时间：2026-12-20 01:30:00；新增范围用例的执行记录读取。
        """
        return [check for check in GATE_RELATIVE if (repo / _marker(check)).exists()]

    def _write_scope(self, repo: Path, relative_paths: Tuple[str, ...]) -> None:
        """在临时仓库里写入指定相对路径的改动文件，并把它排除在忽略范围之外。

        [参数] repo: 临时仓库根；relative_paths: 仓库相对路径元组。
        [返回] None。
        最近修改时间：2026-12-20 01:30:00；新增范围用例的改动文件构造，并解除夹具目录前缀对样本路径的忽略。
        """
        # 1. 夹具把八个规则目录写进 info/exclude，目录前缀行会连带忽略样本路径；
        #    这里把对应目录行就地改成通配并追加否定规则，让样本文件以未跟踪状态出现在改动清单里。
        exclude = repo / ".git" / "info" / "exclude"
        lines = exclude.read_text(encoding="utf-8").splitlines()
        for relative in relative_paths:
            prefix = relative.split("/", 1)[0] + "/"
            lines = [line + "*" if line == prefix else line for line in lines]
            negation = "!" + relative
            if negation not in lines:
                lines.append(negation)
        exclude.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        for relative in relative_paths:
            target = repo / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("scope", encoding="utf-8", newline="\n")

    def _marker_root(self, repo: Path, check: str) -> Path:
        """读取假检查脚本写入的实际被检仓库根路径。

        [参数] repo: 临时仓库根；check: 子检查名。
        [返回] Path：假脚本记录的根目录，缺失时返回仓库根。
        最近修改时间：2026-12-20 16:10:00；新增根目录回写读取，支撑被检仓库根断言。
        """
        root_file = repo / (MARKER_NAME + "_" + check + ".root")
        if not root_file.exists():
            return repo
        return Path(root_file.read_text(encoding="utf-8"))

    def _marker_rules_root(self, repo: Path, check: str) -> Path:
        """读取假检查脚本写入的实际规则资产根路径。

        [参数] repo: 临时仓库根；check: 子检查名。
        [返回] Path：假脚本记录的规则资产根目录，缺失时返回仓库根。
        最近修改时间：2026-12-20 17:45:00；新增拆分根回写读取，支撑规则资产根断言。
        """
        root_file = repo / (MARKER_NAME + "_" + check + ".rules-root.root")
        if not root_file.exists():
            return repo
        return Path(root_file.read_text(encoding="utf-8"))

    def test_business_repo_owner_router_keeps_rules_root(self) -> None:
        """业务仓库下 owner-router 必须同时收到被检仓库根与规则资产根。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 17:45:00；新增拆分根断言，防止业务仓库找不到来源映射。
        """
        repo = self._make_repo()
        business = self._make_business_repo()
        # owner-router 只在改动触及代码或 Markdown 时运行，样本必须命中范围谓词。
        (business / SCOPE_CODE_FILE).parent.mkdir(parents=True, exist_ok=True)
        (business / SCOPE_CODE_FILE).write_text("print(1)\n", encoding="utf-8", newline=chr(10))
        stdin_text = self._payload(business)
        result = self._run(repo, CLOSEOUT_ARGS, stdin_text, env_mode="pass", run_cwd=business)
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)
        self.assertTrue((business / _marker("owner-router")).exists())
        self.assertEqual(str(business.resolve()), str(self._marker_root(business, "owner-router").resolve()))
        self.assertEqual(str(repo.resolve()), str(self._marker_rules_root(business, "owner-router").resolve()))

    def test_business_repo_rules_scoped_checks_keep_rules_root(self) -> None:
        """业务仓库下规则语义词检查的 --root 必须指向规则资产根而不是业务仓库根。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 18:00:00；新增规则根语义断言，防止业务仓库被当规则语料扫描根。
        """
        repo = self._make_repo()
        business = self._make_business_repo()
        for relative in SCOPE_ALL_SAMPLES:
            target = business / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("# stub\n", encoding="utf-8", newline=chr(10))
        stdin_text = self._payload(business)
        result = self._run(repo, CLOSEOUT_ARGS, stdin_text, env_mode="pass", run_cwd=business)
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)
        for check in ("skill-corpus", "description-audit", "pua-consistency"):
            with self.subTest(check=check):
                self.assertTrue((business / _marker(check)).exists())
                self.assertEqual(str(repo.resolve()), str(self._marker_root(business, check).resolve()))

    def _run_closeout_scope(self, relative_paths: Tuple[str, ...]) -> Tuple[subprocess.CompletedProcess, List[str]]:
        """构造只含指定改动的工作树并运行合并检查，返回结果与被执行子检查名。

        [参数] relative_paths: 本次改动路径元组。
        [返回] 元组：子进程结果与假脚本实际写入标记的子检查名列表。
        最近修改时间：2026-12-20 01:30:00；新增范围用例的统一执行入口。
        """
        repo = self._make_repo()
        self._write_scope(repo, relative_paths)
        result = self._run(repo, CLOSEOUT_ARGS, self._payload(repo), env_mode="pass")
        called = [check for check in GATE_RELATIVE if (repo / _marker(check)).exists()]
        return result, called

    def test_closeout_markdown_only_skips_code_checks(self) -> None:
        """只改 Markdown 时必须跳过代码规则类子检查，只跑文档与入口相关项。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 01:30:00；新增纯文档改动的范围短路用例。
        """
        result, called = self._run_closeout_scope(("scope-note.md",))
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)
        self.assertNotIn("code-rules", called)
        self.assertNotIn("test-pollution", called)
        self.assertNotIn("pua-consistency", called)
        self.assertIn("punctuation", called)
        self.assertIn("owner-router", called)
        self.assertIn("markdown-links", called)

    def test_closeout_code_only_skips_punctuation(self) -> None:
        """只改源码时必须跳过标点检查，并执行代码规则类子检查。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 01:30:00；新增纯代码改动的范围短路用例。
        """
        result, called = self._run_closeout_scope(("pkg/sample.py",))
        self.assertEqual(0, result.returncode)
        self.assertNotIn("punctuation", called)
        self.assertNotIn("skill-corpus", called)
        self.assertNotIn("description-audit", called)
        self.assertNotIn("pua-consistency", called)
        self.assertIn("code-rules", called)
        self.assertIn("test-pollution", called)
        self.assertIn("owner-router", called)

    def test_closeout_pua_change_runs_pua_check(self) -> None:
        """改动落在 pua 目录时必须执行 pua 一致性检查。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 01:30:00；新增 pua 目录改动的范围用例。
        """
        result, called = self._run_closeout_scope(("pua/README.md",))
        self.assertEqual(0, result.returncode)
        self.assertIn("pua-consistency", called)

    def test_closeout_skill_entry_change_runs_corpus_checks(self) -> None:
        """改动落在仓库根单层 skill 入口时必须执行语料与描述审计检查。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 01:30:00；新增 skill 入口改动的范围用例。
        """
        result, called = self._run_closeout_scope(("sample-skill/SKILL.md",))
        self.assertEqual(0, result.returncode)
        self.assertIn("skill-corpus", called)
        self.assertIn("description-audit", called)

    def test_closeout_untracked_directory_expands_to_files(self) -> None:
        """未跟踪目录必须展开为实际文件参与范围判定，不能按目录名漏判。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 01:30:00；新增未跟踪目录展开的范围用例。
        """
        result, called = self._run_closeout_scope(("newpkg/module.py",))
        self.assertEqual(0, result.returncode)
        self.assertIn("code-rules", called)
        self.assertIn("test-pollution", called)
        self.assertNotIn("markdown-links", called)

    def test_closeout_unmatched_change_runs_no_check(self) -> None:
        """改动不命中任何范围时必须不执行任何子检查并静默放行。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 01:30:00；新增无关后缀改动的空跑用例。
        """
        result, called = self._run_closeout_scope(("dirty.txt",))
        self.assertEqual(0, result.returncode)
        # frontend-static 自带 SKIP 门控且范围谓词恒为真，其余八项均不命中。
        self.assertEqual(["frontend-static"], called)
        self.assertEqual(b"", result.stderr)

    def test_closeout_passes_when_all_checks_pass(self) -> None:
        """合并检查下九项子检查都通过时必须零输出放行。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 04:20:00；扩展为九项子检查全部通过（新增 markdown-links）。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline=chr(10))
        self._write_scope(repo, SCOPE_ALL_SAMPLES)
        stdin_text = self._payload(repo)
        result = self._run(
            repo,
            CLOSEOUT_ARGS,
            stdin_text,
            subcheck_modes={
                "code-rules": "pass",
                "test-pollution": "pass",
                "skill-corpus": "pass",
                "description-audit": "pass",
                "pua-consistency": "pass",
                "owner-router": "pass",
                "punctuation": "pass",
                "frontend-static": "pass",
                "markdown-links": "pass",
            },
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
        self._write_scope(repo, SCOPE_ALL_SAMPLES)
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
        self._write_scope(repo, SCOPE_ALL_SAMPLES)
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

    def test_closeout_blocks_on_skill_corpus_marker(self) -> None:
        """合并检查下 skill-corpus 子检查阻断时必须阻断并给出对应标记。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-19 22:10:00；新增 skill-corpus 阻断用例。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline=chr(10))
        self._write_scope(repo, SCOPE_ALL_SAMPLES)
        stdin_text = self._payload(repo)
        result = self._run(
            repo,
            CLOSEOUT_ARGS,
            stdin_text,
            subcheck_modes={
                "code-rules": "pass",
                "test-pollution": "pass",
                "skill-corpus": "block",
                "description-audit": "pass",
            },
        )
        text = result.stderr.decode("utf-8")
        self.assertEqual(2, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertLessEqual(len(result.stderr), STDERR_LIMIT)
        self.assertIn("[FAIL]", text)
        self.assertIn(GATE_BLOCK_MARKER["skill-corpus"], text)
        self.assertIn("[repo-stop-gate] repo-closeout 检查发现阻断项", text)
        self.assertNotIn(PROBE_TOKEN, text)

    def test_closeout_blocks_on_description_audit_marker(self) -> None:
        """合并检查下 description-audit 子检查阻断时必须阻断并给出对应标记。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-19 22:10:00；新增 description-audit 阻断用例。
        """
        repo = self._make_repo()
        (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline=chr(10))
        self._write_scope(repo, SCOPE_ALL_SAMPLES)
        stdin_text = self._payload(repo)
        result = self._run(
            repo,
            CLOSEOUT_ARGS,
            stdin_text,
            subcheck_modes={
                "code-rules": "pass",
                "test-pollution": "pass",
                "skill-corpus": "pass",
                "description-audit": "block",
            },
        )
        text = result.stderr.decode("utf-8")
        self.assertEqual(2, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertLessEqual(len(result.stderr), STDERR_LIMIT)
        self.assertIn("[audit] gaps=", text)
        self.assertIn(GATE_BLOCK_MARKER["description-audit"], text)
        self.assertIn("[repo-stop-gate] repo-closeout 检查发现阻断项", text)
        self.assertNotIn(PROBE_TOKEN, text)

    def test_closeout_new_check_without_marker_warns(self) -> None:
        """新增子检查退出码非零但缺少阻断标记时必须告警而不是阻断。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-19 22:40:00；无标记告警覆盖退出码 1 与 2 两类失败。
        """
        for check, mode in (
            ("skill-corpus", "block_no_marker"),
            ("description-audit", "block_no_marker"),
            ("pua-consistency", "block_no_marker"),
            ("owner-router", "fail_two_no_marker"),
            ("punctuation", "block_no_marker"),
            ("frontend-static", "block_no_marker"),
        ):
            with self.subTest(check=check):
                repo = self._make_repo()
                (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline=chr(10))
                self._write_scope(repo, SCOPE_ALL_SAMPLES)
                stdin_text = self._payload(repo)
                result = self._run(
                    repo,
                    CLOSEOUT_ARGS,
                    stdin_text,
                    subcheck_modes={check: mode},
                )
                text = result.stderr.decode("utf-8")
                self.assertEqual(1, result.returncode)
                self.assertEqual(b"", result.stdout)
                self.assertIn("[repo-stop-gate] repo-closeout 检查未能完成", text)
                self.assertNotIn("无标记失败输出", text)

    def test_closeout_new_check_timeout_warns(self) -> None:
        """新增子检查超时后必须按告警返回且不等待完整休眠时长。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-19 23:50:00；超时告警覆盖新增标点与语料子检查。
        """
        for check in ("skill-corpus", "punctuation"):
            with self.subTest(check=check):
                repo = self._make_repo()
                (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline=chr(10))
                self._write_scope(repo, SCOPE_ALL_SAMPLES)
                stdin_text = self._payload(repo)
                started = time.monotonic()
                result = self._run(
                    repo,
                    CLOSEOUT_ARGS,
                    stdin_text,
                    subcheck_modes={check: "sleep"},
                )
                elapsed = time.monotonic() - started
                self.assertEqual(1, result.returncode)
                self.assertEqual(b"", result.stdout)
                self.assertIn("检查未能完成", result.stderr.decode("utf-8"))
                self.assertLess(elapsed, 5.0)

    def test_closeout_new_check_crash_warns(self) -> None:
        """新增子检查异常退出时必须按告警返回。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-19 23:50:00；异常退出告警覆盖全部后增子检查。
        """
        for check in ("description-audit", "pua-consistency", "owner-router", "punctuation", "frontend-static"):
            with self.subTest(check=check):
                repo = self._make_repo()
                (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline=chr(10))
                self._write_scope(repo, SCOPE_ALL_SAMPLES)
                stdin_text = self._payload(repo)
                result = self._run(
                    repo,
                    CLOSEOUT_ARGS,
                    stdin_text,
                    subcheck_modes={check: "crash"},
                )
                self.assertEqual(1, result.returncode)
                self.assertEqual(b"", result.stdout)
                self.assertIn("检查未能完成", result.stderr.decode("utf-8"))

    def test_closeout_blocks_on_added_check_markers(self) -> None:
        """新增子检查各自输出阻断标记时都必须阻断。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 04:20:00；覆盖新增子检查的逐项标记阻断判定，新增 markdown-links。
        """
        for check, mode in (
            ("pua-consistency", "block"),
            ("owner-router", "block_two"),
            ("punctuation", "block"),
            ("frontend-static", "block"),
            ("markdown-links", "block"),
        ):
            with self.subTest(check=check):
                repo = self._make_repo()
                (repo / DIRTY_FILE_NAME).write_text("x", encoding="utf-8", newline=chr(10))
                self._write_scope(repo, SCOPE_ALL_SAMPLES)
                stdin_text = self._payload(repo)
                result = self._run(
                    repo,
                    CLOSEOUT_ARGS,
                    stdin_text,
                    subcheck_modes={check: mode},
                )
                text = result.stderr.decode("utf-8")
                self.assertEqual(2, result.returncode)
                self.assertEqual(b"", result.stdout)
                self.assertLessEqual(len(result.stderr), STDERR_LIMIT)
                self.assertIn(GATE_BLOCK_MARKER[check], text)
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
                self.assertFalse((repo / _marker("code-rules")).exists())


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
        最近修改时间：2026-12-20 04:45:00；收口处理器超时保持 10 秒，与宿主 1 到 10 秒上限一致。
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

    def test_internal_timeouts_leave_budget_margin(self) -> None:
        """九项内部超时合计必须比声明超时少 3 秒以上。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 14:40:00；新增内部超时合计余量用例，防止再次出现接近声明值的分配。
        """
        declaration = self._declaration_paths()["repo-closeout"]
        handler = self._load_declaration(declaration)["hooks"][0]["handler"]
        declared = int(handler["timeout_seconds"])
        source = (ROOT / WRAPPER_RELATIVE).read_text(encoding="utf-8")
        start = source.index("CLOSEOUT_CHECKS")
        end = source.index("CLOSEOUT_CHECK_NAME")
        internal_total = _sum_internal_timeouts(source[start:end])
        self.assertLessEqual(internal_total, declared - 3.0)
        self.assertGreaterEqual(internal_total, 0.0)

    def test_stop_timeouts_fit_shared_budget(self) -> None:
        """Stop 超时合计必须不超过同事件共享预算。

        [参数] 无。
        [返回] None。
        最近修改时间：2026-12-20 04:45:00；合并后 Stop 只剩一个处理器，超时合计 10 秒。
        """
        paths = self._declaration_paths()
        stop_total = 0
        for identifier in ("repo-closeout",):
            handler = self._load_declaration(paths[identifier])["hooks"][0]["handler"]
            stop_total += int(handler["timeout_seconds"])
        self.assertEqual(10, stop_total)
        self.assertLessEqual(stop_total, 10)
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
        最近修改时间：2026-12-20 14:10:00；写入演练两个处理器超时 5 秒加 10 秒，合计 15 秒。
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
