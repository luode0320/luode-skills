"""全仓 Markdown 链接与锚点可达性守卫。

2026-12-17 的断链修复与字典体系下线都暴露出同一个缺口：仓库里没有任何常驻机制
能在文档改动落地后回答「这些链接还指得到东西吗」。此前每轮只能临时写脚本扫描，
扫描器放在系统临时目录里、用完即弃，既进不了回归，也留不下证据。

本守卫把扫描固化成回归用例，判据与当轮一次性扫描脚本一致：

1. 目标文件必须存在——链接指向不存在的路径即判失败；
2. 跨文件锚点必须命中目标文档的真实标题；
3. 页内片段锚点必须命中本页真实标题。

模板占位符与示例文档中的假链接不属于断链，但必须逐条登记在白名单常量中：
新增一条白名单必须同时给出理由，避免白名单退化成「什么都放过」的兜底口。
白名单是双向断言：登记的链接必须仍然缺失，被移除的链接也必须同步删掉登记项，
否则文件演进后守卫会以「白名单登记已变化」报警，与真实断链无法区分。
"""

from __future__ import annotations

import os
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
# 扫描时跳过的目录：版本控制与构建产物、宿主运行时目录、缓存目录。
SKIPPED_DIRECTORIES = frozenset(
    {
        ".git",
        # .system 是宿主运行时资产目录：.gitignore 排除其大部分内容，仅个别文件被强制跟踪，
        # 目录内的 reference 链接指向宿主本地安装的资产，仓库内不保证存在，跳过以免产生假断链。
        ".system",
        ".workbuddy",
        "__pycache__",
        "build",
        "dist",
        "node_modules",
        "venv",
        ".venv",
    }
)
# 临时目录前缀：会话期间落地的辅助脚本目录不属于仓库资产。
TEMPORARY_DIRECTORY_PREFIX = ".legacy-primary-runtime-"
# 目标文件缺失但按约定不是断链的链接：(来源相对路径, 链接目标, 登记理由)。
EXPECTED_NON_BROKEN_LINKS = (
    (
        "delivery-rules/references/document-handoff-contract.md",
        "../data/images/<document-stem>.login-state-v1.png",
        "图片资产模板占位符，示例文件名",
    ),
    (
        "imagegen/references/error-casebook.md",
        "data:image/jpeg;base64,<...>",
        "Base64 数据 URI 写法示例，非仓库内路径",
    ),
    (
        "imagegen/references/imagegen-workflow.md",
        "data:image/jpeg;base64,...",
        "Base64 数据 URI 写法示例，非仓库内路径",
    ),
    (
        "planning-rules/references/implementation-overview-template.md",
        "../data/images/<document-stem>.login-state-v1.png",
        "图片资产模板占位符，示例文件名",
    ),
    (
        "pua/references/CASE_STUDIES.md",
        "references/xxx",
        "案例文档中的示例路径，用于演示引用写法",
    ),
    (
        "requirement-rules/references/requirement-structure-template.md",
        "../data/images/YYYY-MM-DD_HHmmss_<需求中文简介标题>.login-state-v1.png",
        "图片资产模板占位符，示例文件名",
    ),
    (
        "wecom-unified/references/wecomcli-smartpage-edit.md",
        "<图片URL>",
        "命令示例中的图片占位参数，非仓库内路径",
    ),
    (
        "wecom-unified/references/wecomcli-smartpage-edit.md",
        "<URL>",
        "命令示例中的链接占位参数，非仓库内路径",
    ),
    (
        "wecom-unified/references/wecomcli-smartpage-edit.md",
        "...",
        "命令示例中的省略号参数，非仓库内路径",
    ),
    (
        "wecom-unified/references/wecomcli-smartsheet.md",
        "doc_url",
        "命令示例中的参数占位符，非仓库内路径",
    ),
)
# 页内锚点不存在但按约定不是断链的链接：(来源相对路径, 锚点, 登记理由)。
EXPECTED_NON_BROKEN_ANCHORS = (
    (
        "pua/references/CASE_STUDIES.md",
        "#安全约束",
        "案例文档刻意演示的失效锚点反例",
    ),
    (
        "pua/references/CASE_STUDIES.md",
        "#appendix-a",
        "案例文档刻意演示的失效锚点反例",
    ),
)
# 行内链接：图片语法或普通链接语法，目标中不含空格。
INLINE_LINK_PATTERN = re.compile(r'(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)')
# 引用式链接定义：[标识]: 目标
REFERENCE_DEFINITION_PATTERN = re.compile(r"^\[([^\]]+)\]:\s*(\S+)")
# 引用式链接使用：[文本][标识] 或 [文本][]
REFERENCE_USAGE_PATTERN = re.compile(r"\[([^\]]*)\]\[([^\]]*)\]")
# 代码围栏起始行：围栏内的链接写法只是示例，不参与可达性判定。
FENCE_PATTERN = re.compile(r"^[ \t]*```")
# 外部协议前缀：这类链接不解析本地可达性。
EXTERNAL_SCHEMES = ("http://", "https://", "mailto:", "tel:", "ftp://")


def slugify(title: str) -> str:
    """把标题文本规整为 Markdown 锚点形态。

    [参数] title: 标题原文。
    [返回] str：小写、空格转连字符、去除标点后的锚点文本。
    最近修改时间：2026-12-17 18:30:00；固定锚点归一化口径，供标题与链接两侧共用。
    """
    # 1. 先做空白归一，再剔除标点，顺序与 Markdown 渲染器一致。
    normalized = title.strip().lower()
    normalized = re.sub(r"[\s\u3000]+", "-", normalized)
    normalized = re.sub(r"[^\w\u4e00-\u9fff-]", "", normalized)
    return normalized.strip("-")


def collect_anchors(text: str) -> set[str]:
    """收集文档中真实存在的锚点集合。

    [参数] text: 文档全文。
    [返回] set[str]：小写锚点集合，含显式 id、a[name] 与各级标题。
    最近修改时间：2026-12-17 18:30:00；固定锚点来源口径，覆盖显式与隐式两类。
    """
    anchors: set[str] = set()
    for pattern in (r'id="([^"]+)"', r'<a\s+name="([^"]+)"'):
        anchors.update(match.group(1).lower() for match in re.finditer(pattern, text))
    # 1. 标题只在代码围栏外参与锚点计算。
    inside_fence = False
    for line in text.splitlines():
        if FENCE_PATTERN.match(line):
            inside_fence = not inside_fence
            continue
        if inside_fence:
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            anchors.add(slugify(heading.group(2)))
    return anchors


def collect_reference_definitions(text: str) -> dict[str, str]:
    """收集文档中的引用式链接定义。

    [参数] text: 文档全文。
    [返回] dict[str, str]：小写标识到链接目标的映射。
    最近修改时间：2026-12-17 18:30:00；固定引用式定义口径，支撑引用式链接解析。
    """
    definitions: dict[str, str] = {}
    inside_fence = False
    for line in text.splitlines():
        if FENCE_PATTERN.match(line):
            inside_fence = not inside_fence
            continue
        if inside_fence:
            continue
        definition = REFERENCE_DEFINITION_PATTERN.match(line.strip())
        if definition:
            definitions[definition.group(1).strip().lower()] = definition.group(2).strip()
    return definitions


def markdown_files() -> list[Path]:
    """枚举仓库内参与扫描的 Markdown 文件。

    [参数] 无。
    [返回] list[Path]：按路径排序的 Markdown 文件列表。
    最近修改时间：2026-12-20 17:20:00；改为进入被跳过目录前剪枝的 os.walk，避免全量遍历 node_modules。
    """
    # 1. 用 os.walk 在进入被跳过目录前就剪枝，避免为 node_modules 等目录付出全量遍历成本。
    collected: list[Path] = []
    for current, dirs, names in os.walk(ROOT):
        dirs[:] = sorted(
            name
            for name in dirs
            if name not in SKIPPED_DIRECTORIES and not name.startswith(TEMPORARY_DIRECTORY_PREFIX)
        )
        for name in names:
            if name.endswith(".md"):
                collected.append(Path(current) / name)
    return sorted(collected)


def local_targets(text: str, definitions: dict[str, str]) -> list[str]:
    """提取文档中需要校验本地可达性的链接目标。

    [参数] text: 文档全文；definitions: 引用式链接定义表。
    [返回] list[str]：需要校验的链接目标列表。
    最近修改时间：2026-12-17 18:30:00；固定目标提取口径，同时覆盖行内式与引用式写法。
    """
    targets: list[str] = []
    inside_fence = False
    for line in text.splitlines():
        if FENCE_PATTERN.match(line):
            inside_fence = not inside_fence
            continue
        if inside_fence:
            continue
        for match in INLINE_LINK_PATTERN.finditer(line):
            targets.append(match.group(3))
        for match in REFERENCE_USAGE_PATTERN.finditer(line):
            label = match.group(1).strip()
            identifier = match.group(2).strip()
            key = identifier.lower() if identifier else label.lower()
            if key in definitions:
                targets.append(definitions[key])
            elif label.lower() in definitions:
                targets.append(definitions[label.lower()])
    return targets


class MarkdownLinkIntegrityTest(unittest.TestCase):
    """链接组：本地链接必须指向存在的文件与真实锚点。"""

    def test_local_links_reach_existing_files(self) -> None:
        """本地链接的目标文件必须全部存在。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-17 19:20:00；移除随图片资产契约下线而失效的白名单登记。
        """
        expected = {(source, target) for source, target, _ in EXPECTED_NON_BROKEN_LINKS}
        actual: set[tuple[str, str]] = set()
        for path in markdown_files():
            relative = path.relative_to(ROOT).as_posix()
            text = path.read_text(encoding="utf-8", errors="replace")
            definitions = collect_reference_definitions(text)
            for target in local_targets(text, definitions):
                if target.startswith(EXTERNAL_SCHEMES) or target.startswith("#"):
                    continue
                file_part = target.split("#", 1)[0]
                if not file_part:
                    continue
                resolved = (path.parent / file_part).resolve()
                if not resolved.is_file():
                    actual.add((relative, target))
        self.assertEqual(actual, expected, "本地链接目标文件缺失或白名单登记已变化")

    def test_cross_file_anchors_exist(self) -> None:
        """跨文件锚点必须命中目标文档的真实标题。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-17 18:30:00；把跨文件锚点回归固化为常驻守卫。
        """
        broken: list[str] = []
        for path in markdown_files():
            relative = path.relative_to(ROOT).as_posix()
            text = path.read_text(encoding="utf-8", errors="replace")
            definitions = collect_reference_definitions(text)
            for target in local_targets(text, definitions):
                if target.startswith(EXTERNAL_SCHEMES) or "#" not in target:
                    continue
                file_part, anchor = target.split("#", 1)
                resolved = (path.parent / file_part).resolve()
                if not resolved.is_file():
                    continue
                target_anchors = collect_anchors(resolved.read_text(encoding="utf-8", errors="replace"))
                if slugify(anchor) not in target_anchors:
                    broken.append(f"{relative} -> {target}")
        self.assertEqual(broken, [], f"跨文件锚点不存在：{broken}")

    def test_page_anchors_exist(self) -> None:
        """页内片段锚点必须命中本页真实标题。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-17 18:30:00；把页内锚点回归固化为常驻守卫。
        """
        expected = {(source, anchor) for source, anchor, _ in EXPECTED_NON_BROKEN_ANCHORS}
        actual: set[tuple[str, str]] = set()
        for path in markdown_files():
            relative = path.relative_to(ROOT).as_posix()
            text = path.read_text(encoding="utf-8", errors="replace")
            for target in local_targets(text, collect_reference_definitions(text)):
                if not target.startswith("#"):
                    continue
                if slugify(target[1:]) not in collect_anchors(text):
                    actual.add((relative, target))
        self.assertEqual(actual, expected, "页内锚点不存在或白名单登记已变化")

    def test_scan_scope_is_not_empty(self) -> None:
        """扫描范围不得为空，避免路径写错后守卫静默通过。

        [参数] 无。
        [返回] None：断言失败时抛出 AssertionError。
        最近修改时间：2026-12-17 18:30:00；防止扫描范围写错导致守卫空转。
        """
        self.assertGreaterEqual(len(markdown_files()), 500, "Markdown 扫描范围异常")


if __name__ == "__main__":
    unittest.main()
