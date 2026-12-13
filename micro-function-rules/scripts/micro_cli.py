import argparse
import subprocess
from pathlib import Path
from micro_common import BUSINESS_DIRS
from micro_base import log
from micro_history import Baseline, HistoryCheck, check_append_only, git_changed_go_files, moved_unit_sources, resolve_git_tree
from micro_init import DESIGN_SECTION_HEADER, MARKER_SECTION_HEADER, cmd_init
from micro_symbols import SymbolOptions, check_symbols
from micro_gate import EvidenceOptions, check_evidence
from micro_scope import ScopeOptions, collect_scope, normalize_paths
from micro_sample_scope import SampleOptions, verified_sample_files


def has_marker(root):
    """判断目标项目是否已写入微函数标记。

    [参数] root: 项目根目录 Path
    [返回] True 当 CLAUDE.md/AGENTS.md 存在「微函数架构约束」章节或 项目设计.md 存在索引段
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    for rule_file in ["CLAUDE.md", "AGENTS.md"]:
        target = root / rule_file
        if target.is_file() and f"## {MARKER_SECTION_HEADER}" in target.read_text(encoding="utf-8"):
            return True
    design = root / "项目设计.md"
    if design.is_file() and f"## {DESIGN_SECTION_HEADER}" in design.read_text(encoding="utf-8"):
        return True
    return False


def detect_new_project(root, business_dir):
    """机器判定当前仓库是否为「候选新项目」。

    [参数] root: 项目根目录 Path; business_dir: 源码根相对路径
    [返回] (判定结果, 业务目录数)；结果取值 candidate_new / guard / skip
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    source_root = root / business_dir
    biz_count = 0
    if source_root.is_dir():
        for domain in source_root.iterdir():
            if domain.is_dir():
                for biz in BUSINESS_DIRS:
                    if (domain / biz).is_dir() or (source_root / biz).is_dir():
                        biz_count += 1
                        break
    if has_marker(root):
        return "guard", biz_count
    if biz_count == 0:
        return "candidate_new", biz_count
    return "skip", biz_count


def cmd_check(args):
    """check 子命令: 执行业务函数结构门禁; --detect-new 时改为候选新项目判定。

    [参数] args: argparse 解析结果(含 root, business_dir, detect_new, base)
    [返回] 退出码 0(通过) / 1(存在违规)
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    root = Path(args.root).resolve()
    if args.detect_new:
        result, biz_count = detect_new_project(root, args.business_dir)
        log(f"候选新项目判定: root={root}, business_dir={args.business_dir} -> {result}")
        if result == "candidate_new":
            log("结论: 候选新项目(无业务目录且无标记), 建议先向用户说明微函数架构收益并征得确认")
        elif result == "guard":
            log("结论: 已有微函数标记, 进入守护模式(改动后 check 校验函数级门禁)")
        else:
            log(f"结论: 存在业务目录({biz_count} 处)但无标记, 不引导也不写标记")
        return 0
    log(f"开始微函数门禁校验: root={root}, business_dir={args.business_dir}")
    try:
        tree = resolve_git_tree(root, args.base)
        git_changed_go_files(root, tree)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        log(f"无法执行增量检查: {exc}")
        return 2
    violations = []
    try:
        business_paths = normalize_paths(root, args.business_path)
        baseline = Baseline(root, tree, business_paths)
        moved = moved_unit_sources(baseline, violations)
        check_append_only(baseline, HistoryCheck(violations, moved))
        samples = verified_sample_files(baseline, SampleOptions(args.evidence, moved, args.nonbusiness_path, args.local_verified))
        business_files, unknown, manual_review = collect_scope(baseline, ScopeOptions(args.business_dir, args.nonbusiness_path, samples))
        if manual_review:
            # 1. 非 Go 业务源码不阻断提交，但必须显式提示需人工核验。
            log("以下业务路径变更不由本检查器覆盖，需人工核验: " + ", ".join(manual_review))
        if unknown:
            log("未分类或不受支持的源码变更: " + ", ".join(unknown))
            return 2
        if not business_files:
            log("未发现业务函数文件，无法确认扫描范围，请检查源码根配置")
            return 2
        _, symbol_errors = check_symbols(root, SymbolOptions(business_files, samples))
        violations.extend(symbol_errors)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        log(f"无法完成范围、样本或符号检查: {exc}")
        return 2
    if violations:
        log(f"发现 {len(violations)} 处微函数门禁违规:")
        for item in violations:
            log(f"  {item}")
        log("修复: 见 micro-function-rules 的 references/(版本结构/单文件单元/入口纯度/单一调用方/只增不改)")
        return 1
    try:
        evidence_errors = check_evidence(baseline, EvidenceOptions(moved, args.evidence, args.local_verified))
    except (OSError, subprocess.SubprocessError, ValueError, TypeError) as exc:
        log(f"无法核验证据: {exc}")
        return 2
    if evidence_errors:
        for error in evidence_errors:
            log(f"[测试证据] {error}")
        return 1
    log("结构、符号和执行证据检查通过；仍须人工核验样本与目标入口的关联")
    return 0


def build_parser():
    """构造命令行参数解析器。

    [参数] 无
    [返回] argparse.ArgumentParser 实例
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    parser = argparse.ArgumentParser(
        prog="micro_function",
        description="微函数架构确定性门禁",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="校验业务函数结构门禁")
    p_check.add_argument("--root", default=".", help="项目根目录(默认当前目录)")
    p_check.add_argument("--business-dir", default="internal", help="源码根相对路径(业务目录在其下)")
    p_check.add_argument("--business-path", action="append", default=[], help="补充明确的业务目录或 Go 文件")
    p_check.add_argument("--nonbusiness-path", action="append", default=[], help="明确归类的非业务路径，包括契约样本")
    p_check.add_argument("--base", default="HEAD", help="只增不改检查的 git 基线引用(默认 HEAD)")
    p_check.add_argument("--detect-new", action="store_true", help="改为候选新项目机器判定(不校验门禁)")
    p_check.add_argument("--evidence", action="append", default=[], help="函数单元执行证据 JSON，可多次指定")
    p_check.add_argument("--local-verified", action="store_true", help="确认测试及样本的 MySQL 使用 local 配置，其他依赖符合授权")
    p_check.set_defaults(func=cmd_check)

    p_init = sub.add_parser("init", help="幂等写入微函数标记到目标项目规则文件")
    p_init.add_argument("--root", default=".", help="项目根目录(默认当前目录)")
    p_init.set_defaults(func=cmd_init)

    return parser


def main(argv=None):
    """脚本入口: 解析参数并分发到对应子命令。

    [参数] argv: 可选参数列表(默认读取 sys.argv)
    [返回] 子命令退出码
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)
