"""业务页面的字号回归扫描：示例页之外的真实页面，按字号三档逐页量测排版。

[职责] 只承载全量流程：派生业务路由、建已登录页面、逐页跑探针、汇总命中并裁决。
  页内量测脚本与示例页健康守卫共用同一判据口径，见 demo_health_env.py。
[背景] 示例页健康守卫（check_demo_health.py）只扫 /gallery/* 示例页，
  工作台、用户管理、字典管理这类业务页面此前不在任何守卫的扫描范围内；
  而字号变大对表格与表单的影响恰恰集中在这些页面上。
[判据] 四类：横向文字裁切、纵向文字裁切、坏文本（NaN/undefined/Invalid Date/[object Object]）、
  页面横向溢出；全部取自运行时 DOM 与计算样式，不读组件源码、不比对截图。
[用法] python -X utf8 -B frontend-design/scripts/check_business_pages.py --base http://localhost:5199
       加 --font-scale large 扫其它字号档位；加 --theme dark 扫暗色主题；
       加 --channel chrome 复用系统浏览器（本机没有 playwright 自带浏览器包时必填）。
[返回] 退出码 0=全部通过；1=存在命中。输出 BUSINESS_PAGES: PASS/FAIL。
最近修改时间：2026-12-12 20:30:00；改动原因：字号 +1px 后补业务页面扫描覆盖面，
  判据口径与示例页守卫一致。
"""
import argparse
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from demo_health_env import FONT_SCALES, open_page

ROOT = Path(__file__).resolve().parents[1]

# 业务页面路由：从 mock 菜单真相源派生，不手写清单。
# mock/server.mjs 的 menus 表是业务页面的唯一来源，改菜单时这里会自动跟随。
MOCK_SOURCE = ROOT / "component-library" / "mock" / "server.mjs"

# 菜单行格式：{ id: N, parentId: N, name: '...', type: 'menu'|'dir', icon: '...', path: '/...' }
MENU_ROW_RE = re.compile(
    r"\{ id: (\d+), parentId: (\d+), name: '([^']*)', type: '(\w+)', icon: '[^']*', path: '([^']*)'"
)


def derive_business_routes() -> list[str]:
    """从 mock 菜单表派生业务页面路由。

    [参数] 无
    [返回] 业务页面路由列表；不含 /gallery 下的组件库示例页
    最近修改时间：2026-12-12 22:05:00；改动原因：路由改为从菜单真相源派生，避免手写清单与菜单漂移。
    """
    source = MOCK_SOURCE.read_text(encoding="utf-8")
    start = source.index("const menus = [")
    end = source.index("\n]", start)
    routes = [
        path
        for _id, _parent, _name, kind, path in MENU_ROW_RE.findall(source[start:end])
        if kind == "menu" and not path.startswith("/gallery")
    ]
    return routes

# 页内量测脚本：与 demo_health_env.PROBE 的裁切与坏文本口径一致，
# 差别只在于作用范围——业务页面没有 .g-cell 卡片壳，按整页 main 判定。
# 注意：这个字符串必须是 raw string（r"""）。否则 Python 会把正则里的
# \[object Object\] 转义成 [object Object]，正则失去转义后会把任何含
# "Object" 字样的正常文本判成坏文本。
PROBE = r"""() => {
  const BAD = [
    ['NaN', /NaN/],
    ['undefined', /undefined/],
    ['invalid-date', /Invalid Date/],
    ['object-object', /\[object Object\]/],
    ['object-promise', /\[object Promise\]/],
  ]
  // 视觉隐藏：绝对定位且宽高≤1px，或 clip 生效。这类元素本来就不给人眼看，不参与裁切判定。
  const isVisualHidden = (cs, r) => cs.position === 'absolute' && (r.width <= 1 || r.height <= 1 || (cs.clip !== 'auto' && cs.clip !== ''))
  const out = { texts: 0, badText: [], clipped: [], clippedY: [], overflowX: 0 }
  out.overflowX = Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)
  const main = document.querySelector('main') || document.body
  for (const el of main.querySelectorAll('*')) {
    const cs = getComputedStyle(el)
    const r = el.getBoundingClientRect()
    if (isVisualHidden(cs, r)) continue
    const text = (el.textContent || '').trim()
    // 只看承载文本的叶子：容器尺寸由子元素决定，拿它判裁切会把正常布局报成缺陷
    const leafText = [...el.childNodes].some((n) => n.nodeType === 3 && (n.nodeValue || '').trim())
    if (!leafText || !text) continue
    out.texts++
    for (const [kind, re] of BAD) {
      if (re.test(text)) { out.badText.push({ kind, text: text.slice(0, 60) }); break }
    }
    const scrollableX = ['auto', 'scroll'].includes(cs.overflowX) || ['auto', 'scroll'].includes(cs.overflow)
    const scrollableY = ['auto', 'scroll'].includes(cs.overflowY) || ['auto', 'scroll'].includes(cs.overflow)
    const ellipsed = cs.textOverflow === 'ellipsis' || cs.webkitLineClamp !== 'none'
    if (!scrollableX && !ellipsed && ['hidden', 'clip'].includes(cs.overflowX) && el.scrollWidth - el.clientWidth > 2 && el.clientWidth > 0) {
      out.clipped.push({ sel: el.tagName + '.' + String(el.className || '').split(/\s+/)[0], gap: el.scrollWidth - el.clientWidth, text: text.slice(0, 60) })
    }
    if (!scrollableY && !ellipsed && ['hidden', 'clip'].includes(cs.overflowY) && el.scrollHeight - el.clientHeight > 2 && el.clientHeight > 0) {
      out.clippedY.push({ sel: el.tagName + '.' + String(el.className || '').split(/\s+/)[0], gap: el.scrollHeight - el.clientHeight, text: text.slice(0, 60) })
    }
  }
  return out
}"""

# 页面覆盖下限：扫描根不全时命中为 0 会被误读成「全部通过」
MIN_PAGES = 11


def main() -> int:
    """逐页扫描业务页面并汇总命中。

    [参数] 无（命令行参数 --base / --font-scale / --theme / --channel / --json 由 argparse 解析）
    [返回] 退出码：0 四类判据零命中，1 存在命中或扫描根不可信
    最近修改时间：2026-12-12 21:40:00；改动原因：新增业务页面扫描脚本，补齐示例页之外的字号回归覆盖面。
    """
    parser = argparse.ArgumentParser(description="Scan business pages for layout defects at a given font scale")
    parser.add_argument("--base", default="http://localhost:5173")
    parser.add_argument("--font-scale", default="regular", choices=list(FONT_SCALES), help="扫描所用字号档位")
    parser.add_argument("--theme", default="light", choices=["light", "dark"], help="扫描所用主题")
    parser.add_argument("--channel", default=None, help="系统浏览器通道（chrome / msedge）；本机无 playwright 浏览器包时必填")
    parser.add_argument("--json", action="store_true", help="输出原始 JSON")
    args = parser.parse_args()

    routes = derive_business_routes()
    if len(routes) < MIN_PAGES:
        print(f"BUSINESS_PAGES: FAIL (业务路由只解析出 {len(routes)} 页，低于下限 {MIN_PAGES})")
        return 1

    findings: list[str] = []
    texts = 0
    counts = {"badText": 0, "clipped": 0, "clippedY": 0, "overflowX": 0}
    raw: dict = {}
    with sync_playwright() as pw:
        browser, page, _logs, _errors = open_page(pw, args.base, args.theme, args.channel, args.font_scale)
        try:
            for route in routes:
                page.goto(args.base + route, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(700)
                probe = page.evaluate(PROBE)
                raw[route] = probe
                texts += probe["texts"]
                for key in ("badText", "clipped", "clippedY"):
                    for item in probe.get(key, []):
                        counts[key] += 1
                        findings.append(f"{key} {route} {json.dumps(item, ensure_ascii=False)[:160]}")
                if probe.get("overflowX", 0) > 0:
                    counts["overflowX"] += 1
                    findings.append(f"overflowX {route} 溢出 {probe['overflowX']}px")
        finally:
            browser.close()

    if args.json:
        print(json.dumps(raw, ensure_ascii=False, indent=1))
    if texts <= 0:
        print(f"BUSINESS_PAGES: FAIL (扫描根不可信：量到的叶子文本元素为 {texts}，页面可能没渲染出来)")
        return 1
    if findings:
        print(f"BUSINESS_PAGES: FAIL ({len(findings)} 项；主题 {args.theme}，字号 {args.font_scale}，扫描 {len(routes)} 页 {texts} 个文本元素)")
        for line in findings[:80]:
            print("  -", line)
        if len(findings) > 80:
            print(f"  ... 另有 {len(findings) - 80} 项")
        return 1
    print(f"BUSINESS_PAGES: PASS (主题 {args.theme}，字号 {args.font_scale}，扫描 {len(routes)} 页 {texts} 个叶子文本元素，四类判据零命中)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
