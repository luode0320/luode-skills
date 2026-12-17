#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""[用途] 动效语言守卫：禁止新增浏览器默认 ease，并确认冻结层的默认 ease 都被覆盖块接住。
       三条判据：
       ① 可写层（components/extend、components/workspace）的 transition 必须用具名曲线；
       ② 冻结层（src/styles/*.css）的默认 ease 段必须被 build_motion_overrides 的派生块覆盖；
       ③ 全 src 的 keyframes animation 若带默认 ease / 未声明缓动，必须有对应的
          animation-timing-function 覆盖，或本身就是 linear / --ease-*。
[边界] 只判缓动，不判时长与曲线选择是否合适——那要靠慢放人眼验收。
[用法] python -X utf8 -B frontend-design/scripts/check_motion_language.py
       python -X utf8 -B frontend-design/scripts/check_motion_language.py --selftest
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motion_language as ml  # noqa: E402
import build_motion_overrides as bmo  # noqa: E402
import component_root  # noqa: E402

# 组件库 src 目录相对组件库根的落点。
SRC_RELATIVE = Path("src")

# 可写层相对组件库根的落点：只这两层允许改写。
WRITABLE = ("src/components/extend", "src/components/workspace")

ANIMATION_RE = re.compile(r"(animation\s*:\s*)([^;}]+)(;?)")
NONE_VALUE = re.compile(r"^\s*none\s*$", re.I)


def style_blocks(path: Path) -> list[str]:
    """[参数] path：待读取的 .vue 或 .css 文件路径。

    [返回] list[str]：.vue 的 <style> 内容；.css 返回全文。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".css":
        return [text]
    return [m.group(1) for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", text, re.S)]


def audit_transitions(label: str, css: str) -> list[str]:
    """[参数] label：来源标签；css：待审样式文本。

    [返回] list[str]：仍是默认 ease 的过渡段清单。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    out: list[str] = []
    for m in ml.TRANSITION_RE.finditer(css):
        for part in ml.split_parts(m.group(2)):
            prop, _dur, timing = ml.parse_part(part)
            if ml.needs_rewrite(timing):
                out.append(f"DEFAULT_EASE     {label} :: {prop} 用 {timing or '缺省 ease'}")
    return out


def covered_selectors(src: Path) -> set[str]:
    """收集动效覆盖块已接住的选择器集合。

    [参数] src：组件库 src 目录路径（样式层位于其 styles 子目录）。
    [返回] set[str]：覆盖层中已用具名缓动接住的选择器集合。
    最近修改时间：2026-12-17 07:55:00；改按目标组件根的覆盖层实际内容取集合，并修正目录层级。
    """
    overrides = src / "styles" / "overrides.css"
    # 1. 覆盖层缺失时没有可豁免的选择器，按空集合继续判。
    if not overrides.exists():
        return set()
    text = ml.strip_comments(overrides.read_text(encoding="utf-8"))
    covered: set[str] = set()
    for _ctx, selector, body in bmo.parse_rules(text):
        # 2. 覆盖块接住缓动有两种合法写法：整条 transition 带上具名缓动，
        #    或单列 transition-timing-function 覆盖既有 transition 的缓动实参；
        #    只要声明体里带具名缓动且提到 transition 就算接住。
        if "var(--ease-" not in body or "transition" not in body:
            continue
        covered.update(s.strip() for s in selector.split(","))
    return covered


def animated_overrides(src: Path) -> set[str]:
    """收集 overrides.css 里已经手写 animation-timing-function 的选择器集合。

    [参数] src：组件库根目录路径。
    [返回] set[str]：已经手写 animation-timing-function 的选择器集合；覆盖层缺失时返回空集合。
    最近修改时间：2026-12-17 07:10:00；覆盖层文件缺失时不再抛未捕获异常，改为返回空集合。
    """
    overrides = src / "styles" / "overrides.css"
    # 1. 外部组件根可能没有覆盖层文件；此时没有可豁免的选择器，按空集合继续判。
    if not overrides.exists():
        return set()
    text = ml.strip_comments(overrides.read_text(encoding="utf-8"))
    found: set[str] = set()
    for ctx, selector, body in bmo.parse_rules(text):
        if "animation-timing-function" in body:
            found.update(s.strip() for s in selector.split(","))
    return found


def audit_animations(label: str, css: str, whitelisted: set[str]) -> list[str]:
    """[参数] label：来源标签；css：待审样式文本；whitelisted：已有覆盖的选择器集合。

    [返回] list[str]：缺缓动的动画清单。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    out: list[str] = []
    for m in ANIMATION_RE.finditer(css):
        value = m.group(2).strip()
        if NONE_VALUE.match(value):
            continue
        if "var(--ease-" in value or re.search(r"\blinear\b", value):
            continue
        timing = next((t for t in value.split() if t in ml.EASE_FAMILY), None)
        # 取该音符所在的规则选择器：从上一个 `}` 之后切到本条规则的 `{` 之前。
        # 没有前置 `}` 时要从 0 开始，从 1 开始会把选择器首字符吃掉（自证抓到过）。
        start = css.rfind("{", 0, m.start())
        if start == -1:
            start = 0
        head_start = css.rfind("}", 0, start)
        selector = " ".join(css[head_start + 1:start].split())
        names = {s.strip() for s in selector.split(",")}
        if names & whitelisted:
            continue
        out.append(f"ANIM_NO_CURVE    {label} :: {selector[:48]} 用 {timing or '缺省 ease'}")
    return out


def selftest() -> int:
    """判据自证：阳性与阴性对照必须命中预期。

    [参数] 无。
    [返回] int：0 表示判据自证通过，1 表示阳性或阴性对照不符。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    fails: list[str] = []
    bad_t = ".a { transition: color .2s ease; }\n.b { transition: opacity .2s; }"
    got = audit_transitions("t.css", ml.strip_comments(bad_t))
    if len(got) != 2:
        fails.append(f"可写层判据漏报：{got}")

    good_t = ".a { transition: color var(--ease-reveal) .2s; }\n.b { transition: width .3s linear; }"
    if audit_transitions("t.css", ml.strip_comments(good_t)):
        fails.append("可写层判据误报已具名曲线的规则")

    bad_a = ".spin { animation: spin .7s linear infinite; }\n.fade { animation: fade-in .2s ease both; }"
    got_a = audit_animations("a.css", ml.strip_comments(bad_a), set())
    if len(got_a) != 1 or "fade" not in got_a[0]:
        fails.append(f"动画判据不符：{got_a}")
    if audit_animations("a.css", ml.strip_comments(".x { animation: none; }"), set()):
        fails.append("animation: none 被误报")
    if audit_animations("a.css", ml.strip_comments(".fade { animation: fade-in .2s ease both; }"), {".fade"}):
        fails.append("已有覆盖的动画仍被误报")

    if fails:
        print("MOTION_LANGUAGE_SELFTEST: FAIL")
        for f in fails:
            print("  - " + f)
        return 1
    print("MOTION_LANGUAGE_SELFTEST: PASS（默认 ease 与缺省缓动必报、具名曲线与 linear 放行、animation:none 与已覆盖动画不误报）")
    return 0


def main(argv: list[str]) -> int:
    """CLI 入口：按三条判据检查动效语言是否合规。

    [参数] argv：命令行参数列表；含 --selftest 时只跑自证。
    [返回] int：0 全部合规，1 存在违规，2 组件库根解析失败。
    最近修改时间：2026-12-17 01:30:00；补齐函数头元信息。
    """
    if "--selftest" in argv:
        return selftest()

    library, reason, is_default_root = component_root.parse_component_root(argv)
    if library is None:
        print(f"MOTION_LANGUAGE: FAIL（{reason}）")
        return 2
    lib = library
    src = lib / SRC_RELATIVE

    findings: list[str] = []

    # ① 可写层：不允许默认 ease
    for rel in WRITABLE:
        for path in sorted((lib / rel).glob("*.vue")):
            for css in style_blocks(path):
                findings.extend(audit_transitions(f"{rel}/{path.name}", ml.strip_comments(css)))

    # ② 冻结层：默认 ease 必须被派生块接住
    covered = covered_selectors(src)
    frozen_default_ease = 0
    for name in bmo.SOURCE_FILES:
        path = src / "styles" / name
        if not path.exists():
            continue
        css = ml.strip_comments(path.read_text(encoding="utf-8"))
        for ctx, selector, body in bmo.parse_rules(css):
            if not bmo.timings_for(selector, body):
                continue
            frozen_default_ease += 1
            if selector.strip() not in covered:
                findings.append(f"UNCOVERED        src/styles/{name} :: {selector[:48]} 未被覆盖块接住")
        _ = ctx

    # ③ 动画：默认 ease 必须有覆盖
    whitelisted = animated_overrides(src)
    for path in sorted(src.rglob("*")):
        if path.suffix not in (".vue", ".css") or path.name == "overrides.css":
            continue
        label = str(path.relative_to(lib)).replace("\\", "/")
        for css in style_blocks(path):
            findings.extend(audit_animations(label, ml.strip_comments(css), whitelisted))

    if not findings:
        print(
            f"MOTION_LANGUAGE: PASS（可写层 {len(WRITABLE)} 个目录零默认 ease；"
            f"冻结层 {frozen_default_ease} 条默认缓动规则全部被覆盖块接住；动画均有具名曲线或覆盖）"
        )
        return 0

    print(f"MOTION_LANGUAGE: FAIL（{len(findings)} 项）")
    for line in findings:
        print("  " + line)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
