"""自举装载器：把中立声明同步到目标环境配置文件。

装载器遵守读合并保留、同目录临时文件加原子替换、字节级幂等、失败保留原文件四项硬约束。
目标环境的全部知识来自运行环境档案，本模块不内置任何具体环境的字段名或上限。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Tuple

SCRIPTS_DIR = Path(__file__).resolve().parent
ADAPTER_DIR = SCRIPTS_DIR / "adapters"
for _module_dir in (SCRIPTS_DIR, ADAPTER_DIR):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

from host_adapter import ProfileError, load_profile, resolve_load_point  # noqa: E402
from host_context import LoadPointQuery, MergeContext  # noqa: E402
from host_document import MergeError, count_handlers, read_existing, serialize  # noqa: E402
from atomic_writer import write_atomically  # noqa: E402
from spec_catalog import discover_specs  # noqa: E402
from spec_merger import build_document  # noqa: E402
from sync_contract import WHOLE_FILE_LABEL, SyncOutcome, SyncRequest  # noqa: E402
from sync_reporter import emit  # noqa: E402
from validate_hook_spec import SpecError, validate_specs  # noqa: E402

REPO_ROOT = SCRIPTS_DIR.parents[1]


def describe_skips(skips: tuple) -> str:
    """把跳过记录渲染成一行说明。

    [参数] skips: 跳过记录元组。
    [返回] str：逐条拼接的跳过说明。
    最近修改时间：2026-12-13 21:58:00；跳过说明改用共享文案常量。
    """
    # 1. 每条记录都带上来源文件、标识与原因，便于定位究竟哪一条没有装上。
    parts = []
    for record in skips:
        identifier = record.identifier or WHOLE_FILE_LABEL
        parts.append(f"{record.source.name} / {identifier}：{record.reason}")
    return "；".join(parts)


def prepare_sync(request: SyncRequest) -> SyncOutcome:
    """完成同步前的全部准备工作，不写盘。

    [参数] request: 同步请求。
    [返回] SyncOutcome：目标路径、处理器数量与待写入字节。
    最近修改时间：2026-12-13 21:58:00；改为批量校验与条目合并，全部跳过时拒绝写入。
    """
    # 1. 任一阶段失败都走同一出口：保留原文件并报出阶段与原因。
    profile = load_profile(request.profile_path)
    batch = validate_specs(request.spec_paths, profile)
    if not batch.entries:
        raise SpecError("全部声明均被跳过：" + describe_skips(batch.skips))
    query = LoadPointQuery(scope=request.scope, workspace=request.workspace)
    target = resolve_load_point(profile, query)
    existing = read_existing(target)
    document = build_document(MergeContext(existing=existing, profile=profile, entries=batch.entries))
    payload = serialize(document, profile)
    before_count = count_handlers(existing, profile)
    after_count = count_handlers(document, profile)
    limits = profile["limits"]
    if after_count > limits["max_handlers"]:
        raise MergeError(f"处理器数量超限：{after_count}，上限 {limits['max_handlers']}")
    if len(payload) > limits["max_config_bytes"]:
        raise MergeError(f"文件体积超限：{len(payload)}，上限 {limits['max_config_bytes']}")
    current = target.read_bytes() if target.exists() else b""
    return SyncOutcome(
        target=target,
        before_count=before_count,
        after_count=after_count,
        payload=payload,
        changed=current != payload,
        written=False,
        skips=batch.skips,
    )


def execute(request: SyncRequest) -> SyncOutcome:
    """执行一次同步并返回结果快照。

    [参数] request: 同步请求。
    [返回] SyncOutcome：同步结果快照。
    最近修改时间：2026-12-13 21:38:00；新增同步执行入口。
    """
    # 1. 准备阶段失败时统一报错退出；写入阶段失败保留原文件。
    outcome = prepare_sync(request)
    if not outcome.changed or not request.apply:
        return outcome
    try:
        write_atomically(outcome.target, outcome.payload)
    except OSError as error:
        raise MergeError(f"写入阶段：{error}") from error
    return SyncOutcome(
        target=outcome.target,
        before_count=outcome.before_count,
        after_count=outcome.after_count,
        payload=outcome.payload,
        changed=outcome.changed,
        written=True,
        skips=outcome.skips,
    )


def sync_to_stream(request: SyncRequest, stream) -> int:
    """执行一次同步并把结论写入指定输出通道。

    [参数] request: 同步请求；stream: 结论输出通道。
    [返回] int：成功为 0，失败为 1。
    最近修改时间：2026-12-13 21:38:00；新增可控通道同步入口。
    """
    # 1. 自举场景要求标准输出为空，结论统一走传入通道。
    try:
        outcome = execute(request)
    except (ProfileError, SpecError, MergeError) as error:
        print(f"装载失败：{error}", file=sys.stderr)
        return 1
    emit(outcome, stream)
    return 0


def sync(request: SyncRequest) -> int:
    """执行一次同步并把结论写入标准输出。

    [参数] request: 同步请求。
    [返回] int：成功为 0，失败为 1。
    最近修改时间：2026-12-13 21:38:00；新增同步主流程。
    """
    # 1. 命令行场景结论走标准输出，失败原因仍走标准错误。
    return sync_to_stream(request, sys.stdout)


def resolve_spec_paths(args) -> Tuple[Path, ...]:
    """按命令行参数解析声明来源。

    [参数] args: 已解析的命令行参数。
    [返回] tuple[Path]：声明文件路径序列。
    最近修改时间：2026-12-13 21:38:00；新增声明来源解析，支持单文件与目录两种入口。
    """
    # 1. 单文件入口原样返回单元素元组，目录入口交给目录发现模块枚举。
    if args.spec is not None:
        return (args.spec,)
    return discover_specs(args.spec_dir)


def main() -> int:
    """解析命令行参数并执行同步。

    [参数] 无：全部参数来自命令行。
    [返回] int：同步成功为 0，失败为 1。
    最近修改时间：2026-12-13 21:38:00；新增命令行入口。
    """
    # 1. 声明与档案路径由命令行给出，目标作用域来自档案。
    parser = argparse.ArgumentParser(description="把中立 Hook 声明同步到目标环境配置")
    sources = parser.add_mutually_exclusive_group(required=True)
    sources.add_argument("--spec", type=Path, help="单个中立声明文件路径")
    sources.add_argument("--spec-dir", type=Path, help="中立声明目录路径，装载目录内全部合法声明")
    parser.add_argument("--profile", required=True, type=Path, help="运行环境档案文件路径")
    parser.add_argument("--scope", required=True, help="目标作用域标识")
    parser.add_argument("--workspace", type=Path, default=REPO_ROOT, help="项目根目录")
    parser.add_argument("--apply", action="store_true", help="真正写入目标配置")
    parser.add_argument("--stderr-only", action="store_true", help="结论改写标准错误，标准输出保持为空")
    args = parser.parse_args()
    try:
        spec_paths = resolve_spec_paths(args)
    except SpecError as error:
        print(f"声明来源不可用：{error}", file=sys.stderr)
        return 1
    request = SyncRequest(
        spec_paths=spec_paths,
        profile_path=args.profile,
        scope=args.scope,
        workspace=args.workspace,
        apply=args.apply,
    )
    return sync_to_stream(request, sys.stderr if args.stderr_only else sys.stdout)


if __name__ == "__main__":
    raise SystemExit(main())
