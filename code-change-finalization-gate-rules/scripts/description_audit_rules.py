"""description 审计的判据词表与 front matter 解析。"""

from __future__ import annotations

import re

# description 触发线索：命中任一即视为写了何时使用
TRIGGER_HINTS = (
    "触发", "当", "用于", "使用", "启用", "必须命中", "凡是",
    "Use when", "use when", "Use this skill", "Should be used",
)

# 明确职责边界：不做什么、不管什么、交给谁、只管什么
BOUNDARY_PATTERNS = (
    "不代替", "不要用", "不要把它", "不负责", "不拥有", "不用于", "不适用",
    "不吞并", "不自动", "不使用本", "转交", "让位", "归入", "改用", "继续负责",
    "独占", "硬排除", "只负责", "仅负责", "只管", "只做", "仅补充",
    "本 skill 只", "本 Skill 只", "本 skill 负责", "本 Skill 负责", "不作", "各归",
    r"归(?=[\s`])", r"转(?=[\s`])",
    "Do not use", "Don't use", "Not for", "out of scope", "owned by", "Scope:",
    "才应调用", "才调用", "才应使用", "默认仍使用本 skill", "默认使用本 skill",
    r"交给(?:\s*`|\s*[^，。；]{0,10}?(?:能力|规则|流程|skill))",
)

# 禁止与自我约束：写了不做什么，但没把相邻职责让渡出去
CONSTRAINT_HINTS = (
    "严禁", "禁止", "不得", "不改", "不动", "不破坏", "阻断",
    "不臆造", "不重放", "不为", "不生成", "不含", "为准",
)

# 长度分档：(字符上限, 得分, 档名)，上限为 None 表示兜底档
LENGTH_BANDS = ((80, 0, "too_short"), (200, 70, "terse"), (700, 100, "ok"), (None, 85, "long"))

# 本地原创 skill 之外的同步件判据
SYNCED_SUFFIX = "__skillhub"
IMPORTED_DIRECTORY = re.compile(r"^skill_\d+$")


def split_front_matter(text: str) -> str | None:
    """取出 SKILL.md 的 YAML front matter 正文。

    [参数] text 为 SKILL.md 全文。
    [返回] front matter 正文；首行不是 --- 时返回 None。
    最近修改时间：2026-12-10 17:30:00，新增判据层拆分。
    """
    # 1. 只接受首行起始的 front matter 块。
    if not text.startswith("---"):
        return None
    # 2. 结束标记按行首 --- 定位，缺失时退化为文件头。
    end = text.find("\n---", 3)
    return text[3:end] if end > 0 else text[3:]


def read_description(front: str) -> str | None:
    """解析 front matter 的 description，支持块标量与引号包裹。

    [参数] front 为 front matter 正文。
    [返回] 归一化后的 description；缺少该键时返回 None。
    最近修改时间：2026-12-10 17:30:00，新增块标量与引号解析。
    """
    # 1. 只认精确键 description，避免误取 description_zh 一类近似键。
    lines = front.splitlines()
    for index, line in enumerate(lines):
        matched = re.match(r"^description:(.*)$", line)
        if not matched:
            continue
        rest = matched.group(1).strip()
        # 2. 收集缩进续行，遇到同级键即停止。
        body = []
        for following in lines[index + 1:]:
            if following.strip() and not following.startswith((" ", "\t")):
                break
            if following.strip():
                body.append(following.strip())
        # 3. 块标量按 > 折叠空格、按 | 保留换行。
        if rest[:1] in (">", "|"):
            return ("\n" if rest[0] == "|" else " ").join(body)
        # 4. 引号包裹取首尾引号之间的正文。
        if rest[:1] in ('"', "'"):
            inner = " ".join([rest] + body)[1:]
            position = inner.rfind(rest[0])
            return inner[:position] if position >= 0 else inner
        # 5. 无引号时按普通标量拼接。
        return " ".join([rest] + body).strip()
    return None


def score_length(length: int) -> tuple[int, str]:
    """按字符数给 description 长度打分。

    [参数] length 为 description 字符数。
    [返回] 分档得分与档名。
    最近修改时间：2026-12-10 17:30:00，新增。
    """
    # 1. 顺序命中第一个满足宽度的分档。
    for upper, score, band in LENGTH_BANDS:
        if upper is None or length < upper:
            return score, band
    return 0, "unknown"


def match_hits(description: str, patterns: tuple[str, ...]) -> list[str]:
    """收集 description 命中的判据词。

    [参数] description 为归一化正文，patterns 为字符串或正则词表。
    [返回] 去重后的命中项，便于人工复核。
    最近修改时间：2026-12-10 17:30:00，新增。
    """
    # 1. 逐项按正则匹配并保序去重。
    hits: list[str] = []
    for pattern in patterns:
        if re.search(pattern, description) and pattern not in hits:
            hits.append(pattern)
    return hits


def selftest() -> int:
    """校验 description 解析的四种写法。

    [参数] 无。
    [返回] 0 表示全部通过，1 表示存在失败。
    最近修改时间：2026-12-10 17:50:00，新增解析自检。
    """
    # 1. 覆盖块标量折叠、单引号、双引号与近似键干扰。
    cases = (
        ("description: >-\n  第一行\n  第二行\nmetadata:\n  version: 1\n", "第一行 第二行"),
        ("description: '单引号正文'\n", "单引号正文"),
        ('description: "双引号正文"\n', "双引号正文"),
        ("description_zh: 干扰项\ndescription: 精确键\n", "精确键"),
    )
    # 2. 逐例比对解析结果并汇总失败数。
    failures = 0
    for front, expected in cases:
        actual = read_description(front)
        if actual != expected:
            print(f"[selftest-fail] {expected!r} -> {actual!r}")
            failures += 1
    print(f"[selftest] cases={len(cases)} failures={failures}")
    return 0 if failures == 0 else 1
