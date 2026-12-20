# -*- coding: utf-8 -*-
"""大章下沉与 references 索引守卫。

本轮把 8 个超过 4 KB 的二级章节从 SKILL.md 正文搬进同 skill 的 references/
正文只留触发条件、要点与一句路由。搬走之后有三个地方会静默出错：

1. 细则原文没进 references，规则语义随正文一起丢失；
2. 正文没留路由句，命中 skill 后读不到细则；
3. references/INDEX.md 没登记新文件，或登记了磁盘上不存在的路径。

三个问题都不会让任何命令报错，只有断言能拦住，因此这里把「原文关键词在 reference 里」、
「正文保留路由句」「INDEX 与磁盘一一对应」写成可执行断言。
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "test" / "skill-body-slim" / "cases.json"

# 需要索引守卫的 references 目录：先前列出的 3 个，加上 2026-12-20 补齐索引的 12 个 skill。
INDEXED_SKILLS = (
    "artifact-storage-rules",
    "bug-rules",
    "code-change-finalization-gate-rules",
    "context-recovery-rules",
    "delivery-rules",
    "github-release-rules",
    "hook-framework-rules",
    "imagegen",
    "ops-rules",
    "planning-rules",
    "pua",
    "rea",
    "requirement-rules",
    "ssh-server-ops-rules",
    "testing-rules",
)

# 本轮新增 reference 的 skill 中，需要索引登记的其余目录。
REFERENCED_SKILLS = (
    "frontend-design",
    "package-structure-rules",
    "pptx",
    "wecom-unified",
    "windows-encoding-rules",
)

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})([\w-]*)\s*$")
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def load_cases() -> list[dict]:
    """读取大章下沉样本清单。

    [参数] 无。
    [返回] list[dict]：cases.json 中的样本条目。
    最近修改时间：2026-12-15 03:18:00；补齐迁移测试函数头元信息。
    """
    return json.loads(CASES.read_text(encoding="utf-8"))


def section_of(lines: list[str], title: str) -> list[str] | None:
    """返回以 H2 标题为界的那一段正文，不含标题行本身。

    [参数] lines: SKILL.md 按行切分后的文本；title: 目标二级标题。
    [返回] list[str] | None：目标章节正文行；标题缺失时返回 None。
    最近修改时间：2026-12-15 03:18:00；补齐迁移测试函数头元信息。
    """
    heads: list[tuple[int, int, str]] = []
    inside = False
    marker = ""
    for index, line in enumerate(lines):
        fence = FENCE_RE.match(line)
        if fence:
            char = fence.group(1)[0]
            if not inside:
                inside = True
                marker = char
            elif char == marker:
                inside = False
                marker = ""
            continue
        if inside:
            continue
        matched = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if matched:
            heads.append((index, len(matched.group(1)), matched.group(2)))
    for position, (index, level, text) in enumerate(heads):
        if level != 2 or text.strip() != title:
            continue
        end = len(lines)
        for next_index, next_level, _ in heads[position + 1 :]:
            if next_level <= 2:
                end = next_index
                break
        return lines[index + 1 : end]
    return None


class DownstreamReferenceTest(unittest.TestCase):
    """每条下沉动作三个断言。"""

    @classmethod
    def setUpClass(cls) -> None:
        """加载大章下沉样本清单。

        [参数] cls: 测试类自身。
        [返回] None：无返回值。
        最近修改时间：2026-12-15 03:18:00；补齐迁移测试函数头元信息。
        """
        cls.cases = load_cases()

    def test_case_count_matches_baseline(self) -> None:
        """验证样本条数与基线一致。

        最近修改时间：2026-12-15 03:18:00；补齐迁移测试函数头元信息。
        """
        self.assertEqual(len(self.cases), 8)

    def test_reference_holds_original_detail(self) -> None:
        """细则原文进了 reference，原章节关键词可找到。

        最近修改时间：2026-12-15 03:18:00；补齐迁移测试函数头元信息。
        """
        for case in self.cases:
            with self.subTest(case=case["key"]):
                path = ROOT.joinpath(case["skill"], *case["ref"].split("/"))
                self.assertTrue(path.exists(), f"缺少 reference：{path}")
                self.assertIn(case["keyword"], path.read_text(encoding="utf-8"))

    def test_body_keeps_route_to_reference(self) -> None:
        """正文保留指向该 reference 的路由句，且章节标题仍在。

        最近修改时间：2026-12-15 03:18:00；补齐迁移测试函数头元信息。
        """
        for case in self.cases:
            with self.subTest(case=case["key"]):
                skill_path = ROOT / case["skill"] / "SKILL.md"
                lines = skill_path.read_text(encoding="utf-8").split("\n")
                section = section_of(lines, case["h2"])
                self.assertIsNotNone(section, f"正文缺少章节：{case['h2']}")
                body = "\n".join(section)
                self.assertIn(case["ref"], body, f"正文缺少路由句：{case['ref']}")
                self.assertIn("按需读取", body)

    def test_body_section_has_trigger_and_points(self) -> None:
        """正文摘要保留触发条件与可执行要点。

        最近修改时间：2026-12-15 03:18:00；补齐迁移测试函数头元信息。
        """
        for case in self.cases:
            with self.subTest(case=case["key"]):
                skill_path = ROOT / case["skill"] / "SKILL.md"
                lines = skill_path.read_text(encoding="utf-8").split("\n")
                section = section_of(lines, case["h2"])
                self.assertIsNotNone(section)
                self.assertTrue(
                    any(line.startswith("> 触发条件") for line in section),
                    f"缺少触发条件：{case['h2']}",
                )
                # 摘要要点指路由句之前的要点；必须原样保留的三级子节（红线原文）
                # 与稳定 ID 条款不属于摘要要点，不计入三到五条的约束。
                points = []
                for line in section:
                    if line.startswith("### ") or "见 references/" in line or "按需读取" in line:
                        break
                    if line.startswith("- ") and not re.match(r"- `?RULE-", line):
                        points.append(line)
                self.assertGreaterEqual(len(points), 3, f"要点少于三条：{case['h2']}")
                self.assertLessEqual(len(points), 5, f"要点多于五条：{case['h2']}")


class ReferenceIndexTest(unittest.TestCase):
    """INDEX.md 条目与磁盘文件一一对应。"""

    def _assert_index_matches_disk(self, skill: str) -> None:
        """核对指定 skill 的 INDEX.md 与磁盘文件是否一致。

        [参数] skill: 待核对的 skill 目录名。
        [返回] None：断言通过时无返回值。
        最近修改时间：2026-12-15 03:18:00；补齐迁移测试函数头元信息。
        """
        directory = ROOT / skill / "references"
        index_path = directory / "INDEX.md"
        self.assertTrue(index_path.exists(), f"缺少索引：{index_path}")
        disk = sorted(
            path.name
            for path in directory.iterdir()
            if path.is_file() and path.name != "INDEX.md"
        )
        text = index_path.read_text(encoding="utf-8")
        registered = [name for name, _ in LINK_RE.findall(text)]
        self.assertEqual(
            sorted(registered),
            disk,
            f"{skill} 的索引条目与磁盘文件不一致",
        )
        for name in registered:
            self.assertTrue((directory / name).exists(), f"登记了不存在的文件：{name}")

    def test_target_six_directories_have_matching_index(self) -> None:
        """验证目标 skill 目录索引与磁盘一致。

        最近修改时间：2026-12-15 03:18:00；补齐迁移测试函数头元信息。
        """
        for skill in INDEXED_SKILLS:
            with self.subTest(skill=skill):
                self._assert_index_matches_disk(skill)

    def test_referenced_skills_have_matching_index(self) -> None:
        """验证其余被引用 skill 目录索引与磁盘一致。

        最近修改时间：2026-12-15 03:18:00；补齐迁移测试函数头元信息。
        """
        for skill in REFERENCED_SKILLS:
            with self.subTest(skill=skill):
                self._assert_index_matches_disk(skill)

    def test_index_declares_matching_count(self) -> None:
        """验证 INDEX.md 声明数量与磁盘一致。

        最近修改时间：2026-12-15 03:18:00；补齐迁移测试函数头元信息。
        """
        for skill in INDEXED_SKILLS + REFERENCED_SKILLS:
            with self.subTest(skill=skill):
                directory = ROOT / skill / "references"
                text = (directory / "INDEX.md").read_text(encoding="utf-8")
                count = len(
                    [
                        path
                        for path in directory.iterdir()
                        if path.is_file() and path.name != "INDEX.md"
                    ]
                )
                self.assertIn(f"全部 {count} 个 references", text)


if __name__ == "__main__":
    unittest.main()
