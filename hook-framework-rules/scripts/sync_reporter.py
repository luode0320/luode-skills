"""同步结果的输出通道管理。

本模块只负责把同步结论送到指定输出通道，不参与同步判定。
自举场景要求标准输出为空，结论必须走标准错误以免被宿主当作模型上下文。
"""
from __future__ import annotations

import sys

from sync_contract import WHOLE_FILE_LABEL, SyncOutcome

RESULT_SKIPPED = "字节一致，跳过写入"

RESULT_CHECK_ONLY = "校验模式，未写入"

RESULT_WRITTEN = "已写入"


def render(outcome: SyncOutcome) -> list:
    """把同步结果渲染成输出行。

    [参数] outcome: 同步结果快照。
    [返回] list[str]：待输出的文本行。
    最近修改时间：2026-12-13 21:58:00；新增跳过明细输出。
    """
    # 1. 目标路径与处理器数量每次必出，写入结论按实际分支给出。
    lines = [
        f"目标：{outcome.target}",
        f"处理器数量：{outcome.before_count} -> {outcome.after_count}",
        f"结果：{resolve_result(outcome)}",
    ]
    if outcome.skips:
        lines.append(f"跳过 {len(outcome.skips)} 条声明：")
        for record in outcome.skips:
            lines.append(f"  - {skip_label(record)}：{record.reason}")
    return lines


def skip_label(record) -> str:
    """拼出一条跳过记录的可读标签。

    [参数] record: 跳过记录。
    [返回] str：来源文件与声明标识的组合标签。
    最近修改时间：2026-12-13 21:58:00；新增跳过标签拼装。
    """
    # 1. 整份文件失败时没有条目标识，用固定文案代替，避免输出空位。
    identifier = record.identifier or WHOLE_FILE_LABEL
    return f"{record.source.name} / {identifier}"


def resolve_result(outcome: SyncOutcome) -> str:
    """判定本次同步的写入结论。

    [参数] outcome: 同步结果快照。
    [返回] str：写入结论文本。
    最近修改时间：2026-12-13 21:58:00；新增写入结论判定。
    """
    # 1. 已写盘、字节一致、校验模式三种分支互斥。
    if outcome.written:
        return RESULT_WRITTEN
    if not outcome.changed:
        return RESULT_SKIPPED
    return RESULT_CHECK_ONLY


def emit(outcome: SyncOutcome, stream=None) -> None:
    """把同步结论写入指定输出通道。

    [参数] outcome: 同步结果快照；stream: 输出通道，缺省为标准输出。
    [返回] None：输出完成后无返回。
    最近修改时间：2026-12-13 21:58:00；新增同步结论输出。
    """
    # 1. 通道缺省走标准输出，自举场景由调用方显式传入标准错误。
    target = stream if stream is not None else sys.stdout
    for line in render(outcome):
        print(line, file=target)
