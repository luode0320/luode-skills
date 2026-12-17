"""仓库级 Stop 门禁包装脚本：把两条只读检查接入会话结束时的门禁。

本脚本只作为宿主与既有检查脚本之间的适配层：读取宿主编排上下文、判定当前工作目录是否归属本仓库、
在有改动时以只读参数调用对应检查脚本，并把结论映射为宿主可识别的退出码。
标准输出恒为空，阻断原因与告警只写标准错误，且总长度受上限约束。
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]

CHECK_SCRIPTS: Dict[str, Tuple[str, int, str]] = {
    "code-rules": (
        "git-collaboration-rules/scripts/code_rules_gate.py",
        5,
        "[code-rules-gate] 失败子门禁：",
    ),
    "test-pollution": (
        "test-strategy-rules/scripts/scan_test_pollution.py",
        7,
        "POLLUTION: FAIL",
    ),
}

# 合并检查：同一处理器内顺序执行代码规则与测试污染两项检查，共用一次改动状态读取。
# 每项为（检查名, 脚本相对路径, 内部超时秒数, 阻断标记）。
CLOSEOUT_CHECKS: Tuple[Tuple[str, str, int, str], ...] = (
    (
        "code-rules",
        "git-collaboration-rules/scripts/code_rules_gate.py",
        3,
        "[code-rules-gate] 失败子门禁：",
    ),
    (
        "test-pollution",
        "test-strategy-rules/scripts/scan_test_pollution.py",
        4,
        "POLLUTION: FAIL",
    ),
)

# 合并检查名：一个处理器覆盖收口期全部只读门禁，占用一次 Stop 事件预算。
CLOSEOUT_CHECK_NAME = "repo-closeout"

GIT_STATUS_TIMEOUT_SECONDS = 3

MAX_STDERR_BYTES = 1600

MAX_CHILD_OUTPUT_BYTES = 1400

EXIT_ALLOW = 0

EXIT_WARN = 1

EXIT_BLOCK = 2

GIT_EXECUTABLE = "git"

GIT_STATUS_ARGS: Tuple[str, ...] = ("status", "--porcelain", "--untracked-files=normal")

PYTHON_FLAG_NO_BYTECODE = "-B"

GATE_ROOT_ARG = "--root"

GATE_DIFF_ARG = "--diff-only"

CHECK_FLAG = "--check"

ENCODING_UTF8 = "utf-8"

CHILD_ENV_UTF8_MODE = "PYTHONUTF8"

CHILD_ENV_IO_ENCODING = "PYTHONIOENCODING"

CHILD_ENV_NO_BYTECODE = "PYTHONDONTWRITEBYTECODE"

CHILD_ENV_ENABLED = "1"

STOP_ACTIVE_KEY = "stop_hook_active"

CWD_KEY = "cwd"

MSG_STDIN_INVALID = "[repo-stop-gate] 无法解析输入上下文，已跳过检查"

MSG_CWD_INVALID = "[repo-stop-gate] 无法解析工作目录上下文，已跳过检查"

MSG_GIT_FAILED = "[repo-stop-gate] 无法读取仓库改动状态，请人工复核"

MSG_ARGS_INVALID = "[repo-stop-gate] 参数不合法，检查未能完成，请人工复核"

MSG_BLOCK_HEAD = "[repo-stop-gate] {check} 检查发现阻断项，请修复后重新结束回复"

MSG_WARN = "[repo-stop-gate] {check} 检查未能完成，请人工复核"

MSG_TRUNCATED = "（输出已截断）"


def parse_check(argv: List[str]) -> str:
    """解析命令行里的检查名。

    [参数] argv: 命令行参数列表，不含解释器与脚本名。
    [返回] str：合法检查名，参数不合法时返回空字符串。
    最近修改时间：2026-12-17 02:20:00；新增合并检查名，参数只接受一种形态。
    """
    # 1. 只接受「--check 检查名」两段形态，其余组合一律判为参数不合法。
    if len(argv) != 2 or argv[0] != CHECK_FLAG:
        return ""
    name = argv[1]
    if name == CLOSEOUT_CHECK_NAME:
        return CLOSEOUT_CHECK_NAME
    return name if name in CHECK_SCRIPTS else ""


def read_stdin_context(stream: Any) -> Optional[Dict[str, Any]]:
    """读取并解析宿主传入的上下文。

    [参数] stream: 标准输入流，二进制或文本均可。
    [返回] dict 或 None：解析成功且顶层为对象时返回该对象，否则返回 None。
    最近修改时间：2026-12-15 23:45:00；新增上下文解析，异常一律收敛为 None。
    """
    # 1. 读取全量文本后解析 JSON，解析失败或顶层不是对象都视为无上下文。
    try:
        raw = stream.read()
    except (OSError, ValueError):
        return None
    if isinstance(raw, bytes):
        text = raw.decode(ENCODING_UTF8, "ignore")
    else:
        text = str(raw)
    try:
        payload = json.loads(text)
    except ValueError:
        return None
    if not isinstance(payload, dict):
        return None
    return payload


def resolve_cwd(payload: Dict[str, Any]) -> Optional[Path]:
    """从上下文里解析工作目录。

    [参数] payload: 宿主传入的上下文对象。
    [返回] Path 或 None：解析成功返回绝对路径，缺失或非法返回 None。
    最近修改时间：2026-12-15 23:45:00；新增工作目录解析，只接受非空字符串。
    """
    # 1. 目录字段必须是可解析的非空字符串，其余类型直接判为解析失败。
    value = payload.get(CWD_KEY)
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return Path(value).resolve()
    except (OSError, ValueError):
        return None


def is_inside_repo(cwd: Path) -> bool:
    """判断工作目录是否归属本仓库。

    [参数] cwd: 已解析的工作目录。
    [返回] bool：等于仓库根或位于其子目录时为真。
    最近修改时间：2026-12-15 23:45:00；新增归属判定，用路径前缀关系代替字符串比较。
    """
    # 1. 归属只看解析后的路径关系，不看原始文本，避免别名路径误判。
    return cwd == REPO_ROOT or cwd.is_relative_to(REPO_ROOT)


def repo_has_changes() -> Optional[bool]:
    """读取仓库改动状态。

    [参数] 无。
    [返回] bool 或 None：有改动为真、无改动为假、读取失败为 None。
    最近修改时间：2026-12-15 23:45:00；新增改动状态读取，失败与超时收敛为 None。
    """
    # 1. 以仓库根为工作目录读取改动清单，失败或超时都不当作「无改动」。
    try:
        completed = subprocess.run(
            [GIT_EXECUTABLE, *GIT_STATUS_ARGS],
            cwd=str(REPO_ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=GIT_STATUS_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if completed.returncode != 0:
        return None
    return bool(completed.stdout.strip())


def run_check_script(relative: str, internal_timeout: int) -> Tuple[Optional[int], str]:
    """以只读参数运行单个检查脚本。

    [参数] relative: 检查脚本相对仓库根的路径；internal_timeout: 子进程超时秒数。
    [返回] 元组：退出码在超时或启动失败时为 None，第二项为合并输出文本。
    最近修改时间：2026-12-17 02:20:00；抽出单检查执行，供单检查与合并检查共用。
    """
    # 1. 脚本路径与根目录都取本仓库，子进程环境固定 UTF-8 且不写字节码。
    script = REPO_ROOT / relative
    environment = os.environ.copy()
    environment[CHILD_ENV_UTF8_MODE] = CHILD_ENV_ENABLED
    environment[CHILD_ENV_IO_ENCODING] = ENCODING_UTF8
    environment[CHILD_ENV_NO_BYTECODE] = CHILD_ENV_ENABLED
    try:
        completed = subprocess.run(
            [
                sys.executable,
                PYTHON_FLAG_NO_BYTECODE,
                str(script),
                GATE_ROOT_ARG,
                str(REPO_ROOT),
                GATE_DIFF_ARG,
            ],
            cwd=str(REPO_ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=internal_timeout,
            env=environment,
        )
    except subprocess.TimeoutExpired:
        return None, ""
    except OSError:
        return None, ""
    return completed.returncode, completed.stdout.decode(ENCODING_UTF8, "ignore")


def run_gate(check: str) -> Tuple[Optional[int], str, bool]:
    """以只读参数运行指定检查。

    [参数] check: 已校验的检查名。
    [返回] 三元组：退出码在超时或启动失败时为 None，第二项为合并输出文本，第三项为是否判定为阻断。
    最近修改时间：2026-12-17 02:30:00；合并检查顺序执行两项子检查并返回首个阻断项。
    """
    # 1. 合并检查顺序跑完各项，遇到阻断项即返回，避免后续检查继续消耗预算。
    if check == CLOSEOUT_CHECK_NAME:
        for _name, relative, internal_timeout, marker in CLOSEOUT_CHECKS:
            code, output_text = run_check_script(relative, internal_timeout)
            if code is None:
                return None, "", False
            if code == EXIT_ALLOW:
                continue
            return code, output_text, code == EXIT_WARN and marker in output_text
        return EXIT_ALLOW, "", False
    relative, internal_timeout, marker = CHECK_SCRIPTS[check]
    code, output_text = run_check_script(relative, internal_timeout)
    blocked = code == EXIT_WARN and marker in output_text
    return code, output_text, blocked


def build_excerpt(output_text: str) -> Tuple[str, bool]:
    """把子进程输出裁剪为可回传的摘要。

    [参数] output_text: 子进程合并输出文本。
    [返回] 元组：第一项为裁剪后的文本，第二项表示是否发生截断。
    最近修改时间：2026-12-15 23:45:00；新增摘要裁剪，按 UTF-8 字节计长。
    """
    # 1. 按字节上限裁剪后重新解码，丢弃被截断的半个多字节字符。
    data = output_text.encode(ENCODING_UTF8)
    if len(data) <= MAX_CHILD_OUTPUT_BYTES:
        return output_text, False
    return data[:MAX_CHILD_OUTPUT_BYTES].decode(ENCODING_UTF8, "ignore"), True


def emit_block(check: str, output_text: str) -> int:
    """输出阻断原因并返回阻断退出码。

    [参数] check: 检查名；output_text: 子进程合并输出文本。
    [返回] int：阻断退出码。
    最近修改时间：2026-12-15 23:45:00；新增阻断输出，写标准错误前统一裁剪。
    """
    # 1. 首行是固定阻断文案，其后是截断后的检查摘要，总长不超过上限。
    excerpt, truncated = build_excerpt(output_text)
    lines = [MSG_BLOCK_HEAD.format(check=check), excerpt]
    if truncated:
        lines.append(MSG_TRUNCATED)
    text = "\n".join(lines)
    data = text.encode(ENCODING_UTF8)[:MAX_STDERR_BYTES]
    sys.stderr.buffer.write(data.decode(ENCODING_UTF8, "ignore").encode(ENCODING_UTF8))
    sys.stderr.buffer.flush()
    return EXIT_BLOCK


def emit_warning(message: str) -> int:
    """输出单行告警并返回告警退出码。

    [参数] message: 固定告警文案，不含任何上下文原文。
    [返回] int：告警退出码。
    最近修改时间：2026-12-15 23:45:00；新增告警输出，只写固定文案单行。
    """
    # 1. 告警只输出给定固定文案，不拼接标准输入内容与异常原文。
    data = (message + "\n").encode(ENCODING_UTF8)[:MAX_STDERR_BYTES]
    sys.stderr.buffer.write(data.decode(ENCODING_UTF8, "ignore").encode(ENCODING_UTF8))
    sys.stderr.buffer.flush()
    return EXIT_WARN


def main(argv: Optional[List[str]] = None) -> int:
    """执行八步判断并返回宿主退出码。

    [参数] argv: 命令行参数列表，缺省取进程实际参数。
    [返回] int：0 放行或跳过，1 非阻断告警，2 阻断。
    最近修改时间：2026-12-15 23:45:00；新增八步判断主流程。
    """
    # 1. 参数不合法时直接告警，无法确定要运行哪条检查。
    arguments = list(sys.argv[1:] if argv is None else argv)
    check = parse_check(arguments)
    if not check:
        return emit_warning(MSG_ARGS_INVALID)
    # 2. 读取宿主上下文；无法解析时告警而不是阻断，避免误伤会话。
    stream = getattr(sys.stdin, "buffer", sys.stdin)
    payload = read_stdin_context(stream)
    if payload is None:
        return emit_warning(MSG_STDIN_INVALID)
    # 3. 续跑状态为真时静默放行，避免阻断后形成循环。
    if payload.get(STOP_ACTIVE_KEY) is True:
        return EXIT_ALLOW
    # 4. 归属守卫在读取改动状态与启动子进程之前完成。
    cwd = resolve_cwd(payload)
    if cwd is None:
        return emit_warning(MSG_CWD_INVALID)
    if not is_inside_repo(cwd):
        return EXIT_ALLOW
    # 5. 工作树干净时跳过检查，不为无关改动付出子进程成本。
    changes = repo_has_changes()
    if changes is None:
        return emit_warning(MSG_GIT_FAILED)
    if not changes:
        return EXIT_ALLOW
    # 6. 运行检查脚本，只有退出码 1 且含阻断标记才判阻断。
    code, output_text, blocked = run_gate(check)
    if code == EXIT_ALLOW:
        return EXIT_ALLOW
    if blocked:
        return emit_block(check, output_text)
    # 7. 其余情形一律告警，交给人工复核。
    return emit_warning(MSG_WARN.format(check=check))


if __name__ == "__main__":
    raise SystemExit(main())
