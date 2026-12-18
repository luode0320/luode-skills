"""硬编码违例判定主流程。

把「同一业务字面量重复出现」与「map + 字面量 key 硬编码解析」两类判定
从命令行入口中拆出，保持入口文件只承担参数解析与输出。

判据仍归 `code-conventions-rules`；本模块只提供可复用的违例明细结构。
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from hardcode_literals import collect_literals, collect_map_key_usage


def check_files(paths: list[Path], root: Path, line_filter: dict[Path, set[int]] | None = None) -> list[dict]:
    """对给定文件集合执行硬编码判定。

    [参数] paths: 待检查文件列表；root: 仓库根目录；line_filter: 仅统计这些行号的字面量与 map 位点，None 表示统计全文。
    [返回] list[dict]：违例明细，每项含 path、line、kind、detail。
    最近修改时间：2026-12-17 18:12:27；map 硬编码解析同样按增量行过滤，避免存量日志前缀阻断无关提交。
    """

    # 1. 按增量行过滤后汇总业务字面量出现位置。
    occurrences: dict[str, list[tuple[Path, int]]] = defaultdict(list)
    for path in paths:
        allowed = line_filter.get(path.resolve()) if line_filter is not None else None
        for literal, lines in collect_literals(path).items():
            for line in lines:
                if allowed is not None and line not in allowed:
                    continue
                occurrences[literal].append((path, line))
    findings: list[dict] = []
    # 2. 同一业务字面量出现在 2 处及以上时判为重复硬编码。
    for literal, places in occurrences.items():
        if len(places) < 2:
            continue
        first_path, first_line = places[0]
        detail = "、".join(f"{p.relative_to(root).as_posix()}:{ln}" for p, ln in places[:5])
        findings.append(
            {
                "path": first_path.relative_to(root).as_posix(),
                "line": first_line,
                "kind": "重复业务字面量",
                "detail": f"字面量 {literal!r} 出现 {len(places)} 处，应抽成共享常量或复用既有常量：{detail}",
            }
        )
    # 3. map 加字面量 key 的硬编码解析按位点逐条报告；同样按增量行过滤，存量位点不阻断无关提交。
    for path in paths:
        allowed = line_filter.get(path.resolve()) if line_filter is not None else None
        for line, key in collect_map_key_usage(path):
            if allowed is not None and line not in allowed:
                continue
            findings.append(
                {
                    "path": path.relative_to(root).as_posix(),
                    "line": line,
                    "kind": "map 硬编码解析",
                    "detail": f"疑似用 map + 字面量 key {key!r} 解析字段，应经 DTO 或结构体解析层访问",
                }
            )
    findings.sort(key=lambda item: (item["path"], item["line"], item["kind"]))
    return findings


__all__ = ["check_files"]
