"""审计本地 skill 的 description 长度、触发覆盖与边界覆盖。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from description_audit_collect import collect_skills, selftest_exclusion
from description_audit_rules import (
    BOUNDARY_PATTERNS, CONSTRAINT_HINTS, TRIGGER_HINTS,
    is_placeholder, match_hits, read_description, score_length, selftest, split_front_matter,
    strip_mechanical_prefix,
)


def audit_skill(skill_file: Path) -> dict:
    """审计单个 SKILL.md 的 description。

    [参数] skill_file 为 SKILL.md 路径。
    [返回] 该 skill 的逐项得分与命中证据。
    最近修改时间：2026-12-10 17:30:00，新增三维打分。
    """
    # 1. 解析 description，缺失时按空正文计零分。
    front = split_front_matter(skill_file.read_text(encoding="utf-8"))
    description = read_description(front) if front is not None else None
    text = (description or "").strip()
    # 2. 三维分别打分，边界分强判据与仅约束两档。
    length_score, band = score_length(len(text))
    # 2.1 机械前缀不承载触发信息，剥离后再判触发线索。
    trigger_hits = match_hits(strip_mechanical_prefix(text), TRIGGER_HINTS)
    boundary_hits = match_hits(text, BOUNDARY_PATTERNS)
    constraint_hits = match_hits(text, CONSTRAINT_HINTS)
    # 3. 占位式描述不承认任何边界命中，单独归入 placeholder 档。
    placeholder = is_placeholder(text)
    if placeholder:
        boundary = "placeholder"
    else:
        boundary = "strong" if boundary_hits else ("weak" if constraint_hits else "none")
    trigger_score = 100 if trigger_hits else 0
    boundary_score = {"strong": 100, "weak": 70, "none": 0, "placeholder": 0}[boundary]
    # 3. 总分为三维等权平均。
    return {
        "name": skill_file.parent.name,
        "path": skill_file.as_posix(),
        "description_chars": len(text),
        "length_band": band,
        "scores": {
            "length": length_score,
            "trigger": trigger_score,
            "boundary": boundary_score,
            "total": round((length_score + trigger_score + boundary_score) / 3),
        },
        "description_present": bool(text),
        "trigger_hits": trigger_hits,
        "boundary": boundary,
        "placeholder": placeholder,
        "boundary_hits": boundary_hits + constraint_hits,
    }


def build_report(root: Path) -> dict:
    """汇总整个仓库的 description 审计结果。

    [参数] root 为仓库根目录。
    [返回] 含逐项记录、候选清单与统计的报告。
    最近修改时间：2026-12-10 17:30:00，新增候选分层。
    """
    # 1. 逐项审计并汇总三维分布。
    skills, excluded = collect_skills(root)
    records = [audit_skill(path) for path in skills]
    bands: dict[str, int] = {}
    for record in records:
        bands[record["length_band"]] = bands.get(record["length_band"], 0) + 1
    # 2. 候选清单按维度分开，缺边界为待人工核验主清单。
    total = sum(record["scores"]["total"] for record in records)
    return {
        "root": root.as_posix(),
        "summary": {
            "local_skills": len(records),
            "excluded": len(excluded),
            "average_total": round(total / len(records)) if records else 0,
            "length_bands": bands,
            "boundary": {key: sum(1 for r in records if r["boundary"] == key)
                         for key in ("strong", "weak", "none", "placeholder")},
        },
        "candidates": {
            "missing_description": [r["name"] for r in records if not r["description_present"]],
            "no_trigger": [r["name"] for r in records if not r["trigger_hits"]],
            "no_boundary": [r["name"] for r in records if r["boundary"] == "none"],
            "placeholder": [r["name"] for r in records if r.get("placeholder")],
        },
        "excluded": excluded,
        "skills": records,
    }


# 阻断类缺口键：任一项非空即判定审计不通过，退出码非零。
# 边界弱档 `weak` 不属于阻断键，只计入边界分档分布。
BLOCKING_CANDIDATE_KEYS = (
    "missing_description",
    "no_trigger",
    "no_boundary",
    "placeholder",
)


def collect_blocking_gaps(report: dict) -> dict[str, list[str]]:
    """汇总阻断类缺口，只保留真正非空的类别。

    [参数] report 为审计报告。
    [返回] dict：阻断类缺口键到命中 skill 名列表的映射，无缺口时为空字典。
    最近修改时间：2026-12-17 00:25:00；新增阻断缺口汇总，供退出码判定使用。
    """
    # 1. 逐个阻断键取候选清单，空列表表示该类缺口不存在。
    candidates = report["candidates"]
    gaps: dict[str, list[str]] = {}
    for key in BLOCKING_CANDIDATE_KEYS:
        names = candidates.get(key) or []
        if names:
            gaps[key] = list(names)
    return gaps


def print_summary(report: dict, show_hits: bool) -> None:
    """打印人类可读的审计摘要。

    [参数] report 为审计报告，show_hits 控制是否展开命中词。
    [返回] 无。
    最近修改时间：2026-12-10 17:30:00，新增。
    """
    # 1. 先给规模、均分与分档分布。
    summary = report["summary"]
    print(f"[audit] local={summary['local_skills']} excluded={summary['excluded']} average={summary['average_total']}")
    print(f"[length] {summary['length_bands']}")
    print(f"[boundary] {summary['boundary']}")
    # 2. 再按维度列候选清单。
    candidates = report["candidates"]
    for key, label in (("missing_description", "no-description"), ("no_trigger", "no-trigger"),
                       ("no_boundary", "no-boundary"), ("placeholder", "placeholder")):
        print(f"[{label}] {len(candidates[key])}")
        for name in candidates[key]:
            print(f"  - {name}")
    # 3. 需要复核时逐项展开得分与命中词。
    if show_hits:
        for record in report["skills"]:
            print(f"  {record['scores']['total']:>3} {record['name']} {record['boundary_hits']}")


def main(argv: list[str] | None = None) -> int:
    """执行审计并输出摘要与可选 JSON。

    [参数] argv 为命令行参数，缺省时取 sys.argv。
    [返回] 进程退出码，0 表示无缺口，1 表示存在阻断类缺口。
    最近修改时间：2026-12-17 00:25:00；缺口项改为返回非零退出码，不再恒返回 0。
    """
    # 1. 解析参数并确认根目录含 skill。
    parser = argparse.ArgumentParser(description="审计本地 skill 的 description 质量")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2], help="仓库根目录")
    parser.add_argument("--json", type=Path, help="JSON 报告输出路径")
    parser.add_argument("--show-hits", action="store_true", help="逐项展开得分与命中词")
    parser.add_argument("--selftest", action="store_true", help="只跑解析自检")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    # 2. 自检模式不依赖仓库根，汇总解析层与收集层用例结果。
    if args.selftest:
        failures = selftest() + selftest_exclusion()
        print(f"[selftest] failures={failures}")
        return 0 if failures == 0 else 1
    root = args.root.resolve()
    if not list(root.glob("*/SKILL.md")):
        print(f"[audit-error] 未找到 skill 目录：{root}", file=sys.stderr)
        return 2
    # 2. 统一 stdout 编码，保证中文摘要不乱码。
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # 3. 汇总后打印摘要，并按需落盘 JSON。
    report = build_report(root)
    print_summary(report, args.show_hits)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[json] {args.json}")
    # 4. 存在阻断类缺口时返回非零退出码，让缺口可以被机器阻断而不只落在摘要里。
    gaps = collect_blocking_gaps(report)
    if gaps:
        total = sum(len(names) for names in gaps.values())
        print(f"[audit] gaps={total} -> {','.join(sorted(gaps))}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
