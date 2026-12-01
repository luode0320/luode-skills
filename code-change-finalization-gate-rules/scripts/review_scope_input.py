"""解析审核入口的 NUL 分隔范围。"""

from __future__ import annotations

import json


def display_path(path: str) -> str:
    """为含控制字符的 Git 路径提供可见边界。

    [参数] path 为 Git 记录中的路径。
    [返回] 保留正常字符，转义控制字符的路径。
    最近修改时间：2026-12-01，避免路径伪装为审核记录。
    """
    if path.isprintable() and not path.startswith("[") and '"' not in path and "\\" not in path:
        return path
    return json.dumps(path, ensure_ascii=not path.isprintable())


def diff_paths(fields: list[str]) -> tuple[list[str], list[str]]:
    """还原 Git 差异清单并保留重命名前后的路径。

    [参数] fields 为一个差异分组的 NUL 字段。
    [返回] 可读记录和参与规则匹配的路径。
    最近修改时间：2026-12-01，统一差异与 OCR 文件范围。
    """
    lines = []
    paths = []
    offset = 0
    # 1. 复制和重命名同时包含来源与目标。
    while offset < len(fields):
        status = fields[offset]
        end = offset + (3 if status.startswith(("C", "R")) else 2)
        if end > len(fields):
            raise ValueError("Git 差异路径记录不完整。")
        changed = fields[offset + 1 : end]
        lines.append("\t".join([status, *map(display_path, changed)]))
        paths.extend(changed)
        offset = end
    return lines, paths


def read_scope(raw: bytes) -> tuple[list[str], list[str]]:
    """读取审核脚本的范围分组。

    [参数] raw 为完整的 NUL 分隔范围输入。
    [返回] 可读范围和全部文件路径。
    最近修改时间：2026-12-01，区分空范围和采集失败。
    """
    groups = raw[1:-1].decode("utf-8", errors="surrogateescape").split("\0\0")
    if not raw.startswith(b"\0") or not raw.endswith(b"\0") or groups.pop() != "[scope-end]":
        raise ValueError("审核范围收集未完成，无法加载 OCR 规则。")
    lines = []
    paths = []
    # 1. 保留原范围分层，从同一批记录提取待匹配路径。
    for group in groups:
        section, *fields = group.split("\0")
        lines.append(section)
        if section in {"[staged]", "[unstaged]", "[changes]"}:
            changed_lines, changed_paths = diff_paths(fields)
            lines.extend(changed_lines)
            paths.extend(changed_paths)
        else:
            lines.extend(map(display_path, fields))
            if section in {"[code]", "[untracked]", "[snippet]"}:
                paths.extend(fields)
    return lines, paths
