"""示例页健康扫描的运行环境：路由派生、已登录页面装配与页内量测脚本。

[职责] 只回答「扫哪些页、怎么把浏览器摆到可量测状态、在页面里量什么」，
  不含命中裁决（见 demo_health_judges.py）、阳性对照（见 demo_health_selftest.py）
  与全量流程（见 check_demo_health.py）。
[口径] 路由全部从分类真相源派生，守卫不自己手写路由清单；
  十类判据的页内实现集中在 PROBE 一处，改动必须与 judges 侧的裁决口径同步。
[环境] 浏览器用系统 Chrome/Edge 的 channel 启动：本机没有 ms-playwright 浏览器包，
  裸 launch() 会报 Executable doesn't exist；channel 是环境适配，不改任何判据口径。
[档位] 字号三档（compact/regular/large）由 localStorage 的 scaffold.appearance.ext.fontScale
  决定，必须在应用脚本执行前写入，事后改会被 appearance-ext.ts 的 watch 覆盖回去。
最近修改时间：2026-12-12 19:50:00；改动原因：字号 +1px 后补纵向裁切判据（缺口 1）、
  补字号档位注入与系统浏览器 channel（缺口 2），横向判据阈值保持原样。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATEGORY_SOURCE = ROOT / "component-library" / "src" / "data" / "component-categories.ts"

def derive_routes() -> list[str]:
    """从分类真相源派生全部示例页路由。

    [参数] 无 [返回] 路由列表；每个父分类下的每个子分组对应一个三级路径。
    最近修改时间：2026-10-19 01:11:31；改动原因：示例守卫体系入库时随该脚本一并引入。
    """
    source = CATEGORY_SOURCE.read_text(encoding="utf-8")
    data_files = re.findall(r"from '\./(component-categories\.[a-z]+\.ts)'", source)
    routes: list[str] = []
    for name in data_files:
        text = (CATEGORY_SOURCE.parent / name).read_text(encoding="utf-8")
        for block in re.split(r"\n  \{\n", text):
            cat = re.search(r"key: '([a-z-]+)'", block)
            if not cat:
                continue
            for sub in re.findall(r"key: '([a-z-]+)'", block)[1:]:
                routes.append(f"/gallery/{cat.group(1)}/{sub}")
    return routes

SIGN_IN = """async (base) => {
    const login = await fetch(base + '/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'admin', password: 'admin123', captcha: '1024', uuid: 'probe' }),
    }).then((r) => r.json())
    localStorage.setItem('scaffold.token', login.data.token)
    localStorage.setItem('scaffold.expiresAt', String(Date.now() + login.data.expiresIn * 1000))
    return Boolean(login.data.token)
}"""

# 主题由 src/composables/appearance.ts 从 localStorage 读取后写到 <html data-theme>，
# 因此必须在应用脚本执行前写入，事后改 dataset 会被组件的 watch 覆盖回去。
THEME_JS = """(theme) => {
    let cur = {}
    try { cur = JSON.parse(localStorage.getItem('scaffold.appearance') || '{}') } catch (e) { cur = {} }
    localStorage.setItem('scaffold.appearance', JSON.stringify({
        density: 'regular', railCollapsed: false, ...cur, theme,
    }))
}"""

# 字号档位写在独立的 scaffold.appearance.ext 键里（与主题那个键分开：
# 上游 appearance.ts 会整对象回写 scaffold.appearance，塞同一个键会被主题切换冲掉）。
# 同样必须在应用脚本执行前写入，事后写会被 appearance-ext.ts 的 watch 覆盖。
FONT_SCALE_JS = """(scale) => {
  let cur = {}
  try { cur = JSON.parse(localStorage.getItem('scaffold.appearance.ext') || '{}') } catch (e) { cur = {} }
  localStorage.setItem('scaffold.appearance.ext', JSON.stringify({ ...cur, fontScale: scale }))
}"""

FONT_SCALES = ("compact", "regular", "large")

# exemption: 守卫脚本的会话环境工厂，参数同源于一次扫描配置；同目录既有守卫一律用位置参数调用，
# 收敛成结构体反而要改全部调用方，收益不抵改动面。
def open_page(pw, base: str, theme: str = "light", channel: str | None = None,
              font_scale: str = "regular"):
    """建一个已登录、主题与字号档位已指定的页面。

    [参数] pw playwright 实例、base 本地服务地址、theme 主题（light / dark）、
           channel 系统浏览器通道（None=用 playwright 自带包；本机没有该包时必须传 chrome/msedge）、
           font_scale 字号档位（compact / regular / large）
    [返回] (browser, page, logs, errors)
    最近修改时间：2026-12-12 21:30:00；改动原因：新增 channel 与 font_scale 参数，支持系统浏览器通道与三档字号扫描。
    """
    if font_scale not in FONT_SCALES:
        raise ValueError(f"未知字号档位: {font_scale}，可选 {FONT_SCALES}")
    # channel=None 时保持原行为，不改变既有调用方的语义
    browser = pw.chromium.launch(**({"channel": channel} if channel else {}))
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    logs: list[dict] = []
    errors: list[dict] = []
    page.on("console", lambda m: logs.append({"type": m.type, "text": m.text[:300]}))
    page.on("pageerror", lambda e: errors.append({"type": "pageerror", "text": str(e)[:300]}))
    page.goto(base + "/login", wait_until="domcontentloaded", timeout=60000)
    page.evaluate(SIGN_IN, base)
    page.evaluate(THEME_JS, theme)
    # 档位与主题同理：写在 /login 这次加载之后，靠调用方随后的 page.goto 重载生效
    page.evaluate(FONT_SCALE_JS, font_scale)
    return browser, page, logs, errors

PROBE = r"""() => {
  const BAD = [
    ['NaN', /\bNaN\b/],
    ['undefined', /\bundefined\b/],
    ['invalid-date', /Invalid Date/],
    ['object-object', /\[object Object\]/],
    ['object-promise', /\[object Promise\]/],
  ]
  const INTERACTIVE = 'button, a[href], input, select, textarea, [role="button"], [role="switch"], [role="tab"], [role="checkbox"], [role="radio"], [role="menuitem"], [tabindex]:not([tabindex="-1"])'
  // 视觉隐藏：绝对定位且宽高≤1px，或 clip 生效。这类元素本来就不给人眼看，不参与裁切判定。
  const isVisualHidden = (cs, r) => cs.position === 'absolute' && (r.width <= 1 || r.height <= 1 || (cs.clip !== 'auto' && cs.clip !== ''))
  const rgba = (s) => {
    const m = /rgba?\(([^)]+)\)/.exec(s || '')
    if (!m) return null
    const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(Number)
    return [p[0] || 0, p[1] || 0, p[2] || 0, p.length > 3 ? p[3] : 1]
  }
  const lum = (c) => {
    const f = c.slice(0, 3).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4) })
    return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]
  }
  // 有效背景：沿祖先链把每一层半透明背景按 alpha 合成下去，直到遇到不透明层。
  // 只取「第一个不透明祖先」会跳过半透明遮罩——遮罩恰恰是决定文字可读性的那一层，
  // 跳过它会把「白字压深色遮罩」误算成「白字压白卡」，报出根本不存在的缺陷。
  const bgOf = (el) => {
    const layers = []
    let base = [255, 255, 255, 1]
    let painted = false
    for (let n = el; n; n = n.parentElement) {
      const cs2 = getComputedStyle(n)
      // 渐变或图片背景的实际底色取决于色标与图像内容，backgroundColor 读不到；
      // 这种层一旦出现在文字与不透明底之间，对比度就无法可靠测量，标记后跳过该元素。
      if (cs2.backgroundImage && cs2.backgroundImage !== 'none') painted = true
      const c = rgba(cs2.backgroundColor)
      if (!c) continue
      if (c[3] >= 0.999) { base = c; break }
      if (c[3] > 0) layers.push(c)
    }
    let out = base.slice(0, 3)
    for (let i = layers.length - 1; i >= 0; i--) {
      const c = layers[i]
      out = out.map((v, k) => c[k] * c[3] + v * (1 - c[3]))
    }
    return { rgb: out.concat(1), measurable: !painted }
  }
  const contrast = (fg, bg) => {
    const a = lum(fg) + 0.05, b = lum(bg) + 0.05
    return a > b ? a / b : b / a
  }
  const out = { cells: 0, renderError: [], badText: [], brokenImg: [], zeroIcon: [], clipped: [], clippedY: [], noName: [], lowContrast: [], overflowX: 0 }
  out.overflowX = Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)

  for (const cell of document.querySelectorAll('.g-cell')) {
    out.cells++
    const name = (cell.querySelector('.g-cell-name')?.childNodes[0]?.textContent || '').trim()
    const variant = (cell.querySelector('.g-cell-variant')?.textContent || '').trim()
    const tag = name + (variant ? '#' + variant : '')
    if (cell.querySelector('.g-cell-status.is-bad')) {
      out.renderError.push({ tag, detail: (cell.querySelector('.g-cell-err')?.textContent || '').trim().slice(0, 200) })
    }
    const body = cell.querySelector('.g-cell-body')
    if (!body) continue

    const tw = document.createTreeWalker(body, NodeFilter.SHOW_TEXT)
    let node
    while ((node = tw.nextNode())) {
      const t = (node.nodeValue || '').trim()
      if (!t) continue
      for (const [kind, re] of BAD) {
        if (re.test(t)) { out.badText.push({ tag, kind, text: t.slice(0, 90) }); break }
      }
    }

    for (const img of body.querySelectorAll('img')) {
      if (img.complete && img.naturalWidth === 0) {
        out.brokenImg.push({ tag, src: (img.currentSrc || img.src || '').slice(0, 140), alt: img.alt || '' })
      }
    }

    for (const svg of body.querySelectorAll('svg')) {
      const cs = getComputedStyle(svg)
      if (cs.display === 'none' || cs.visibility === 'hidden') continue
      const r = svg.getBoundingClientRect()
      if (r.width < 2 || r.height < 2) out.zeroIcon.push({ tag, cls: (svg.getAttribute('class') || '').slice(0, 60) })
    }

    for (const el of body.querySelectorAll('*')) {
      const text = (el.textContent || '').trim()
      const cs = getComputedStyle(el)
      const r = el.getBoundingClientRect()
      if (isVisualHidden(cs, r)) continue
      // 只看承载文本的叶子：容器宽度由子元素决定，拿它判裁切会把正常布局报成缺陷
      const leafText = [...el.childNodes].some((n) => n.nodeType === 3 && (n.nodeValue || '').trim())
      if (leafText && text) {
        const scrollableX = ['auto', 'scroll'].includes(cs.overflowX) || ['auto', 'scroll'].includes(cs.overflow)
        const scrollableY = ['auto', 'scroll'].includes(cs.overflowY) || ['auto', 'scroll'].includes(cs.overflow)
        const ellipsed = cs.textOverflow === 'ellipsis' || cs.webkitLineClamp !== 'none'
        if (!scrollableX && !ellipsed && ['hidden', 'clip'].includes(cs.overflowX) && el.scrollWidth - el.clientWidth > 2 && el.clientWidth > 0) {
          out.clipped.push({ tag, sel: el.tagName + '.' + String(el.className || '').split(/\s+/)[0], gap: el.scrollWidth - el.clientWidth, text: text.slice(0, 60) })
        }
        // 纵向裁切：字号变大最典型的故障是固定高度容器装不下变高的文字行，
        // 只测横向会整类漏掉。口径与横向对称：可纵向滚动的不算（那是设计好的滚动区），
        // 有 line-clamp 的不算（那是刻意的截断），高度为 0 的不算（无盒可裁）。
        if (!scrollableY && !ellipsed && ['hidden', 'clip'].includes(cs.overflowY) && el.scrollHeight - el.clientHeight > 2 && el.clientHeight > 0) {
          out.clippedY.push({ tag, sel: el.tagName + '.' + String(el.className || '').split(/\s+/)[0], gap: el.scrollHeight - el.clientHeight, text: text.slice(0, 60) })
        }
      }
      // 低对比：半透明与禁用态的低对比是设计意图，不判
      const faded = Number(cs.opacity) < 0.9 || el.closest('[disabled], .is-disabled, [aria-disabled="true"]')
      const fg = rgba(cs.color)
      if (leafText && text && !faded && fg) {
        const back = bgOf(el)
        if (back.measurable) {
          const bg = back.rgb
          // 文字色自身也可能半透明（如 rgba(255,255,255,.56)），必须先合成到背景上再算对比度
          const solid = fg[3] >= 0.999 ? fg.slice(0, 3) : bg.slice(0, 3).map((v, k) => fg[k] * fg[3] + v * (1 - fg[3]))
          const ratio = contrast(solid.concat(1), bg)
          if (ratio < 1.5) out.lowContrast.push({ tag, sel: el.tagName + '.' + String(el.className || '').split(/\s+/)[0], ratio: Math.round(ratio * 100) / 100, text: text.slice(0, 40) })
        }
      }
    }

    for (const el of body.querySelectorAll(INTERACTIVE)) {
      if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.tagName === 'SELECT') continue
      const nm = (el.getAttribute('aria-label') || el.textContent || el.getAttribute('title') || '').trim()
      if (!nm && !el.querySelector('img[alt]:not([alt=""])')) {
        out.noName.push({ tag, sel: el.tagName + '.' + String(el.className || '').split(/\s+/)[0] })
      }
    }
  }
  return out
}"""
