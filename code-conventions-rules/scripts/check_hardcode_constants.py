"""校验业务字面量硬编码与重复定义。

判据来源：`common-util-rules/SKILL.md` 的「复用红线（强制）」中两条——
业务枚举、分类名称、状态文案、前缀标识等稳定字面量在 2 处及以上出现时
必须抽成共享常量；静态属性、静态常量或分类配置使用前必须先检索既有实现。
本脚本只做机器可判定的部分，不替代人工判定的复用语义。

字面量识别原语在同目录 `hardcode_literals.py`，增量枚举在 `git-collaboration-rules/scripts/scan_scope.py`；
`--diff-only` 只统计本轮 diff 新增/修改行，未跟踪文件按全部行计。

用法：
    python common-util-rules/scripts/check_hardcode_constants.py --root . --diff-only
    python common-util-rules/scripts/check_hardcode_constants.py --root . --path <file>
    python common-util-rules/scripts/check_hardcode_constants.py --selftest
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
SHARED_SCAN_DIR = SCRIPTS_DIR.parents[1] / "git-collaboration-rules" / "scripts"
for _module_dir in (SCRIPTS_DIR, SHARED_SCAN_DIR):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

from hardcode_findings import check_files  # noqa: E402
from scan_scope import changed_files, is_test_asset, should_skip  # noqa: E402

# 门禁脚本自身：其内部的中文字面量是违例类别名与断言样本，不是被检业务枚举。
SELF_SCRIPT_MARKERS = ("check_hardcode_constants.py", "check_credential_placement.py", "hardcode_literals.py")


def _is_test_asset(relative: str) -> bool:
    """判断相对路径是否属于测试资产。

    [参数] relative: 仓库相对路径。
    [返回] bool: 命中测试目录或测试文件命名时为 True。
    最近修改时间：2026-12-14 11:25:00；改用共享扫描口径模块的判定，消除两门禁口径漂移。
    """

    # 1. 测试资产内的中文串是断言样本，不是业务枚举。
    return is_test_asset(relative)


def _is_self_script(relative: str) -> bool:
    """判断相对路径是否属于门禁脚本自身。

    [参数] relative: 仓库相对路径。
    [返回] bool: 命中门禁脚本名单时为 True。
    最近修改时间：2026-12-13 17:40:00；由 check_hardcode_constants 拆出为独立判定函数。
    """

    # 1. 门禁脚本自身的违例类别名不属于被检业务枚举。
    return any(marker in relative for marker in SELF_SCRIPT_MARKERS)


DIFF_HUNK_PATTERN = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def _parse_diff_lines(diff_text: str, root: Path, lines: dict[Path, set[int]]) -> None:
    """把 unified diff 的新增行号并入过滤映射。

    [参数] diff_text: git diff 输出；root: 仓库根目录；lines: 待填充的行号映射。
    [返回] 无。
    最近修改时间：2026-12-14 17:20:00；新增增量行解析，供 --diff-only 使用。
    """

    # 1. 逐文件记录新侧行号；删除文件（/dev/null）不参与统计。
    current: Path | None = None
    for raw in diff_text.splitlines():
        if raw.startswith("+++ "):
            target = raw[4:].strip()
            relative = target[2:] if target.startswith("b/") else target
            current = None if target == "/dev/null" else (root / relative).resolve()
            if current is not None:
                lines.setdefault(current, set())
            continue
        if current is None:
            continue
        match = DIFF_HUNK_PATTERN.match(raw)
        if not match:
            continue
        start = int(match.group(1))
        count = int(match.group(2)) if match.group(2) is not None else 1
        lines[current].update(range(start, start + count))


def changed_lines(root: Path) -> dict[Path, set[int]]:
    """列出本轮改动的新增行号，未跟踪文件按全部行计。

    [参数] root: 仓库根目录。
    [返回] dict[Path, set[int]]：文件绝对路径到新增行号集合的映射。
    最近修改时间：2026-12-14 17:20:00；统一已暂存、未暂存与未跟踪三种口径。
    """

    # 1. 合并已暂存与未暂存的零上下文 diff。
    lines: dict[Path, set[int]] = {}
    for extra in (["--cached"], []):
        result = subprocess.run(
            ["git", "-c", "core.quotePath=false", "diff", "-U0", "--no-color", *extra],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        _parse_diff_lines(result.stdout, root, lines)
    # 2. 未跟踪文件没有 diff，按全部行视为新增。
    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=normal"],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    for line in status.stdout.splitlines():
        if not line.startswith("??"):
            continue
        relative = line[3:].strip().strip(chr(34))
        candidate = (root / relative).resolve()
        if candidate.is_file():
            items = [candidate]
        elif candidate.is_dir():
            items = [item for item in candidate.rglob("*") if item.is_file()]
        else:
            items = []
        for item in items:
            try:
                total = len(item.read_text(encoding="utf-8").splitlines())
            except (OSError, UnicodeDecodeError):
                continue
            lines.setdefault(item, set()).update(range(1, total + 1))
    return lines


def filter_targets(paths: list[Path], root: Path) -> list[Path]:
    """过滤掉不参与硬编码判定的目标文件。

    [参数] paths: 候选文件列表；root: 仓库根目录。
    [返回] list[Path]：保留参与判定的文件列表。
    最近修改时间：2026-12-13 17:40:00；由 check_hardcode_constants 拆出为独立过滤函数。
    """

    # 1. 跳过目录、测试资产与门禁脚本自身三类范围。
    kept: list[Path] = []
    for path in paths:
        if not path.is_file() or should_skip(path, root):
            continue
        relative = path.relative_to(root).as_posix()
        if _is_test_asset(relative) or _is_self_script(relative):
            continue
        kept.append(path)
    return kept


def _selftest() -> int:
    """运行内置正反例自检。

    [参数] 无。
    [返回] int: 全部用例通过返回 0，否则返回 1。
    最近修改时间：2026-12-13 17:40:00；由 check_hardcode_constants 拆出为独立自检函数。
    """

    # 1. 在临时目录构造正反例，避免污染仓库工作区。
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        sample = root / "sample.py"
        sample.write_text(
            "STATUS_PENDING = \"待审核\"\n"
            "def a():\n"
            "    return \"待审核\"\n"
            "def b():\n"
            "    return \"待审核\"\n",
            encoding="utf-8",
        )
        dup = check_files([sample], root)
        if not any(item["kind"] == "重复业务字面量" for item in dup):
            print("[FAIL] 重复业务字面量未被检出")
            return 1
        # 2. 正例：技术词重复不应被判为业务字面量重复。
        sample.write_text(
            "def a():\n"
            "    return \"content-type\"\n"
            "def b():\n"
            "    return \"content-type\"\n",
            encoding="utf-8",
        )
        tech = check_files([sample], root)
        if any(item["kind"] == "重复业务字面量" for item in tech):
            print("[FAIL] 技术词被误判为业务字面量")
            return 1
        # 3. 正例：无重复时不应产生违例。
        sample.write_text("def a():\n    return \"订单已完成\"\n", encoding="utf-8")
        clean = check_files([sample], root)
        if clean:
            print("[FAIL] 无违规场景产生了误报")
            return 1
        # 4. 正例：增量行过滤只统计新增行，存量重复行不再命中。
        sample.write_text("A = \"待审核\"\nB = \"待审核\"\n", encoding="utf-8")
        filtered = check_files([sample], root, {sample.resolve(): {2}})
        if filtered:
            print("[FAIL] 增量行过滤未生效")
            return 1
    print("[selftest] HARDCODE: PASS")
    return 0


def main() -> int:
    """解析命令行参数并输出校验结论。

    [参数] 无：全部参数来自命令行。
    [返回] int: 存在违例时返回 1，否则返回 0。
    最近修改时间：2026-12-13 17:40:00；由 check_hardcode_constants 拆出为独立入口函数。
    """

    parser = argparse.ArgumentParser(description="校验业务字面量硬编码与重复定义")
    parser.add_argument("--root", default=".")
    parser.add_argument("--path", action="append", default=[])
    parser.add_argument("--diff-only", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        return _selftest()

    root = Path(args.root).resolve()
    line_filter: dict[Path, set[int]] | None = None
    if args.path:
        targets = [(root / p).resolve() for p in args.path]
    elif args.diff_only:
        targets = changed_files(root)
        line_filter = changed_lines(root)
    else:
        targets = [p for p in root.rglob("*") if p.is_file()]
    targets = filter_targets(targets, root)

    findings = check_files(targets, root, line_filter)
    print(f"扫描文件 {len(targets)} 个；违例 {len(findings)} 处")
    for item in findings:
        print(f"[{item['kind']}] {item['path']}:{item['line']} -> {item['detail']}")
    print(f"HARDCODE: {'FAIL' if findings else 'PASS'}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
