# 珍珠玻璃组件库：Arco 能力深度对齐与档位补齐（2026-12-10）

## 审查范围与方法

- 对象：`frontend-design/component-library`（Vue 3 + Vite + TS，珍珠玻璃主题），含 `ui / business / extend / charts / layout / workspace` 六层 154 个 `.vue`。
- 外部基准：`@arco-design/web-vue@2.58.0` 真实 npm 包（`npm pack` 下载后解压），读 `es/index.js` 导出表与每组件 `*.d.ts` 的 `interface *Props` 声明，不用本地清单自证。
- 核验口径：
  1. **组件名粒度**：131 个 Arco 导出名逐条映射（covered / merged / gap）。
  2. **能力粒度**：用仓库既有 AST 契约 `references/component-catalog.json` 与 Arco 官方 `interface.d.ts` 顶层成员逐条比对，按「命名差异 / 架构差异 / 真缺口」三类归并，只把第三类当缺陷。
  3. **实现验证**：每个新增 prop 都必须真实落到模板与 scoped 样式，由 `check_component_contracts.py`（死契约）与 `check_state_wiring.py`（声明必有可见行为）兜底。
- 复现：`bash frontend-design/scripts/_sweep.sh` + `npm run build` + `npm run test:unit`。

## 结论摘要

组件名层面**无缺失**（131/131，covered 101 / merged 30 / gap 0；74 品类全覆盖），但「同名组件的能力深度」存在真实落差：**8 处 Arco 官方 props 在本地缺失**，集中在控件档位（`size`）、校验态（`invalid`）、只读态（`readonly`）与后端数据适配（`fieldNames`）。

本轮全部补齐，示例从 854 格增至 **869 格**，`_sweep.sh` 37 项闸门、构建与 27 个单测全绿。

## 组件清单与实现状态

| 层 | 数量 | 说明 |
| --- | ---: | --- |
| `ui/` | 27 | 上游基础控件 |
| `business/` | 20 | 上游业务件 |
| `extend/` | 84 | 本地品类对齐层 |
| `charts/` | 6 | 自研图表，零图表库 |
| `layout/` | 6 | 应用外壳 |
| `workspace/` | 9 | 工作台版式 |
| 根级 | 2 | `Icon`、`NeuralNet` |
| **合计** | **154** | 与 `component-categories.ts` 双向对账一致（10 父分类 / 101 子分组） |

## Arco 对比：能力缺口与处理

| 组件 | Arco 对应 | 补齐 props | 处理方式 |
| --- | --- | --- | --- |
| `ui/Select` | Select | `size` / `fieldNames` / `valueKey` | 档位走 `--control-h-*`；选项归一按映射读 `label/value/disabled/group`，未给映射时行为与原实现完全一致 |
| `ui/Pagination` | Pagination | `size` | 页码按钮与每页条数下拉同步收放 |
| `ui/Tag` | Tag | `size` | 只收放字号与内距，**不改高度**——改高度会让行内标签与基线错位 |
| `ui/StatusTag` | Tag | `loading` / `size` | 原样转发给 Tag；状态未判定时圆点换转圈 |
| `business/DictTag` | Tag | `loading` / `size` | 字典取数中不再把「—」当真实空值报出 |
| `ui/DataTable` | Table | `bordered` | `false` 时收掉外框与竖线，消除与面板边线叠成的双层框 |
| `extend/DatePicker` | DatePicker | `size` / `invalid` / `readonly` | `invalid` 沿用既有 `is-invalid` 语义（**不新造 `error` 二名**）；`readonly` 可开面板翻月但不写回、不给清空入口 |
| `extend/TreeSelect` | TreeSelect | `size` / `invalid` / `filterable` / `fieldNames` / `maxTagCount` | 面板内过滤保留祖先路径；`{id,name,children}` 直喂；多选摘要按 `maxTagCount` 折叠 |

### 判定为「非缺口」的三处

| Arco 项 | 本地实现 | 依据 |
| --- | --- | --- |
| `Menu.disabled` | 运行时 `defineProps` 对象已声明 | 静态类型抽取读不到运行时对象声明，非真实缺失 |
| `Tabs.disabled` | 已有同名 props | 抽取口径未命中，人工复核确认存在 |
| `Split.min/max` | `SplitPane` 用 `v-model` 尺寸 + 夹紧逻辑 | 语义等价，命名不同 |

## 修改清单

| 文件 | 变更 |
| --- | --- |
| `src/components/ui/Select.vue` | `size` / `fieldNames` / `valueKey` + 选项归一 + 档位 scoped 样式 |
| `src/components/ui/Pagination.vue` | `size` + 页码按钮档位样式 + 转发给内部 Select |
| `src/components/ui/Tag.vue` | `size` + 档位样式（字号与内距，不动高度） |
| `src/components/ui/StatusTag.vue` | `loading` / `size` 转发 |
| `src/components/business/DictTag.vue` | `loading` / `size` 转发 |
| `src/components/ui/DataTable.vue` | `bordered` + 无边框 scoped 样式 |
| `src/components/extend/DatePicker.vue` | `size` / `invalid` / `readonly` + 写回拦截 + 档位样式 |
| `src/components/extend/TreeSelect.vue` | `size` / `invalid` / `filterable` / `fieldNames` / `maxTagCount` + `treeData` 归一 + `filteredRows` |
| `src/views/gallery/demo-variants.curated-{inputs,general,business,datetime}.ts` | 新增 15 格示例（档位 / 校验 / 只读 / 字段映射 / 加载 / 嵌面板 / 表单内嵌） |
| `references/component-catalog.{md,json}` | 按 `build_component_catalog.mjs` 重新生成 |
| `scripts/fidelity_upstream.py` | 登记 3 个新受管例外并写明原因 |

## 验证证据

| 项 | 结果 |
| --- | --- |
| `bash scripts/_sweep.sh` | 37 项全绿，失败项：无 |
| `npx vue-tsc --noEmit` | 通过 |
| `npm run build` | `✓ built in 5.18s` |
| `npm run test:unit` | 27 / 27 通过 |
| `verify_fidelity --offline` | `FIDELITY: PASS`（274 local / 139 upstream-tracked） |
| `check_demo_variants` | `PASS`（154 组件 869 组示例） |
| 示例规模 | 854 → **869** 格 |

## 浏览器实测（登录后逐项核对）

| 组件 | 实测结论 |
| --- | --- |
| `Select` 紧凑档位 | `is-sm`，高 36→**30px**，字号 14→**13px**；基础档未变 |
| `Select` 后端字段映射 | 面板列出「研发中心 / 财务部 / 法务部」，选中值 `2` 正确显示为「财务部」 |
| `Select` 表单网格内嵌 | 卡内只渲染一个下拉（自带 `slot` 被默认插槽覆盖），见遗留 1 |
| `DatePicker` 紧凑档位 | 高 36→**30px**，字号 14→**13px** |
| `DatePicker` 校验不通过 | 触发 `is-invalid`，红描边，与 Select 同语义 |
| `DatePicker` 只读 | 可打开面板；点选 22 号后值仍为 `2026-03-05`、面板保持打开，且无清空入口 |
| `TreeSelect` 后端字段映射 | `{id,name,children}` 正常渲染为「研发中心 › 前端组 / 后端组」，选中「后端组」 |
| `TreeSelect` 校验不通过 | 触发 `is-invalid`，红描边 |
| `DataTable` 嵌面板无外框 | `is-borderless`，表头 `border-top` 透明，外层表格自绘边线保留 |
| `Tag` 档位 | `is-sm` 13px、`is-lg` **15px**、内距 9/10px，**高度均 24px 不变**（符合「不动高度」的设计） |
| `StatusTag` 状态判定中 | `.tag-spinner` 真实渲染，圆点被转圈替换 |
| `DictTag` 字典加载中 / 小档 | `.tag-spinner` 渲染；`is-sm` 生效 |

## 遗留问题

1. **`Select` 的「表单网格内嵌」示例未达预期**：卡片实际只渲染一个下拉，前面写的字段标签与状态标签没有出现。示例里同时给了 `props` 与 `slots.default`，示例宿主以默认插槽渲染，把自带的 `props` 分支覆盖掉了。属示例层缺陷，不影响组件本身；修正方式是把该格改为纯 `slots` 表达或拆成两格。
2. `fidelity_selftest` 的前置断言（`pristine_baseline_accepted` 等 4 项）要求工作树无有意改动，改动期必红；须在提交后于干净工作树复跑确认。
3. `extend/Tree` 仍缺 `draggable` / `allowDrop`（拖拽排序），属新增交互而非状态补齐，影响面大，未纳入本轮。
4. 冻结层 `business/PermissionButton.vue` 的 `iconOnly` 分支丢 `loading`（上一轮已记录），本轮未动。
