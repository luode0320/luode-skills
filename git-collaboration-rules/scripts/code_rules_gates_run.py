"""代码规则子门禁的执行编排。

本模块只负责「按子门禁定义逐个执行并汇总结论」，
不定义跑哪些子门禁（定义在 `code_rules_gates.py`），也不复制各 Owner 的判据。

执行原语与退出码归一化在同目录 `code_rules_gate_exec.py`。

路径口径：子门禁脚本从规则资产根加载，被检范围取自业务仓库根，
两者由 `GateContext` 分离，业务仓库不需要存在规则目录。
"""
from __future__ import annotations

import sys

from code_rules_gate_exec import GateExecution, _run_json_gate, _run_plain
from code_rules_gates import STATUS_FAIL, STATUS_HINT, STATUS_SKIP
from gate_context import GateContext


def _run_gate(context: GateContext, gate: dict) -> dict:
    """执行单个子门禁并返回结论。

    [参数] context: 门禁运行上下文；gate: 子门禁定义。
    [返回] dict: 含 label、status、returncode、output 的结论。
    最近修改时间：2026-12-20 17:10:00；提示级子门禁脚本缺失时降为 HINT，保持提示级永不阻断。
    """

    # 1. 基础设施失败优先判定：路由缺失与脚本缺失都是阻断条件，不得静默放行。
    infrastructure_error = gate.get("infrastructure_error")
    if infrastructure_error:
        return {
            "label": gate["label"],
            "status": STATUS_FAIL,
            "returncode": 2,
            "output": infrastructure_error,
        }
    # 2. 明确不适用时直接给出 SKIP 结论，不执行脚本也不静默放行。
    skip_reason = gate.get("skip_reason")
    if skip_reason:
        return {
            "label": gate["label"],
            "status": STATUS_SKIP,
            "returncode": 2,
            "output": skip_reason,
        }
    # 3. 子门禁脚本从规则资产根加载，工作目录与 --root 取业务仓库根。
    script = context.rules_root / gate["script"]
    if not script.is_file():
        # 提示级子门禁永不阻断：脚本缺失同样只降为 HINT，不改变整体退出码。
        missing_status = STATUS_HINT if gate.get("hint_only") else STATUS_FAIL
        return {
            "label": gate["label"],
            "status": missing_status,
            "returncode": 2,
            "output": f"门禁脚本不存在：{script}",
        }
    execution = GateExecution(
        label=gate["label"],
        command=[sys.executable, "-B", str(script), *gate["args"]],
        cwd=context.target_root,
        fail_on_incomplete=bool(gate.get("fail_on_incomplete")),
        hint_only=bool(gate.get("hint_only")),
    )
    if gate.get("json_output"):
        return _run_json_gate(execution)
    return _run_plain(execution)


def run_gates(context: GateContext, gates: list[dict]) -> list[dict]:
    """执行全部子门禁并返回结论列表。

    [参数] context: 门禁运行上下文；gates: 子门禁定义列表。
    [返回] list[dict]: 每个子门禁的结论。
    最近修改时间：2026-12-13 22:00:00；由 code_rules_gates 拆出为独立编排函数。
    """

    # 1. 逐个执行子门禁并按定义归一化结论。
    return [_run_gate(context, gate) for gate in gates]
