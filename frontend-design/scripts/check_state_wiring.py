#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""[用途] 组件状态接线的静态守卫，两类判据（只针对本仓库可写层，上游冻结文件不参与）：
       ① `loading` 声明了却看不到 —— 模板里只剩 `:loading="loading"` 这类透传绑定，
          组件自身没有任何加载分支；调用方给了 loading 却看不到变化，等同死参数。
       ② 字号脱离标度 —— 模板内联或组件样式里出现 10–15px 的裸字号，
          绕开 --fs-caption/sm/body/lg/title 五档，字号档位切换时不会跟着变。
[边界] 只判静态可见性，不判加载态的形状是否合适（骨架 / 转圈 / 遮罩由各组件自定）。
       上游逐字节冻结的 61 个组件不纳入：改它们会破坏还原度基线，缺陷只能报不能修。
[用法] python scripts/check_state_wiring.py
       python scripts/check_state_wiring.py --selftest
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import component_root  # noqa: E402

# 组件目录相对组件库根的落点。
COMPONENTS_RELATIVE = Path("src") / "components"

# 缺省自带组件库可写层的规模基线：扫到的组件少于此值说明目录或基线读取异常。
STATE_WIRING_MIN_COMPONENTS = 80

# 冻结基线相对本 skill 根的落点：基线描述的是本 skill 的上游还原度，不随外部组件根改变。
BASELINE_RELATIVE = Path("references") / "component-library-baseline.json"

PROPS_RE = re.compile(r"defineProps<\{([\s\S]*?)\}>")
TEMPLATE_RE = re.compile(r"<template\b([\s\S]*)</template>")
STYLE_RE = re.compile(r"<style\b[^>]*>([\s\S]*?)</style>")
PASS_THROUGH_RE = re.compile(r':loading="[^"]*"')
INLINE_STYLE_RE = re.compile(r'style="([^"]*)"')
FONT_PX_RE = re.compile(r"font-size:\s*([\d.]+)px")
# 标度覆盖区间：五档令牌只接住 10–15px，16px 以上是标题/读数区，按设计不进标度
SCALE_LOW, SCALE_HIGH = 10.0, 15.99


def frozen_names(baseline: Path) -> set[str]:
    """[参数] 无 [返回] 上游逐字节冻结的组件文件名集合；基线缺失时返回空集并让守卫照常扫全量。

    最近修改时间: 2026-12-10 03:05:00 新增，状态可见性静态守卫
    """
    if not baseline.exists():
        return set()
    data = json.loads(baseline.read_text(encoding="utf-8"))
    return {p.split("/")[-1] for p in data.get("files", []) if p.endswith(".vue")}


def declared_props(script: str) -> set[str]:
    """[参数] 脚本区文本 [返回] defineProps 泛型里声明的 prop 名集合。

    最近修改时间: 2026-12-10 03:05:00 新增，状态可见性静态守卫
    """
    m = PROPS_RE.search(script)
    if not m:
        return set()
    return set(re.findall(r"(\w+)\??\s*:", m.group(1)))


def strip_comments(text: str) -> str:
    """[参数] CSS / 模板片段 [返回] 去掉块注释与行注释后的文本。

    注释里常写「原来是 font-size: 12px」这类修复说明，若不剥离会被当成真实声明，
    报出并不存在的裸字号。

    最近修改时间: 2026-12-10 03:05:00 新增，状态可见性静态守卫
    """
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"^\s*//.*$", "", text, flags=re.M)


def off_scale_font(text: str) -> list[str]:
    """[参数] 模板或样式文本 [返回] 落在标度区间的裸字号写法（去重后按出现顺序）。

    最近修改时间: 2026-12-10 03:05:00 新增，状态可见性静态守卫
    """
    hits: list[str] = []
    for raw in FONT_PX_RE.findall(strip_comments(text)):
        try:
            size = float(raw)
        except ValueError:
            continue
        if SCALE_LOW <= size <= SCALE_HIGH:
            hits.append(f"font-size: {raw}px")
    return hits


def audit_source(label: str, raw: str) -> list[str]:
    """[参数] label 报告用文件名, raw 整个 SFC 文本 [返回] 状态接线缺陷清单。

    最近修改时间: 2026-12-10 03:05:00 新增，状态可见性静态守卫
    """
    findings: list[str] = []
    script_m = re.search(r"<script\b([\s\S]*?)</script>", raw)
    script = script_m.group(1) if script_m else ""
    tpl_m = TEMPLATE_RE.search(raw)
    template = tpl_m.group(1) if tpl_m else ""

    # ---- ① loading 只有透传、没有自身加载分支 ----
    if "loading" in declared_props(script):
        visible = PASS_THROUGH_RE.sub("", template)
        if "loading" not in visible:
            findings.append(f"LOADING_NO_UI   {label} :: 声明了 loading，但模板只剩透传绑定，组件自身无加载态")

    # ---- ② 裸字号脱离五档标度 ----
    for attr in INLINE_STYLE_RE.findall(template):
        for hit in off_scale_font(attr):
            findings.append(f"RAW_FONT_INLINE {label} :: 模板内联 {hit}，应改用 --fs-* 令牌或语义类")
    for block in STYLE_RE.findall(raw):
        for hit in off_scale_font(block):
            findings.append(f"RAW_FONT_STYLE  {label} :: 样式块 {hit}，应改用 --fs-* 令牌")

    return findings


# ---- 阳性 / 阴性对照 --------------------------------------------------------
# 必须报 2 项：只有透传的 loading、内联 13px 字号。
SELFTEST_BAD = '''<script setup lang="ts">
const props = withDefaults(defineProps<{ loading?: boolean; label?: string }>(), { loading: false })
</script>
<template>
  <button :loading="loading"><span style="font-size: 13px">{{ label }}</span></button>
</template>
'''

# 必须报 1 项：样式块里 12px 落在标度内。
SELFTEST_BAD_STYLE = '''<script setup lang="ts">
const props = defineProps<{ loading?: boolean }>()
</script>
<template>
  <div v-if="loading" class="skel" />
  <div v-else class="body">x</div>
</template>
<style scoped>
.skel { height: 8px; }
.body { font-size: 12px; }
</style>
'''

# 必须零误报：有自身加载分支、字号走令牌、16px 以上不进标度、注释里的旧字号不算声明。
SELFTEST_GOOD = '''<script setup lang="ts">
const props = defineProps<{ loading?: boolean }>()
</script>
<template>
  <div v-if="loading" class="skel" />
  <div v-else class="body" style="font-size: var(--fs-body)">x</div>
</template>
<style scoped>
/* 修复说明：原来是 font-size: 12px，现改走令牌 */
.body { font-size: var(--fs-body); }
.title { font-size: 22px; }
</style>
'''


def selftest() -> int:
    """[参数] 无 [返回] 0 表示判据自证通过。

    最近修改时间: 2026-12-10 03:05:00 新增，状态可见性静态守卫的阴性对照
    """
    bad = audit_source("bad.vue", SELFTEST_BAD)
    bad_style = audit_source("bad-style.vue", SELFTEST_BAD_STYLE)
    good = audit_source("good.vue", SELFTEST_GOOD)
    fails: list[str] = []

    if not any(line.startswith("LOADING_NO_UI") for line in bad):
        fails.append("阳性对照：只有透传绑定的 loading 未被告警")
    if not any(line.startswith("RAW_FONT_INLINE") for line in bad):
        fails.append("阳性对照：模板内联 13px 未被告警")
    if not any(line.startswith("RAW_FONT_STYLE") for line in bad_style):
        fails.append("阳性对照：样式块 12px 未被告警")
    if good:
        fails.append(f"阴性对照误报：{good}")

    if fails:
        print("STATE_WIRING_SELFTEST: FAIL")
        for item in fails:
            print("  - " + item)
        return 1
    print("STATE_WIRING_SELFTEST: PASS（透传 loading / 内联 13px / 样式块 12px 各报 1 项；令牌字号与 22px 标题零误报）")
    return 0


def main(argv: list[str]) -> int:
    """[参数] argv 命令行参数 [返回] 0 表示可写层全绿，1 表示存在缺陷或扫描范围异常。

    最近修改时间: 2026-12-10 03:05:00 新增，状态可见性静态守卫
    """
    if "--selftest" in argv:
        return selftest()

    library, reason, is_default_root = component_root.parse_component_root(argv)
    if library is None:
        print(f"STATE_WIRING: FAIL（{reason}）")
        return 2
    baseline = Path(__file__).resolve().parent.parent / BASELINE_RELATIVE
    root = library / COMPONENTS_RELATIVE
    frozen = frozen_names(baseline)
    files = [p for p in sorted(root.rglob("*.vue")) if p.name not in frozen]
    minimum = component_root.minimum_component_count(is_default_root, STATE_WIRING_MIN_COMPONENTS)
    if len(files) < minimum:
        print(f"STATE_WIRING: FAIL（可写层只扫到 {len(files)} 个组件，目录或基线读取异常）")
        return 1

    findings: list[str] = []
    for path in files:
        rel = path.relative_to(root.parent)
        findings.extend(audit_source(str(rel), path.read_text(encoding="utf-8")))

    if findings:
        print(f"STATE_WIRING: FAIL（{len(findings)} 项）")
        for line in findings:
            print("  " + line)
        return 1

    print(f"STATE_WIRING: PASS（可写层 {len(files)} 个组件；loading 均有自身加载态，字号全走五档令牌）")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
