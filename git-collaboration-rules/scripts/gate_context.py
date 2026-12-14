"""门禁运行上下文：分离规则资产根与被检仓库根。

本模块只定义「规则资产在哪里」与「被检仓库在哪里」两件事：
- 规则资产根：随 Skill 分发的门禁脚本与子门禁脚本所在目录。
- 被检仓库根：业务仓库根目录，增量改动与项目形态判定都取自这里。

两者分离后，共享 Skill 的门禁脚本可以在任意业务仓库中运行，
不再要求业务仓库根目录存在 `git-collaboration-rules/` 等规则目录。
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# 规则资产根：本文件位于 <规则资产根>/git-collaboration-rules/scripts/ 下，上溯两级即规则资产根。
RULES_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class GateContext:
    """门禁运行上下文。

    [参数] target_root: 被检业务仓库根目录；rules_root: 规则资产根目录。
    [返回] 无：本类为纯数据容器。
    最近修改时间：2026-12-14 14:30:00；新增规则资产根与被检仓库根的分离语义。
    """

    target_root: Path
    rules_root: Path

    @classmethod
    def for_target(cls, target_root: Path | str) -> "GateContext":
        """按被检仓库根目录构造上下文，规则资产根取默认位置。

        [参数] target_root: 被检业务仓库根目录。
        [返回] GateContext: 上下文实例。
        最近修改时间：2026-12-14 14:30:00；新增默认上下文构造入口。
        """

        # 1. 规则资产根固定为 Skill 分发位置，被检仓库根由调用方指定。
        return cls(target_root=Path(target_root).resolve(), rules_root=RULES_ROOT)
