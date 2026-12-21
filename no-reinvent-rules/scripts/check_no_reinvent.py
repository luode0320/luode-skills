#!/usr/bin/env python3
"""提示级子门禁：本轮新增代码行命中 demo/mock 式实现写法或占位交付语句时给出提示。

本脚本只识别可机械判定的反 demo 充数信号：本轮新增行命中
demo/mock/example 式实现标识（如 mock_data、fake_response、unittest.mock、Mock()）
或明确的占位交付语句。判定对象是实现写法而不是文件名，文件名是否含 demo 不作为判据；
是否重复造轮子等语义判断不在此脚本范围内，结论恒为提示级，不阻断提交。

改动范围与测试资产口径统一取自共享模块：改动文件与新增行复用
code-conventions-rules/scripts/check_hardcode_constants.py 的增量口径，
跳过目录与测试资产复用 git-collaboration-rules/scripts/scan_scope.py。

用法：
    python no-reinvent-rules/scripts/check_no_reinvent.py --root . --diff-only

退出码：0 无需提示；1 需要提示（提示级，不阻断）；2 参数或范围异常。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
RULE_ROOT = SCRIPTS_DIR.parents[1]
SHARED_SCAN_DIR = RULE_ROOT / "git-collaboration-rules" / "scripts"
CONVENTIONS_DIR = RULE_ROOT / "code-conventions-rules" / "scripts"
for _module_dir in (SHARED_SCAN_DIR, CONVENTIONS_DIR):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

from check_hardcode_constants import changed_lines  # noqa: E402
from scan_scope import is_code_source, is_test_asset, should_skip  # noqa: E402

SELF_PATH = Path(__file__).resolve()

VERDICT_HINT = "NO_REINVENT: HINT"
VERDICT_PASS = "NO_REINVENT: PASS"
VERDICT_ERROR = "NO_REINVENT: ERROR"

# 行内豁免标记：确属合理用法时在命中行标注 no-reinvent-allow: <理由>。
ALLOW_MARKER = "no-reinvent-allow"

# 示例、样例、夹具与文档目录中的演示写法属合理用途，不参与判定。
EXCLUDED_DIR_NAMES = frozenset(
    {"examples", "example", "samples", "sample", "fixtures", "fixture", "docs", "doc"}
)

# 反例清单中的明确占位交付语句，命中任一条即提示。
PLACEHOLDER_PHRASES = (
    "以后再接真实接口",
    "后续替换为真实实现",
    "后续替换成真实实现",
    "稍后替换为真实实现",
    "后续接入真实接口",
    "占位实现",
    "占位数据",
    "暂用假数据",
    "先用假数据",
    "仅用于演示",
    "仅供演示",
    "待接入真实",
    "placeholder implementation",
    "replace with real implementation",
    "demo only",
    "mock implementation",
    "fake implementation",
    "hardcoded data",
)

# 业务源码里的 demo/mock 式实现标识：假数据变量、mock 调用与演示模式开关。
MOCK_IMPL_PATTERN = re.compile(
    r"(?:"
    r"\b(?:mock|fake|dummy|stub|demo|example)_(?:data|response|result|client|service|api|impl|implementation|handler|mode|only|payload|output|input|user|order|list|repo|repository|store|db|value)\b"
    r"|\b(?:mock|fake|dummy|stub|demo|example)(?:Data|Response|Result|Client|Service|Api|Impl|Implementation|Handler|Mode|Only|Payload|Output|Input|User|Order|List|Repo|Repository|Store|Db|Value)\b"
    r"|\bunittest\.mock\b"
    r"|\b(?:Mock|MagicMock)\s*\("
    r")",
    re.IGNORECASE,
)

# TODO 注释里明确指向真实实现、占位或 mock 数据时，属未完成占位信号。
TODO_PLACEHOLDER_PATTERN = re.compile(
    r"(?i)\bTODO\b[^\n]{0,40}?(?:真实|占位|mock|fake|placeholder)"
)

# 提示里最多列出的命中条数，避免报告过长淹没其它子门禁输出。
HINT_ITEM_LIMIT = 20

# 单文件扫描上限：超大文件跳过，避免占用 Stop 门禁预算。
MAX_FILE_BYTES = 1_000_000


def _should_examine(path: Path, root: Path) -> bool:
    """判断改动文件是否属于本检查的扫描范围。

    [参数] path: 改动文件绝对路径；root: 仓库根目录。
    [返回] bool: 属于源码文件且不在跳过目录、测试资产与示例目录时为 True。
    最近修改时间：2026-12-22 01:15:00；保留源码与目录范围过滤，取消文件名判据。
    """
    # 1. 检查脚本自身、共享跳过目录与测试资产都不参与判定。
    if path.resolve() == SELF_PATH or should_skip(path, root):
        return False
    relative = path.relative_to(root).as_posix()
    if is_test_asset(relative):
        return False
    # 2. 示例、夹具与文档目录中的演示写法属合理用途；只扫代码文件。
    parts = relative.split("/")
    if any(part.lower() in EXCLUDED_DIR_NAMES for part in parts[:-1]):
        return False
    return is_code_source(relative)


def _read_lines(path: Path) -> list[str]:
    """读取改动文件文本行，读取失败或超大文件返回空列表。

    [参数] path: 待读取文件绝对路径。
    [返回] list[str]: 文件文本行列表；不可读或超过大小上限时为空列表。
    最近修改时间：2026-12-22 01:15:00；沿用文件文本读取与超大文件限制。
    """
    # 1. 超大文件直接跳过，避免在收口门禁里产生额外 I/O 成本。
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            return []
        return path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []


def _find_signal(line_text: str) -> str:
    """返回新增行命中的 demo/mock 式实现写法说明。

    [参数] line_text: 单行文本。
    [返回] str: 命中原因说明；未命中时返回空字符串。
    最近修改时间：2026-12-22 01:15:00；改为按实现写法与占位语句识别，不再判断文件名。
    """
    # 1. 先匹配明确占位交付短语，再匹配 TODO 占位与 mock 式实现标识。
    lowered = line_text.lower()
    for phrase in PLACEHOLDER_PHRASES:
        if phrase.lower() in lowered:
            return f"占位交付语句：{phrase}"
    todo_match = TODO_PLACEHOLDER_PATTERN.search(line_text)
    if todo_match:
        return f"TODO 占位：{todo_match.group(0).strip()}"
    mock_match = MOCK_IMPL_PATTERN.search(line_text)
    if mock_match:
        return f"demo/mock 式实现标识：{mock_match.group(0)}"
    return ""


def collect_findings(root: Path, lines_by_file: dict[Path, set[int]]) -> list[tuple[str, int, str]]:
    """收集本轮新增行命中的 demo/mock 式实现信号。

    [参数] root: 仓库根目录；lines_by_file: 改动文件到新增行号集合的映射。
    [返回] list[tuple[str, int, str]]: 命中列表，每项为相对路径、行号与命中原因。
    最近修改时间：2026-12-22 01:15:00；改为逐新增行检查实现写法，不再按文件名判定。
    """
    # 1. 逐文件过滤范围，再逐新增行匹配实现写法信号；行内豁免标记按行生效。
    findings: list[tuple[str, int, str]] = []
    for path, added_lines in lines_by_file.items():
        if not added_lines or not path.is_file():
            continue
        if not _should_examine(path, root):
            continue
        relative = path.relative_to(root).as_posix()
        text_lines = _read_lines(path)
        for line_number in sorted(added_lines):
            if not 1 <= line_number <= len(text_lines):
                continue
            line_text = text_lines[line_number - 1]
            if ALLOW_MARKER in line_text:
                continue
            reason = _find_signal(line_text)
            if reason:
                findings.append((relative, line_number, reason))
    findings.sort(key=lambda item: (item[0], item[1], item[2]))
    return findings


def main() -> int:
    """解析命令行参数并输出提示级结论。

    [参数] 无：全部参数来自命令行。
    [返回] int: 无需提示返回 0，需要提示返回 1，范围异常返回 2。
    最近修改时间：2026-12-22 01:15:00；输出口径改为实现写法维度。
    """
    parser = argparse.ArgumentParser(description="提示级子门禁：检查新增行里的 demo/mock 式实现写法与占位交付语句")
    parser.add_argument("--root", default=".")
    parser.add_argument("--diff-only", action="store_true", default=True)
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"{VERDICT_ERROR}：目标根目录不存在：{root}")
        return 2

    findings = collect_findings(root, changed_lines(root))
    # 1. 未命中任何信号时直接通过。
    if not findings:
        print(f"{VERDICT_PASS}：本轮新增行未命中 demo/mock 式实现写法或占位交付语句")
        return 0
    # 2. 命中时逐条列出，提示级退出码 1 由聚合器映射为 HINT。
    print(f"{VERDICT_HINT}：本轮新增行命中 {len(findings)} 处疑似 demo/mock 式实现写法或占位交付语句")
    for relative, line_number, reason in findings[:HINT_ITEM_LIMIT]:
        print(f"  - {relative}:{line_number} {reason}")
    if len(findings) > HINT_ITEM_LIMIT:
        print(f"  ... 另有 {len(findings) - HINT_ITEM_LIMIT} 处未列出")
    print("提示级结论：请对照复用阶梯与反例清单自查是否用演示或占位实现冒充真实功能；确属合理用法可在命中行内标注 no-reinvent-allow: <理由>。")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
