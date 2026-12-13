"""安装 / 卸载 / 查询 git pre-commit 与 commit-msg hook。

`pre_commit_gate.sh` 是本仓库唯一的提交前门禁链，但默认没有任何强制触发点，
规则是否生效全看当轮是否自觉调用。本脚本把门禁挂到 git hook，
让「模型没想起来」时仍然生效。

职责拆分：钩子正文在 `precommit_hook_templates.py`，生效目录解析在 `precommit_hook_paths.py`，
本模块只负责安装 / 卸载 / 状态查询与命令行入口。

特性：
- 幂等：连跑两次安装，hook 文件内容一致。
- 原子替换：先写临时文件再 `os.replace`，避免半写文件。
- 可回退：提供 `--uninstall` 与 `--status`。

用法：
    python git-collaboration-rules/scripts/install_precommit_hook.py --install
    python git-collaboration-rules/scripts/install_precommit_hook.py --status
    python git-collaboration-rules/scripts/install_precommit_hook.py --uninstall
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from precommit_hook_paths import hook_path, hooks_dir, is_installed  # noqa: E402
from precommit_hook_templates import HOOK_FILES, MARKER  # noqa: E402


def _write_hook(target: Path, body: str) -> None:
    """原子写入 hook 文件。

    [参数] target: hook 文件路径；body: 钩子正文。
    [返回] 无。
    最近修改时间：2026-12-13 19:40:00；新增原子写入实现。
    """

    # 1. 先写临时文件再原子替换，避免出现半写文件。
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + ".tmp")
    temporary.write_text(body, encoding="utf-8", newline="\n")
    os.replace(temporary, target)
    try:
        os.chmod(target, 0o755)
    except OSError:
        # 2. Windows 上权限位不可用不影响钩子执行。
        pass


def install(root: Path) -> int:
    """幂等安装 pre-commit 与 commit-msg hook。

    [参数] root: 仓库根目录。
    [返回] int: 安装成功返回 0，否则返回 1。
    最近修改时间：2026-12-13 19:40:00；新增幂等安装实现。
    """

    # 1. 两个 hook 都要装，缺一不可：前者跑规则门禁，后者校验标题。
    for name, body in HOOK_FILES:
        target = hook_path(root, name)
        _write_hook(target, body)
        print(f"已安装 {name} hook：{target}")
    return 0


def uninstall(root: Path) -> int:
    """卸载由本脚本安装的 hook。

    [参数] root: 仓库根目录。
    [返回] int: 卸载成功或本就未安装返回 0，否则返回 1。
    最近修改时间：2026-12-13 19:40:00；新增卸载实现。
    """

    # 1. 只删除带本脚本标记的钩子，用户自建钩子一律不动。
    removed = 0
    for name, _body in HOOK_FILES:
        target = hook_path(root, name)
        if not target.is_file():
            continue
        try:
            content = target.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            print(f"读取现有 {name} hook 失败，未执行卸载")
            return 1
        if MARKER not in content:
            print(f"现有 {name} hook 非本脚本安装，未执行卸载")
            continue
        target.unlink()
        removed += 1
        print(f"已卸载 {name} hook：{target}")
    if removed == 0:
        print("未找到本脚本安装的 hook，无需卸载")
    return 0


def status(root: Path) -> int:
    """输出 hook 的安装状态。

    [参数] root: 仓库根目录。
    [返回] int: 全部已安装返回 0，否则返回 1。
    最近修改时间：2026-12-13 19:40:00；新增状态查询实现。
    """

    # 1. 同时报告生效目录与判定结果，便于排查 core.hooksPath 配置。
    print(f"hooks 目录：{hooks_dir(root)}")
    installed_all = True
    for name, _body in HOOK_FILES:
        installed = is_installed(root, name)
        installed_all = installed_all and installed
        print(f"{name}：{'已安装' if installed else '未安装'}（{hook_path(root, name)}）")
    return 0 if installed_all else 1


def main() -> int:
    """解析命令行参数并执行安装、卸载或状态查询。

    [参数] 无: 全部参数来自命令行。
    [返回] int: 执行成功返回 0，未安装状态查询返回 1。
    最近修改时间：2026-12-13 19:40:00；新增命令行入口。
    """

    parser = argparse.ArgumentParser(description="安装或卸载代码规则 git hook")
    parser.add_argument("--root", default=".")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--install", action="store_true")
    group.add_argument("--uninstall", action="store_true")
    group.add_argument("--status", action="store_true")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if args.uninstall:
        return uninstall(root)
    if args.status:
        return status(root)
    return install(root)


if __name__ == "__main__":
    raise SystemExit(main())
