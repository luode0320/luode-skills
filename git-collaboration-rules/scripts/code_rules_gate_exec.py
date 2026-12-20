"""代码规则子门禁的执行原语与结论归一化。

本模块只负责「执行子门禁脚本并把退出码归一化成 PASS / FAIL / SKIP」，
不定义跑哪些子门禁（定义在 `code_rules_gates.py`），也不复制各 Owner 的判据。

退出码语义：0 通过、1 存在违规、2 配置或范围问题。
2 的归属由门禁定义中的 `fail_on_incomplete` 决定：适用场景下视为「扫描未完成」，
按失败关闭处理；只有真正不适用时才归为 SKIP。
0 / 1 / 2 之外的退出码属基础设施异常，按失败关闭处理，不得静默放行。
"""
from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path

from code_rules_gates import STATUS_FAIL, STATUS_HINT, STATUS_PASS, STATUS_SKIP

# 子门禁执行异常时的统一说明文案，避免多处重复同一句提示。
EXEC_FAILURE_MESSAGE = "无法执行：{exc}"

@dataclass(frozen=True)
class GateExecution:
    """单个子门禁的执行参数。

    [参数] label: 子门禁显示名；command: 执行命令；cwd: 工作目录；
           fail_on_incomplete: 退出码 2 是否按失败处理；hint_only: 退出码 1 是否按提示级处理。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-20 16:50:00；新增提示级开关，退出码 1 可映射为不阻断的 HINT。
    """

    label: str
    command: list[str]
    cwd: Path
    fail_on_incomplete: bool
    hint_only: bool = False


def _execute(command: list[str], cwd: Path) -> tuple[object, str]:
    """执行子门禁脚本并捕获输出。

    [参数] command: 执行命令；cwd: 工作目录。
    [返回] tuple: 子进程结果与错误说明；执行异常时子进程结果为 None。
    最近修改时间：2026-12-13 22:00:00；由 code_rules_gates 拆出为独立执行原语。
    """

    # 1. 脚本自身异常按「无法执行」记录，由调用方按失败关闭处理。
    try:
        completed = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return None, EXEC_FAILURE_MESSAGE.format(exc=exc)
    return completed, ""


def _normalize_exit(returncode: int, fail_on_incomplete: bool, hint_only: bool = False) -> str:
    """按退出码归一化子门禁状态。

    [参数] returncode: 子门禁退出码；fail_on_incomplete: 退出码 2 是否按失败处理；
           hint_only: 退出码 1 是否按提示级处理。
    [返回] str: PASS、FAIL、SKIP 或 HINT。
    最近修改时间：2026-12-20 16:50:00；新增提示级归一化，退出码 1 可映射为不阻断的 HINT。
    """

    # 1. 0 通过、1 违规或提示；2 视门禁定义区分「扫描未完成」与「不适用」。
    if returncode == 0:
        return STATUS_PASS
    if returncode == 1:
        return STATUS_HINT if hint_only else STATUS_FAIL
    if returncode == 2:
        return STATUS_FAIL if fail_on_incomplete else STATUS_SKIP
    # 2. 0 / 1 / 2 之外的退出码属基础设施异常，按失败关闭处理，避免漏检被当成通过。
    return STATUS_FAIL


def _run_plain(execution: GateExecution, completed: object | None = None) -> dict:
    """执行一个按退出码判定的子门禁。

    [参数] execution: 子门禁执行参数；completed: 已完成的子进程，缺省时现场执行。
    [返回] dict: 含 label、status、returncode、output 的结论。
    最近修改时间：2026-12-13 22:00:00；由 code_rules_gates 拆出为独立执行函数。
    """

    # 1. 子进程已执行完毕时直接复用结果，避免重复执行同一个门禁。
    if completed is None:
        completed, error = _execute(execution.command, execution.cwd)
        if completed is None:
            return {
                "label": execution.label,
                "status": STATUS_FAIL,
                "returncode": 2,
                "output": error,
            }
    output = (completed.stdout or "") + (completed.stderr or "")
    status = _normalize_exit(completed.returncode, execution.fail_on_incomplete, execution.hint_only)
    return {
        "label": execution.label,
        "status": status,
        "returncode": completed.returncode,
        "output": output,
    }


def _run_json_gate(execution: GateExecution) -> dict:
    """执行输出 JSON 的子门禁并按 ok 字段判定。

    [参数] execution: 子门禁执行参数。
    [返回] dict: 含 label、status、returncode、output 的结论。
    最近修改时间：2026-12-14 15:40:00；ok 为 false 一律按失败关闭，不再降级为 SKIP。
    """

    # 1. 落点门禁的退出码 2 同时表示「违规」与「参数缺失」，须读 JSON 的 ok 字段消歧。
    completed, error = _execute(execution.command, execution.cwd)
    if completed is None:
        return {
            "label": execution.label,
            "status": STATUS_FAIL,
            "returncode": 2,
            "output": error,
        }
    output = (completed.stdout or "") + (completed.stderr or "")
    try:
        payload = json.loads(completed.stdout)
    except (ValueError, TypeError):
        # 2. 输出不是 JSON 时属基础设施异常，按失败关闭处理，不得退回退出码判定后静默放行。
        return {
            "label": execution.label,
            "status": STATUS_FAIL,
            "returncode": completed.returncode,
            "output": output or "子门禁未输出可解析的 JSON 结论",
        }
    if not isinstance(payload, dict) or "ok" not in payload:
        return {
            "label": execution.label,
            "status": STATUS_FAIL,
            "returncode": completed.returncode,
            "output": output or "子门禁 JSON 结论缺少 ok 字段",
        }
    if payload.get("ok") is True:
        return {
            "label": execution.label,
            "status": STATUS_PASS,
            "returncode": completed.returncode,
            "output": output,
        }
    # 3. ok 为 false 时一律失败关闭：配置问题同样意味着扫描未完成，不得降级为不适用。
    return {
        "label": execution.label,
        "status": STATUS_FAIL,
        "returncode": completed.returncode,
        "output": output,
    }
