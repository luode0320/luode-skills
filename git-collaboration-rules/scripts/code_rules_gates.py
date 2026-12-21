"""代码规则子门禁的集合定义。

本模块只定义「本轮要跑哪些子门禁」，不执行脚本、不复制任何 Owner 的判据。
执行与结论归一化在同目录 `code_rules_gate_exec.py`，编排入口在 `code_rules_gates_run.py`，
它们是 `git-collaboration-rules/scripts/pre_commit_gate.sh` 第 8 步的内部实现，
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

from code_project_shape import detect_code_project
from gate_context import GateContext

# 子门禁退出码语义：0 通过、1 存在违规、2 配置或范围问题（不适用）。
STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_SKIP = "SKIP"
# 提示级结论：需要人工看一眼但不阻断，不参与退出码判定。
STATUS_HINT = "HINT"

# 仓库不是代码项目时的落点门禁不适用原因。
# 落点检查需要显式声明项目类型与源码语言，规则资产仓库没有业务项目形态，
# 直接全仓扫描会产生与业务无关的落点噪音，因此标记为不适用而不是静默消失。
PLACEMENT_SKIP_REASON = "仓库无代码项目构建标记，落点门禁的项目形态判定不适用"

# 共享 Owner 路由缺失时的阻断说明。
# 路由不可用会让硬编码、落点等子门禁直接消失，属于基础设施失败而不是不适用，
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
    [返回] list[dict]: 注释头一项基础子门禁定义。
    最近修改时间：2026-12-13 22:00:00；由 code_rules_gates 拆出为独立定义函数。
    """

    # 1. 注释头门禁覆盖全部改动文件，恒定参与。
    return [
        {
            "label": "HEADER",
            "script": "code-conventions-rules/scripts/check_function_header.py",
            "args": ["--diff-only"],
        },
    ]


def collect_gates(context: GateContext) -> list[dict]:
    """按静态 Owner 路由决定本轮需要执行的子门禁。

    [参数] context: 门禁运行上下文，区分规则资产根与被检仓库根。
    [返回] list[dict]: 含 label、script、args 的子门禁定义列表。
    最近修改时间：2026-12-22 01:15:00；新增 NO-REINVENT 提示级子门禁定义。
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
    # 2. 硬编码检查：代码约定 Owner 命中时参与。
    if "code-conventions-rules" in owners:
        gates.append(
            {
                "label": "HARDCODE",
                "script": "code-conventions-rules/scripts/check_hardcode_constants.py",
                "args": ["--diff-only"],
            }
        )
    # 3. 落点门禁只在被检仓库是代码项目时实际执行检查；不适用时也要显式给出 SKIP 原因。
    shape = detect_code_project(context.target_root)
    placement_gate = {
        "label": "PLACEMENT",
        "script": "package-structure-rules/scripts/placement_catalog.py",
        "json_output": True,
    }
    if shape is None:
        # 4. 非代码项目不适用时也显式给出 SKIP 原因，不让该子门禁从报告中消失。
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
            "--diff-only",
        ] + (["--language", shape["language"]] if shape.get("language") else [])
    gates.append(placement_gate)
    # 5. 测试伴随提示：只在有业务源码改动却未动测试文件时给提示，恒为提示级不阻断。
    gates.append(
        {
            "label": "TEST-COMPANION",
            "script": "git-collaboration-rules/scripts/check_test_companion.py",
            "args": ["--diff-only"],
            "hint_only": True,
        }
    )
    # 6. 反 demo 充数提示：新增行命中 demo/mock 式实现写法或占位交付语句时给提示，恒为提示级不阻断。
    gates.append(
        {
            "label": "NO-REINVENT",
            "script": "no-reinvent-rules/scripts/check_no_reinvent.py",
            "args": ["--diff-only"],
            "hint_only": True,
        }
    )
    return gates


__all__ = [
    "PLACEMENT_SKIP_REASON",
    "ROUTER_MISSING_REASON",
    "STATUS_FAIL",
    "STATUS_HINT",
    "STATUS_PASS",
    "STATUS_SKIP",
    "collect_gates",
]
