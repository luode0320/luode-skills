"""description 审计的 skill 收集与同步件排除判据。"""

from __future__ import annotations

import re
import tempfile
from pathlib import Path

# 本地原创 skill 之外的同步件判据
SYNCED_SUFFIX = "__skillhub"
IMPORTED_DIRECTORY = re.compile(r"^skill_\d+$")


def exclusion_reason(directory_name: str) -> str | None:
    """判定 skill 目录是否属于排除口径。

    [参数] directory_name 为 skill 目录名，不含父路径。
    [返回] 排除原因；应计入本地口径时返回 None。
    最近修改时间：2026-12-10 19:05:00，改为只看目录名，消除路径依赖。
    """
    # 1. 只认目录名本身，父路径含 __skillhub 不得连带排除本地 skill。
    if directory_name.endswith(SYNCED_SUFFIX):
        return "skillhub-sync"
    if IMPORTED_DIRECTORY.match(directory_name):
        return "skillhub-import"
    return None


def collect_skills(root: Path) -> tuple[list[Path], list[dict]]:
    """收集本地原创 SKILL.md 并记录被排除的同步件。

    [参数] root 为仓库根目录。
    [返回] 待审计文件列表与被排除条目列表。
    最近修改时间：2026-12-10 19:05:00，排除判据改按目录名，避免路径依赖。
    """
    # 1. 遍历仓库一层的 skill 目录。
    candidates = sorted(root.glob("*/SKILL.md"))
    # 2. 排除口径只看 skill 目录名，父路径含关键字不得连带排除。
    kept: list[Path] = []
    excluded: list[dict] = []
    for path in candidates:
        reason = exclusion_reason(path.parent.name)
        if reason:
            excluded.append({"name": path.parent.name, "reason": reason})
        else:
            kept.append(path)
    return kept, excluded


def selftest_exclusion() -> int:
    """校验排除判据不随父路径变化。

    [参数] 无。
    [返回] 失败用例数，0 表示通过。
    最近修改时间：2026-12-10 19:05:00，新增父路径含 __skillhub 的回归场景。
    """
    # 1. 临时目录名含 __skillhub，模拟仓库落在同步件路径下的场景。
    failures = 0
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / "probe__skillhub"
        for name in ("alpha-rules", "beta__skillhub"):
            directory = root / name
            directory.mkdir(parents=True)
            body = "---\nname: " + name + "\ndescription: 当用户触发时使用；不负责其它域。\n---\n"
            (directory / "SKILL.md").write_text(body, encoding="utf-8")
        kept, excluded = collect_skills(root)
        # 2. 排除数恰为 1，纳入本地口径的 skill 恰为 1。
        if len(excluded) != 1 or len(kept) != 1:
            print(f"[selftest-fail] 路径依赖 排除={len(excluded)} 本地={len(kept)}")
            failures += 1
    return failures
