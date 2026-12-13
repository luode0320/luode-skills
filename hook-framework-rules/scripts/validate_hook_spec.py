"""中立 Hook 声明的结构校验器。

校验范围覆盖别名合法性、处理器字段闭集、必填字段、取值上限与匹配表达式支持情况。
上限与支持情况全部来自运行环境档案，校验器不内置任何具体环境的数值。
批量通道按条校验：单条不合法只跳过该条，其余条目照常进入装载集合。
字段级规则（别名、匹配表达式、处理器字段、超时）由 spec_entry_rules 承载。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List

SCRIPTS_DIR = Path(__file__).resolve().parent
ADAPTER_DIR = SCRIPTS_DIR / "adapters"
for _module_dir in (SCRIPTS_DIR, ADAPTER_DIR):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

from spec_context import BatchState, DeclarationContext, SkipRecord, ValidatedBatch  # noqa: E402
from spec_entry_rules import validate_event, validate_handler  # noqa: E402

DECLARATION_FIELDS = ("id", "event", "handler", "matcher")

REQUIRED_DECLARATION_FIELDS = ("id", "event", "handler")

DECLARATION_TOP_FIELDS = ("spec_version", "hooks")


class SpecError(Exception):
    """声明违反中立规范时抛出的错误。

    [参数] 无。
    [返回] 无：异常类只承载失败原因。
    最近修改时间：2026-12-13 21:38:00；批量通道复用该错误类型。
    """


def load_spec(path: Path) -> Dict[str, Any]:
    """读取中立声明文件。

    [参数] path: 声明文件路径。
    [返回] dict：声明内容。
    最近修改时间：2026-12-13 21:38:00；新增声明读取入口。
    """
    # 1. 读取与解析失败统一归入声明读取阶段。
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as error:
        raise SpecError(f"声明读取失败：{path}：{error}") from error
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as error:
        raise SpecError(f"声明不是合法 JSON：{path}：{error}") from error
    return spec


def validate_spec_header(spec: Any) -> List[str]:
    """校验声明文件的顶层结构。

    [参数] spec: 声明内容。
    [返回] list[str]：顶层问题清单，为空表示结构可用。
    最近修改时间：2026-12-13 21:38:00；抽为公共入口，供单份校验与批量校验复用。
    """
    # 1. 顶层不可用时逐条校验无法定位，先一次性拦下。
    if not isinstance(spec, dict):
        return ["声明顶层必须是对象"]
    problems: List[str] = []
    absent = [field for field in DECLARATION_TOP_FIELDS if field not in spec]
    if absent:
        problems.append(f"声明缺少顶层字段：{absent}")
        return problems
    extra = [field for field in spec if field not in DECLARATION_TOP_FIELDS]
    if extra:
        problems.append(f"声明出现多余顶层字段：{extra}")
    if not isinstance(spec["hooks"], list) or not spec["hooks"]:
        problems.append("声明 hooks 必须是非空数组")
    return problems


def validate_specs(paths: Iterable[Path], profile: Dict[str, Any]) -> ValidatedBatch:
    """批量校验一批声明文件并把不合法条目分流到跳过清单。

    [参数] paths: 声明文件路径序列；profile: 运行环境档案。
    [返回] ValidatedBatch：合法条目元组与跳过记录元组。
    最近修改时间：2026-12-13 21:38:00；新增批量校验入口。
    """
    # 1. 按传入顺序逐文件累计，单条或整份文件的失败都只登记跳过，不中断整批。
    state = BatchState(profile=profile)
    for path in paths:
        collect_declaration_file(path, state)
    return ValidatedBatch(entries=tuple(state.entries), skips=tuple(state.skips))


def collect_declaration_file(path: Path, state: BatchState) -> None:
    """把一个声明文件内的合法条目并入批量状态。

    [参数] path: 声明文件路径；state: 批量校验累加状态。
    [返回] None：结果直接写入累加状态。
    最近修改时间：2026-12-13 21:38:00；新增单文件聚合校验。
    """
    # 1. 文件读取或顶层结构失败时整份跳过，其余文件继续处理。
    try:
        spec = load_spec(path)
    except SpecError as error:
        state.skips.append(SkipRecord(source=path, identifier="", reason=str(error)))
        return
    header_problems = validate_spec_header(spec)
    if header_problems:
        joined = "；".join(header_problems)
        state.skips.append(SkipRecord(source=path, identifier="", reason=joined))
        return
    # 2. 逐条校验：单条不合法只跳过该条；标识冲突时保留先出现的条目并记录其来源文件。
    accepted: Dict[str, int] = {}
    for index, item in enumerate(spec["hooks"]):
        context = DeclarationContext(item=item, index=index, profile=state.profile, seen_ids=dict(accepted))
        problems = validate_declaration(context)
        identifier = item.get("id") if isinstance(item, dict) else None
        if not problems and isinstance(identifier, str) and identifier in state.seen_ids:
            problems = [f"第 {index} 条声明的 id 已被 {state.seen_ids[identifier]} 使用：{identifier}"]
        if problems:
            reason = "；".join(problems)
            key = identifier if isinstance(identifier, str) else ""
            state.skips.append(SkipRecord(source=path, identifier=key, reason=reason))
            continue
        accepted[identifier] = index
        state.seen_ids[identifier] = path.name
        state.entries.append(item)


def validate_declaration(context: DeclarationContext) -> List[str]:
    """校验单条声明。

    [参数] context: 单条声明的校验上下文。
    [返回] list[str]：问题清单，为空表示该条通过。
    最近修改时间：2026-12-13 21:38:00；新增单条声明校验。
    """
    # 1. 每条声明逐字段校验，问题带上序号便于定位。
    problems: List[str] = []
    item = context.item
    index = context.index
    if not isinstance(item, dict):
        return [f"第 {index} 条声明必须是对象"]
    absent = [field for field in REQUIRED_DECLARATION_FIELDS if field not in item]
    if absent:
        problems.append(f"第 {index} 条声明缺少字段：{absent}")
        return problems
    extra = [field for field in item if field not in DECLARATION_FIELDS]
    if extra:
        problems.append(f"第 {index} 条声明出现多余字段：{extra}")
    identifier = item["id"]
    if not isinstance(identifier, str) or not identifier.strip():
        problems.append(f"第 {index} 条声明的 id 必须是非空字符串")
    elif identifier in context.seen_ids:
        problems.append(f"第 {index} 条声明的 id 重复：{identifier}")
    else:
        context.seen_ids[identifier] = index
    problems.extend(validate_event(context))
    problems.extend(validate_handler(context))
    return problems
