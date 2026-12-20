"""代码规则子门禁聚合器。

本脚本只编排既有门禁脚本并汇总判定，不复制任何 Owner 的判据。
它是 `git-collaboration-rules/scripts/pre_commit_gate.sh` 第 8 步的内部实现，
不对外作为顶层门禁入口暴露，避免与 `code-change-finalization-gate-rules/scripts/review.sh`
形成两个平行的门禁编排器。

路径口径：门禁脚本与子门禁从规则资产根（随 Skill 分发）加载，
增量改动与项目形态判定取自 `--root` 指定的业务仓库根，两者互不依赖。

退出码约定沿用子门禁自身语义：0 通过、1 存在违规、2 配置或范围问题。
退出码 2 的归属由子门禁定义决定：真正不适用（例如仓库不是代码项目）归为 SKIP 并说明原因；
扫描范围未能确定这类「扫描未完成」按失败关闭处理，避免本可检出的违规被跳过。
带 `hint_only` 标记的子门禁（如测试伴随提示）退出码 1 归一化为 HINT，只在报告中展示，不参与阻断。

用法：
    python git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only
    python git-collaboration-rules/scripts/code_rules_gate.py --root . --selftest
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from code_rules_gates import STATUS_FAIL, STATUS_HINT, collect_gates  # noqa: E402
from code_rules_gates_run import run_gates  # noqa: E402
from gate_context import GateContext  # noqa: E402


def render(results: list[dict]) -> str:
    """把子门禁结论渲染为可读报告。

    [参数] results: 子门禁结论列表。
    [返回] str: 渲染后的报告文本。
    最近修改时间：2026-12-20 16:55:00；提示级 HINT 结论与失败项一样展开输出，但不影响退出码。
    """

    # 1. 先给总览，再展开每个非通过子门禁的关键输出。
    lines = ["[code-rules-gate] 子门禁结论："]
    for item in results:
        lines.append(f"  {item['label']}: {item['status']}")
    lines.append("")
    for item in results:
        if item["status"] == "PASS":
            continue
        lines.append(f"--- {item['label']} ({item['status']}) ---")
        output = item["output"].strip()
        if output:
            lines.append(output)
        lines.append("")
    return "\n".join(lines)


def _selftest(context: GateContext) -> int:
    """运行聚合器自检：子门禁集合必须完整且脚本必须存在。

    [参数] context: 门禁运行上下文。
    [返回] int: 自检通过返回 0，否则返回 1。
    最近修改时间：2026-12-13 18:30:00；由 code_rules_gate 拆出为独立自检函数。
    """

    # 1. 子门禁定义必须覆盖注释与硬编码两项基础检查。
    gates = collect_gates(context)
    labels = {gate["label"] for gate in gates}
    for required in ("HEADER", "HARDCODE"):
        if required not in labels:
            print(f"[FAIL] 缺少子门禁：{required}")
            return 1
    # 2. 每个子门禁脚本都必须落在规则资产根内，脚本缺失时按失败处理。
    for gate in gates:
        if not (context.rules_root / gate["script"]).is_file():
            print(f"[FAIL] 子门禁脚本不存在：{gate['script']}")
            return 1
    print("[selftest] CODE-RULES-GATE: PASS")
    return 0


def main() -> int:
    """解析命令行参数并输出子门禁汇总结论。

    [参数] 无: 全部参数来自命令行。
    [返回] int: 存在违规子门禁时返回 1，否则返回 0；提示级 HINT 不影响退出码。
    最近修改时间：2026-12-20 16:55:00；明确提示级 HINT 不参与阻断判定。
    """

    parser = argparse.ArgumentParser(description="代码规则子门禁聚合器")
    parser.add_argument("--root", default=".")
    parser.add_argument("--diff-only", action="store_true", default=True)
    parser.add_argument("--all", action="store_true", help="改为检查全部文件而非增量")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    context = GateContext.for_target(args.root)
    if args.selftest:
        return _selftest(context)

    results = run_gates(context, collect_gates(context))
    print(render(results))
    failed = [item for item in results if item["status"] == STATUS_FAIL]
    if failed:
        print(f"[code-rules-gate] 失败子门禁：{', '.join(item['label'] for item in failed)}")
        return 1
    hinted = [item for item in results if item["status"] == STATUS_HINT]
    if hinted:
        print(f"[code-rules-gate] 提示级子门禁（不阻断）：{', '.join(item['label'] for item in hinted)}")
    print("[code-rules-gate] CODE RULES GATE: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
