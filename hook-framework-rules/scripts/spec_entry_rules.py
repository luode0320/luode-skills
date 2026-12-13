"""单条声明的字段级校验规则。

校验事件别名、匹配表达式、处理器字段与超时取值；别名表、字段闭集、
取值上限与匹配表达式支持情况全部来自运行环境档案，本模块不内置环境数值。
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import List

SCRIPTS_DIR = Path(__file__).resolve().parent
ADAPTER_DIR = SCRIPTS_DIR / "adapters"
for _module_dir in (SCRIPTS_DIR, ADAPTER_DIR):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

from host_profile import NEUTRAL_EVENTS, NEUTRAL_HANDLER_FIELDS  # noqa: E402
from spec_context import DeclarationContext  # noqa: E402


def validate_event(context: DeclarationContext) -> List[str]:
    """校验声明的事件别名与匹配表达式。

    [参数] context: 单条声明的校验上下文。
    [返回] list[str]：问题清单，为空表示通过。
    最近修改时间：2026-12-14 00:20:00；从声明校验模块拆出字段级规则。
    """
    # 1. 别名必须在中立别名表内，匹配表达式必须被档案判定为受支持。
    problems: List[str] = []
    item = context.item
    index = context.index
    event = item.get("event")
    if event not in NEUTRAL_EVENTS:
        problems.append(f"第 {index} 条声明的事件别名不在别名表内：{event}")
        return problems
    matcher = item.get("matcher")
    if matcher is None:
        return problems
    if not isinstance(matcher, str) or not matcher.strip():
        problems.append(f"第 {index} 条声明的 matcher 必须是非空字符串")
        return problems
    unsupported = context.profile["matcher"].get("unsupported_events", [])
    if event in unsupported:
        problems.append(f"第 {index} 条声明的事件不接受匹配表达式：{event}")
    max_length = context.profile["matcher"].get("max_length")
    if isinstance(max_length, int) and len(matcher) > max_length:
        problems.append(f"第 {index} 条声明的 matcher 长度超限：{len(matcher)}，上限 {max_length}")
    return problems


def validate_handler(context: DeclarationContext) -> List[str]:
    """校验声明中的处理器字段。

    [参数] context: 单条声明的校验上下文。
    [返回] list[str]：问题清单，为空表示通过。
    最近修改时间：2026-12-14 00:20:00；从声明校验模块拆出字段级规则。
    """
    # 1. 字段闭集、必填项与档案确认的上限一并校验。
    problems: List[str] = []
    handler = context.item.get("handler")
    index = context.index
    if not isinstance(handler, dict):
        return [f"第 {index} 条声明的 handler 必须是对象"]
    extra = [field for field in handler if field not in NEUTRAL_HANDLER_FIELDS]
    if extra:
        problems.append(f"第 {index} 条声明的 handler 出现多余字段：{extra}")
    if "command" not in handler:
        problems.append(f"第 {index} 条声明的 handler 缺少 command")
    limits = context.profile["limits"]
    for field in ("command", "command_windows", "name"):
        value = handler.get(field)
        if value is None:
            continue
        if not isinstance(value, str) or not value.strip():
            problems.append(f"第 {index} 条声明的 handler.{field} 必须是非空字符串")
    name = handler.get("name")
    max_name = limits.get("max_name_length")
    if isinstance(name, str) and isinstance(max_name, int) and len(name) > max_name:
        problems.append(f"第 {index} 条声明的 handler.name 长度超限：{len(name)}，上限 {max_name}")
    problems.extend(validate_timeout(context))
    return problems


def validate_timeout(context: DeclarationContext) -> List[str]:
    """校验处理器超时秒数。

    [参数] context: 单条声明的校验上下文。
    [返回] list[str]：问题清单，为空表示通过。
    最近修改时间：2026-12-14 00:20:00；从声明校验模块拆出字段级规则。
    """
    # 1. 超时必须为整数，且落在档案确认的闭区间内。
    problems: List[str] = []
    index = context.index
    timeout = context.item.get("handler", {}).get("timeout_seconds")
    if timeout is None:
        return problems
    minimum = context.profile["limits"].get("min_timeout_seconds")
    maximum = context.profile["limits"].get("max_timeout_seconds")
    if not isinstance(timeout, int) or isinstance(timeout, bool):
        return [f"第 {index} 条声明的 handler.timeout_seconds 必须是整数"]
    if isinstance(minimum, int) and isinstance(maximum, int) and not minimum <= timeout <= maximum:
        return [f"第 {index} 条声明的 handler.timeout_seconds 越界：{timeout}，范围 {minimum} 到 {maximum}"]
    return problems
