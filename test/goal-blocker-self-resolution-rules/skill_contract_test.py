from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL_DIR = ROOT / "goal-blocker-self-resolution-rules"


def load_rule_corpus(skill_dir: Path = SKILL_DIR) -> str:
    """读取指定 skill 目录下全部 Markdown 规则文本。

    [参数] skill_dir: 待读取的 skill 目录路径。
    [返回] str：全部 Markdown 文件按路径排序拼接后的规则语料。
    最近修改时间：2026-12-15 19:30:00 新增契约测试语料读取辅助函数。
    """
    files = sorted(path for path in skill_dir.rglob("*.md") if path.is_file())
    if not files:
        raise AssertionError(f"未找到规则文档：{skill_dir}")
    return "\n".join(path.read_text(encoding="utf-8") for path in files)


def parse_frontmatter(skill_file: Path) -> tuple[dict[str, str], str]:
    """解析 SKILL.md 的 frontmatter 字段与正文。

    [参数] skill_file: SKILL.md 文件路径。
    [返回] tuple[dict[str, str], str]：frontmatter 键值字典与正文文本。
    最近修改时间：2026-12-15 19:30:00 新增契约测试 frontmatter 解析辅助函数。
    """
    text = skill_file.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    if not match:
        raise AssertionError("SKILL.md 缺少合法 frontmatter")
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        key, separator, value = line.partition(":")
        if separator:
            fields[key.strip()] = value.strip().strip("'")
    return fields, match.group(2)


class GoalBlockerSelfResolutionSkillContractTests(unittest.TestCase):
    def test_skill_frontmatter_and_sections(self) -> None:
        """校验 SKILL.md 的 frontmatter 字段、四段式描述与十个章节。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-15 19:30:00 新增规则契约测试。
        """
        skill_file = SKILL_DIR / "SKILL.md"
        self.assertTrue(skill_file.exists())
        fields, body = parse_frontmatter(skill_file)
        self.assertEqual(set(fields), {"name", "description"})
        self.assertEqual("goal-blocker-self-resolution-rules", fields["name"])
        description = fields["description"]
        for marker in ("【适用】", "【边界】", "【不负责】", "【触发】"):
            self.assertIn(marker, description)
        self.assertNotIn("<", description)
        self.assertNotIn(">", description)
        self.assertLessEqual(len(description), 1024)
        self.assertIn("# Goal 模式阻塞自解决", body)
        sections = [
            "适用范围与激活条件",
            "触发条件",
            "固定处理流程",
            "自查渠道与顺序",
            "证据分类与脱敏",
            "尝试预算与控频",
            "授权边界与红线",
            "集中交接与独立步骤继续",
            "禁止事项",
            "参考文档",
        ]
        positions = [body.index(f"## {title}") for title in sections]
        self.assertEqual(positions, sorted(positions))

    def test_reference_index_and_files(self) -> None:
        """校验 references 目录四个文件存在且 INDEX.md 列出三份参考文档。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-15 19:30:00 新增规则契约测试。
        """
        references = SKILL_DIR / "references"
        index_file = references / "INDEX.md"
        self.assertTrue(index_file.exists())
        self.assertTrue(index_file.read_text(encoding="utf-8").strip())
        names = ["self-resolution-channels.md", "evidence-budget-and-handoff.md", "authorization-boundaries.md"]
        index_text = index_file.read_text(encoding="utf-8")
        for name in names:
            target = references / name
            self.assertTrue(target.exists())
            self.assertTrue(target.read_text(encoding="utf-8").strip())
            self.assertIn(name, index_text)

    def test_channels_and_environment_coverage(self) -> None:
        """校验规则语料覆盖渠道顺序、本地知识库与三个环境。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-15 19:30:00 新增规则契约测试。
        """
        corpus = load_rule_corpus()
        required = [
            "当前仓库",
            "兄弟项目",
            "MySQL",
            "Redis",
            "MongoDB",
            "local",
            "test",
            "prod",
            "北极星",
            "Apifox",
            "公司内部知识库系统",
            "D:\\谷歌云盘\\知识库",
            "60-Secrets/_SECRETS_INDEX.md",
            "GitHub",
            "其他权威来源",
            "knowledge-flow",
            "低风险",
            "倒序查询需写明原因",
        ]
        for token in required:
            self.assertIn(token, corpus)
        self.assertLess(corpus.index("当前仓库"), corpus.index("兄弟项目"))
        self.assertLess(corpus.index("兄弟项目"), corpus.index("北极星"))
        self.assertLess(corpus.index("其他权威来源"), corpus.index("MySQL、Redis、MongoDB 的 local、test、prod 只读查询"))

    def test_evidence_budget_and_failure_classification(self) -> None:
        """校验规则语料覆盖三态证据、失败类型与六项预算阈值。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-15 19:30:00 新增规则契约测试。
        """
        corpus = load_rule_corpus()
        required = [
            "FOUND",
            "NOT_FOUND_CONFIRMED",
            "UNVERIFIED",
            "连接失败",
            "无权限",
            "超时",
            "登录",
            "验证码",
            "每渠道最多 2 次尝试",
            "单问题最多 10 次尝试",
            "总时间预算 5 分钟",
            "每个环境每个问题最多 2 条只读查询",
            "单次返回不超过 100 行",
            "单次查询超时 15 秒",
            "不得把 UNVERIFIED 写成 NOT_FOUND_CONFIRMED",
        ]
        for token in required:
            self.assertIn(token, corpus)

    def test_handoff_independent_steps_and_red_lines(self) -> None:
        """校验规则语料覆盖交接、独立步骤、激活条件与红线。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-15 19:30:00 新增规则契约测试。
        """
        corpus = load_rule_corpus()
        required = [
            "先自查后阻断",
            "集中交接",
            "恢复重入点",
            "独立步骤",
            "/goal",
            "active",
            "agent 自行创建",
            "WRT-*",
            "会话级跨项目写入授权",
            "MySQL 写操作默认允许 local、apifox、tmp",
            "当前轮显式授权",
            "只读身份",
            "事前已有用户明确授权或已登记的范围限定只读授权",
            "发现凭据本身不构成使用许可",
            "未授权目标",
            "不得自行扩大授权",
            "不得将其他项目配置中的凭据用于写操作、范围外访问或回显",
            "验证码",
            "权限审批",
            "破坏性",
            "付费",
            "不可逆",
            "凭据原值",
            "不回显",
        ]
        for token in required:
            self.assertIn(token, corpus)

    def test_unauthorized_target_and_found_credentials_are_not_permitted(self) -> None:
        """校验未授权目标与发现凭据不构成使用许可且走集中交接。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-15 19:30:00 新增规则契约测试。
        """
        corpus = load_rule_corpus()
        for token in (
            "事前已有用户明确授权或已登记的范围限定只读授权",
            "发现凭据本身不构成使用许可",
            "未授权目标只能记为 UNVERIFIED",
            "不得自行扩大授权",
            "未授权目标不得自行建立连接",
        ):
            self.assertIn(token, corpus)
        self.assertIn("未授权目标只能记为 UNVERIFIED 并纳入集中交接", corpus)

    def test_evidence_redaction_and_no_fabrication(self) -> None:
        """校验证据字段、脱敏引用方式与不伪造要求。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-15 19:30:00 新增规则契约测试。
        """
        corpus = load_rule_corpus()
        for token in (
            "证据字段",
            "阻塞项 ID",
            "数据需求",
            "已查渠道",
            "查询摘要",
            "证据分类",
            "尝试与预算",
            "最小补充项",
            "恢复重入点",
            "不伪造",
            "<见 60-Secrets/文件名>",
        ):
            self.assertIn(token, corpus)

    def test_blocker_stop_requires_visible_explanation_and_options(self) -> None:
        """校验阻塞停止前必须输出用户可见说明与后续方案。

        [参数] 无。
        [返回] 无。
        最近修改时间：2026-12-30 16:30:00 新增阻塞停止用户可见收口契约断言。
        """
        corpus = load_rule_corpus()
        for token in (
            "面向用户的回复",
            "禁止只调用工具",
            "阻塞点",
            "根因",
            "最小事项",
            "后续方案",
            "推荐项",
            "A/B 选项",
            "恢复重入点",
            "根因未确认",
        ):
            self.assertIn(token, corpus)


if __name__ == "__main__":
    unittest.main()
