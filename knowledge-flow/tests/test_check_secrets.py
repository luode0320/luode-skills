#!/usr/bin/env python3
"""check_secrets.py 的回归夹具：在临时目录里造四类场景，核对退出码与命中项。

夹具全部在系统临时目录内自建自清，不触碰真实知识库；凭据值一律用合成假值。

场景与期望：
    A 合规：1 个已登记凭据 → PASS(0)
    B 未登记：文件存在但索引表没登记 → FAIL(1)，index_alignment 命中
    C 文件名不合规：`github密钥.yaml` → FAIL(1)，filename 命中
    D 泄漏：把凭据值复制进活动区笔记 → FAIL(1)，leak 命中

用法：python tests/test_check_secrets.py
退出码：0 全通过 / 1 有场景不符预期。
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_secrets.py"
FAKE_PASSWORD = "Pa55w0rd-Fake-For-Test-Only"
FAKE_TOKEN = "sk-fake0000test0000value0000"

INDEX_HEADER = """# 知识库凭据索引

## 索引表

| 编号 | 类型 | 服务 | 环境 | 文件名 | 用途 | 使用项目 | 状态 | 最近更新 | 轮换记录 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
"""


def build_root() -> Path:
    """建一个最小知识库骨架（含活动区目录与 60-Secrets）。

    [参数] 无。
    [返回] Path: 临时知识库根。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    root = Path(tempfile.mkdtemp(prefix="secrets_fixture_"))
    for dirname in ("20-Knowledge", "30-MOCs", "50-Sources", "90-Archive", "60-Secrets"):
        (root / dirname).mkdir(parents=True, exist_ok=True)
    return root


def write_credential(root: Path, name: str = "account--github--test.yaml", ident: str | None = None) -> Path:
    """写一份合成凭据文件。

    [参数] root: 知识库根；name: 文件名；ident: id 字段，默认取文件名去扩展名。
    [返回] Path: 凭据文件路径。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    ident = ident if ident is not None else name.rsplit(".", 1)[0]
    target = root / "60-Secrets" / name
    target.write_text(
        "\n".join(
            [
                "id: " + ident,
                "type: account",
                "service: github",
                "env: test",
                "created: 2026-11-30",
                "updated: 2026-11-30",
                "credential:",
                "  username: fakeuser",
                "  password: " + FAKE_PASSWORD,
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return target


def write_index(root: Path, rows: list[str]) -> None:
    """写索引表，rows 为表格数据行。

    [参数] root: 知识库根；rows: 每行一个 `| ... |` 字符串。
    [返回] 无。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    body = INDEX_HEADER + "\n".join(rows) + ("\n" if rows else "")
    (root / "60-Secrets" / "_SECRETS_INDEX.md").write_text(body, encoding="utf-8")


def run(root: Path) -> tuple[int, str]:
    """对给定根目录执行 check_secrets.py。

    [参数] root: 知识库根。
    [返回] tuple[int, str]: (退出码, stdout)。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    # 子进程强制 UTF-8 输出：Windows 默认 stdout 走 GBK，父进程按 UTF-8 解码会炸。
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def main() -> int:
    """跑全部四个场景并核对预期。

    [参数] 无。
    [返回] int: 0 全通过 / 1 有场景不符。
    最近修改时间: 2026-11-30 随凭据目录设计新建。
    """
    results: list[tuple[str, bool, str]] = []

    # 场景 A：合规
    root = build_root()
    try:
        write_credential(root)
        write_index(root, ["| 1 | account | github | test | account--github--test.yaml | 测试 | demo | active | 2026-11-30 | - |"])
        code, out = run(root)
        results.append(("A 合规 → PASS(0)", code == 0, f"exit={code}"))
    finally:
        shutil.rmtree(root, ignore_errors=True)

    # 场景 B：未登记
    root = build_root()
    try:
        write_credential(root)
        write_index(root, [])
        code, out = run(root)
        hit = "index_alignment" in out and "未在 _SECRETS_INDEX.md 登记" in out
        results.append(("B 未登记 → FAIL(1) 命中 index_alignment", code == 1 and hit, f"exit={code}"))
    finally:
        shutil.rmtree(root, ignore_errors=True)

    # 场景 C：文件名不合规
    root = build_root()
    try:
        write_credential(root, name="github密钥.yaml", ident="github密钥")
        write_index(root, ["| 1 | account | github | test | github密钥.yaml | 测试 | demo | active | 2026-11-30 | - |"])
        code, out = run(root)
        hit = "filename" in out and "三段式" in out
        results.append(("C 文件名不合规 → FAIL(1) 命中 filename", code == 1 and hit, f"exit={code}"))
    finally:
        shutil.rmtree(root, ignore_errors=True)

    # 场景 D：泄漏进活动区笔记
    root = build_root()
    try:
        write_credential(root)
        write_index(root, ["| 1 | account | github | test | account--github--test.yaml | 测试 | demo | active | 2026-11-30 | - |"])
        (root / "20-Knowledge" / "leak.md").write_text(
            f"# 泄漏测试\n\n密码是 {FAKE_PASSWORD}\n", encoding="utf-8"
        )
        code, out = run(root)
        hit = "leak" in out and "出现 60-Secrets 中的凭据值" in out
        results.append(("D 泄漏 → FAIL(1) 命中 leak", code == 1 and hit, f"exit={code}"))
    finally:
        shutil.rmtree(root, ignore_errors=True)

    # 场景 E：id 与文件名不一致
    root = build_root()
    try:
        write_credential(root, ident="wrong-id")
        write_index(root, ["| 1 | account | github | test | account--github--test.yaml | 测试 | demo | active | 2026-11-30 | - |"])
        code, out = run(root)
        hit = "id_consistency" in out and "不一致" in out
        results.append(("E id 不一致 → FAIL(1) 命中 id_consistency", code == 1 and hit, f"exit={code}"))
    finally:
        shutil.rmtree(root, ignore_errors=True)

    # 场景 F：幽灵索引行
    root = build_root()
    try:
        write_index(root, ["| 1 | account | github | test | account--ghost--test.yaml | 测试 | demo | active | 2026-11-30 | - |"])
        code, out = run(root)
        hit = "幽灵行" in out
        results.append(("F 幽灵行 → FAIL(1) 命中 index_alignment", code == 1 and hit, f"exit={code}"))
    finally:
        shutil.rmtree(root, ignore_errors=True)

    print("=== check_secrets.py 回归 ===")
    failed = 0
    for name, ok, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}  ({detail})")
        if not ok:
            failed += 1
    print(f"结果: {'全部通过' if failed == 0 else f'{failed} 个场景不符预期'}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
