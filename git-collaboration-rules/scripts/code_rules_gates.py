"""代码规则子门禁的集合定义。

本模块只定义「本轮要跑哪些子门禁」，不执行脚本、不复制任何 Owner 的判据。
执行与结论归一化在同目录 `code_rules_gate_exec.py`，编排入口在 `code_rules_gates_run.py`，
它们是 `git-collaboration-rules/scripts/pre_commit_gate.sh` 第 9 步的内部实现，
不对外作为顶层门禁入口暴露，避免与 `code-change-finalization-gate-rules/scripts/review.sh`
形成两个平行的门禁编排器。

路径口径：子门禁脚本路径相对规则资产根，被检范围取业务仓库根，两者由
`gate_context.GateContext` 分离，业务仓库不需要存在规则目录。

子门禁与 Owner 的对应关系由 `code-style-consistency-rules/scripts/static_owner_router.py`
的 `OWNER_NAMES` 决定，不在本模块内复制路由常量。
"""
from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path

from code_project_shape import detect_code_project, micro_function_applicable
from gate_context import GateContext

# 子门禁退出码语义：0 通过、1 存在违规、2 配置或范围问题（不适用）。
STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_SKIP = "SKIP"

# 仓库不是代码项目时的落点门禁不适用原因。
# 落点检查需要显式声明项目类型与源码语言，规则资产仓库没有业务项目形态，
# 直接全仓扫描会产生与业务无关的落点噪音，因此标记为不适用而不是静默消失。
PLACEMENT_SKIP_REASON = "仓库无代码项目构建标记，落点门禁的项目形态判定不适用"

# 字典产物门禁在业务仓库不适用的原因。
# generate_dictionary.py 的 ROOT 由脚本自身位置推导且没有 --root 参数，
# 在业务仓库运行时它仍然校验规则资产仓库自己的字典，结论与被检仓库无关；
# 这种「检测对象不是被检仓库」的情形必须显式标记不适用，不得输出误导性的 PASS。
DICTIONARY_SKIP_REASON = "被检根与规则资产根不同，字典产物校验只适用于规则资产仓库自身"

# 共享 Owner 路由缺失时的阻断说明。
# 路由不可用会让硬编码、微函数等子门禁直接消失，属于基础设施失败而不是不适用，
# 因此必须阻断，不得退回最小子门禁集合后静默放行。
ROUTER_MISSING_REASON = "共享 Owner 路由模块不可用，无法判定本轮应跑的子门禁"


def _load_router(rules_root: Path) -> object | None:
    """按规则资产根加载共享静态 Owner 路由模块。

    [参数] rules_root: 规则资产根目录。
    [返回] object|None: 路由模块；文件缺失或加载失败时返回 None。
    最近修改时间：2026-12-14 16:10:00；改为按规则资产根显式路径加载，不再命中全局模块缓存。
    """

    # 1. 路由脚本必须真实位于当前规则资产根内，缺失即基础设施失败。
    router_path = rules_root / "code-style-consistency-rules" / "scripts" / "static_owner_router.py"
    if not router_path.is_file():
        return None
    # 2. 按文件路径加载：同名模块若已在本进程导入过，用普通 import 会命中缓存，
    #    从而把其它规则资产位置的路由误当成本规则资产根的路由，绕过缺失检测。
    digest = hashlib.sha256(str(router_path.resolve()).encode("utf-8")).hexdigest()[:12]
    spec = importlib.util.spec_from_file_location(f"luode_rules_router_{digest}", router_path)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except (OSError, ImportError, SyntaxError):
        return None
    # 3. 路由模块必须声明 Owner 集合，缺失说明该文件不是可用的路由实现。
    if not hasattr(module, "OWNER_NAMES"):
        return None
    return module


def _base_gates() -> list[dict]:
    """返回恒定参与的基础子门禁定义。

    [参数] 无。
    [返回] list[dict]: 注释头与凭据落点两项子门禁定义。
    最近修改时间：2026-12-13 22:00:00；由 code_rules_gates 拆出为独立定义函数。
    """

    # 1. 注释头门禁覆盖全部改动文件；凭据落点属红线口径，同样恒定参与。
    return [
        {
            "label": "HEADER",
            "script": "comment-rules/scripts/check_function_header.py",
            "args": ["--diff-only"],
        },
        {
            "label": "CREDENTIAL",
            "script": "knowledge-flow/scripts/check_credential_placement.py",
            "args": ["--diff-only"],
        },
    ]


def _dictionary_gate(context: GateContext) -> dict:
    """返回字典产物与规则资产是否同步的子门禁定义。

    [参数] context: 门禁运行上下文，区分规则资产根与被检仓库根。
    [返回] dict: 含 label、script、args，不适用的场合还含 skip_reason。
    最近修改时间：2026-12-14 21:35:00；新增字典产物同步校验子门禁。
    """

    # 1. 脚本路径相对规则资产根；--check 只读比较不写盘，退出码 1 即存在漂移违规。
    gate = {
        "label": "DICTIONARY",
        "script": "skill-dictionary/generate_dictionary.py",
        "args": ["--check"],
    }
    # 2. 字典脚本无 --root，只能校验规则资产仓库自身；其它被检仓库显式标记不适用。
    if context.target_root.resolve() != context.rules_root.resolve():
        gate["args"] = []
        gate["skip_reason"] = DICTIONARY_SKIP_REASON
    return gate


def collect_gates(context: GateContext) -> list[dict]:
    """按静态 Owner 路由决定本轮需要执行的子门禁。

    [参数] context: 门禁运行上下文，区分规则资产根与被检仓库根。
    [返回] list[dict]: 含 label、script、args 的子门禁定义列表。
    最近修改时间：2026-12-13 22:00:00；由 code_rules_gates 拆出为独立编排函数。
    """

    # 1. 路由不可用时属基础设施失败，直接阻断，不得退回最小集合静默放行。
    router = _load_router(context.rules_root)
    if router is None:
        gates = _base_gates()
        for gate in gates:
            gate["infrastructure_error"] = ROUTER_MISSING_REASON
        return gates
    owners = set(router.OWNER_NAMES)
    gates: list[dict] = list(_base_gates())
    # 2. 硬编码检查：公共工具与代码质量 Owner 命中时参与。
    if owners.intersection({"common-util-rules", "code-quality-rules"}):
        gates.append(
            {
                "label": "HARDCODE",
                "script": "common-util-rules/scripts/check_hardcode_constants.py",
                "args": ["--diff-only"],
            }
        )
    # 3. 微函数门禁：微函数 Owner 命中时参与；首版只跑结构判定，不要求 local 证据。
    if "micro-function-rules" in owners:
        inapplicable = micro_function_applicable(context.target_root)
        gate = {
            "label": "MICRO",
            "script": "micro-function-rules/scripts/micro_function.py",
            "args": ["check", "--root", ".", "--base", "HEAD"],
            # 4. 退出码 2 表示扫描范围未能确定，按失败关闭处理，避免漏检被当成通过。
            "fail_on_incomplete": True,
        }
        if inapplicable is not None:
            # 5. 仓库形态不适用时显式给出 SKIP 原因，不执行也不静默放行。
            gate["skip_reason"] = inapplicable
        gates.append(gate)
    # 6. 落点门禁只在被检仓库是代码项目时实际执行检查；不适用时也要显式给出 SKIP 原因。
    shape = detect_code_project(context.target_root)
    placement_gate = {
        "label": "PLACEMENT",
        "script": "package-structure-rules/scripts/placement_catalog.py",
        "json_output": True,
    }
    if shape is None:
        # 7. 非代码项目不适用时也显式给出 SKIP 原因，不让该子门禁从报告中消失。
        placement_gate["args"] = []
        placement_gate["skip_reason"] = PLACEMENT_SKIP_REASON
    else:
        placement_gate["args"] = [
            "check",
            "--root",
            ".",
            "--policy",
            "strict",
            "--project-kind",
            shape["project_kind"],
        ] + (["--language", shape["language"]] if shape.get("language") else [])
    gates.append(placement_gate)
    # 8. 字典产物校验只在规则资产仓库自身适用，其余场合由子门禁定义给出 SKIP 原因。
    gates.append(_dictionary_gate(context))
    return gates


__all__ = [
    "DICTIONARY_SKIP_REASON",
    "PLACEMENT_SKIP_REASON",
    "ROUTER_MISSING_REASON",
    "STATUS_FAIL",
    "STATUS_PASS",
    "STATUS_SKIP",
    "collect_gates",
]
