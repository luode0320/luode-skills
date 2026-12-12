# 2) 应用 Vue 基础能力（必做）

> 归属 owner：`vue-best-practices`。
> 本文件从 `vue-best-practices/SKILL.md` 的《2) 应用 Vue 基础能力（必做）》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

这些是必须掌握并在每个 Vue 任务中落实的基础能力，请结合 `1.1` 中已加载资料执行。

#### 前端格式化与保存规则

- 处理 Vue 项目时，若仓库内存在 `prettier.config.js` / `.prettierrc*`，默认将其视为前端格式化真相源。
- 若项目存在 Prettier 配置但未安装本地 `prettier` 依赖，且当前任务已经涉及格式化、保存后样式漂移、缩进不一致或需要统一排版，优先补齐本地 `prettier` 依赖，再处理文件格式。
- 若项目缺少编辑器接线，优先补齐：
  - `.editorconfig`
  - `.vscode/settings.json`
- VS Code 场景下，默认将 `esbenp.prettier-vscode` 设为前端文件的 `editor.defaultFormatter`，避免依赖编辑器内建格式化器、Volar 或其他插件猜测缩进。
- 处理单文件格式问题时，优先使用项目本地 Prettier 按项目配置真实写回，例如：
  - `npx prettier --config ./prettier.config.js --write src/views/xxx.vue`
- 若项目格式化配置明确要求 `useTabs: true`、`vueIndentScriptAndStyle: true` 或其他非默认选项，不要以个人偏好改成另一套风格；必须跟随项目真相源。
- 不要把 ESLint 当作 Vue 项目的主要排版工具，除非项目明确把格式化规则写进 ESLint 并实际启用。
- 若本轮改动包含格式化配置文件或格式化落地，完成前应至少执行一次最小验证：
  - `npm run build`
  - 或项目中等价的前端构建命令
- 若只是局部“看起来不顺眼”，但项目已有明确格式化真相源，不要引入第二套配置或手工维持例外格式。

#### 响应式

- 必读资料： [reactivity](references/reactivity.md)
- 源状态保持最小化（`ref`/`reactive`），能派生的都用 `computed`。
- 副作用场景按需使用 watcher。
- 避免在模板中重复计算高开销逻辑。

#### SFC 结构与模板安全

- 必读资料： [sfc](references/sfc.md)
- SFC 区块顺序固定为：`<script>` → `<template>` → `<style>`。
- SFC 职责保持聚焦；组件过大要拆分。
- 模板保持声明式；分支与派生逻辑放到 script。
- 遵守 Vue 模板安全规则（`v-html`、列表渲染、条件渲染选择）。

#### 保持组件聚焦

当组件出现**不止一个明确职责**时必须拆分（例如：数据编排 + 大量 UI，或多个相互独立 UI 区块）。

- 优先 **小组件 + composables**，避免“巨型组件”
- 将 **UI 区块** 拆到子组件（props 输入，events 输出）。
- 将 **状态/副作用** 拆到 composables（`useXxx()`）。

按客观触发条件拆分，只要满足任一条件就拆：

- 同时承担编排/状态和多个区块的展示模板。
- 模板中有 3 个及以上独立 UI 区块（例如：表单、筛选、列表、底部状态）。
- 模板块出现重复或具备复用价值（列表项、卡片、条目行等）。

入口/根组件与路由视图规则：

- 入口/根组件与路由视图应保持轻量，仅承载壳层布局、provider 接线、功能组合。
- 当功能包含独立部分时，不要把完整功能实现塞进入口/根/视图组件。
- 对 CRUD/列表类功能（todo、table、catalog、inbox），至少拆为：
  - 功能容器组件
  - 输入/表单组件
  - 列表（和/或条目）组件
  - 底部动作或筛选/状态组件
- 仅在非常小的一次性 demo 中允许单文件实现，且要明确说明不拆分的理由。

#### 组件数据流

- 必读资料： [component-data-flow](references/component-data-flow.md)
- 默认模型：props 向下、events 向上。
- 仅在真实双向绑定合约下使用 `v-model`。
- 仅在深层树共享上下文时使用 provide/inject。
- 使用 `defineProps`、`defineEmits`、`InjectionKey` 等保持合约显式且可类型约束。

#### Composables

- 必读资料： [composables](references/composables.md)
- 当逻辑可复用、有状态或副作用较重时，抽为 composable。
- composable API 保持小、可预测、类型清晰。
- 功能逻辑与展示组件分离。
