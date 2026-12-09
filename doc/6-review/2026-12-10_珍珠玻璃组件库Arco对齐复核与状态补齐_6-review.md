# 珍珠玻璃组件库：Arco 对齐复核与状态补齐（2026-12-10）

## 审查范围与方法

- 对象：`frontend-design/component-library`（Vue 3 + Vite + TS，珍珠玻璃主题），含 `ui / business / extend / charts / layout / workspace` 六层 154 个 `.vue`。
- 外部基准：`@arco-design/web-vue@2.59.0` 真实包（`es/index.js` 导出表 + 每个组件的 `*.d.ts` 属性声明），不用本地清单自证。
- 三层核验：
  1. **名称粒度**：131 个 Arco 导出名逐条映射到本地实现（`covered` 有独立等价组件 / `merged` 由既有组件以配置或插槽覆盖 / `gap` 真缺口）。
  2. **能力粒度**：用 TypeScript AST 抽取两侧 `defineProps` 契约，按语义归并「命名差异 / 架构差异 / 真缺口」三类，只把第三类当缺陷。
  3. **实现粒度**：读全部组件源码，统计边界态（`loading` / `emptyText` / `disabled` / `readonly` / `invalid`）的声明与渲染，并用 Playwright 在真实后台里实测交互。
- 复现：`bash frontend-design/scripts/_sweep.sh`（35 项闸门）+ `npm run build` + `npm run test:unit` + 本轮浏览器实测脚本（临时目录，未入库）。

## 结论摘要

**组件名层面已无缺失**：Arco 2.59.0 的 131 个导出名全部有落点（`covered 101 / merged 30 / gap 0`），74 个品类目录全覆盖。真正的缺口在**能力层与可见性层**：三个组件把「声明了的状态」丢在了半路，两处 Arco 分组能力只是文档上写着「已覆盖」而实现里没有，示例层还有 4 个空态从没被验证过。

本轮修掉 5 类问题、新增 1 道静态守卫、示例从 809 格增至 **819 格**，`_sweep.sh` 串起的 35 道闸门、构建与 27 个单测保持绿色。

## 组件清单与实现状态

### 分层分布

| 层 | 数量 | 说明 |
| --- | ---: | --- |
| `ui/` | 27 | 上游基础控件（Button / DataTable / Select / Modal 等） |
| `business/` | 20 | 上游业务件（ListPage / FormDialog / PermissionMatrix 等） |
| `extend/` | 84 | 本地品类对齐层，补到 Arco 同等广度 |
| `charts/` | 6 | 自研图表，零图表库 |
| `layout/` | 6 | 应用外壳（AppShell / Sidebar / Topbar 等） |
| `workspace/` | 9 | 工作台版式（BentoGrid / Band / ShareList 等） |
| 根级 | 2 | `Icon`、`NeuralNet` |
| **合计** | **154** | 与 `component-categories.ts` 双向对账一致（10 个父分类、101 个子分组） |

### 边界态覆盖率

| 能力 | 声明组件数 | 说明 |
| --- | ---: | --- |
| `loading` | 19 | 数据类组件；`STATE_WIRING` 保证声明后必有可见加载态 |
| `emptyText` | 16 | 空态文案；`Transfer` 用二元组区分两侧语义 |
| `disabled` | 43 | 交互类组件；原生控件靠 `disabled`，自绘控件补 `aria-disabled` |
| `readonly` | 4 | `TextInput / Textarea / InputTag / Rate` |
| `invalid` | 6 | 表单类，错误态走 `--red-soft` 底 + `--red-text` 字 |

完整逐组件清单（子分组 / 层 / 状态能力 / 示例格数）见本文附录。

### 上游冻结边界

139 个文件（含 61 个组件与七层样式）与上游 `577079e9a347` 逐字节一致，由 `verify_fidelity.py` 守护。**冻结文件不参与本轮修改**，其中仍有 4 处裸字号与 3 处 Arco 状态缺口，见「遗留问题」。

## Arco 对比结论

| 维度 | 结果 |
| --- | --- |
| 导出组件名（131） | 全覆盖：`covered 101 / merged 30 / gap 0` |
| 品类目录（74） | 全覆盖：display 22 / feedback 12 / inputs 22 / layout 8 / navigation 10 |
| props 总量 | Arco 侧 983 项，本地缺 750 项；其中绝大多数是命名差异（`visible`↔`open`、`allowClear`↔`clearable`）与架构差异（本地用固定浮层 + CSS 令牌，不暴露 `popupContainer` / `triggerProps`） |
| 状态类 props | 仅剩 3 项真缺口，全部落在冻结文件：`Pagination.disabled`、`Switch.loading`、`Tag.loading` |

`merged` 的 30 条里，本轮核实出 2 条**名不副实**：

- `Optgroup` 原注「由 `options[].depth` 与 `disabled` 表达」——`depth` 是树形缩进，不是分组标题；
- `MenuItemGroup` 原注「由 items 层级表达」——层级是子菜单，不是分组。

两条都已补齐真实能力并改写注记，不再是「文档写着有、代码里没有」。

## 发现的问题与处理

| 级别 | 问题 | 证据 | 处理 |
| --- | --- | --- | --- |
| P0 | `Upload` 是死控件：`files` 只读 `props.fileList`（注释却声称有内部记录），选文件后列表永远不动 | `extend/Upload.vue` 原 `computed(() => props.fileList)` + 仅 `change` 事件 | 改为「传 `fileList` 即受控 / 不传即自持」双通道，新增 `update:fileList`，进度写回记录 |
| P0 | `Upload` 的模拟进度只 `emit` 不落状态：不受控时进度条不动；`setInterval` 未在卸载时清理 | 原 `runProgress()` 内局部 `timer` 无 `onBeforeUnmount` | 计时器按 uid 建索引，卸载与移除时逐个清理；进度经 `commit()` 写回 |
| P0 | `Upload` 禁用态仍响应拖入高亮 | 原 `@dragover.prevent="dragOver = true"` 未判 `disabled` | 抽 `onDragOver()`，禁用与超限直接返回；样式补 `.is-disabled:hover` 不点亮 |
| P1 | `SplitPane` 缺 `disabled`（Arco Split 有），且分隔条 `role="separator"` + `aria-valuenow` 却不响应方向键 | `extend/SplitPane.vue` 原仅 `Enter` 复位 | 补 `disabled`（`tabindex="-1"` + `aria-disabled` + 光标/抓握条降级）与 `step`；方向键、`Home/End`、`Enter` 全部接上 |
| P1 | `Select` 无选项分组：`Optgroup` 在清单里被标成 `merged`，但 `depth` 只做缩进 | `ui/Select.vue` 原平铺 `v-for` | 新增 `SelectOption.group`；渲染行拆成「标题行 + 选项行」，标题不占键盘序号、不参与筛选计数；样式进 `overrides.css` 覆盖层 |
| P1 | `Menu` 无分组标题：`MenuItemGroup` 被标成 `merged`，但 `children` 是子菜单 | `extend/Menu.vue` 原无分组概念 | 新增 `MenuItem.group`；连续同组只在组首出一条标题，折叠态不渲染 |
| P1 | 空态没有示例：`Select` / `Cascader` / `TreeSelect` 声明了 `emptyText` 却无一格能看见 | 变体统计：`emptyText` 16 个组件中 5 个无空态示例 | 补 4 格空态示例（`BoardView` 因冻结未补，见遗留） |
| P2 | 内联字号脱离五档标度：`Select` 的 `hint` 写死 11px、`Topbar` 账号副行写死 12px | 模板内联 `style="font-size: …px"` | 改用 `--fs-caption`（新增 `.select-hint` 覆盖类与 `.menu-head-sub` scoped 类） |
| P2 | `Steps` 样式块写死 14px，字号档位切换时不跟随 | `.x-step-bang { font-size: 14px }` | 改 `var(--fs-body)` |
| P2 | 上述缺陷没有任何闸门能拦住：`loading` 声明后是否可见、字号是否在标度内，都只能靠人看 | 现有 18 项闸门无一覆盖 | 新增 `check_state_wiring.py`（含 `--selftest`），已接入 `_sweep.sh` 与检查清单 |

**未修但必须记录**：`business/PermissionButton.vue` 的 `iconOnly` 分支完全丢掉 `loading`（只把 `loading` 传给非图标分支的 `Button`），图标态按钮因此没有任何加载反馈；同文件还缺 `aria-disabled`。它是上游逐字节冻结文件，改一行即触发 `FIDELITY: FAIL`，本轮只记录不修。

## 修改清单

| 文件 | 变更 |
| --- | --- |
| `src/components/extend/Upload.vue` | 双值通道 + `update:fileList` + 进度写回 + 计时器清理 + 禁用拖拽 + 限制提示 |
| `src/components/extend/SplitPane.vue` | `disabled` / `step` + 方向键与 `Home/End` 调节 + 禁用态样式 |
| `src/components/ui/Select.vue` | `SelectOption.group` + 分组渲染行 + 选项提示改用语义类 |
| `src/components/extend/Menu.vue` | `MenuItem.group` + 组标题渲染（折叠态不渲染） |
| `src/styles/overrides.css` | 新增 `.select-group`、`.select-hint`（纯新增类，冻结层零改动） |
| `src/components/layout/Topbar.vue` | 账号副行内联字号 → scoped 类 + `--fs-caption` |
| `src/components/extend/Steps.vue` | 14px → `--fs-body` |
| `src/views/gallery/demo-variants.curated-{general,inputs}.ts` | 新增 10 格示例（分组 / 空态 / 禁用 / 自持列表 / 拖拽区 / 自动进度） |
| `src/views/gallery/demo-variants.generated.ts`、`demo-events.generated.ts` | 按脚本重新生成（禁止手改） |
| `references/component-catalog.{md,json}` | 按脚本重新生成 |
| `references/arco-component-parity.json` | 修正 `Optgroup` / `MenuItemGroup` 两条虚标 |
| `scripts/check_state_wiring.py` | 新增静态守卫（可写层 93 个组件；两类判据 + 三正一负自证） |
| `scripts/_sweep.sh`、`references/component-checklist.md`、`LOCAL-GUIDE.md` | 接入新闸门、补判据与本地能力说明 |

## 验证证据

| 项 | 结果 |
| --- | --- |
| `bash scripts/_sweep.sh` | 35 项闸门全绿（含新增 `STATE_WIRING` 与 `STATE_WIRING_SELFTEST`） |
| `npm run build` | `vue-tsc --noEmit` 通过，`vite build ✓ 4.50s` |
| `npm run test:unit` | 27 / 27 通过 |
| 浏览器实测 | `FIX_VERIFY: PASS`：上传受控 2→3 条、自持 0→1 条；Select 三组标题「系统设置 / 内容运营 / 运营工具」；SplitPane 禁用 `aria-disabled=true`、`tabindex=-1`，`ArrowRight` 使 `aria-valuenow` 30→40；Menu 两组标题 |
| 示例规模 | 809 → **819** 格；`DEMO_VARIANTS` 154 组件平均 5.32 格 |
| 分类对账 | `CATEGORIES: PASS`（10 父分类 / 101 子分组 / 154 组件） |
| 还原度 | `FIDELITY: PASS (274 local / 139 upstream-tracked)` |

## 遗留问题

1. **`PermissionButton` 图标态丢 `loading`（P0，冻结）**。修法：从上游提 PR 或把它加入 `LOCAL_MANAGED`。后者会让该文件不再收到上游漂移告警，需评估。
2. **`Pagination.disabled` / `Switch.loading` / `Tag.loading`（P1，冻结）**。三者都是 Arco 有的状态能力，本地冻结层没有。当前可由调用方组合实现（如 `Tag` 内放转圈图标、`Switch` 外层包 `aria-busy`），但没有成为组件契约。
3. **图表与看板的加载 / 空态（P2，冻结）**。`charts/` 6 个与 `business/` 的 `BoardView` / `OrgCanvas` / `MenuStarMap` / `PermissionTree` 没有 `loading` / `emptyText`；它们同属冻结文件，补齐必须走 `LOCAL_MANAGED` 破例。
4. **浮层类空态在示例卡里看不全**。`Select` / `Cascader` / `TreeSelect` 的空态要展开面板才可见，示例卡默认是收起态，只能靠格内提示引导点击。要彻底解决需要给示例层加「自动展开」能力。
5. **冻结文件仍有 4 处 10–15px 裸字号**：`business/DictSwatchbook`（2 处 12px）、`business/GeneratorPipeline`（11.5px）、`layout/Sidebar`（11px）。`Topbar` 虽在基线清单内但属 `LOCAL_MANAGED`，已改走令牌。
6. **`arco-props` 的 `merged` 判定仍靠人工**。`STATE_WIRING` 只能验「声明了的状态是否可见」，验不了「清单里写的覆盖方式是否真的成立」；本轮两条虚标是靠人工逐条核验发现的。若要自动化，需要给每条 `merged` 补一个可执行的等价性断言。

## 附录：完整组件清单

> 口径：「状态能力」取组件 `defineProps` 里声明的状态类 prop（`emptyText` 记为 `empty`）；「示例格数」= 基础示例 1 + 自动派生 + 策展变体。

### 通用（12）

| 子分组 | 组件 | 层 | 状态能力 | 示例格 |
| --- | --- | --- | --- | --- |
| 按钮 | `Button` | ui | loading / disabled | 9 格 |
| 按钮 | `IconButton` | ui | disabled | 6 格 |
| 按钮 | `ButtonGroup` | extend | — | 7 格 |
| 按钮 | `ConfirmButton` | extend | disabled | 12 格 |
| 文字链接 | `LinkText` | extend | loading / disabled | 12 格 |
| 图标 | `Icon` | components | — | 6 格 |
| 排版 | `Typography` | extend | disabled | 5 格 |
| 标识 | `Tag` | ui | — | 5 格 |
| 标识 | `StatusTag` | ui | — | 4 格 |
| 标识 | `Badge` | extend | — | 5 格 |
| 头像 | `Avatar` | ui | — | 7 格 |
| 头像 | `AvatarGroup` | extend | — | 6 格 |

### 布局（8）

| 子分组 | 组件 | 层 | 状态能力 | 示例格 |
| --- | --- | --- | --- | --- |
| 间距 | `Space` | extend | — | 10 格 |
| 分割线 | `Divider` | extend | — | 6 格 |
| 栅格 | `GridRow` | extend | — | 9 格 |
| 栅格 | `GridCol` | extend | — | 6 格 |
| 容器 | `Panel` | ui | — | 4 格 |
| 容器 | `ResizeBox` | extend | — | 8 格 |
| 分栏 | `SplitPane` | extend | — | 4 格 |
| 滚动条 | `StyledScrollbar` | extend | — | 4 格 |

### 导航（16）

| 子分组 | 组件 | 层 | 状态能力 | 示例格 |
| --- | --- | --- | --- | --- |
| 菜单 | `Menu` | extend | empty | 5 格 |
| 菜单 | `MenuNode` | extend | — | 5 格 |
| 下拉 | `Dropdown` | extend | — | 6 格 |
| 下拉 | `DropdownButton` | extend | — | 5 格 |
| 下拉 | `DropdownSubmenu` | extend | disabled | 5 格 |
| 下拉 | `CommandPalette` | layout | — | 1 格 |
| 面包屑 | `Breadcrumb` | extend | — | 5 格 |
| 定位 | `Anchor` | extend | — | 4 格 |
| 定位 | `Affix` | extend | — | 6 格 |
| 定位 | `BackTop` | extend | — | 4 格 |
| 分页 | `Pagination` | ui | — | 5 格 |
| 分页 | `Segmented` | ui | — | 4 格 |
| 步骤条 | `Steps` | extend | loading | 11 格 |
| 标签页 | `Tabs` | extend | — | 11 格 |
| 标签页 | `TabPane` | extend | — | 4 格 |
| 页头 | `PageHeader` | ui | — | 4 格 |

### 数据输入（33）

| 子分组 | 组件 | 层 | 状态能力 | 示例格 |
| --- | --- | --- | --- | --- |
| 文本输入 | `TextInput` | ui | disabled / readonly / invalid | 11 格 |
| 文本输入 | `Textarea` | extend | disabled / readonly / invalid | 6 格 |
| 文本输入 | `InputGroup` | extend | — | 4 格 |
| 搜索输入 | `InputSearch` | extend | loading / disabled | 4 格 |
| 密码输入 | `InputPassword` | extend | disabled | 5 格 |
| 数字输入 | `InputNumber` | extend | disabled | 5 格 |
| 标签输入 | `InputTag` | extend | disabled / readonly | 9 格 |
| 提及输入 | `Mention` | extend | empty / disabled | 7 格 |
| 下拉选择 | `Select` | ui | loading / empty / disabled / invalid | 9 格 |
| 级联选择 | `Cascader` | extend | loading / empty / disabled | 6 格 |
| 级联选择 | `CascaderPanel` | extend | loading / empty | 9 格 |
| 树选择 | `TreeSelect` | extend | loading / empty / disabled | 5 格 |
| 自动补全 | `AutoComplete` | extend | loading / empty / disabled | 6 格 |
| 复选框 | `Checkbox` | ui | disabled | 5 格 |
| 复选框 | `CheckboxGroup` | extend | — | 5 格 |
| 单选框 | `Radio` | extend | disabled | 5 格 |
| 单选框 | `RadioGroup` | extend | disabled | 5 格 |
| 开关 | `Switch` | ui | disabled | 5 格 |
| 滑块 | `Slider` | extend | disabled | 5 格 |
| 评分 | `Rate` | extend | disabled / readonly | 6 格 |
| 表单 | `Field` | ui | — | 4 格 |
| 表单 | `Form` | extend | disabled | 9 格 |
| 日期选择 | `DatePicker` | extend | disabled | 5 格 |
| 日期选择 | `WeekPicker` | extend | disabled | 6 格 |
| 日期选择 | `MonthPicker` | extend | disabled | 6 格 |
| 日期选择 | `QuarterPicker` | extend | disabled | 6 格 |
| 日期选择 | `YearPicker` | extend | disabled | 6 格 |
| 日期区间 | `RangePicker` | extend | disabled | 6 格 |
| 时间选择 | `TimePicker` | extend | disabled | 5 格 |
| 颜色选择 | `ColorPicker` | extend | disabled | 5 格 |
| 穿梭框 | `Transfer` | extend | loading / empty / disabled | 9 格 |
| 上传 | `Upload` | extend | disabled | 6 格 |
| 验证码 | `VerificationCode` | extend | disabled / invalid | 5 格 |

### 数据展示（32）

| 子分组 | 组件 | 层 | 状态能力 | 示例格 |
| --- | --- | --- | --- | --- |
| 表格 | `DataTable` | ui | loading / empty | 6 格 |
| 列表 | `DataList` | extend | loading | 7 格 |
| 列表 | `OverflowList` | extend | empty | 5 格 |
| 树 | `Tree` | extend | loading / empty | 13 格 |
| 树 | `TreeNode` | extend | — | 4 格 |
| 描述列表 | `Descriptions` | extend | loading / empty | 9 格 |
| 折叠面板 | `Collapse` | extend | — | 6 格 |
| 折叠面板 | `CollapseItem` | extend | disabled | 5 格 |
| 时间线 | `Timeline` | extend | empty | 8 格 |
| 时间线 | `TimelineItem` | extend | — | 4 格 |
| 卡片 | `Card` | extend | loading | 7 格 |
| 卡片 | `CardGrid` | extend | — | 5 格 |
| 卡片 | `CardMeta` | extend | — | 4 格 |
| 轮播 | `Carousel` | extend | — | 6 格 |
| 图片 | `Image` | extend | — | 6 格 |
| 图片 | `ImagePreview` | extend | — | 4 格 |
| 图片 | `ImagePreviewGroup` | extend | — | 6 格 |
| 评论 | `Comment` | extend | — | 4 格 |
| 日历 | `Calendar` | extend | — | 5 格 |
| 空状态 | `EmptyState` | ui | — | 4 格 |
| 骨架屏 | `Skeleton` | extend | loading | 6 格 |
| 读数 | `Metric` | ui | — | 4 格 |
| 读数 | `Odometer` | ui | — | 5 格 |
| 读数 | `DeltaPill` | ui | — | 5 格 |
| 规格牌 | `SpecPlate` | ui | — | 4 格 |
| 区块标题 | `SectionLabel` | ui | — | 4 格 |
| 刻度尺 | `Ruler` | ui | — | 4 格 |
| 水印 | `Watermark` | extend | — | 4 格 |
| 倒计时 | `Countdown` | extend | — | 4 格 |
| 悬浮卡 | `HoverCard` | ui | — | 5 格 |
| 文字提示 | `Tooltip` | extend | disabled | 5 格 |
| 文字提示 | `HelpTip` | extend | disabled | 9 格 |

### 反馈（12）

| 子分组 | 组件 | 层 | 状态能力 | 示例格 |
| --- | --- | --- | --- | --- |
| 警示条 | `Alert` | extend | — | 6 格 |
| 通知 | `Notification` | extend | — | 6 格 |
| 结果页 | `Result` | extend | — | 7 格 |
| 加载态 | `Spin` | extend | loading | 6 格 |
| 模态框 | `Modal` | ui | — | 6 格 |
| 抽屉 | `Drawer` | ui | — | 6 格 |
| 气泡卡片 | `Popover` | extend | — | 7 格 |
| 气泡确认 | `Popconfirm` | extend | disabled | 6 格 |
| 浮层触发 | `Trigger` | extend | disabled | 10 格 |
| 进度 | `Progress` | extend | — | 12 格 |
| 轻提示 | `ToastHost` | ui | — | 4 格 |
| 确认框 | `ConfirmHost` | ui | — | 3 格 |

### 图表（6）

| 子分组 | 组件 | 层 | 状态能力 | 示例格 |
| --- | --- | --- | --- | --- |
| 直角坐标 | `TrendChart` | charts | — | 6 格 |
| 直角坐标 | `BarChart` | charts | — | 4 格 |
| 环形刻度 | `TickRing` | charts | — | 7 格 |
| 热力矩阵 | `HeatGrid` | charts | — | 5 格 |
| 泳道图 | `Swimlane` | charts | — | 5 格 |
| 关系图 | `RelationGraph` | charts | — | 4 格 |

### 业务组件（20）

| 子分组 | 组件 | 层 | 状态能力 | 示例格 |
| --- | --- | --- | --- | --- |
| 增删改查 | `ListPage` | business | — | 4 格 |
| 增删改查 | `SearchForm` | business | — | 5 格 |
| 增删改查 | `FormDialog` | business | — | 6 格 |
| 增删改查 | `BoardView` | business | empty | 5 格 |
| 权限 | `PermissionMatrix` | business | — | 5 格 |
| 权限 | `PermissionTree` | business | — | 4 格 |
| 权限 | `PermissionTrace` | business | — | 4 格 |
| 权限 | `PermissionButton` | business | loading / disabled | 8 格 |
| 菜单星系 | `MenuStarMap` | business | — | 4 格 |
| 组织架构 | `OrgCanvas` | business | — | 4 格 |
| 组织架构 | `InsightPanel` | business | — | 4 格 |
| 岗位阶梯 | `PostLadder` | business | loading | 5 格 |
| 字典 | `DictSwatchbook` | business | — | 4 格 |
| 字典 | `DictTag` | business | — | 5 格 |
| 字典 | `DictSelect` | business | disabled / invalid | 6 格 |
| 部门选择 | `DeptTree` | business | — | 4 格 |
| 部门选择 | `DeptSelect` | business | invalid | 6 格 |
| 用户选择 | `UserSelect` | business | — | 6 格 |
| 智能辅助 | `AskDock` | business | — | 5 格 |
| 智能辅助 | `GeneratorPipeline` | business | — | 4 格 |

### 工作台版式（8）

| 子分组 | 组件 | 层 | 状态能力 | 示例格 |
| --- | --- | --- | --- | --- |
| 便当格 | `BentoGrid` | workspace | — | 4 格 |
| 便当格 | `BentoCard` | workspace | — | 7 格 |
| 横带 | `Band` | workspace | — | 4 格 |
| 读数条 | `ReadoutStrip` | workspace | — | 5 格 |
| 读数条 | `KeyValueReadout` | workspace | — | 6 格 |
| 分享榜 | `ShareList` | workspace | empty | 6 格 |
| 动态列表 | `ActivityList` | workspace | empty | 6 格 |
| 快捷入口 | `ShortcutGrid` | workspace | — | 5 格 |

### 外壳与系统（7）

| 子分组 | 组件 | 层 | 状态能力 | 示例格 |
| --- | --- | --- | --- | --- |
| 应用外壳 | `AppShell` | layout | — | 4 格 |
| 侧栏 | `Sidebar` | layout | — | 4 格 |
| 顶栏 | `Topbar` | layout | — | 4 格 |
| 系统对话框 | `AppearanceDialog` | layout | — | 1 格 |
| 系统对话框 | `AppearanceSettings` | workspace | — | 3 格 |
| 系统对话框 | `PasswordDialog` | layout | — | 1 格 |
| 神经网络视图 | `NeuralNet` | components | — | 4 格 |
