"""代码规则子门禁的执行与结论归一化。

本模块只负责「执行子门禁脚本并把退出码归一化成 PASS / FAIL / SKIP」，
不定义跑哪些子门禁（定义在 `code_rules_gates.py`），也不复制各 Owner 的判据。

退出码语义：0 通过、1 存在违规、2 配置或范围问题。
2 的归属由门禁定义中的 `fail_on_incomplete` 决定：适用场景下视为「扫描未完成」，
按失败关闭处理，避免本可检出的违规被跳过；只有真正不适用时才归为 SKIP。
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from code_rules_gates import STATUS_FAIL, STATUS_PASS, STATUS_SKIP

# 子门禁执行异常时的统一说明文案，避免多处重复同一句提示。
EXEC_FAILURE_MESSAGE = "无法执行：{exc}"

# 落点门禁 JSON 输出里的「参数或目录问题」标记，用于把配置错误与真实违规分开。
CONFIG_ERROR_MARKERS = ("必须指定", "目录不存在", "清单")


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


def _normalize_exit(returncode: int, fail_on_incomplete: bool) -> str:
    """按退出码归一化子门禁状态。

    [参数] returncode: 子门禁退出码；fail_on_incomplete: 退出码 2 是否按失败处理。
    [返回] str: PASS、FAIL 或 SKIP。
    最近修改时间：2026-12-13 22:00:00；新增退出码归一化原语。
    """

    # 1. 0 通过、1 违规；2 视门禁定义区分「扫描未完成」与「不适用」。
    if returncode == 0:
        return STATUS_PASS
    if returncode == 1:
        return STATUS_FAIL
    return STATUS_FAIL if fail_on_incomplete else STATUS_SKIP


def _run_plain(label, command, cwd, fail_on_incomplete, completed=None, error="") -> dict:
    """执行一个按退出码判定的子门禁。

    [参数] label: 子门禁显示名；command: 执行命令；cwd: 工作目录；
           fail_on_incomplete: 退出码 2 是否按失败处理；completed: 已完成的子进程；error: 异常说明。
    [返回] dict: 含 label、status、returncode、output 的结论。
    最近修改时间：2026-12-13 22:00:00；由 code_rules_gates 拆出为独立执行函数。
    """

    # 1. 子进程已执行完毕时直接复用结果，避免重复执行同一个门禁。
    if completed is None:
        completed, error = _execute(command, cwd)
    if completed is None:
        return {
            "label": label,
            "status": STATUS_FAIL,
            "returncode": 2,
            "output": error,
        }
    output = (completed.stdout or "") + (completed.stderr or "")
    status = _normalize_exit(completed.returncode, fail_on_incomplete)
    return {
        "label": label,
        "status": status,
        "returncode": completed.returncode,
        "output": output,
    }


def _run_json_gate(label: str, command: list[str], cwd: Path, fail_on_incomplete: bool) -> dict:
    """执行输出 JSON 的子门禁并按 ok 字段判定。

    [参数] label: 子门禁显示名；command: 执行命令；cwd: 工作目录；fail_on_incomplete: 2 是否按失败处理。
    [返回] dict: 含 label、status、returncode、output 的结论。
    最近修改时间：2026-12-13 22:00:00；由 code_rules_gates 拆出为独立 JSON 判定函数。
    """

    # 1. 落点门禁的退出码 2 同时表示「违规」与「参数缺失」，必须读 JSON 的 ok 字段消歧。
    completed, error = _execute(command, cwd)
    if completed is None:
        return {
            "label": label,
            "status": STATUS_FAIL,
            "returncode": 2,
            "output": error,
        }
    output = (completed.stdout or "") + (completed.stderr or "")
    try:
        payload = json.loads(completed.stdout)
    except (ValueError, TypeError):
        # 2. 输出不是 JSON 时退回退出码判定。
        return _run_plain(label, command, cwd, fail_on_incomplete, completed=completed)
    if not isinstance(payload, dict) or "ok" not in payload:
        return _run_plain(label, command, cwd, fail_on_incomplete, completed=completed)
    if payload.get("ok") is True:
        return {
            "label": label,
            "status": STATUS_PASS,
            "returncode": completed.returncode,
            "output": output,
        }
    # 3. ok 为 false 时仍要区分「参数或目录问题」与「真实落点违规」。
    errors = payload.get("errors") or []
    is_config_error = any(
        any(marker in str(item) for marker in CONFIG_ERROR_MARKERS) for item in errors
    )
    status = STATUS_SKIP if is_config_error else STATUS_FAIL
    return {
        "label": label,
        "status": status,
        "returncode": completed.returncode,
        "output": output,
    }


def run_gates(root: Path, gates: list[dict], diff_only: bool = True) -> list[dict]:
    """执行全部子门禁并返回结论列表。

    [参数] root: 仓库根目录；gates: 子门禁定义列表；diff_only: 是否只检查增量改动。
    [返回] list[dict]: 每个子门禁的结论。
    最近修改时间：2026-12-13 22:00:00；由 code_rules_gates 拆出为独立编排函数。
    """

    # 1. 逐个执行子门禁并按定义归一化结论。
    results: list[dict] = []
    for gate in gates:
        label = gate["label"]
        fail_on_incomplete = bool(gate.get("fail_on_incomplete"))
        # 2. 明确不适用时直接给出 SKIP 结论，不执行脚本也不静默放行。
        if gate.get("skip_reason"):
            results.append(
                {
                    "label": label,
                    "status": STATUS_SKIP,
                    "returncode": 2,
                    "output": gate["skip_reason"],
                }
            )
            continue
        script = root / gate["script"]
        if not script.is_file():
            results.append(
                {
                    "label": label,
                    "status": STATUS_SKIP,
                    "returncode": 2,
                    "output": f"门禁脚本不存在：{gate['script']}",
                }
            )
            continue
        command = [sys.executable, "-B", str(script), *gate["args"]]
        if not diff_only and "--diff-only" in gate["args"]:
            command = [item for item in command if item != "--diff-only"]
        if gate.get("json_output"):
            results.append(_run_json_gate(label, command, root, fail_on_incomplete))
            continue
        results.append(_run_plain(label, command, root, fail_on_incomplete))
    return results


__all__ = ["EXEC_FAILURE_MESSAGE", "run_gates"]
