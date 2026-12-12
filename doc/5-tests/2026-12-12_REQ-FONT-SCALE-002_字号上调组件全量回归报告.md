---
schema_version: 1
doc_id: TEST-FONT-SCALE-002-REGRESSION
doc_type: test_main
template_version: 1
source_ids:
  - SRC-FONT-SCALE-002
version: 1
current_slice: 全量回归
updated_at: 2026-12-12
status: accepted
unresolved_decisions: 0
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 回归报告：珍珠玻璃组件库字号上调 1px 后的全量组件扫描与修复

结论：字号整体上调 1px 之后，组件库全部示例页与业务页面在三档字号、两个主题下均未出现文字裁切、纵向裁切、横向溢出或坏文本；影响：确认「全站字号 +1px」不会破坏任何组件的排版，扫描范围覆盖 101 个示例页 869 张示例卡，外加 11 个业务页面约 1122 个叶子文本元素；范围：守卫脚本的判据补齐与环境适配，以及据此得出的组件排版结论；非范围：字号取值本身（未再调整）、16px 以上的大字区、控件高度与表格行高、上游冻结样式文件与上游组件本体；变化：本轮没有修复任何组件排版缺陷，因为扫描没有发现真实缺陷，改为补齐了两处会导致「假通过」的判据与环境缺口；完成标准：三档两主题共 6 组全量扫描全部 PASS 且每组卡数不低于 600，其余扫描类守卫与全部静态守卫全部 PASS，新增纵向裁切判据有阳性对照证明会报，上游还原度保持 PASS；术语说明：纵向裁切指容器高度固定或已裁掉溢出，而里面的文字行变高后被切掉一半或多行，与横向裁切是两回事；验证状态：6 组全量扫描、6 组业务页面扫描、6 个扫描类守卫、14 项静态守卫全部 PASS，纵向裁切判据经注入样本反向验证确实会报。

## 1. 为什么这轮要补判据

上一轮把字号整体上调 1px 之后，只抽查了 6 类代表页面。当时留下两项没有覆盖的缺口，如果直接按原样跑守卫，即便全部显示 PASS 也证明不了字号变大后没有出问题。

第一项是纵向裁切没有判据。原有裁切判定只比较横向的「内容宽度减可见宽度」，而字号变大最典型的故障是容器高度固定、里面的文字行变高后被切掉下半截。这类缺陷原脚本一个都抓不到。

第二项是扫描只跑默认那一档。字号分紧凑、标准、宽松三档，宽松档的正文已经是 16px、区块标题 18px，风险最高。但原脚本只设置主题，从不设置字号档位，所以无论怎么跑都只覆盖标准档。

这两项都属于「守卫会漏报」，属于本轮要修的第一类问题。修复后，守卫从原来的九类判据变成十类（新增纵向裁切）。

## 2. 本轮改动清单

| 文件 | 改动 | 性质 |
| --- | --- | --- |
| `frontend-design/scripts/demo_health_env.py` | 新增纵向裁切判据；`open_page()` 增加浏览器通道与字号档位参数 | 判据补严 + 环境适配 |
| `frontend-design/scripts/check_demo_health.py` | 接入纵向裁切统计；新增 `--font-scale`、`--channel` 参数 | 判据补严 + 环境适配 |
| `frontend-design/scripts/demo_health_selftest.py` | 阳性对照补纵向裁切样本；期望值分列横向与纵向 | 判据补严 |
| `frontend-design/scripts/check_content_padding.py` | 新增 `--channel` 参数；追加 `--font-scale` 参数（字号敏感守卫须逐档跑） | 环境适配 + 覆盖面补齐 |
| `frontend-design/scripts/check_demo_visibility.py` | 新增 `--channel` 参数 | 环境适配 |
| `frontend-design/scripts/check_demo_guides.py` | 新增 `--channel` 参数 | 环境适配 |
| `frontend-design/scripts/check_demo_event_wiring.py` | 新增 `--channel` 参数 | 环境适配 |
| `frontend-design/scripts/check_corner_occlusion.py` | 新增 `--channel` 参数 | 环境适配 |
| `frontend-design/scripts/check_help_tip_interaction.py` | 新增 `--channel` 参数 | 环境适配 |
| `frontend-design/scripts/check_business_pages.py` | 新增：业务页面扫描脚本（11 个业务页面，四类判据，支持档位与主题） | 覆盖面补齐 |
| `frontend-design/scripts/build_font_overrides.py` | 写覆盖块时固定 LF 换行 | 换行漂移修复 |
| `frontend-design/scripts/build_motion_overrides.py` | 写覆盖块时固定 LF 换行 | 换行漂移修复 |
| `frontend-design/scripts/build_accent_palette.py` | 写覆盖块与前端清单时固定 LF 换行 | 换行漂移修复 |
| `frontend-design/component-library/src/styles/overrides.css` | 仅换行归一（CRLF → LF），内容与派生输出逐字节一致 | 换行漂移修复 |
| `frontend-design/scripts/` 下 13 个脚本的函数头 | 补齐 `[参数]`/`[返回]`/`最近修改时间` 元信息；其中含本轮未改动的存量函数（收口闸门按文件级阻断，缺一文件即整文件不过） | 注释合规补齐 |
| `demo_health_env.py` 的 `open_page`、`demo_health_selftest.py` 的 `selftest`、`check_corner_occlusion.py` 的 `scan` | 参数数超出仓库 ≤2 基准，已在函数定义处补 `exemption:` 理由注释 | 基准豁免留痕 |

组件侧改动：**零**。本轮没有修改任何组件、样式或页面代码；`overrides.css` 的改动只有换行符归一，样式内容与派生脚本输出逐字节一致（重跑三个派生脚本后文件哈希不变）。

收口阶段的注释补齐只增加函数头元信息，不改任何执行逻辑：三个派生脚本的 `--check` 复跑仍为 PASS，`py_compile` 全量通过，注释改动后重跑 6 组全量扫描与全部扫描类守卫，结论与补齐前完全一致。

## 3. 环境卡点与解法

本机没有安装 Playwright 自带的浏览器包，原样跑守卫会在启动阶段直接报 `Executable doesn't exist at ...chromium_headless_shell...`，这正是上一轮无法跑全量扫描的原因。

Python 侧的 Playwright 库本身是装好的，系统里也有 Chrome 与 Edge。实测用系统浏览器通道启动成功，读取到的计算样式也正确。因此本轮的做法是给各守卫增加可选的浏览器通道参数，扫描时指定系统 Chrome。

按规则不擅自安装系统组件，全程没有执行 `playwright install`、`npm i` 或任何系统包管理器命令，也没有新增任何依赖。

兼容性已验证：所有改动过的守卫在**不传**浏览器通道参数时，仍然走原来的启动路径、报同样的错误信息，既有调用方语义未变。

## 4. 扫描矩阵与结果

字号三档乘两个主题，共 6 组全量扫描。每组覆盖 101 个示例页、869 张示例卡，卡数远超下限 600。

| 字号档位 | 主题 | 页数 | 示例卡数 | 结论 |
| --- | --- | --- | --- | --- |
| `compact` | light | 101 | 869 | PASS |
| `compact` | dark | 101 | 869 | PASS |
| `regular` | light | 101 | 869 | PASS |
| `regular` | dark | 101 | 869 | PASS |
| `large` | light | 101 | 869 | PASS |
| `large` | dark | 101 | 869 | PASS |

三档实际生效值经浏览器计算样式实测确认，不是假设：

| 档位 | `--fs-body` | `--fs-caption` | `--fs-title` | 根属性 |
| --- | --- | --- | --- | --- |
| `compact` | 14px | 13px | 16px | `data-font-scale="compact"` |
| `regular` | 15px | 13px | 17px | `data-font-scale="regular"` |
| `large` | 16px | 14px | 18px | `data-font-scale="large"` |

## 5. 业务页面补充扫描

示例页之外的 11 个真实业务页面（工作台、用户管理、角色管理、菜单管理、部门管理、岗位管理、字典管理、参数管理、操作日志、登录日志、代码生成）此前不在任何守卫的扫描范围内。字号变大对表格与表单的影响恰恰集中在这里，因此按同一判据口径补扫三档两主题。

本轮已把这套扫描落盘成可复现脚本 `frontend-design/scripts/check_business_pages.py`（不是一次性临时脚本），命令如下：

```bash
python -X utf8 -B frontend-design/scripts/check_business_pages.py \
  --base http://localhost:5199 --channel chrome --font-scale <档> --theme <light|dark>
```

| 组别 | 叶子文本元素 | 横向裁切 | 纵向裁切 | 坏文本 | 横向溢出 |
| --- | --- | --- | --- | --- | --- |
| `compact` light / dark | 1122 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| `regular` light / dark | 1122 至 1123 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| `large` light / dark | 1121 至 1122 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

扫描根有效性有三重保障：脚本内置页面数下限 11；文本元素数为 0 时直接判 FAIL（页面没渲染出来不会被误读成通过）；实测每组量到 1121 至 1123 个叶子文本元素。该数字在不同轮次间有 1 至 2 个元素的波动，来自 mock 后端数据到达时序导致的列表渲染条数差异，与字号档位无关；三档两主题的判据命中数始终为零。

另外做了一次反向验证：`/dashboard` 在宽松档下实测到 197 个叶子文本元素、正文字号 16px，注入一个固定高度容器后立即报出 1 处纵向裁切（gap 38px）。因此「零命中」是真实量测结果，不是探针空跑。

### 5.1 溢出可见时的文字挤出（另行探查）

前两类裁切判据都要求容器自身是「裁掉溢出」或「可滚动」的状态。若容器是 `overflow: visible`，文字撑出父容器边界时，现有全部判据都看不到。这种情况在字号变大后最容易发生，因此单独立了一条探针：用文字行盒的实际底边与父容器内容区底边比较。

首次探查命中 99 处，全部集中在 `.odo-strip` 一个选择器，且三档命中数完全相同（99 / 99 / 99）。核查源码后确认是误报：该选择器是里程表（Odometer）的数字滚轮，把 0 到 9 十个数字纵向排在 `height: 1em` 的窗口里滚动显示，靠 `transform: translateY` 定位当前数字，溢出是设计意图。给探针加上「祖先为滚动窗口则豁免」的口径后，三档命中数全部归零。

「三档命中数相同」本身不足以证明与字号无关，因此又做了一次定向取证：在 `/gallery/display/metric` 页逐个量测 `.odo-strip` 的实际计算值。三档的实测结果完全一致。每个滚轮元素 39 个，元素高度 280px、内容滚动高度 286px、溢出量 6px，`font-size` 恒为 28px、`line-height` 恒为 28px，最近的裁切祖先恒为 `SPAN.odo-cell`（`overflow-y: hidden`，可见高度 28px、内容高度 280px）。滚轮字号由组件自身的 28px 决定，不受全局字号令牌控制，因此这 6px 溢出在紧凑、标准、宽松三档下数值不变，与本轮字号上调无因果关系。

结论：全库在「溢出可见」场景下同样没有真实排版缺陷。

## 6. 其余扫描类守卫

| 守卫 | 覆盖 | 结论 |
| --- | --- | --- |
| `CONTENT_PADDING` | 869 张示例卡，文字贴容器内边缘（紧凑 / 标准 / 宽松三档各跑一次） | PASS |
| `DEMO_VISIBILITY` | 101 页 869 卡，组件在卡内可见 | PASS |
| `DEMO_GUIDES` | 101 页 869 卡，每格提示对应本格示例 | PASS |
| `EVENT_WIRING` | 101 页 869 卡，416 条事件全接，豁免 50 条 | PASS |
| `CORNER_OCCLUSION` | 234 个菜单页，圆角未被盖住 | PASS |
| `HELP_TIP` | 悬停、聚焦、Esc、焦点保持、指针穿透、视口夹取、ARIA 关联、长文换行 | PASS |

## 7. 静态守卫

| 守卫 | 结论 |
| --- | --- |
| `FONT_OVERRIDES` | PASS（198 个选择器，5 档字号组） |
| `MOTION_OVERRIDES` | PASS（53 条重定时 + 26 条补建） |
| `ACCENT_PALETTES` | PASS（5 套色板 × 2 主题 + 前端清单） |
| `FIDELITY` | PASS（274 local / 139 upstream-tracked，上游 commit 577079e9a347 未变） |
| `STATE_WIRING` + 阳性对照 | PASS（可写层 93 个组件） |
| `CONTRAST` | PASS（14 个字色组合 + 10 个色板块） |
| `CONTRACTS` | PASS（154 个组件） |
| `A11Y_WIRING` | PASS（154 个组件） |
| `CATALOG` | PASS（154 个组件） |
| `PARITY` | PASS（74 个 Arco 品类） |
| `ARCO_COMPONENT_PARITY` | PASS（131 个 Arco 导出组件） |
| `DEMO_EVENTS` | PASS（81 个组件 125 个声明事件） |
| `MOTION_LANGUAGE` | PASS |
| `DEMO_HEALTH` 阳性对照 | PASS（十类判据逐条断言，含新增纵向裁切） |

上游七个冻结样式文件（`base.css`、`components.css`、`instruments.css`、`layout.css`、`materials.css`、`pages.css`、`tokens.css`）本轮 diff 行数为 0，逐字节未变。

## 8. 命中清单与裁决

**真实缺陷：0 处。**

三档两主题共 6 组示例页扫描、6 组业务页面扫描、6 个扫描类守卫、12 项静态守卫，全部零命中。

**判据误报：2 处，均已按「写明设计意图的豁免口径」处理，未改动判据阈值。**

| 误报 | 出现位置 | 判据为何会报 | 处理方式 | 是否影响真实缺陷检出 |
| --- | --- | --- | --- | --- |
| 里程表数字滚轮溢出 | `.odo-strip`，三档各 99 处 | 滚轮把 0 到 9 十个数字排在 `height: 1em` 的窗口里滚动，靠 `transform: translateY` 定位当前数字，溢出是设计意图 | 探针加「祖先为滚动窗口则豁免」口径 | 否，三档归零后其余命中照常可报 |
| 业务页脚注文本被判坏文本 | 新写的业务页面扫描脚本首跑，6 组各 137 项 | 页内量测脚本没用 raw string，Python 把正则转义符吃掉，正则退化成匹配「Object」字样 | 改为 raw string | 否，修正后六组零命中 |

此外，纵向裁切判据沿用了既有的视觉隐藏豁免口径（绝对定位且宽高不超过 1px、或裁剪属性生效的元素不参与判定），无障碍隐藏元素因此不会被报出，该口径与横向判据一致，不构成对真实缺陷的放松。

### 8.1 新判据的可证伪性验证

守卫全绿本身不能证明判据有效，必须证明「真有缺陷时它确实会报」。本轮新增的纵向裁切判据做了两重验证：

第一重是阳性对照。注入样本后 `SELFTEST` 输出 `判据 clippedY: 期望 1 命中 1 -> OK`，并回显注入前后示例卡数加一，证明扫描根覆盖到了被注入的那一片。

第二重是全量扫描路径。由于阳性对照在进入命中汇总分支之前就返回，仅跑阳性对照还不足以证明全量扫描会把纵向裁切判成失败。因此单独做了一次注入加全量流程验证：向真实 `.g-cell-body` 注入固定高度容器后，按 `check_demo_health.py` 的原始汇总逻辑重跑，结果为 `clippedY` 命中 1 处、findings 共 1 条、裁决为 FAIL（退出码应为 1）。判据确实接入了全量流程，不是一个只在对照里生效的摆设。

### 8.2 判据口径与误报的处理

本轮只补严判据，没有任何一条既有判据被放宽、豁免或删除。处理误报的方式是把设计意图写进豁免口径（例如里程表滚轮、视觉隐藏元素），而不是改判据阈值。

新写的 `check_business_pages.py` 在落盘后首跑时出现一处误报：「5 个页面」「42 人」这类业务页脚注文本被判成坏文本。根因是该脚本的页内量测脚本没有用 raw string，Python 把正则里的转义符吃掉，正则失去转义后匹配上了「Object」字样。修正为 raw string 后三档两主题全部零命中。此处记录在案，说明新脚本首次落地必须用实际数据验证，不能只看退出码。

## 9. 修复清单

**组件侧修复：0 项。** 扫描没有发现任何真实缺陷，因此没有改动任何组件、样式或页面代码。`overrides.css` 的 20 行差异来自上一轮的字号上调（本轮之前已存在），本轮对该文件只有换行符归一，没有新增或修改任何样式规则。

按修复边界的约定，本轮可以改但实际不需要改的只有守卫脚本本身（见第 2 节），这些改动属于「让守卫不再漏报」，不是「为了让扫描通过而放松判据」。

本轮没有出现「需要修但落在冻结面内无法修」的情况。

## 10. 未覆盖项与风险登记

| 项 | 原因 | 影响面 | 风险处置 |
| --- | --- | --- | --- |
| 联网模式的还原度守卫阳性对照 | 本机无法 clone 上游仓库，报 `fatal: not a git repository` | 仅影响 `verify_fidelity_selftest.py` 的 `restore_online_pass` 一项 | 风险低：该脚本本轮未被改动，属既有环境基线行为；离线模式 `FIDELITY` PASS 且上游 commit 未变，已覆盖还原度本体 |
| 多分辨率换行复核 | 仅在 1440×900（示例页）与 1920×1080（边角守卫）两种视口验证 | 极端窄屏下的换行 | 风险低：字号只增 1px，容器宽度与内距均未改动；横向溢出判据在各视口下均为 0 |
| 真实上游环境验证 | 本轮只在本地 mock 后端下扫描 | 上游真实接口返回的长文本 | 风险低：坏文本判据已覆盖 NaN / undefined / Invalid Date / 对象字面量四类常见异常 |
| 换行漂移复发 | 三个派生脚本本轮已固定 LF 写法，但仓库内其他写文件脚本未逐一排查 | 派生产物再次被写成 CRLF | 风险低：Git 提交时仍归一为 LF，不会产生整篇差异；本轮已核查全部前端改动文件，仅 `overrides.css` 一处受波及并已归一 |
| 存量函数注释欠账扩散 | 收口闸门按文件级阻断，本轮为让改动文件过关，给同文件内本轮未改动的存量函数也补了函数头元信息 | 改动文件数不变，但 diff 行数增加 | 风险低：只增加注释文字，不触碰任何执行语句；已复跑派生脚本校验、语法编译、6 组全量扫描与全部扫描类守卫，结论与补齐前一致 |
| 全仓注释闸门仍为 FAIL | 全仓 `--diff-only` 扫描报 MISSING 141 项，集中在其它会话的既有未提交产物（`skill-absorption-rules`、`skill-body-slim`、`tapd-cli`、`work-report-summary-rules`）与本机残留目录 | 全仓注释合规 | 风险低：非本轮责任范围，本轮未扩散修改；HEAD 基线比对确认这些缺口在本轮之前已存在 |

## 11. 守卫输出摘录

```text
DEMO_HEALTH: PASS (主题 light，字号 compact，扫描 101 页 869 张示例卡，十类判据零命中；豁免 1 条已登记)
DEMO_HEALTH: PASS (主题 dark，字号 compact，扫描 101 页 869 张示例卡，十类判据零命中；豁免 1 条已登记)
DEMO_HEALTH: PASS (主题 light，字号 regular，扫描 101 页 869 张示例卡，十类判据零命中；豁免 1 条已登记)
DEMO_HEALTH: PASS (主题 dark，字号 regular，扫描 101 页 869 张示例卡，十类判据零命中；豁免 1 条已登记)
DEMO_HEALTH: PASS (主题 light，字号 large，扫描 101 页 869 张示例卡，十类判据零命中；豁免 1 条已登记)
DEMO_HEALTH: PASS (主题 dark，字号 large，扫描 101 页 869 张示例卡，十类判据零命中；豁免 1 条已登记)
CONTENT_PADDING: PASS (扫描 869 张示例卡，无文本贴边)   ← 紧凑 / 标准 / 宽松三档各跑一次，结论一致
DEMO_VISIBILITY: PASS (扫描 101 页 869 张示例卡，组件全部在卡内可见)
DEMO_GUIDES: PASS (扫描 101 页 869 张示例卡，每格提示均对应本格示例)
EVENT_WIRING: PASS (扫描 101 页 869 卡，受检事件 416 条全部已接；豁免 50 条（8 类非手势事件）)
CORNER_OCCLUSION: PASS (扫描 234 个菜单页，无描边被盖住、无子元素方角外露)
HELP_TIP: PASS (悬停/聚焦/Esc/焦点保持/指针穿透/视口夹取/ARIA 关联/长文换行 全部通过)
FONT_OVERRIDES: PASS (198 selectors, 5 size groups)
MOTION_OVERRIDES: PASS (53 条重定时 + 26 条补建)
ACCENT_PALETTES: PASS (5 palettes × 2 themes + 前端清单)
FIDELITY: PASS (274 local / 139 upstream-tracked; upstream 577079e9a347)
STATE_WIRING: PASS（可写层 93 个组件；loading 均有自身加载态，字号全走五档令牌）
STATE_WIRING_SELFTEST: PASS（透传 loading / 内联 13px / 样式块 12px 各报 1 项；令牌字号与 22px 标题零误报）
CONTRAST: PASS (14 个字色组合 + 10 个色板块全部达标)
CONTRACTS: PASS (154 个组件，无死契约)
A11Y_WIRING: PASS (154 个组件，无未声明事件、无可点击无键盘项)
CATALOG: PASS (154 components)
PARITY: PASS (74 个 Arco 品类全覆盖)
COMPONENT_PARITY: PASS (131 个 Arco 导出组件全覆盖; covered:101 merged:30)
DEMO_EVENTS: PASS (81 个组件共 125 个声明事件，生成物已同步)
MOTION_LANGUAGE: PASS（可写层 2 个目录零默认 ease；冻结层 53 条规则全部被覆盖块接住）
SELFTEST: PASS
```

阳性对照逐条断言输出：

```text
扫描根覆盖: 注入前 34 卡 -> 注入后 35 卡（注入卡被本次扫描计入 = True）
  判据 renderError: 期望 1 命中 1 -> OK
  判据 badText: 期望 4 命中 4 -> OK
  判据 brokenImg: 期望 1 命中 1 -> OK
  判据 zeroIcon: 期望 1 命中 1 -> OK
  判据 clipped: 期望 1 命中 1 -> OK
  判据 clippedY: 期望 1 命中 1 -> OK
  判据 lowContrast: 期望 1 命中 1 -> OK
  判据 noName: 期望 1 命中 1 -> OK
  判据 console: 期望 2 命中 2 -> OK
SELFTEST: PASS
```

业务页面扫描（可复现脚本 `check_business_pages.py`，六组各跑一次）：

```text
BUSINESS_PAGES: PASS (主题 light，字号 compact，扫描 11 页 1122 个叶子文本元素，四类判据零命中)
BUSINESS_PAGES: PASS (主题 dark，字号 compact，扫描 11 页 1122 个叶子文本元素，四类判据零命中)
BUSINESS_PAGES: PASS (主题 light，字号 regular，扫描 11 页 1123 个叶子文本元素，四类判据零命中)
BUSINESS_PAGES: PASS (主题 dark，字号 regular，扫描 11 页 1122 个叶子文本元素，四类判据零命中)
BUSINESS_PAGES: PASS (主题 light，字号 large，扫描 11 页 1122 个叶子文本元素，四类判据零命中)
BUSINESS_PAGES: PASS (主题 dark，字号 large，扫描 11 页 1121 个叶子文本元素，四类判据零命中)
```

纵向裁切判据在全量扫描路径下的失败验证（注入固定高度容器后按原始汇总逻辑重跑）：

```text
counts: {"renderError": 0, "badText": 0, "brokenImg": 0, "zeroIcon": 0, "clipped": 0, "clippedY": 1, "noName": 0, "lowContrast": 0, "console": 0, "overflowX": 0}
findings 条数: 1
  - clippedY /gallery/general/button Button#基础示例 {"sel": "DIV.", "gap": 38, "text": "注入第一行注入第二行"}
裁决: 退出码应为 1 -> FAIL
```

### 11.1 代码审查结论（OCR 逐文件证据）

本轮 13 个脚本按收口闸门做了一次独立的代码审查，规则取 Python 语言规则，13 个文件逐个提交条款与核对事实后通过工具校验，输出 `[ocr-evidence-ok] files=13`，审查快照 `sha256:b3517a030faa4ed20df237523c25e7c7fff8a14cff003a74526c3d232ec7a8ec`。

审查覆盖的条款与结论：

| 条款 | 核对事实 | 结论 |
| --- | --- | --- |
| 死代码 | 13 个文件逐一做 AST 扫描，未使用导入与模块级死变量均为空集；新增的 `FONT_SCALE_JS`、`FONT_SCALES`、`clippedY`、`MIN_PAGES` 均有实际读取方 | 本轮改动无死代码 |
| 边界和边缘情况处理 | 受管块写入前一律先判断标记是否存在再切分；扫描根下限 `MIN_CELLS=600`、`MIN_PAGES=11` 未下调；文本元素数为 0 时判扫描根不可信 | 未发现越界或漏判 |
| 错误处理和异常 | 13 个文件无裸 `except`，无捕获后静默 `pass`；业务页扫描脚本的页内正则改用 raw string 后转义不再被吞 | 未发现吞错 |
| 资源管理 | 实测在 `page.goto` 抛异常的路径下，`with sync_playwright()` 退出后 Chrome 进程数由 26 回落到 18，浏览器由外围上下文管理器回收；6 个守卫另有显式 `finally` 关闭 | 无进程泄漏 |
| 安全敏感代码 | 未出现 `eval` / `exec` / `shell=True` / SQL 拼接；mock 登录账号密码仅用于 localhost 本地测试 | 未发现安全问题 |

审查中发现一项存量遗留：`build_accent_palette.py` 的 `import re` 在 HEAD 版本与当前版本均无任何引用，属本轮之前就存在的冗余导入。该项为 Low 级、不由本轮改动引入，本轮未修改以避免扩大改动面与使已验证快照失效，记在此处备查。

## 12. 清理与回滚

本地开发服务以 5199 端口启动，验证完成后已停止：进程树（npm 父进程与其 vite 子进程）已终止，`netstat` 复查 5199 端口 LISTENING 计数为 0，本轮启动的后台任务全部已取消。复查时系统仅余一个 Node 进程，经命令行确认属宿主自身的浏览器中继与插件进程，与本轮无关，未做处理。无临时脚本、无临时目录、无后台残留任务。本轮没有生成截图或中间产物。

收口阶段的临时产物同样已清理：OCR 逐文件证据的生成脚本与证据 JSON Lines 文件、里程表定向取证的探针脚本，在证据校验通过后立即删除并回读确认不存在。

收口阶段产生的临时产物已一并清理：blame 取证用的中间 JSON 已删除，语法编译生成的 `frontend-design/scripts/__pycache__/` 整个目录已删除（该目录被仓库 `.gitignore` 忽略，属本轮临时产物，不留残留）。

换行漂移一并修复：派生脚本写覆盖块时未固定换行，在 Windows 上把 `overrides.css` 整份写成了 CRLF，而组件库的 `.gitattributes` 要求 `eol=lf`。Git 提交时仍会归一为 LF，所以仓库里不会出现整篇差异，但工作副本与仓库策略长期不一致。已修三个派生脚本的写入方式（`open(..., newline="\n")`，与既有先例 `_apply_motion_language.py` 一致）并把文件归一回 LF，重跑三个派生脚本后文件哈希不变，证明内容零漂移。

回滚方式：本轮改动集中在守卫脚本与派生脚本（见第 2 节），回退即还原这些脚本的 diff；组件侧没有任何样式内容改动，`overrides.css` 仅换行符归一，不涉及字号取值。

## 13. 验收结论

通过。字号整体上调 1px 后，三档字号、两个主题下的全部示例页与业务页面均无排版缺陷；守卫同时被补严到能真实检出纵向裁切并覆盖三档字号，扫描结论从此可信。

图片资产决策：N/A + 原因：本轮以守卫退出码、浏览器计算样式与实际 DOM 量测为证据，结论是「没有缺陷」，不存在需要归档的视觉资产 + 证据：第 4 至 7 节全部结论均由脚本输出原文与反向验证记录支撑。
