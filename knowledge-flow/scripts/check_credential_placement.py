"""校验凭据落点是否符合「默认知识库 + 回退留痕」口径。

判据来源：`AGENTS.md` 的受管章节「凭据与服务器信息默认存知识库（最高优先级，强制）」——
默认真源是知识库 `60-Secrets/`；项目代码 / 配置只在知识库不可读或用户当轮明确要求时
才作回退，且必须把回退原因记进 `PROJECT_CURRENT.md`。

本脚本只判定「是否疑似把凭据原值写进了项目代码 / 配置且未登记回退理由」，
不判定知识库自身合规性（那由 `knowledge-flow/scripts/check_secrets.py` 负责）。

已知限制：测试资产（`test/` 目录与测试文件命名）被排除在外，其中的凭据原值不会被本门禁
拦下，需人工核对；排除口径与硬编码门禁共用 `git-collaboration-rules/scripts/scan_scope.py`
的 `is_test_asset()`，避免两个门禁对同一目录判定不一致。

红线：任何输出都不得包含凭据原值，只报文件名、行号与类别。

用法：
    python knowledge-flow/scripts/check_credential_placement.py --root . --diff-only
    python knowledge-flow/scripts/check_credential_placement.py --root . --path <file>
    python knowledge-flow/scripts/check_credential_placement.py --selftest
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
SHARED_SCAN_DIR = SCRIPTS_DIR.parents[1] / "git-collaboration-rules" / "scripts"
for _module_dir in (SCRIPTS_DIR, SHARED_SCAN_DIR):
    if str(_module_dir) not in sys.path:
        sys.path.insert(0, str(_module_dir))
sys.dont_write_bytecode = True

from credential_findings import check_files  # noqa: E402
from scan_scope import changed_files, is_test_asset, should_skip  # noqa: E402

# 门禁脚本自身：其内部用于自检的字面量是断言样本，不是真实凭据落点。
SELF_SCRIPT_MARKERS = (
    "check_credential_placement.py",
    "credential_patterns.py",
    "credential_findings.py",
    "check_hardcode_constants.py",
)


def _is_self_script(relative: str) -> bool:
    """判断相对路径是否属于门禁脚本自身。

    [参数] relative: 仓库相对路径。
    [返回] bool: 命中门禁脚本名单时为 True。
    最近修改时间：2026-12-13 23:50:00；新增门禁脚本自身排除口径。
    """

    # 1. 门禁脚本内的凭据字面量是自检样本，不是真实凭据落点。
    return any(marker in relative for marker in SELF_SCRIPT_MARKERS)


def _is_test_asset(relative: str) -> bool:
    """判断相对路径是否属于测试资产。

    [参数] relative: 仓库相对路径。
    [返回] bool: 命中测试目录或测试文件命名时为 True。
    最近修改时间：2026-12-14 11:35:00；补测试资产排除，与硬编码门禁保持同一口径。
    """

    # 1. 测试资产里的高熵串是夹具样本，不是真实凭据落点。
    return is_test_asset(relative)


def _selftest() -> int:
    """运行内置正反例自检。

    [参数] 无。
    [返回] int: 全部用例通过返回 0，否则返回 1。
    最近修改时间：2026-12-13 18:05:00；由 check_credential_placement 拆出为独立自检函数。
    """

    # 1. 在临时目录构造正反例，避免污染仓库工作区。
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        sample = root / "config.py"
        # 2. 反例：真实凭据原值落点应被检出，且输出不含原值。
        sample.write_text('DB_PASSWORD = "RealSecretValue123456"\n', encoding="utf-8")
        hits = check_files([sample], root)
        if not hits:
            print("[FAIL] 凭据落点未被检出")
            return 1
        if "RealSecretValue123456" in str(hits):
            print("[FAIL] 判定结果泄露了凭据原值")
            return 1
        # 3. 正例：占位符不算真实凭据。
        sample.write_text('DB_PASSWORD = "<见 60-Secrets/db.yaml>"\n', encoding="utf-8")
        if check_files([sample], root):
            print("[FAIL] 占位符被误判为凭据落点")
            return 1
        # 4. 正例：非凭据键名不算落点问题。
        sample.write_text('DB_HOST = "127.0.0.1"\n', encoding="utf-8")
        if check_files([sample], root):
            print("[FAIL] 普通配置被误判为凭据落点")
            return 1
        # 5. 正例：已按该凭据登记回退理由后不再判为落点问题。
        sample.write_text('DB_PASSWORD = "RealSecretValue123456"\n', encoding="utf-8")
        (root / "PROJECT_CURRENT.md").write_text(
            "# 状态\n\n凭据回退：db_password 知识库不可读，本轮按用户要求写入代码。\n",
            encoding="utf-8",
        )
        if check_files([sample], root):
            print("[FAIL] 已登记回退理由仍被判为落点问题")
            return 1
        # 6. 反例：留痕只提到另一个凭据时不得抑制本条告警。
        sample.write_text('GIT_TOKEN = "AnotherSecretValue654321"\n', encoding="utf-8")
        if not check_files([sample], root):
            print("[FAIL] 无关凭据的留痕错误地抑制了本条告警")
            return 1
        # 7. 正例：私钥本体无论是否登记回退都判为落点问题。
        (root / "id_rsa.pem").write_text(
            "-----BEGIN RSA PRIVATE KEY-----\n", encoding="utf-8"
        )
        if not check_files([root / "id_rsa.pem"], root):
            print("[FAIL] 私钥本体未被检出")
            return 1
    print("[selftest] CREDENTIAL: PASS")
    return 0


def main() -> int:
    """解析命令行参数并输出校验结论。

    [参数] 无：全部参数来自命令行。
    [返回] int: 存在违例时返回 1，否则返回 0。
    最近修改时间：2026-12-13 18:05:00；由 check_credential_placement 拆出为独立入口函数。
    """

    parser = argparse.ArgumentParser(description="校验凭据落点是否符合知识库默认口径")
    parser.add_argument("--root", default=".")
    parser.add_argument("--path", action="append", default=[])
    parser.add_argument("--diff-only", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        return _selftest()

    root = Path(args.root).resolve()
    if args.path:
        targets = [(root / p).resolve() for p in args.path]
    elif args.diff_only:
        targets = changed_files(root)
    else:
        targets = [p for p in root.rglob("*") if p.is_file()]
    targets = [
        item
        for item in targets
        if item.is_file()
        and not should_skip(item, root)
        and not _is_test_asset(item.relative_to(root).as_posix())
        and not _is_self_script(item.relative_to(root).as_posix())
    ]

    findings = check_files(targets, root)
    print(f"扫描文件 {len(targets)} 个；疑似凭据落点 {len(findings)} 处")
    for item in findings:
        print(f"[{item['kind']}] {item['path']}:{item['line']} -> 凭据原值不得回显")
    print(f"CREDENTIAL: {'FAIL' if findings else 'PASS'}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
