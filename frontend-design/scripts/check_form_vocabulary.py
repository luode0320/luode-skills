#!/usr/bin/env python3
"""表单词汇守卫：三块本地补齐的表单形态必须留在覆盖层，且不许长出第二层描边。

[为什么需要] 2026-11 复盘了一套后台的组件缺陷，那里暴露的问题组件库答对了三个
（单层描边、标签不塌、空态不画灰盒），真正缺的是三种真实表单形态的词汇：数量带单位、
选一个文件、危险操作要手抄确认。缺词汇的代价不是画错，而是每个业务方各写一套——
单位靠 span 硬凑、原生 file 控件裸奔、危险区拿红按钮代替确认。这些词汇补在
`overrides.css`，冻结层零改动；但补出来的东西没有任何组件引用，删掉不会有测试红，
所以必须有一道守卫盯着它还在不在。

[判据] 四组：
  ① 词汇齐备：三块形态的关键规则与关键属性都还在覆盖层里；
  ② 词汇不外溢：本地独占的类名不许出现在七个冻结样式层——那意味着有人绕开覆盖层
     直接改上游，逐字节一致会立刻破；
  ③ 单层描边不变量：外壳变体的内层 input 不许补 border / border-radius /
     box-shadow / background。冻结层已给内层 border:0，补回去就是「药丸套药丸」；
  ④ 两条基线不许倒退：`.empty` 不许回到虚线灰盒，`.page.is-contained` 必须同时
     有 max-width 与 margin-inline（缺 margin-inline 就是宽屏下贴左留一条死白）。

[边界] 只判「词汇在不在、有没有越界」，不判配色与间距取值好不好看——那要靠真机截图。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import component_root  # noqa: E402

# 样式目录相对组件库根的落点。
STYLES_RELATIVE = Path("src") / "styles"

# 覆盖层文件名：冻结层与覆盖层同目录，靠文件名区分。
OVERRIDES_FILENAME = "overrides.css"

# 本地独占词汇：只允许出现在覆盖层
LOCAL_VOCABULARY = ("is-unit", "shell-affix", "is-file", "danger-zone", "is-contained", "content-max")

# 必须存在的关键规则 → 该规则体内必须出现的属性
REQUIRED_RULES: dict[str, tuple[str, ...]] = {
    ".input-shell.is-unit": ("min-width", "gap"),
    ".shell-affix": ("flex", "font-size", "color"),
    ".input-shell.is-file": ("height", "min-height", "padding"),
    '.input-shell.is-file > input[type="file"]': ("height", "padding"),
    '.input-shell.is-file > input[type="file"]::file-selector-button': ("border", "border-radius", "background"),
    ".danger-zone": ("padding", "background", "box-shadow"),
    ".danger-zone .field": ("max-width",),
    ".page.is-contained": ("max-width", "margin-inline"),
}

# 内层控件：只提供内容与光标，描边一律归外壳
INNER_SELECTORS = (".input-shell.is-unit > input", '.input-shell.is-file > input[type="file"]')
INNER_FORBIDDEN = ("border", "border-radius", "box-shadow", "background")

RULE_RE = re.compile(r"([^{}]+)\{([^{}]*)\}")
PROP_RE = re.compile(r"(--?[a-z0-9-]+|[a-z-]+)\s*:")


def rules_of(css: str) -> dict[str, str]:
    """解析样式文本为选择器到规则体的映射。

    [参数] css: 样式文本。
    [返回] dict[str, str]：选择器 → 规则体（同选择器多次出现时后者覆盖前者）。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    out: dict[str, str] = {}
    for m in RULE_RE.finditer(strip_comments(css)):
        selector = " ".join(m.group(1).split())
        out[selector] = m.group(2)
    return out


def props_of(body: str) -> set[str]:
    """提取规则体里出现的属性名。

    [参数] body: 规则体文本。
    [返回] set[str]：该体内出现的属性名集合（去掉前导 --）。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    return {name.lstrip("-") for name in PROP_RE.findall(body)}


def strip_comments(css: str) -> str:
    """去掉样式注释，避免注释里的花括号打乱规则切分。

    [参数] css: 样式文本。
    [返回] str：去掉注释后的文本。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def check_required(rules: dict[str, str]) -> list[str]:
    """检查必需规则与属性是否齐备。

    [参数] rules: 覆盖层规则表。
    [返回] list[str]：缺失的规则或属性说明。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    problems: list[str] = []
    for selector, wanted in REQUIRED_RULES.items():
        body = rules.get(selector)
        if body is None:
            problems.append(f"MISSING_RULE     {selector}")
            continue
        have = props_of(body)
        for prop in wanted:
            if prop not in have:
                problems.append(f"MISSING_PROP     {selector} :: {prop}")
    return problems


def check_no_overflow(styles: Path, overrides: Path) -> list[str]:
    """检查本地独占词汇是否外溢到冻结样式层。

    [参数] styles: 样式目录；overrides: 覆盖层文件。
    [返回] list[str]：冻结样式层里出现本地独占词汇的位置。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    problems: list[str] = []
    for path in sorted(styles.glob("*.css")):
        if path.name == overrides.name:
            continue
        text = strip_comments(path.read_text(encoding="utf-8"))
        for word in LOCAL_VOCABULARY:
            for line_no, line in enumerate(text.splitlines(), 1):
                if word in line:
                    problems.append(f"LEAKED_LAYER     src/styles/{path.name}:{line_no} :: {word} :: {line.strip()[:60]}")
    return problems


def check_single_border(rules: dict[str, str]) -> list[str]:
    """检查内层控件是否被补上第二层描边。

    [参数] rules: 覆盖层规则表。
    [返回] list[str]：内层控件被补上描边的规则。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    problems: list[str] = []
    for selector in INNER_SELECTORS:
        body = rules.get(selector)
        if body is None:
            problems.append(f"MISSING_RULE     {selector}")
            continue
        have = props_of(body)
        for prop in INNER_FORBIDDEN:
            if prop in have:
                problems.append(f"DOUBLE_BORDER    {selector} :: 不许出现 {prop}，描边与背景归外壳")
    return problems


def check_baselines(rules: dict[str, str]) -> list[str]:
    """检查两条视觉基线是否被改回旧形态。

    [参数] rules: 覆盖层规则表。
    [返回] list[str]：两条视觉基线被改回去的说明。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    problems: list[str] = []
    empty = rules.get(".empty")
    if empty is not None:
        for word in ("dashed", "groove-bg", "groove-inset"):
            if word in empty:
                problems.append(f"GRAY_BOX         .empty 又变回灰盒子（含 {word}），空态应当是留白 + 图标")
    contained = rules.get(".page.is-contained") or ""
    if "margin-inline" in props_of(contained) and "auto" not in contained:
        problems.append("NOT_CENTERED     .page.is-contained 的 margin-inline 不是 auto，宽屏下会贴左")
    return problems


def selftest(styles: Path, overrides: Path) -> int:
    """判据自证：四组判据都能抓到对应的坏样本。

    [参数] styles: 样式目录；overrides: 覆盖层文件。
    [返回] int：0 表示四组判据全部抓到坏样本，1 表示有遗漏。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    ok = True

    broken = rules_of(overrides.read_text(encoding="utf-8"))
    broken = dict(broken)
    broken.pop(".shell-affix", None)
    if not check_required(broken):
        print("SELFTEST FAIL  删掉 .shell-affix 规则没有被抓到")
        ok = False

    broken = dict(rules_of(overrides.read_text(encoding="utf-8")))
    broken[".input-shell.is-unit > input"] += " border: 1px solid red;"
    if not check_single_border(broken):
        print("SELFTEST FAIL  给内层 input 补 border 没有被抓到")
        ok = False

    broken = dict(rules_of(overrides.read_text(encoding="utf-8")))
    broken[".empty"] = "border: 1px dashed rgba(0,0,0,.2);"
    if not check_baselines(broken):
        print("SELFTEST FAIL  .empty 改回虚线灰盒没有被抓到")
        ok = False

    if check_no_overflow(styles, overrides):
        print("SELFTEST FAIL  当前冻结层本不该有本地词汇，却报了泄漏")
        ok = False

    print("FORM_VOCABULARY_SELFTEST: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    """运行表单词汇守卫四组判据并输出结论。

    [参数] argv: 命令行参数列表，支持 --selftest 与 --component-root。
    [返回] int：0 通过，1 存在违规，2 组件根不可用。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    argv = list(argv if argv is not None else sys.argv[1:])
    library, reason, is_default_root = component_root.parse_component_root(argv)
    if library is None:
        print(f"FORM_VOCABULARY: FAIL（{reason}）")
        return 2
    styles = library / STYLES_RELATIVE
    overrides = styles / OVERRIDES_FILENAME
    if not overrides.exists():
        print(f"FORM_VOCABULARY: FAIL（找不到 {overrides}）")
        return 1

    if "--selftest" in argv:
        return selftest(styles, overrides)

    rules = rules_of(overrides.read_text(encoding="utf-8"))
    problems = (
        check_required(rules)
        + check_no_overflow(styles, overrides)
        + check_single_border(rules)
        + check_baselines(rules)
    )

    if problems:
        print(f"FORM_VOCABULARY: FAIL（{len(problems)} 处）")
        for item in problems:
            print(f"  {item}")
        return 1

    print(
        "FORM_VOCABULARY: PASS（"
        f"{len(REQUIRED_RULES)} 组词汇齐备；冻结层零泄漏；内层单层描边；空态与居中基线未倒退）"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
