#!/usr/bin/env python3
"""按分桶生成可直接采用的短 description，原文归档供人工核对。"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from skill_corpus_scope import classify
from skill_frontmatter import read_description, read_front, read_name

CLAUSE = re.compile(r"[。；;：:\n]")
QUOTED = re.compile(r"[“\"]([^”\"]{2,32})[”\"]")
BOUNDARY = re.compile(r"(不代替[^，。；]{0,40}|不要[^，。；]{0,40}|不负责[^，。；]{0,40}|不拥有[^，。；]{0,40}|不用于[^，。；]{0,40}|转交[^，。；]{0,40}|改用[^，。；]{0,40}|让位[^，。；]{0,40}|只负责[^，。；]{0,40}|只管[^，。；]{0,40}|各归[^，。；]{0,40}|Not for[^，。；]{0,40}|严禁[^，。；]{0,20}|禁止[^，。；]{0,20}|不得[^，。；]{0,20})")


def clean(value: str) -> str:
    """把 YAML 单行值压成安全文本。"""
    value = re.sub(r"\s+", " ", value).strip()
    value = value.replace("<", "").replace(">", "")
    return value.replace("|", "\\|").replace("'", "")


def clauses(text: str) -> list[str]:
    """按中文标点切出短句。"""
    return [part.strip() for part in CLAUSE.split(text) if part.strip()]


def capability(text: str, limit: int) -> str:
    """选第一句能力摘要；过长时保留主谓短语。"""
    parts = clauses(text)
    first = clean(parts[0]) if parts else clean(text)
    if len(first) <= limit:
        return first
    cut = first[:limit]
    for marker in ("，", "、", " ", "/"):
        position = cut.rfind(marker)
        if position >= limit // 2:
            return cut[:position]
    return cut


def trigger_samples(text: str, limit: int) -> str:
    """优先保留显式引号样例，否则取触发信号句。"""
    samples: list[str] = []
    for match in QUOTED.finditer(text):
        item = clean(match.group(1))
        if item and item not in samples:
            samples.append(item)
        if sum(len(x) + 1 for x in samples) >= limit:
            break
    if not samples:
        for part in clauses(text)[:3]:
            if any(hint in part for hint in ("触发", "当", "用于", "使用", "需要", "要求")):
                samples.append(clean(part)[:24])
                break
    if not samples:
        samples.append(capability(text, 20))
    joined = "、".join(samples)
    return joined[:limit]


def boundary_for(text: str, fallback_name: str) -> str:
    """选择原文边界；缺失时用能被审计识别的相邻域提示。"""
    found = [clean(m.group(0)) for m in BOUNDARY.finditer(text)]
    found = [item for item in found if 2 <= len(item) <= 30]
    if found:
        return max(found, key=len)
    return "不代替相邻规则"


def compact(text: str, name: str) -> tuple[str, str, str]:
    """生成短 description，并返回保留的触发样例与边界。"""
    base = clean(text)
    boundary = boundary_for(base, "")
    core_limit = max(36, 176 - len(name) - len(boundary) - 20)
    core = capability(base, min(core_limit, 70))
    samples = trigger_samples(base, 30)
    result = f"当{name}任务触发：{core}。样例：{samples}。边界：{boundary}。"
    return clean(result[:180]), samples, boundary


def main() -> int:
    """输出 JSON 候选，供逐项核对后写入。"""
    parser = argparse.ArgumentParser(description="生成 description 候选")
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--tier", choices=("400", "300"), default="400")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = []
    for skill_file in sorted(args.root.glob("*/SKILL.md")):
        text = skill_file.read_text(encoding="utf-8")
        front = read_front(text)
        if front is None:
            continue
        fm, _ = front
        parsed = read_description(fm)
        if parsed is None:
            continue
        original, _, _, _ = parsed
        length = len(original)
        selected = (length >= 400) if args.tier == "400" else (300 <= length < 400)
        if not selected:
            continue
        name = read_name(fm, skill_file.parent.name)
        short, samples, boundary = compact(original, name)
        rows.append({
            "directory": skill_file.parent.name,
            "category": classify(skill_file.parent.name),
            "original": original,
            "proposed": short,
            "samples": samples,
            "boundary": boundary,
            "original_chars": length,
            "proposed_chars": len(short),
        })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"DESC PROPOSALS tier={args.tier} count={len(rows)} output={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())