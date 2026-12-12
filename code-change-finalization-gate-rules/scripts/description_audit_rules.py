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
    "不吞并", "不自动", "不使用本", "不改", "不动", "不破坏", "不臆造", "不重放", "不为", "不生成",
    "转交", "让位", "归入", "改用", "继续负责",
    "独占", "硬排除", "只负责", "仅负责", "只管", "只做", "仅补充",
    "本 skill 只", "本 Skill 只", "本 skill 负责", "本 Skill 负责", "不作", "各归",
    r"归(?=[\s`])", r"转(?=[\s`])",
    "Do not use", "Don't use", "Not for", "out of scope", "owned by", "Scope:",
    "才应调用", "才调用", "才应使用", "默认仍使用本 skill", "默认使用本 skill",
    r"交给(?:\s*`|\s*[^，。；]{0,10}?(?:能力|规则|流程|skill))",
)

# 禁止与自我约束：写了不做什么，但没把相邻职责让渡出去
CONSTRAINT_HINTS = (
    "严禁", "禁止", "不得", "阻断", "不含", "为准",
)

# 占位式描述：模板套壳生成，触发句与样例句重复，边界句是空话
# 命中后不得计入强边界，须单独判为 placeholder 并重写
PLACEHOLDER_TRIGGER = r"^当[^，。：]{1,40}任务触发[：:]"
PLACEHOLDER_BOUNDARY = r"边界[：:]\s*不代替相邻规则"

# 机械前缀：description 以「当<名字>任务触发：」开头时，该前缀本身不含任何触发信息，
# 真实触发信号必须出现在冒号之后，故不得据前缀判定已写触发线索。
MECHANICAL_PREFIX = re.compile(r"^当[^，。：]{1,40}任务触发[：:]\s*")


# 长度分档：(字符上限, 得分, 档名)，上限为 None 表示兜底档
LENGTH_BANDS = ((80, 0, "too_short"), (200, 70, "terse"), (700, 100, "ok"), (None, 85, "long"))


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
            inner = inner[:position] if position >= 0 else inner
            # 5. 按 YAML 规范还原引号内的转义：单引号形态 '' 表示 '，双引号形态 \\\" 表示 "。
            if rest[0] == "'":
                return inner.replace("''", "'")
            return inner.replace('\\\"', '"')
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


def strip_mechanical_prefix(description: str) -> str:
    """去掉 description 开头的机械前缀，只留真实触发信号正文。
    [参数] description 为归一化正文。
    [返回] 去除「当<名字>任务触发：」前缀后的正文；无该前缀时原样返回。
    最近修改时间：2026-12-12 21:10:00，新增机械前缀剥离。
    """
    # 1. 前缀本身不承载触发信息，剥离后再判是否真的写了何时使用。
    return MECHANICAL_PREFIX.sub("", description, count=1).strip()


def is_placeholder(description: str) -> bool:
    """判断 description 是否为模板占位。

    [参数] description 为归一化正文。
    [返回] 同时命中模板触发句与空话边界句时为 True。
    最近修改时间：2026-12-12 19:45:00，新增占位判据。
    """
    # 1. 两个特征必须同时出现，避免把正常写作误判为占位。
    has_trigger = re.search(PLACEHOLDER_TRIGGER, description) is not None
    has_boundary = re.search(PLACEHOLDER_BOUNDARY, description) is not None
    return has_trigger and has_boundary


def selftest() -> int:
    """校验 description 解析的五种写法。

    [参数] 无。
    [返回] 失败用例数，0 表示全部通过。
    最近修改时间：2026-12-10 19:05:00，改为返回失败数便于与收集层用例汇总。
    """
    # 1. 覆盖块标量折叠、单双引号转义还原与近似键干扰。
    cases = (
        ("description: >-\n  第一行\n  第二行\nmetadata:\n  version: 1\n", "第一行 第二行"),
        ("description: 'it''s body'\n", "it's body"),
        ('description: "双引号正文"\n', "双引号正文"),
        ('description: "说\\"引号\\"正文"\n', '说"引号"正文'),
        ("description_zh: 干扰项\ndescription: 精确键\n", "精确键"),
    )
    # 2. 逐例比对解析结果并汇总失败数。
    failures = 0
    for front, expected in cases:
        actual = read_description(front)
        if actual != expected:
            print(f"[selftest-fail] {expected!r} -> {actual!r}")
            failures += 1
    print(f"[selftest-parse] cases={len(cases)} failures={failures}")
    # 3. 占位判据回归：模板套壳必须判 True，真实边界句必须判 False。
    placeholder_cases = (
        ("当demo-rules任务触发：做某事。样例：做某事。边界：不代替相邻规则。", True),
        ("当新增或修改接口入口时触发。负责路由命名；不负责响应结构，那属于 response-rules。", False),
        ("做某事时使用。边界：不代替相邻规则。", False),
        ("当demo任务触发：做某事。不负责相邻规则。", False),
    )
    placeholder_failures = 0
    for sample, expected in placeholder_cases:
        actual = is_placeholder(sample)
        if actual != expected:
            print(f"[selftest-placeholder-fail] {expected} -> {actual}: {sample!r}")
            placeholder_failures += 1
    print(f"[selftest-placeholder] cases={len(placeholder_cases)} failures={placeholder_failures}")
    # 4. 机械前缀剥离回归：只剩前缀的必须剥成空串，前缀后带真实触发句的必须保留正文。
    prefix_cases = (
        ("当demo-rules任务触发：当新增接口时触发。", "当新增接口时触发。"),
        ("当demo-rules任务触发：", ""),
        ("做某事时使用。", "做某事时使用。"),
    )
    prefix_failures = 0
    for sample, expected in prefix_cases:
        actual = strip_mechanical_prefix(sample)
        if actual != expected:
            print(f"[selftest-prefix-fail] {expected!r} -> {actual!r}")
            prefix_failures += 1
    print(f"[selftest-prefix] cases={len(prefix_cases)} failures={prefix_failures}")
    failures += prefix_failures
    failures += placeholder_failures
    return failures
