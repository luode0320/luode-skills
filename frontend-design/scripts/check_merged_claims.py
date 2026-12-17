#!/usr/bin/env python3
"""Arco merged 声明守卫：核对「由已有组件配置/插槽覆盖」的每条声明在实现里真实成立。

[用途] component-parity 只验 kind 与文件存在，验不了注记里写的覆盖方式是否成立；本轮就因此
       抓出 AppShell 两条虚标（声明有默认插槽与 footer 插槽，实现里写死 router-view、两者皆无）。
       本脚本为每条 merged 登记可执行断言，清单新增 merged 却未登记断言时直接报 UNREGISTERED，
       避免「文档写着有、代码里没有」再次静默通过。
[边界] 只验注记声明的契约（props / 插槽 / 关键标识），不判断视觉与交互质量；
       断言表与清单必须双向对齐：清单有而表缺报 UNREGISTERED，表有而清单无报 STALE_CLAIM。
[用法] python check_merged_claims.py [--selftest]
[返回] 退出码 0=全部成立；1=存在未成立或未登记的声明。
最近修改时间：2026-12-10 13:40:00；新建：把 merged 注记从人工核验升级为可执行断言。
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import component_root  # noqa: E402
from component_lookup import locate

# 断言清单相对本 skill 根的落点：清单描述的是本 skill 的组件库现状，不随外部组件根改变。
PARITY_RELATIVE = Path("references") / "arco-component-parity.json"

# 断言语法：file=实现文件存在；prop:<名>=defineProps 声明该 prop；
# slot:<名>=模板渲染该插槽（default 指无 name 的默认插槽）；field:<标识>=源码出现该标识。
# 每条断言都对应清单 note 里的一句具体说法，note 改写时这里必须同步，否则等于没验。
CLAIMS: dict[str, tuple[str, tuple[str, ...]]] = {
    "AnchorLink": ("Anchor", ("prop:items",)),
    "BreadcrumbItem": ("Breadcrumb", ("prop:items",)),
    "CarouselItem": ("Carousel", ("slot:default",)),
    "ConfigProvider": ("composables/appearance.ts", ("field:export const appearance",)),
    "DescriptionsItem": ("Descriptions", ("prop:data", "field:span")),
    "Dgroup": ("Dropdown", ("prop:items", "field:divided")),
    "Doption": ("Dropdown", ("prop:items",)),
    "FormItem": ("Field", ("file",)),
    "GridItem": ("GridCol", ("file", "field:span")),
    "ImagePreviewAction": ("ImagePreview", ("field:x-preview-tools",)),
    "LayoutContent": ("AppShell", ("slot:default",)),
    "LayoutFooter": ("AppShell", ("slot:footer",)),
    "ListItem": ("DataList", ("slot:item",)),
    "ListItemMeta": ("DataList", ("slot:item",)),
    "MenuItemGroup": ("Menu", ("prop:items", "field:group")),
    "Optgroup": ("Select", ("prop:options", "field:group")),
    "Option": ("Select", ("prop:options",)),
    "SkeletonLine": ("Skeleton", ("prop:rows", "prop:type")),
    "SkeletonShape": ("Skeleton", ("prop:type", "field:'circle'")),
    "Step": ("Steps", ("prop:items",)),
    "SubMenu": ("Menu", ("prop:items", "field:children")),
    "TableColumn": ("DataTable", ("prop:columns",)),
    "Tbody": ("DataTable", ("prop:columns",)),
    "Td": ("DataTable", ("prop:columns",)),
    "Th": ("DataTable", ("prop:columns",)),
    "Thead": ("DataTable", ("prop:data",)),
    "Tr": ("DataTable", ("prop:data",)),
    "TypographyParagraph": ("Typography", ("prop:type", "field:'paragraph'")),
    "TypographyText": ("Typography", ("prop:type", "field:'text'")),
    "TypographyTitle": ("Typography", ("prop:type", "prop:heading")),
}


def read_text(path: Path) -> str:
    """[参数] path 源码路径 [返回] UTF-8 文本；文件缺失返回空串
    最近修改时间：2026-12-10 13:40:00；新建：merged 声明守卫的源码读取入口。
    """
    return path.read_text(encoding="utf-8") if path.exists() else ""


def contract_of(src: str) -> tuple[set[str], set[str]]:
    """[参数] src 组件源码 [返回] (defineProps 声明的键集合, 模板插槽名集合)
    最近修改时间：2026-12-10 13:40:00；新建：抽取 props 与具名插槽两类契约。
    """
    props: set[str] = set()
    for block in re.finditer(r"defineProps<\{(.*?)\}>", src, re.S):
        props.update(re.findall(r"^\s{2}([A-Za-z_]\w*)\??\s*:", block.group(1), re.M))
    slots = set(re.findall(r'<slot[^>]*?name="([^"]+)"', src))
    if re.search(r"<slot(?=[\s/>])(?![^>]*\bname=)", src):
        slots.add("default")
    return props, slots


def verify(claim: tuple[str, tuple[str, ...]], lib: Path) -> list[str]:
    """[参数] claim (覆盖组件, 断言列表), lib 组件库根 [返回] 未成立的断言说明列表
    最近修改时间：2026-12-10 14:05:00；断言与组件收敛为 claim 元组，保持两参数形态。
    """
    target, rules = claim
    if "file" in rules:
        return [] if locate(target, lib) else [f"{target} 实现文件不存在"]
    path = locate(target, lib)
    if path is None:
        return [f"{target} 实现文件不存在"]
    src = read_text(path)
    props, slots = contract_of(src)
    failed: list[str] = []
    for rule in rules:
        kind, _, arg = rule.partition(":")
        if kind == "prop" and arg not in props:
            failed.append(f"{target} 未声明 prop:{arg}")
        elif kind == "slot" and arg not in slots:
            failed.append(f"{target} 未渲染 slot:{arg}")
        elif kind == "field" and arg not in src:
            failed.append(f"{target} 缺少实现标识 {arg}")
    return failed


def selftest() -> int:
    """[参数] 无 [返回] 退出码；用临时组件自证正例放行、三类负例必报
    最近修改时间：2026-12-10 13:40:00；新建：临时目录自建自清，不落项目文件。
    """
    with tempfile.TemporaryDirectory() as tmp:
        lib = Path(tmp)
        target = lib / "src" / "components" / "extend" / "Fake.vue"
        target.parent.mkdir(parents=True)
        target.write_text(
            '<script setup lang="ts">\ndefineProps<{\n  alpha?: string\n}>()\n</script>\n'
            "<template><slot name=\"footer\" /><slot /></template>\n",
            encoding="utf-8",
        )
        ok = verify(("Fake", ("prop:alpha", "slot:footer", "slot:default", "field:alpha")), lib) == []
        bad_prop = verify(("Fake", ("prop:missing",)), lib) != []
        bad_slot = verify(("Fake", ("slot:missing",)), lib) != []
        bad_file = verify(("Ghost", ("prop:alpha",)), lib) != []
    if ok and bad_prop and bad_slot and bad_file:
        print("MERGED_CLAIMS_SELFTEST: PASS（正例放行；缺 prop / 缺插槽 / 缺文件三类必报）")
        return 0
    print(f"MERGED_CLAIMS_SELFTEST: FAIL（正例ok={ok} 缺prop={bad_prop} 缺插槽={bad_slot} 缺文件={bad_file}）")
    return 1


def main(argv: list[str] | None = None) -> int:
    """[参数] 无 [返回] 退出码：0 全部成立，1 存在未成立或未登记声明
    最近修改时间：2026-12-10 13:40:00；新建：读清单逐条核验并与断言表双向对账。
    """
    argv = list(argv if argv is not None else sys.argv[1:])
    if "--selftest" in argv:
        return selftest()
    library, reason, is_default_root = component_root.parse_component_root(argv)
    if library is None:
        print(f"MERGED_CLAIMS: FAIL（{reason}）")
        return 2
    parity = Path(__file__).resolve().parent.parent / PARITY_RELATIVE
    try:
        items = json.loads(parity.read_text(encoding="utf-8")).get("components") or []
    except (OSError, json.JSONDecodeError) as exc:
        print(f"MERGED_CLAIMS: FAIL（清单不可读：{exc}）")
        return 1

    merged = {i["arco"]: i for i in items if i.get("kind") == "merged"}
    unregistered = sorted(set(merged) - set(CLAIMS))
    stale = sorted(set(CLAIMS) - set(merged))
    failures: list[str] = []
    for arco, item in sorted(merged.items()):
        if arco not in CLAIMS:
            continue
        name, rules = CLAIMS[arco]
        ours = item.get("ours") or []
        if name not in ours:
            failures.append(f"{arco} 断言目标 {name} 与清单 ours={ours} 不一致")
            continue
        failures.extend(verify((name, rules), library))

    for line in unregistered:
        print(f"UNREGISTERED: {line}（清单标 merged 但未登记可执行断言）")
    for line in stale:
        print(f"STALE_CLAIM: {line}（断言表有、清单已不再是 merged）")
    for line in failures:
        print(f"CLAIM_UNPROVEN: {line}")

    if unregistered or stale or failures:
        print(
            "MERGED_CLAIMS: FAIL "
            f"（未成立 {len(failures)}，未登记 {len(unregistered)}，失效断言 {len(stale)}）"
        )
        return 1
    print(f"MERGED_CLAIMS: PASS ({len(merged)} 条 merged 声明的覆盖方式全部成立)")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
