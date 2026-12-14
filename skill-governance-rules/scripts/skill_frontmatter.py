#!/usr/bin/env python3
"""解析并归一化 SKILL.md 的 description 与 front matter。"""
from __future__ import annotations

import re
from pathlib import Path

BLOCK = {">", ">-", ">+", "|", "|-", "|+"}
DESCRIPTION_LINE = re.compile(r"^description:\s*(.*)$")
NAME_LINE = re.compile(r"^name:\s*(.*)$")


def strip_quotes(value: str) -> str:
    """去掉外层引号并按 YAML 规则还原转义。"""
    value = value.strip()
    if len(value) > 1 and value[0] == value[-1] and value[0] in ("'", '"'):
        inner = value[1:-1]
        return inner.replace("''", "'") if value[0] == "'" else inner.replace('\\"', '"')
    return value


def read_front(text: str) -> tuple[str, str] | None:
    """拆分 YAML front matter 与 Markdown 正文。"""
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end < 0:
        return None
    return text[3:end], text[end + 4:]


def read_description(front: str) -> tuple[str, bool, int, int] | None:
    """返回 description 正文、是否块标量、起始行、结束行。"""
    lines = front.splitlines()
    for index, line in enumerate(lines):
        matched = DESCRIPTION_LINE.match(line)
        if not matched:
            continue
        rest = matched.group(1).strip()
        body: list[str] = []
        cursor = index + 1
        while cursor < len(lines):
            following = lines[cursor]
            if following.strip() and not following.startswith((" ", "\t")):
                break
            if following.strip():
                body.append(following.strip())
            cursor += 1
        if rest in BLOCK:
            return strip_quotes(" ".join(body)), True, index, cursor - 1
        return strip_quotes(" ".join([rest, *body])), False, index, index
    return None


def read_name(front: str, fallback: str) -> str:
    """读取注册名，缺失时回退到目录名。"""
    for line in front.splitlines():
        matched = NAME_LINE.match(line)
        if matched:
            return strip_quotes(matched.group(1)) or fallback
    return fallback


def render_single(description: str, original_block: bool) -> str:
    """按原写法渲染 description，块标量保持折叠标记。"""
    escaped = description.replace("'", "''")
    if original_block:
        body = " ".join(line.strip() for line in escaped.splitlines() if line.strip())
        return "description: >-\n  " + body
    return f"description: '{escaped}'"


def replace_description(front: str, description: str, original_block: bool) -> str:
    """仅替换 front matter 的 description 字段。"""
    parsed = read_description(front)
    if parsed is None:
        return front
    _, _, start, end = parsed
    lines = front.splitlines()
    lines[start:end + 1] = render_single(description, original_block).splitlines()
    return "\n".join(lines)