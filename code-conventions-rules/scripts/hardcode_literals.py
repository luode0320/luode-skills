"""业务字面量提取与重复判定原语。

判据来源：`code-conventions-rules/SKILL.md` 的「复用与封装」与「常量与结构化解析」两条——
业务枚举、分类名称、状态文案、前缀标识等稳定字面量在 2 处及以上出现时
必须抽成共享常量；静态属性、静态常量或分类配置使用前必须先检索既有实现。

本模块只提供「哪些字面量算业务枚举」的判定原语，不做文件扫描与命令行出口。
"""
from __future__ import annotations

import re
from pathlib import Path

# 只对含中文字符的字面量做重复判定。纯 ASCII 的键名、协议词与代码片段
# 高度依赖上下文语义，机器无法与业务枚举稳定区分，纳入判定只会制造误报。
CJK_PATTERN = re.compile(r"[\u4e00-\u9fff]")

# 业务字面量最小有效长度：中文业务词普遍为 2-4 字（如「待审核」「已完成」），
# 因此按「中文字符计 2 分、其余计 1 分」折算长度，避免中文短词被长度阈值漏判。
MIN_LITERAL_LENGTH = 4
MIN_CJK_LITERAL_LENGTH = 2

# 允许重复出现的通用技术词，不参与业务字面量判定。
COMMON_TECH_TOKENS = frozenset(
    {
        "true", "false", "null", "none", "error", "info", "warn", "debug", "trace",
        "data", "name", "type", "value", "list", "text", "code", "status", "message",
        "result", "items", "total", "count", "page", "size", "id", "key", "path", "file",
        "user", "item", "body", "json", "http", "https", "get", "post", "put", "delete",
        "patch", "content", "application", "utf-8", "content-type",
    }
)

# 明显属于框架或协议固定值，不参与业务字面量判定。
TECHNICAL_LITERAL_PATTERNS = (
    re.compile(r"^https?://"),
    re.compile(r"^[./]{1,2}[\w\-./]*$"),
    re.compile(r"^[\w\-.]+\.(py|go|js|ts|tsx|jsx|vue|json|yaml|yml|md|toml|ini|cfg|conf|txt|csv|sql|sh)$"),
    re.compile(r"^[A-Z_][A-Z0-9_]{2,}$"),
    re.compile(r"^[\w.\-]+@[\w.\-]+$"),
    re.compile(r"^\d{4}-\d{2}-\d{2}"),
)

# 检测到 map 解析特征时，才继续做字面量 key 访问匹配。
MAP_PARSING_HINTS = (
    re.compile(r"map\[string\](any|interface\{\})"),
    re.compile(r"map\[string\]\w+"),
    re.compile(r"json\.Unmarshal\([^)]*&?(\w+)\s*\)"),
    re.compile(r"\.(\w+)\[\s*[\"']([^\"']+)[\"']\s*\]"),
)

# 字符串字面量提取：长度门槛交由 is_technical 统一判定，
# 避免在正则层用字符数阈值把中文短业务词挡在捕获之外。
LITERAL_PATTERN = re.compile(r"[\"'](?P<value>[^\"'\n]{2,})[\"']")

# map 取值后用字面量 key 访问的典型写法。
PY_MAP_KEY_ACCESS = re.compile(r"\[\s*[\"'](?P<key>[^\"']+)[\"']\s*\]")
GO_MAP_KEY_ACCESS = re.compile(r"\[\s*\"?(?P<key>[A-Za-z_][\w.]*)\"?\s*\]")

# 可被提取字面量的源文件后缀。
LITERAL_SOURCE_SUFFIXES = frozenset(
    {".py", ".go", ".js", ".ts", ".tsx", ".jsx", ".vue", ".java"}
)

# map 硬编码解析只可能出现在这些后缀里。
MAP_SOURCE_SUFFIXES = frozenset({".py", ".go", ".js", ".ts", ".tsx", ".jsx"})


def is_technical(literal: str) -> bool:
    """判断字面量是否属于通用技术词或框架固定值。

    [参数] literal: 待判断的字符串字面量。
    [返回] bool: 属于技术词或框架固定值时为 True。
    最近修改时间：2026-12-13 17:20:00；由 check_hardcode_constants 拆出为独立原语模块。
    """

    # 1. 只保留含中文的字面量进入判定，其余一律视为技术形态。
    if not CJK_PATTERN.search(literal):
        return True
    # 2. 含中文时再按中文字符感知的有效长度判定，中文短词同样是业务字面量。
    cjk_count = len(CJK_PATTERN.findall(literal))
    effective_length = cjk_count * 2 + (len(literal) - cjk_count)
    if effective_length < MIN_LITERAL_LENGTH and cjk_count < MIN_CJK_LITERAL_LENGTH:
        return True
    if literal.lower() in COMMON_TECH_TOKENS:
        return True
    # 3. 命中协议、路径、扩展名、全大写常量等框架固定值形态时同样排除。
    return any(pattern.match(literal) for pattern in TECHNICAL_LITERAL_PATTERNS)


def collect_literals(path: Path) -> dict[str, list[int]]:
    """收集单个文件中的业务字符串字面量及其出现行号。

    [参数] path: 目标源文件。
    [返回] dict[str, list[int]]：业务字面量到出现行号列表的映射。
    最近修改时间：2026-12-13 17:20:00；由 check_hardcode_constants 拆出为独立原语模块。
    """

    # 1. 只处理本轮可解析的源文件类型。
    if path.suffix not in LITERAL_SOURCE_SUFFIXES:
        return {}
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return {}
    # 2. 跳过注释行，避免把注释里的说明文字当成业务字面量。
    literals: dict[str, list[int]] = {}
    for index, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("#") or stripped.startswith("//"):
            continue
        for match in LITERAL_PATTERN.finditer(line):
            value = match.group("value")
            if not is_technical(value):
                literals.setdefault(value, []).append(index)
    return literals


def collect_map_key_usage(path: Path) -> list[tuple[int, str]]:
    """收集用 map 加字面量 key 硬编码解析的位点。

    [参数] path: 目标源文件。
    [返回] list[tuple[int, str]]：命中行号与 key 的列表。
    最近修改时间：2026-12-13 17:20:00；由 check_hardcode_constants 拆出为独立原语模块。
    """

    # 1. 只处理可能存在 map 解析的源文件类型。
    if path.suffix not in MAP_SOURCE_SUFFIXES:
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    # 2. 文件整体不出现 map 解析特征时直接返回，避免逐行正则开销。
    if not any(hint.search(text) for hint in MAP_PARSING_HINTS):
        return []
    hits: list[tuple[int, str]] = []
    access = PY_MAP_KEY_ACCESS if path.suffix == ".py" else GO_MAP_KEY_ACCESS
    for index, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("#") or stripped.startswith("//"):
            continue
        match = access.search(line)
        if match:
            key = match.group("key")
            if not is_technical(key):
                hits.append((index, key))
    return hits


__all__ = [
    "collect_literals",
    "collect_map_key_usage",
    "is_technical",
]
