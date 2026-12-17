"""手工测试用例的代码痕迹自检：只读扫描 CSV / JSON / XLSX 用例表。

用法：python scripts/check_testcase_echo.py <文件> [--header "列1,列2"] [--contract default|none]
退出码：0 = 可交付（含仅 WARN）；1 = 存在 ERROR；2 = 输入不可读或缺 openpyxl。
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

# 规则层与本文件同目录；以脚本方式直接运行时不会自动加入导入路径。
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from echo_rules import DEFAULT_CONTRACT, CellRef, Finding, scan_cell, scan_structure  # noqa: E402

# 自动定位目标时使用的共享模块：五个共用同一套 --latest / --staged 语义，避免各入口各写一份。
REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "git-collaboration-rules" / "scripts"))

import target_locator  # noqa: E402

# 用例表的搜索目录与允许后缀：用例表是测试域产物，统一落在测试证据区。
TESTCASE_DIRECTORIES = (target_locator.TEST_DOCUMENT_DIRECTORY,)
TESTCASE_SUFFIXES = (".csv", ".json", ".xlsx")


def load_rows(path: Path) -> list[list[str]]:
    """读取用例表为二维字符串数组。

    [参数] path: 输入文件路径，支持 .csv / .json / .xlsx。
    [返回] list[list[str]]：含表头的表格内容。
    最近修改时间：2026-12-14 18:10:00；初次建立。
    """
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            return [list(row) for row in csv.reader(handle)]
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list) or any(not isinstance(row, list) for row in data):
            raise ValueError("JSON 必须是二维数组，例如 [[列1, 列2], [值1, 值2]]")
        return [[str(cell) for cell in row] for row in data]
    if suffix in {".xlsx", ".xlsm"}:
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise RuntimeError("缺少 openpyxl，无法读取 xlsx；请改用 CSV 或先安装 openpyxl") from exc
        sheet = load_workbook(path, read_only=True, data_only=True).active
        return [["" if cell is None else str(cell) for cell in row] for row in sheet.iter_rows(values_only=True)]
    raise ValueError(f"不支持的输入格式：{suffix or path.name}，只支持 .csv / .json / .xlsx")


def report(findings: list[Finding]) -> int:
    """打印命中清单与三态汇总，返回进程退出码。

    [参数] findings: 全部命中记录。
    [返回] int：0 可交付（含仅 WARN），1 存在 ERROR。
    最近修改时间：2026-12-14 18:10:00；初次建立。
    """
    for item in findings:
        snippet = " ".join(item.text.split())[:40]
        print(f"{item.level} 第{item.cell.row}行 第{item.cell.column}列 {item.rule} 命中={snippet}")
    errors = sum(1 for item in findings if item.level == "ERROR")
    if errors:
        print(f"ECHO: FAIL {errors} 处")
        return 1
    if findings:
        print(f"ECHO: WARN {len(findings)} 处（需人工复核）")
        return 0
    print("ECHO: PASS")
    return 0


# resolve_testcase_argument 解析用例表来源并返回唯一目标路径。
# [参数] args: 已解析的命令行参数。
# [返回] tuple[Path|None, str]：唯一目标路径与空说明；来源非法或定位失败时返回 None 与原因。
# 最近修改时间：2026-12-17 02:55:00 + 新增 --latest 与 --staged 自动定位，缺省仍要求显式位置参数。
def resolve_testcase_argument(args: argparse.Namespace) -> tuple[Path | None, str]:
    """按命令行来源解析唯一用例表路径。

    [参数] args: 已解析的命令行参数。
    [返回] tuple[Path|None, str]：唯一目标路径与空说明；来源非法或定位失败时返回 None 与原因。
    最近修改时间：2026-12-17 02:55:00 + 新增 --latest 与 --staged 自动定位，缺省仍要求显式位置参数。
    """
    # 1. 三个来源互斥：位置参数、--latest、--staged 只能选一种。
    sources = [bool(args.path), bool(args.latest), bool(args.staged)]
    if sum(sources) > 1:
        return None, "只能指定一种用例表来源：位置参数、--latest 或 --staged"
    if args.path:
        return Path(args.path), ""
    # 2. 缺省仍要求显式目标，不做隐式推断。
    if not any(sources):
        return None, "必须指定用例表来源：位置参数、--latest 或 --staged"
    if args.latest:
        target, reason = target_locator.resolve_latest(REPO_ROOT, TESTCASE_DIRECTORIES, TESTCASE_SUFFIXES)
    else:
        target, reason = target_locator.resolve_staged(REPO_ROOT, TESTCASE_SUFFIXES, TESTCASE_DIRECTORIES)
    if target is None:
        return None, reason
    return target, ""


def main() -> int:
    """解析参数、扫描用例表并返回退出码。

    [参数] 无（读取命令行）。
    [返回] int：0/1 为扫描结论，2 为输入不可用。
    最近修改时间：2026-12-14 18:10:00；契约解析内联。
    """
    parser = argparse.ArgumentParser(description="手工测试用例代码痕迹自检（只读）")
    parser.add_argument("path", nargs="?", default=None, help="用例文件：.csv / .json / .xlsx")
    parser.add_argument("--header", default="", help="列契约，逗号分隔，优先于 --contract")
    parser.add_argument("--contract", choices=("default", "none"), default="default",
                        help="内置列契约，默认 default（6 列）")
    parser.add_argument(target_locator.LATEST_TARGET_FLAG, action="store_true", help="自动定位最新的用例表")
    parser.add_argument(target_locator.STAGED_TARGET_FLAG, action="store_true", help="自动定位暂存区内的用例表")
    args = parser.parse_args()
    target, reason = resolve_testcase_argument(args)
    if target is None:
        # 零候选是"本仓库暂无用例表"，显式跳过；歧义与非法来源按参数错误处理。
        if reason == target_locator.NO_TARGET_MESSAGE:
            print("SKIP: 未找到用例表")
            return 0
        parser.error(reason)
    try:
        rows = load_rows(target)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"输入不可用：{exc}")
        return 2
    if args.header.strip():
        contract: tuple[str, ...] | None = tuple(i.strip() for i in args.header.split(",") if i.strip())
    else:
        contract = None if args.contract == "none" else DEFAULT_CONTRACT
    header = [cell.strip() for cell in rows[0]] if rows else []
    findings: list[Finding] = []
    for offset, row in enumerate(rows):
        for column, text in enumerate(row):
            name = header[column] if column < len(header) else f"第{column + 1}列"
            findings.extend(scan_cell(text, CellRef(offset + 1, column + 1, name)))
    findings.extend(scan_structure(rows, contract))
    return report(findings)


if __name__ == "__main__":
    sys.exit(main())
