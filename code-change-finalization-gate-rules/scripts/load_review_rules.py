"""根据审核范围加载 OCR 规则并输出逐文件证据。"""

from __future__ import annotations

import json
import re
import sys
from fnmatch import fnmatchcase
from pathlib import Path


OCR_DIRECTORY = Path(__file__).resolve().parents[1] / "references" / "ocr-review"


def read_rule_map() -> dict[str, tuple[str, ...]]:
    """读取 Markdown 中的权威规则映射。

    [参数] 无。
    [返回] 按匹配顺序保存的 glob 与规则文件。
    最近修改时间：2026-12-01，直接消费现有映射表。
    """
    mappings = {}
    # 1. 只取映射表中的数据行并校验规则文件名。
    source = (OCR_DIRECTORY / "rule-path-map.md").read_text(encoding="utf-8")
    for row in source.splitlines():
        if not row.startswith("|"):
            continue
        selector, names, _ = (part.strip() for part in row.strip("|").split("|"))
        if not selector.startswith("`") and selector != "其他/未匹配":
            continue
        rules = tuple(name.strip() for name in names.split(","))
        if not all(re.fullmatch(r"[a-z0-9_]+\.md", name) for name in rules):
            raise ValueError(f"OCR 规则文件名无效（{selector}）。")
        pattern = "**/*" if selector == "其他/未匹配" else selector.strip("`")
        if pattern in mappings:
            raise ValueError(f"OCR 路径模式重复（{pattern}）。")
        mappings[pattern] = rules
    # 2. 通用规则必须位于最后，交给未命中专用规则的文件。
    if not mappings or next(reversed(mappings)) != "**/*":
        raise ValueError("OCR 映射表缺少末尾的通用规则。")
    return mappings


def matches_path(path: str, pattern: str) -> bool:
    """匹配映射表使用的递归路径和后缀分组。

    [参数] path 为仓库相对路径，pattern 为表中的 glob。
    [返回] 路径是否命中。
    最近修改时间：2026-12-01，支持根目录文件与专用目录模式。
    """
    # 1. **/ 允许零层或多层目录，前缀仍须按目录匹配。
    prefix, recursive, filename_pattern = pattern.partition("**/")
    if not recursive:
        return fnmatchcase(path, pattern)
    if not path.startswith(prefix):
        return False
    name = path[len(prefix) :].rsplit("/", 1)[-1]
    # 2. 展开表中的 {a,b} 后缀或名称分组。
    alternatives = re.search(r"\{([^{}]+)\}", filename_pattern)
    if alternatives is None:
        return fnmatchcase(name, filename_pattern)
    start, end = alternatives.span()
    return any(
        fnmatchcase(name, filename_pattern[:start] + choice + filename_pattern[end:])
        for choice in alternatives[1].split(",")
    )


def print_rules(paths: list[str], context: tuple[bytes, bytes | None]) -> None:
    """逐文件匹配并输出实际读取的 OCR 规则全文。

    [参数] paths 为审核路径，context 为原范围和可选片段正文。
    [返回] 向标准输出写入映射、规则正文、完成标记和快照。
    最近修改时间：2026-12-01，绑定审查版本与实际语言规则。
    """
    mappings = read_rule_map() if paths else {}
    matches = {}
    loaded = {}
    # 1. 同一路径只匹配一次，同一份规则只读取一次。
    for path in dict.fromkeys(paths):
        rules = next(rules for pattern, rules in mappings.items() if matches_path(path, pattern))
        matches[path] = rules
        for rule in rules:
            if rule in loaded:
                continue
            body = (OCR_DIRECTORY / "rule_docs" / rule).read_text(encoding="utf-8")
            if not body.strip():
                raise ValueError(f"OCR 规则为空（{rule}）。")
            loaded[rule] = body
    # 2. 采集实际版本后才打印审核规则和快照。
    from review_snapshot import SnapshotRequest, capture_snapshot

    snapshot = capture_snapshot(SnapshotRequest(context[0], list(matches), context[1], loaded))
    print("[ocr-files]")
    for path, rules in matches.items():
        quoted_path = json.dumps(path, ensure_ascii=not path.isprintable())
        print(f"{quoted_path}\t{', '.join(rules)}")
    for rule, body in loaded.items():
        print(f"[ocr-rule {rule}]\n{body.rstrip()}\n[/ocr-rule {rule}]")
    print(f"[ocr-ready] files={len(matches)} rules={len(loaded)}")
    print(f"[ocr-snapshot] {snapshot.token}")
    print(f"[ocr-required] {json.dumps(snapshot.required, ensure_ascii=True, sort_keys=True)}")
    print(f"[ocr-limitations] {json.dumps(snapshot.limitations, ensure_ascii=True)}")
    print(f"[ocr-coverage] {json.dumps(snapshot.coverage, ensure_ascii=True, sort_keys=True)}")


def main() -> int:
    """接收显式审核范围或收口流程已确认的路径。

    [参数] 无，命令行 -- 后可提供已确认路径。
    [返回] 全部规则成功加载时返回 0，范围或规则缺失时返回 2。
    最近修改时间：2026-12-01，读取快照范围和片段正文。
    """
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        # 1. 显式审核用标准输入，常规收口直接传入已确认路径。
        raw = b""
        snippet = None
        if sys.argv[1:2] == ["--"]:
            paths = sys.argv[2:]
        elif len(sys.argv) == 1:
            from review_scope_input import read_scope

            prefix, separator, tail = sys.stdin.buffer.read().partition(b"\0\0[scope-end]\0")
            if not separator:
                raise ValueError("审核范围收集未完成，无法加载 OCR 规则。")
            raw = prefix + separator
            scope, paths = read_scope(raw)
            if scope[:1] == ["[snippet]"]:
                snippet = tail
            elif tail:
                raise ValueError("非片段审核范围后存在额外内容。")
            print("\n".join(scope))
        else:
            raise ValueError("如需直接传入审核路径，请放在 -- 后。")
        # 2. 规则读取失败时整体返回错误，保留实际失败原因。
        print_rules(paths, (raw, snippet))
    except (OSError, UnicodeError, ValueError) as error:
        print(f"错误：{error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
