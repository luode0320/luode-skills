"""复现 description 解析引号转义的失败链路。"""

from __future__ import annotations

import sys
from pathlib import Path

# 1. 把解析实现所在目录加入模块搜索路径。
SCRIPTS = Path(__file__).resolve().parents[2] / "code-change-finalization-gate-rules" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from description_audit_rules import read_description  # noqa: E402

# 2. 覆盖单引号与双引号两种 YAML 转义写法。
CASES = (
    ("description: 'it''s body'\n", "it's body"),
    ('description: "a\\"b"\n', 'a"b'),
)


def main() -> int:
    """逐例比对解析结果并汇总失败数。

    [参数] 无。
    [返回] 进程退出码，0 表示两例均通过。
    最近修改时间：2026-12-12 01:18:00，新增双引号转义用例。
    """
    # 1. 逐例解析并与期望值比对。
    failures = 0
    for front, expected in CASES:
        actual = read_description(front)
        ok = actual == expected
        if not ok:
            failures += 1
        print(f"expected={expected!r} actual={actual!r} ok={ok}")
    print(f"[repro_parse] cases={len(CASES)} failures={failures}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
