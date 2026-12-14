"""用例表的代码痕迹规则层：正则、命中模型与扫描逻辑（只读，无副作用）。"""

from __future__ import annotations

from dataclasses import dataclass
import re

PRECONDITION_COLUMN = "前置条件"
STEPS_COLUMN = "步骤描述"
EXPECT_COLUMN = "预期结果"

# 默认 6 列契约是唯一来源，入口脚本只导入不重复声明列名。
DEFAULT_CONTRACT: tuple[str, ...] = (
    "用例标题", "等级", PRECONDITION_COLUMN, "步骤描述类型", STEPS_COLUMN, EXPECT_COLUMN,
)

# 用例里写「另存为 a.csv」属于正常交付描述，文件名后缀不按符号链判。
FILE_SUFFIXES = frozenset({
    "csv", "xlsx", "xlsm", "json", "md", "txt", "png", "jpg", "jpeg", "pdf",
    "log", "yaml", "yml", "py", "dart", "go", "js", "ts", "html", "zip", "apk",
})
# 品牌与常见英文缩写不是代码标识符，先屏蔽再判驼峰。
WHITELIST = ("iPhone", "iPad", "iCloud", "iTunes", "MacOS", "TestFlight",
             "Android", "Excel", "CSV", "JSON", "API", "URL", "HTTP", "APP")

RE_E1 = re.compile(r"[A-Za-z_]\w*\s*\([A-Za-z0-9_,.\s=]*\)")
RE_E2 = re.compile(r"\b[A-Za-z_]\w*\.[A-Za-z_]\w*\b")
RE_E3 = re.compile(r"==|!=|=\s*(?:true|false)|\bnull\b|\bnil\b|\bundefined\b")
RE_E4_CONST = re.compile(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\b")
RE_E4_CAMEL = re.compile(r"\b(?:[a-z]+[A-Z]\w*|[A-Z][a-z]+\w*[A-Z]\w*)\b")
RE_E5 = re.compile(r"构造|mock|stub|注入|假数据", re.IGNORECASE)
RE_E6 = re.compile(r"返回\s*(?:true|false|null|nil|\d+)|抛出|抛异常|状态码\s*\d{3}")
RE_STEP_NO = re.compile(r"^\s*\d+、")
RE_FILE_SUFFIX = re.compile(r"\b[A-Za-z_]\w*\.([A-Za-z]\w*)\b")
PATTERNS = (("E-1", RE_E1), ("E-2", RE_E2), ("E-3", RE_E3),
            ("E-4", RE_E4_CONST), ("E-4", RE_E4_CAMEL))


@dataclass(frozen=True)
class CellRef:
    """单元格坐标与所属列名。"""

    row: int
    column: int
    name: str


@dataclass(frozen=True)
class Finding:
    """单条命中记录：等级、位置、规则号与原文。"""

    level: str
    cell: CellRef
    rule: str
    text: str


def mask_noise(text: str) -> str:
    """抹掉品牌词与文件名后缀，避免 E-2/E-4 误命中正常交付描述。

    [参数] text: 原始单元格文本。
    [返回] str：噪声被等长空格替换后的文本，长度不变。
    最近修改时间：2026-12-14 18:10:00；初次建立。
    """
    masked = text
    for word in WHITELIST:
        masked = masked.replace(word, " " * len(word))

    def replace(match: re.Match[str]) -> str:
        """按文件后缀白名单决定是否屏蔽该符号链命中。

        [参数] match: 文件名形态的匹配结果。
        [返回] str：后缀属于白名单时返回等长空格，否则返回原文。
        最近修改时间：2026-12-14 18:45:00；补齐函数头三要素。
        """
        if match.group(1).lower() in FILE_SUFFIXES:
            return " " * len(match.group(0))
        return match.group(0)

    return RE_FILE_SUFFIX.sub(replace, masked)


def scan_cell(text: str, ref: CellRef) -> list[Finding]:
    """扫描单个单元格的代码痕迹，返回该格全部命中。

    [参数] text: 单元格文本；ref: 行列坐标与列名。
    [返回] list[Finding]：按规则顺序排列的命中，无命中返回空列表。
    最近修改时间：2026-12-14 18:10:00；E-5/E-6 按列名生效。
    """
    if not text or not text.strip():
        return []
    findings: list[Finding] = []
    probe = mask_noise(text)
    for rule, pattern in PATTERNS:
        if pattern.search(probe):
            findings.append(Finding("ERROR", ref, rule, text))
    if ref.name == PRECONDITION_COLUMN and RE_E5.search(text):
        findings.append(Finding("ERROR", ref, "E-5", text))
    if ref.name == EXPECT_COLUMN and RE_E6.search(text):
        findings.append(Finding("WARN", ref, "E-6", text))
    return findings


def scan_structure(rows: list[list[str]], contract: tuple[str, ...] | None) -> list[Finding]:
    """校验表头契约（E-7）与步骤/预期编号对应关系（E-8）。

    [参数] rows: 二维表格；contract: 列契约，None 表示跳过 E-7。
    [返回] list[Finding]：结构类命中。
    最近修改时间：2026-12-14 18:10:00；编号与条数双判。
    """
    if not rows:
        return []
    findings: list[Finding] = []
    header = [cell.strip() for cell in rows[0]]
    if contract is None:
        print("E-7 SKIP（未提供列契约）")
    elif tuple(header) != contract:
        findings.append(Finding("ERROR", CellRef(1, 1, "表头"), "E-7", " / ".join(header)))
        return findings
    index = {name: header.index(name) for name in (STEPS_COLUMN, EXPECT_COLUMN) if name in header}
    if len(index) != 2:
        return findings
    for offset, row in enumerate(rows[1:], start=2):
        counts = {}
        for name, column in index.items():
            text = row[column] if column < len(row) else ""
            items = [line.strip() for line in text.splitlines() if line.strip()]
            counts[name] = sum(1 for item in items if RE_STEP_NO.match(item))
            bad = [item for item in items if not RE_STEP_NO.match(item)]
            if bad:
                findings.append(Finding("ERROR", CellRef(offset, column + 1, name), "E-8", bad[0]))
        step_count, expect_count = counts[STEPS_COLUMN], counts[EXPECT_COLUMN]
        if step_count and expect_count and step_count != expect_count:
            detail = f"步骤 {step_count} 条 / 预期 {expect_count} 条"
            findings.append(Finding("ERROR", CellRef(offset, index[STEPS_COLUMN] + 1, STEPS_COLUMN), "E-8", detail))
    return findings
