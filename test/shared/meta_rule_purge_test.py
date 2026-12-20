"""元规则清除与安全红线守卫。

2026-10-31 的 skill 体系中等重构删除了全部自我校验型元规则（五字段打卡、闸门预告、
并行线程台账、固定话术模板），并退役了投影 registry、记忆计数吸收与三个纯元规则 skill。
这些删除有一个共同风险：它们只把「要求 AI 证明自己守规矩」的文本删掉了，没有任何
行为会因此报错——一旦后来者从历史提交里把某个 skill 还原回来，或顺手把打卡字段
重新加进模板，流程链会在无人察觉的情况下重新变长。

本守卫把两类不可退让的事实钉成断言：
1. 元规则字面量与已删除的 skill 目录不得回归；
2. 六条安全红线必须在 `AGENTS.md` 与自举脚本常量里同时存在，且 `CLAUDE.md` 不得再回归。

第 2 项是这次重构唯一不能出错的地方：删规则时把红线一起带走，比流程链过长严重得多。
"""

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AGENTS = ROOT / "AGENTS.md"
CLAUDE = ROOT / "CLAUDE.md"
BOOTSTRAP = ROOT / "context-recovery-rules" / "scripts" / "bootstrap_agents.sh"
GATE_REGISTRY = ROOT / "skill-hit-check-rules" / "references" / "deferred-gate-registry.md"
SEED_SUFFIX = "__skillhub"

# 已退役的元规则字面量。命中任一项说明自我校验机制被重新引入。
RETIRED_META_RULE_TOKENS = (
    "命中检查:通过",
    "命中检查：通过",
    "闸门预告",
    "并行技能:",
    "并行技能：",
    "usage_count",
    "absorbed_to",
    "probe-timeout",
    "UI_SYNC_BLOCKED",
    "TASK PLAN PROJECTION",
)

# 已删除的 skill 目录。它们的能力已被宿主原生机制或其他 owner 承接。
RETIRED_SKILL_DIRS = (
    "skill-audit-rules",
    "team-development-rules",
    "memory-usage-tracking-rules",
    "task-plan-rehydration-rules",
    "thread-title-rules",
    "code-context-resync-rules",
    "context-compression-rules",
    "recent-context-bootstrap-rules",
    "project-rule-file-bootstrap-rules",
    "skill-execution-compliance-gate-rules",
    "skill-hit-check-rules",
    "goal-loop-rules",
    "autonomous-execution-rules",
)

# 六条安全红线的锚点原文。任何一条从 AGENTS.md 消失即视为破坏了红线。
RED_LINE_ANCHORS = {
    "RED-1 本地连接调试": "环境隔离只针对 MySQL",
    "RED-2 测试不得污染生产代码": "完全禁止为了测试目的改动生产代码",
    "RED-3 跨项目写入": "会话级跨项目写入授权",
    "RED-4 严禁自动提交 Git": "绝对禁止在用户未于「当前这轮消息」显式提出提交",
    "RED-5 凭据不回显": "过程性输出中回显凭据原值",
    "RED-6 个人文件安全与删除保护": "个人文件安全与删除保护",
}


def active_skill_files() -> list[Path]:
    """收集仓库内自建（非第三方种子）的 SKILL.md。

    [参数] 无。
    [返回] list[Path]：按路径排序的活动 skill 入口文件。
    最近修改时间：2026-10-31；改动原因：为元规则清除建立常驻守卫。
    """
    return sorted(
        path
        for path in ROOT.glob("*/SKILL.md")
        if not path.parent.name.endswith(SEED_SUFFIX)
    )


class MetaRulePurgeTest(unittest.TestCase):
    """元规则组：打卡字面量与退役 skill 目录都不得回归。"""

    def test_no_retired_meta_rule_tokens_in_active_skills(self) -> None:
        """活动 SKILL.md 不得再出现任何已退役的打卡字面量。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-10-31；改动原因：为元规则清除建立常驻守卫。
        """
        offenders: list[str] = []
        for path in active_skill_files():
            text = path.read_text(encoding="utf-8")
            hits = [token for token in RETIRED_META_RULE_TOKENS if token in text]
            if hits:
                offenders.append(f"{path.relative_to(ROOT).as_posix()} -> {hits}")
        self.assertEqual(offenders, [], f"活动 skill 重新出现已退役的元规则：{offenders}")

    def test_retired_skill_directories_stay_removed(self) -> None:
        """已合并或删除的 skill 目录不得重新出现。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-10-31；改动原因：为元规则清除建立常驻守卫。
        """
        revived = [name for name in RETIRED_SKILL_DIRS if (ROOT / name).exists()]
        self.assertEqual(revived, [], f"已退役的 skill 目录重新出现：{revived}")

    def test_gate_registry_stays_removed(self) -> None:
        """已退役的延迟 gate 清单不得回归。

        瘦身已删除 skill-hit-check-rules，其 references/deferred-gate-registry.md
        随之退役；不保留兼容壳，也不得把这张流程编排表重新加回仓库。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-15；skill-hit-check-rules 退役后改为断言清单不得回归。
        """
        self.assertFalse(GATE_REGISTRY.exists(), "已退役的延迟 gate 清单重新出现")

    def test_scan_scope_is_not_empty(self) -> None:
        """扫描范围不得为空，避免路径写错后守卫静默通过。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-10-31；改动原因：为元规则清除建立常驻守卫。
        """
        # 瘦身后活动 skill 收敛到 30 余个，阈值同步下调但仍足以发现路径写错导致的空扫描。
        self.assertGreaterEqual(len(active_skill_files()), 20, "活动 skill 扫描范围异常")


class SafetyRedLineTest(unittest.TestCase):
    """红线组：六条安全红线必须在规则文件与自举脚本中同时存在。"""

    def test_red_lines_present_in_agents_rules(self) -> None:
        """六条安全红线的锚点原文必须仍在 AGENTS.md 中。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-10-31；改动原因：重构删规则后守住安全红线。
        """
        agents = AGENTS.read_text(encoding="utf-8")
        missing = [label for label, anchor in RED_LINE_ANCHORS.items() if anchor not in agents]
        self.assertEqual(missing, [], f"AGENTS.md 丢失安全红线：{missing}")

    def test_red_lines_present_in_bootstrap_source(self) -> None:
        """自举脚本常量必须同样守住红线，否则下次自举会把它们冲掉。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-10-31；改动原因：重构删规则后守住安全红线。
        """
        script = BOOTSTRAP.read_text(encoding="utf-8")
        missing = [label for label, anchor in RED_LINE_ANCHORS.items() if anchor not in script]
        self.assertEqual(missing, [], f"自举脚本丢失安全红线：{missing}")

    def test_claude_rule_file_stays_removed(self) -> None:
        """CLAUDE.md 已退役，不得重新出现。

        仓库只维护 AGENTS.md 一份规则文件；本用例防止旧双文件口径回潮。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-20；改动原因：AGENTS-only 改造后改为断言 CLAUDE.md 不再存在。
        """
        self.assertFalse(CLAUDE.exists(), "CLAUDE.md 已退役，不应重新出现")

    def test_no_tombstone_wording_for_retired_claude_md(self) -> None:
        """退役 CLAUDE.md 后，活跃规则与设计文档不得残留「不再维护 CLAUDE.md」墓碑说明。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-20 19:00:00 删除即干净：守住 CLAUDE.md 墓碑措辞不得残留于活跃规则与生成前言。
        """
        tombstone = ("不再维护 `CLAUDE.md`", "不再维护 CLAUDE.md")
        targets = [ROOT / "AGENTS.md", ROOT / "项目设计.md"]
        targets += sorted((ROOT / "package-structure-rules" / "references").glob("*.md"))
        offenders: list[str] = []
        for path in targets:
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            hits = [token for token in tombstone if token in text]
            if hits:
                offenders.append(f"{path.relative_to(ROOT).as_posix()} -> {hits}")
        self.assertEqual(offenders, [], f"活跃规则残留 CLAUDE.md 墓碑说明：{offenders}")


    def test_goal_blocker_readonly_exception_anchors_present(self) -> None:
        """验证两处规则均包含 Goal 只读例外并清除旧句且红线锚点仍在。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-15 19:35:00 新增 Goal 只读例外红线回归。
        """
        texts = {
            "AGENTS.md": AGENTS.read_text(encoding="utf-8"),
            "bootstrap_agents.sh": BOOTSTRAP.read_text(encoding="utf-8"),
        }
        required = [
            "goal-blocker-self-resolution-rules",
            "仅当用户显式开启",
            "只读身份",
            "事前已有用户明确授权或已登记的范围限定只读授权",
            "发现凭据本身不构成使用许可",
            "不得将其他项目配置中的凭据用于写操作、范围外访问或回显",
            "该例外不覆盖写操作",
            "会话级跨项目写入授权",
            "个人文件安全与删除保护",
        ]
        old = "不得用其配置连接数据库、缓存、消息队列或上下游服务"
        for name, text in texts.items():
            missing = [token for token in required if token not in text]
            self.assertEqual(missing, [], f"{name} 缺少 Goal 只读例外锚点：{missing}")
            self.assertNotIn(old, text, f"{name} 仍含旧跨项目连接表述")
        for label, anchor in RED_LINE_ANCHORS.items():
            for name, text in texts.items():
                self.assertIn(anchor, text, f"{name} 丢失红线锚点：{label}")


if __name__ == "__main__":
    unittest.main()
