"""代码规则子门禁的集合定义。

本模块只定义「本轮要跑哪些子门禁」，不执行脚本、不复制任何 Owner 的判据。
执行与结论归一化在同目录 `code_rules_gates_run.py`，
它是 `git-collaboration-rules/scripts/pre_commit_gate.sh` 第 9 步的内部实现，
不对外作为顶层门禁入口暴露，避免与 `code-change-finalization-gate-rules/scripts/review.sh`
形成两个平行的门禁编排器。

子门禁与 Owner 的对应关系由 `code-style-consistency-rules/scripts/static_owner_router.py`
的 `OWNER_NAMES` 决定，不在本模块内复制路由常量。
"""
from __future__ import annotations

import sys
from pathlib import Path

from code_project_shape import detect_code_project, micro_function_applicable

# 子门禁退出码语义：0 通过、1 存在违规、2 配置或范围问题（不适用）。
STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_SKIP = "SKIP"

# 仓库不是代码项目时的落点门禁不适用原因。
# 落点检查需要显式声明项目类型与源码语言，规则资产仓库没有业务项目形态，
# 直接全仓扫描会产生与业务无关的落点噪音，因此标记为不适用而不是静默消失。
PLACEMENT_SKIP_REASON = "仓库无代码项目构建标记，落点门禁的项目形态判定不适用"


def _load_router(root: Path) -> object | None:
    """加载共享静态 Owner 路由模块。

    [参数] root: 仓库根目录。
    [返回] object|None: 路由模块；不可用时返回 None。
    最近修改时间：2026-12-13 22:00:00；由 code_rules_gates 拆出为独立加载函数。
    """

    # 1. 复用共享静态 Owner 路由，避免在本模块内复制路由常量。
    router_dir = root / "code-style-consistency-rules" / "scripts"
    if str(router_dir) not in sys.path:
        sys.path.insert(0, str(router_dir))
    try:
        import static_owner_router  # type: ignore[import-not-found]
    except ImportError:
        return None
    return static_owner_router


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


def collect_gates(root: Path) -> list[dict]:
    """按静态 Owner 路由决定本轮需要执行的子门禁。

    [参数] root: 仓库根目录。
    [返回] list[dict]: 含 label、script、args 的子门禁定义列表。
    最近修改时间：2026-12-13 22:00:00；由 code_rules_gates 拆出为独立编排函数。
    """

    # 1. 路由不可用时退回最小子门禁集合，不阻断也不猜测路由。
    router = _load_router(root)
    if router is None:
        return _base_gates()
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
        inapplicable = micro_function_applicable(root)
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
    # 5. 落点门禁只在仓库是代码项目时实际执行检查；不适用时也要显式给出 SKIP 原因。
    shape = detect_code_project(root)
    placement_gate = {
        "label": "PLACEMENT",
        "script": "package-structure-rules/scripts/placement_catalog.py",
        "json_output": True,
    }
    if shape is None:
        # 6. 非代码项目不适用时也显式给出 SKIP 原因，不让该子门禁从报告中消失。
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
    return gates


__all__ = [
    "PLACEMENT_SKIP_REASON",
    "STATUS_FAIL",
    "STATUS_PASS",
    "STATUS_SKIP",
    "collect_gates",
]
