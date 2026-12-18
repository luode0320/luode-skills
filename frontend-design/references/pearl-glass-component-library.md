# 默认组件库：珍珠玻璃（中后台场景强制入口）

> 归属 owner：`frontend-design`。
> 本文件从 `frontend-design/SKILL.md` 的《默认组件库：珍珠玻璃（中后台场景强制入口）》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

本 skill 内置一套完整的**珍珠玻璃组件库**（`component-library/`），来源：[scaffold-master](https://github.com/wbr664393425-lgtm/scaffold-master) `scaffold-vue`，上游冻结 commit `577079e9a347555fadddd3865fc0bbcdb00d9fb4`，MIT License（GSAP 为其自有许可，不在 MIT 内）。

**路由规则**：当用户要求 design 的页面属于**中后台 / 管理端 / 数据面板 / 系统管理类**（列表页、表单、工作台、看板、权限矩阵、日志监控等），**默认走本组件库**，从库中选组件组装页面，不从零手写样式；用户明确要求其它风格或非中后台场景（营销页、着陆页、移动端 H5 等）时，走下方通用审美工作流。

**路由优先级**：用户明确说“design 组件库”时，优先于前面的页面类别路由，直接使用本 skill 内置库；未使用该术语时，才按中后台 / 管理端等场景判断默认组件库。

**术语默认指代**：用户说“design 组件库”“design组件库”“design 的珍珠玻璃组件库”“我们的珍珠玻璃组件库”，或要求“按 design 组件库调整前端”时，默认且直接指本 skill 自带的 `component-library/` 珍珠玻璃组件库；不再把这类说法当作未指定组件库，也不转而猜测其它设计系统。应先查本 skill 的 `references/component-catalog.md`，再从内置组件中选型并按组件库规则实现。只有用户明确指定另一套组件库时，才改用其指定对象。

#### 组件库路径与缺失恢复

1. **路径以 skill 根目录为准**：先定位当前实际加载的 `SKILL.md`，其所在目录就是 `frontend-design` 的根目录；`component-library/`、`references/`、`scripts/` 等路径均相对该根目录解析，不相对目标项目的工作目录。目标项目不需要自带 `component-library/`；按组件库调整现有前端时，把组件库当作设计与实现参考，结合目标项目的技术栈适配。
2. **按明确标记检查资产**：先检查已加载 skill 根目录下的 `component-library/README.md` 与 `references/component-catalog.md`。任一缺失或安装副本明显不完整时，再检查规范源 `<repo-root>/frontend-design`（本仓根目录下的 `frontend-design/`,不写死本机绝对路径）的相同文件；不要只在目标项目里搜索 `component-library/`。
3. **区分 WSL 盘符不可达与资源不存在**：若 WSL 无法读取 `D:` 对应的 `/mnt/d`，或出现挂载 / `fstab` 错误，先按 `ops-rules` 的「WSL 拓扑与 Windows 宿主执行」检查盘符挂载和可访问路径；空搜索结果、挂载失败或退出码为 0 均不能证明组件库不存在。可读取已安装副本时，先核对其中的目录索引；仍不可读则报告受阻的准确根路径和访问错误。
4. **缺失结论与用户求助条件**：只有在已加载 skill 根目录和规范源都可访问、且上述标记文件均不存在时，才报告组件库资产缺失。完成这两处检查前，不要求用户提供目录或链接。
5. **运行命令与分发完整性**：文中的相对命令都从实际包含相应资产的 skill 根目录执行；例如运行组件库要进入该根目录下的 `component-library/`，而不是目标项目中同名目录。常规页面适配只需查目录索引和参考实现，不必启动组件库服务；只有需要直接查看组件库时才运行预览。同步 / 安装本 skill 时，必须一并带上 `component-library/`、`scripts/` 与被引用的 `references/` 资产；排除本地缓存、`node_modules/`、`dist/` 和 `.git/`，不得只分发 `SKILL.md`。

#### design+组件库：组件落地与页面重设计同时完成

使用“design 组件库”时，默认进入 **design+ 模式**。完成目标不是把原有按钮、表格、卡片逐个替换成珍珠玻璃组件，而是用组件库的视觉语言重新审视页面结构，让组件选型和页面设计形成一个闭环。

- **先锁定业务边界**：确认页面目的、用户主任务、数据 / API / 权限 / 状态契约；除非用户另有要求，不改查询、接口、权限和业务逻辑。
- **再做页面设计诊断**：检查信息层级、主次路径、页面骨架、分区组合、内容密度、留白、栅格与响应式断点，以及空态、加载态、错误态、禁用态；明确当前布局的问题和新的设计目标。
- **组件选型必须服务于布局**：按目录选取组件并重新组织页面主次关系。允许重排分区、合并或拆分视觉区域、调整列数和间距、引入 `workspace/` 版式组件、重做页面级样式，但不能只换组件却保留与珍珠玻璃语言冲突的旧布局、旧间距和旧装饰。
- **统一设计表达**：页面改造继续遵守组件库的 tokens、材质类、七层样式顺序和动效入口；页面级重设计不能重新散落硬编码颜色、圆角、阴影或另一套组件外观。
- **默认做一轮页面级重排审视，不为形式强行大改**：如果现有骨架已经服务于主任务，可以保留，但交付时必须说明判断依据；如果信息层级或操作路径明显有问题，应在接入组件的同时完成有边界的布局优化。
- **交付必须留下设计决策摘要**：至少说明页面目标与视觉方向、调整前后的信息层级 / 布局变化、组件映射、响应式与关键状态处理，以及保持不变的业务边界。若用户明确要求“只换组件”“只修组件问题”或“不要改布局”，按用户边界执行并跳过页面重排。

#### 组件库结构（七层样式 + 六类组件目录）

| 层 | 位置 | 内容 |
| --- | --- | --- |
| 基础控件 | `component-library/src/components/ui/` | 27 个：Button/IconButton/TextInput/Select/Checkbox/Switch/Segmented/Tag/StatusTag/Avatar/Panel/DataTable/Pagination/Modal/Drawer/Field/EmptyState/Metric/Odometer/SectionLabel/SpecPlate/DeltaPill/Ruler/HoverCard/PageHeader/ToastHost/ConfirmHost |
| 业务组件 | `component-library/src/components/business/` | 20 个：ListPage/FormDialog/SearchForm/BoardView/PermissionMatrix/PermissionTree/PermissionTrace/MenuStarMap/OrgCanvas/PostLadder/DictSwatchbook/DictTag/DictSelect/DeptTree/DeptSelect/UserSelect/GeneratorPipeline/InsightPanel/AskDock/PermissionButton |
| 工作台版式 | `component-library/src/components/workspace/` | 9 个（本地扩展）：BentoGrid/BentoCard/Band/ReadoutStrip/KeyValueReadout/ShareList/ActivityList/ShortcutGrid/AppearanceSettings（AppearanceSettings 语义上归「外壳与系统 → 系统对话框」，物理文件在工作台层） |
| Arco 品类对齐 | `component-library/src/components/extend/` | 本地扩展 84 个：把品类广度补齐到 Arco Design Vue 同等水平（Tabs/Steps/Upload/Tooltip/Dropdown/TreeSelect/Transfer/DatePicker/Calendar/Timeline/Watermark/InputPassword/Descriptions/Form/Textarea…），**品类**覆盖状态见 `references/arco-parity.json`（74 品类）+ `references/arco-categories.json`，**组件粒度**覆盖状态见 `references/arco-component-parity.json`（131 导出名）+ `references/arco-components.json` |
| 自研图表 | `component-library/src/components/charts/` | 6 个：TrendChart/BarChart/TickRing/HeatGrid/Swimlane/RelationGraph（零图表库） |
| 外壳 | `component-library/src/components/layout/` | 6 个：AppShell/Sidebar/Topbar/CommandPalette/AppearanceDialog/PasswordDialog |
| 根级 | `component-library/src/components/` | 2 个：Icon/NeuralNet |
| 样式七层 | `component-library/src/styles/` | tokens → base → materials → components → instruments → layout → pages（严格按此顺序引入） |
| 动效 | `component-library/src/composables/motion.ts` | 唯一动效入口（GSAP）：EASE/DUR 令牌、spring、createFrameLoop、revealCascade 等 |

> `workspace/` 与 `extend/` 都是本仓库的**本地扩展层**（不属于上游 61 个组件，不参与还原度基线）。`workspace/` 把工作台页面里只以 `pages.css` 类名存在的版式词汇固化为组件；`extend/` 用于品类广度对齐——组件样式写在自身 `<style scoped>` 内、只引用 `tokens.css` 令牌，材质复用 `.m-*`、动效复用 `composables/motion.ts`，因而不需要改动冻结的七层样式与 `src/main.ts`。

#### 组件目录索引（一键查找，优先读这个）

**选组件前先查 `references/component-catalog.md`**：它由 `scripts/build_component_catalog.mjs` 从组件源码自动生成（含全部组件的引入路径、必填 props、类型字面量、默认值、事件、插槽、导出类型、用法骨架与参考实现位置），是"组件名 → 怎么用"的唯一速查入口；机器可读版本为 `references/component-catalog.json`。

- 查组件：在 `component-catalog.md` 的「速查表」按名称 / 分类 / 物理目录 / 必填 props 定位，再读同文件的「组件契约」取完整 props 与用法骨架。
- 语义分类：分类真相源在 `component-library/src/data/component-categories.ts`（对齐 Arco 组件菜单：通用 / 布局 / 导航 / 数据输入 / 数据展示 / 反馈 / 图表 / 业务组件 / 工作台版式 / 外壳与系统，共 10 类）。示例页侧栏导航与目录索引的「分类」列都由它驱动；新增/删除组件必须同步该表，收口前跑 `node frontend-design/scripts/check_component_categories.mjs`（必须 `CATEGORIES: PASS`：每个磁盘组件恰好归类一次，无遗漏无幽灵，分类数不低于 8；守卫直接 import 分类模块，不重解析源文件结构）。
- 人工核对全部组件真实渲染：登录后台后进入「组件库」分组（`/gallery/<分类键>`，10 个分类各一条路由），逐卡显示组件名、仓库内路径与挂载状态；必填 props 与插槽样本由 `src/views/gallery/demo-*.ts` 提供。示例页本身也是后台页面，使用真实壳层与真实路由，不再有独立 html 入口。
- 契约变化后重跑：`node scripts/build_component_catalog.mjs`（生成）/ `--check`（校验索引与磁盘是否同步，签名含分类，分类漂移即 STALE）。


#### 中后台 design 工作流（第 3 步的展开）

1. **运行组件库**：`cd component-library && npm install && npm run dev`（内置 mock，零后端可跑，登录页任意账号可进），到 `http://localhost:5173` 实际查看组件真实视觉与动效。
2. **选组件组装**：先查 `references/component-catalog.md` 速查表（名称 / 分组 / 必填 props / 引入路径），再读同文件的组件契约取完整 props、事件、插槽与用法骨架——列表页用 `ListPage` + `DataTable` + `SearchForm`；表单用 `FormDialog` + `Field` + `TextInput`/`Select`/`Switch`；概览读数用 `Metric`/`Odometer`/`SpecPlate`/`DeltaPill`；工作台主次布局用 `workspace/` 的 `BentoGrid` + `BentoCard`，横带分区用 `Band` + `ReadoutStrip`，构成类用 `ShareList`，流水用 `ActivityList`，入口宫格用 `ShortcutGrid`；分区标题用 `SectionLabel`；图表放 `charts/` 对应组件。**新页面不另写一套按钮/表格/弹窗/筛选/卡片布局**，页面只补业务差异。
3. **遵守七层样式纪律**：通用变化写入所属样式层；页面只引用 `tokens.css` 令牌，不手写颜色/圆角/阴影取值；玻璃材质只挂 `m-rail/m-pill/m-float/m-surface/m-groove` 工具类；动效一律 import `composables/motion.ts` 原语，不复制 GSAP 配方。
4. **参考实现**：`component-library/src/views/` 下 15 个页面（Users/Roles/Menus/Depts/Posts/Dict/Configs/OperLog/LoginLog/Generator/Dashboard/Login）是组件组合的权威范例，新页面照其结构组装。
5. **设计规范**：视觉语言、令牌表、版式清单、动效四语态（放/导/结/停摆）、性能红线见 `component-library/DESIGN.md`。

#### 还原度守卫（强制）

- 参照物唯一来自上游 `git cat-file blob` 取回的**对象库原始字节**，不受本机 `core.autocrlf` 与工作树换行展平影响；`references/component-library-baseline.json` 只能由联网模式（`--write-baseline`）生成并带防篡改指纹，离线模式拒绝非上游派生或指纹失配的基线（防止用本地文件自证）。
- 每次涉及组件库的改动收口前运行：
  - `python frontend-design/scripts/verify_fidelity.py`（联网权威）或 `--offline` → 必须 `FIDELITY: PASS`（上游 61 组件与七层样式逐字节一致；`workspace/`、`extend/`、`mock/`、`src/views/gallery/` 等本地新增只记 `LOCAL_ONLY`；`src/composables/auth.ts` 的登记缝隙记 `SEAM`，剥离声明行后必须与上游逐字节相等）
  - `python frontend-design/scripts/verify_fidelity_selftest.py` → 必须 `GUARD_SELFTEST: PASS`（反向变异：本地漂移/缺失/CRLF、基线篡改/自证派生都必须被抓到）
  - `python frontend-design/scripts/component_inventory_test.py` → 必须 `INVENTORY: PASS`（上游 61 + 本地 workspace 8 + extend 品类对齐层，含 barrel 导出契约；extend 名单由 `references/arco-parity.json` 动态派生）
  - `python frontend-design/scripts/check_arco_parity.py` → 必须 `PARITY: PASS`（品类粒度三重校验：`DANGLING` 标 covered 但组件缺失、`STALE_GAP` 标 gap 却已实现、`PHANTOM_CATEGORY`/`MISSING_CATEGORY` 与真实 Arco 品类对不上）
  - `python frontend-design/scripts/check_arco_component_parity.py` → 必须 `COMPONENT_PARITY: PASS`（**组件粒度**校验：`arco-parity.json` 只对齐到 74 个品类目录，而 Arco 实际对外导出 131 个组件名（含 Col/Row、InputSearch、RangePicker、MonthPicker 等子组件）；本守卫逐条校验 `references/arco-component-parity.json` 的 `kind`（covered 有独立实现 / merged 由已有组件配置或插槽覆盖 / gap 真实缺口），`gap` 必须清零）
  - 两份 Arco 真相源均从 npm 包 `@arco-design/web-vue@2.58.0` 的 `es/index.js` 派生、文件内 `extract_command` 可复现重建：`references/arco-categories.json`（74 个品类目录）与 `references/arco-components.json`（131 个导出组件名）；不手抄清单
  - `node frontend-design/scripts/check_component_categories.mjs` → 必须 `CATEGORIES: PASS`（分类真相源 `component-categories.ts` 与磁盘 `.vue` 双向对账：覆盖、唯一、无幽灵、分类数≥8；直接 import 生产模块，不重解析源文件，源文件结构漂移即判失败）
  - `node frontend-design/scripts/build_component_catalog.mjs --check` → 必须 `CATALOG: PASS`（组件契约与目录索引同步，签名含分类，分类漂移即 STALE）
  - `node frontend-design/scripts/check_admin_component_coverage.mjs` → 必须 `ADMIN_COVERAGE: PASS`（后台组件覆盖率：以 `src/views/**` + `src/App.vue` + `src/router/**` 为入口做真实 import/模板引用闭包，154 个组件必须全部可达；只 import 不渲染不计入，防止一行批量导入刷满覆盖率；`import.meta.glob` 按实际匹配集计入，变异自测已验证收窄 glob 会真实掉覆盖率）
  - `python frontend-design/scripts/check_form_vocabulary.py` → 必须 `FORM_VOCABULARY: PASS`（覆盖层里那三块本地补齐的表单词汇——成组数字带单位、文件选择、危险区域——必须齐备；词汇不许外溢到七个冻结层；外壳变体的内层 input 不许补 border/背景，否则就是「药丸套药丸」；`.empty` 不许退回虚线灰盒、`.page.is-contained` 不许缺 `margin-inline:auto`。词汇无组件引用，删掉不会有别的测试红，只能靠这道守着；`--selftest` 反向变异四条已验证）
  - `python frontend-design/scripts/check_state_wiring.py` → 必须 `STATE_WIRING: PASS`（状态可见性：可写层组件声明了 `loading` 就必须有自身加载分支，不能只剩 `:loading="loading"` 透传；模板内联与样式块里不许出现 10–15px 裸字号。这两类缺陷在页面上看不出来——loading 是死参数、字号不随档位变，只能静态守；上游冻结组件不参与，`--selftest` 三正一负已验证）
  - `cd component-library && npm run build` → 必须 vue-tsc 类型检查 + 构建成功
  - `cd component-library && npm run test:unit` → 上游单测必须全绿
- 上游升级：重新冻结 commit → 运行 `python frontend-design/scripts/verify_fidelity.py --write-baseline` 刷新基线，并同步更新本文件顶部的 commit 号。
- 校验外部组件库：十一个静态检查入口统一支持 `--component-root <路径>`，缺省仍校验自带库。参数语义、退出码、规模下限与缺文件失败语义见 `references/component-root-contract.md`。
