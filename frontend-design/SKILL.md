---
name: frontend-design
description: '适用于创建具有鲜明风格、达到生产级质量的前端界面，或用户要做后台管理页面、查组件目录选组件并还原设计时。边界：只负责界面设计与样式实现，输出必须真实可运行，禁止伪代码或占位实现；组件工程拆分、状态管理与接口接线归相邻 skill。'
license: Complete terms in LICENSE.txt
metadata:
  version: "2.2.0"
---

这个 skill 用于指导构建具有鲜明风格、达到生产级质量的前端界面，并避免出现通用化的“AI 味”审美。实现时要输出真实可运行的代码，并且在审美细节与创意选择上保持极高关注。

用户会提供前端需求，例如要构建一个组件、页面、应用或界面。用户也可能同时提供用途、受众或技术约束等上下文。

## 默认组件库：珍珠玻璃（中后台场景强制入口）
> 触发条件：中后台类页面需要选组件库时读这一节。
- 中后台场景默认用内置 `component-library/` 组装页面，不从零手写样式。
- 说“design 组件库”即指自带库，先查 `references/component-catalog.md` 选型。
- 路径以已加载 `SKILL.md` 所在目录为根解析，不相对目标项目目录。
- 收口前必须跑还原度守卫，全部输出 PASS 才算完成。
- 上线时同步做页面结构重设计，不许只换组件。

细则（目录索引、七层样式纪律、守卫清单）见 references/pearl-glass-component-library.md，按需读取。

十一个静态检查入口统一支持 `--component-root <路径>` 指向外部组件库，缺省仍校验自带库；参数语义、退出码与规模下限见 references/component-root-contract.md。

## 工作流（5 步，每步带检查点）
> 触发条件：开始设计或改版界面，按标准步骤推进时读这一节。
- 5 步顺序固定：理解需求、定审美方向、实现可运行代码、自查打磨、交付验收，不得跳步。
- 第 1 步查已有审美偏好，方向不得与既有偏好冲突。
- 第 2 步改视觉取值前先出对比 demo 并经用户确认。
- 第 3 步产出生产级真实可运行代码，组件只是实现手段。
- 第 4 步自查风格统一与交互校验；第 5 步交付前必确认。

细则（每步输入输出与 demo 免做条件）见 references/design-workflow-checkpoints.md，按需读取。

## 触发后强制联动

- 凡本轮新增或修改 `.vue`、`.tsx`、`.jsx`、`.ts`、`.js`、`.html`、`.css`、`.scss`、`.less` 前端代码文件，必须同时命中：
  - `code-conventions-rules`
  - `code-style-consistency-rules`
  - `code-change-finalization-gate-rules`
- 上述任一 skill 未命中，不得给出“已完成前端改动”或“可提交”结论。
- 前端测试前收口统一并入 `code-style-consistency-rules`：至少检查 import 排序/分组、重复或未使用 import、缩进、连续空行、模板 / script / style 区块排版，以及语法、类型、引用与目录归位；若项目存在 Prettier、ESLint、vue-tsc、tsc、npm/yarn/pnpm lint 等本地命令，优先执行对应命令并记录结果。
- 前端注释收口必须覆盖新增或修改的函数、事件处理、异步数据加载、条件渲染、复杂样式和兼容/兜底逻辑；前端代码和后端代码一样属于代码改动，不能以“这是前端”作为跳过注释双 skill 的理由。

## 职责边界与引用

- **珍珠玻璃组件库**（中后台默认组件库：154 组件 + 七层令牌样式 + mock 运行时 + 还原度守卫）→ `component-library/`（来源与许可见 `component-library/README.md`；设计规范见 `component-library/DESIGN.md`；守卫脚本在 `scripts/`）
- **组件目录索引**（154 组件契约与用法速查，按 Arco 语义分类与物理目录双维度导航，选组件的第一入口）→ `references/component-catalog.md` / `references/component-catalog.json`（生成器 `scripts/build_component_catalog.mjs`）
- **组件库示例页**（后台内的组件用法目录，人工核对全部组件真实渲染与挂载状态）→ 后台「组件库」分组，路由 `/gallery/<分类键>`，源码 `component-library/src/views/gallery/`；独立 html 入口已退役，示例统一在真实后台壳层与真实路由内呈现
- **Apple 流体交互设计**（弹簧物理参数、毛玻璃材质、动效降级、交互校验）→ `references/apple-fluid-design.md`
- **设计偏好学习**（从历史交互积累用户视觉品味）→ `frontend-rules`
- **UI 视觉硬规则**（配色规范、主题变量、可访问性底线）→ `frontend-ui-visual-rules`
- **Vue 工程实现** → `vue-best-practices` / `vue`；**React 工程实现** → `vercel-react-best-practices`
- **UI 代码审查**（是否符合 Web Interface Guidelines）→ `web-design-guidelines`
- **组件拆分与目录归属** → `frontend-component-rules`

## 前端审美指导

重点关注：
- **字体**：选择真正好看、有辨识度、有趣味的字体。避免使用 Arial、Inter 这类过于通用的字体，优先使用能提升界面气质的独特字体；要敢于使用有性格、有记忆点的选择。可采用“有辨识度的展示字体 + 克制精致的正文字体”的组合。
- **颜色与主题**：坚持一个统一的审美体系。使用 CSS 变量保持一致性。与其用平均分配、胆小保守的配色，不如使用主导色明确、强调色锐利的方案。
- **动效**：使用动画来表达效果与微交互。对 HTML 场景优先使用纯 CSS 方案；如果是 React 且项目可用 Motion 库，则优先使用它。把重点放在高影响力时刻，例如一套编排良好的页面初始加载动效，配合错峰 reveal（如 animation-delay），往往比到处撒微交互更有感染力。也要使用能制造惊喜的滚动触发与 hover 状态。
- **弹簧物理驱动**：引入弹簧物理参数替代固定时长 transition，使动效更自然。核心参数参考 `references/apple-fluid-design.md`：阻尼比（damping ratio，1.0=无弹跳、<1=弹跳震荡）和响应时间（response，秒）。典型场景：底部 sheet 用 `damping=0.8, response=0.3`，普通 UI 入场用 `damping=1.0, response=0.4`。手势释放时移交原始速度，通过动量投射公式计算吸附点，实现"丢出去自己找到位置"的流畅体验。
- **空间构图**：允许出现非预期布局、不对称、重叠、斜向流动、打破网格的元素，以及大面积留白或受控的高密度排布。
- **背景与视觉细节**：不要默认用纯色背景了事，而要创造氛围与层次感。可以加入符合整体审美的情境化效果与纹理，例如渐变网格、噪点纹理、几何图案、分层透明、戏剧化阴影、装饰性边框、自定义光标、颗粒覆盖层等。
- **毛玻璃材质**：在需要层次感的面板、工具栏、底部 sheet 等场景，使用 `backdrop-filter: blur(20px) saturate(180%)` 配合半透明背景色实现毛玻璃效果。标准配方：`background: rgba(255,255,255,0.6); backdrop-filter: blur(20px) saturate(180%); border-top: 1px solid rgba(255,255,255,0.4)`。深色模式对应调整为 `rgba(0,0,0,0.6)` + `rgba(255,255,255,0.1)`。详细参数见 `references/apple-fluid-design.md`。

**绝对不要**使用那种通用化的 AI 生成审美，例如被过度使用的字体组合（Inter、Roboto、Arial、系统字体）、陈词滥调的配色方案（尤其是白底紫渐变）、可预测的布局与组件套路，以及缺乏场景个性的模板化设计。

要带着创造性去理解上下文，并做出真正像“为这个场景量身设计”的意外选择。每一次设计都不应该长得一样。要在明暗主题、字体选择和审美方向之间主动变化。**不要**不断回到相同的常见选择（例如 Space Grotesk 这一类）。

**重要**：实现复杂度必须与审美愿景匹配。极繁风格需要足够丰富的代码、动画和视觉效果；极简或精致路线则需要克制、精确，以及对间距、字体和细微细节的高度把控。优雅来自于把一种愿景执行到位，而不是把所有效果堆在一起。

## 字体工程可靠性（自托管字体必查，2026-09 实证）

审美之外，字体还有工程可靠性维度。以下问题都在真实项目里翻过车，使用自托管字体（@fontsource 或手写 @font-face）时必须逐项验收：

- **@fontsource 子集陷阱（最易踩）**：@fontsource 按「字重 × 子集（latin / latin-ext / …）」拆分 @font-face 声明。产物目录里存在某字重的字体**文件** ≠ CSS **声明**完整——实测 Outfit 的 500/600 权重只有 latin-ext 子集（unicode-range 不含基本拉丁 a-z），用该字重渲染拉丁文本会因无可用字形回退失败，显示为**乱码块（tofu）**，而非简单变小。
  - **验收动作**：构建后 grep 产物 CSS（不是源码），确认所用字重的 `latin` 基本子集声明真实存在——如 `font-weight:500` 的规则里引用了 `xxx-latin-500.woff2`，而不仅是 `xxx-latin-ext-500`。
  - 需要加粗小字时优先选用已验证 latin 子集完整的字体组合（如 Manrope + JetBrains Mono 各字重子集齐全）。
- **input/textarea 必须显式 line-height**：input 元素默认 `overflow: hidden`，自托管几何字体（Outfit/Manrope 类）字体度量偏紧，依赖 `normal` 行高会裁掉字形下缘。文本输入类元素显式声明 `line-height: 1.5`（或更高）。
- **SPA 自托管必须控缓存**：入口页（index.html，含 SPA 回退分支）响应 `Cache-Control: no-cache`；带 hash 的 assets 加 `Cache-Control: public, max-age=31536000, immutable`。否则浏览器启发式缓存旧入口页、引用旧 hash 资源，出现"改了样式刷新也看不到"的假 bug——排查会浪费大量时间在错误方向上。
- **选型补一条视觉标准**：拉丁字体的 x-height 决定与中文混排的视觉均衡——Outfit 拉丁小写字母视觉高度只有字号的 ~55%，与方块中文同排会显得小一号、弱一档。为中文界面选拉丁字体时优先 x-height 大的（如 Manrope），需要加粗小字时同时用 500/600 字重增强笔画存在感（前提是子集声明完整）。
- **故障定性方法**：用户反馈"文字显示不全"时，先获取清晰放大截图区分三种形态——**乱码块**（tofu → 字体子集/字形缺失）、**偏小**（字号/字重/x-height 视觉问题）、**裁切**（line-height/overflow 问题），三者修法完全不同。再用产物级 grep（检查构建产物 CSS 而非源码）区分"构建丢失 / 浏览器缓存 / 代码错误"，避免在错误层反复修。

## 边界条件

- **需求模糊**（用途/受众/技术栈未知）：先在第 1 步补齐信息再进入设计，不脑补默认受众。
- **技术栈约束冲突**：审美理想与现实约束冲突时（如性能、可访问性、老旧浏览器），优先保可访问性与性能，并向用户说明取舍。
- **无障碍动效降级**：使用 `prefers-reduced-motion` 和 `prefers-reduced-transparency` 媒体查询提供降级方案——弹窗/sheet 降为简单淡入淡出（transition opacity 200ms）、毛玻璃降为纯色背景。不得默认禁用所有动效，降级后保留核心功能语义。无障 config 适配代码参考 `references/apple-fluid-design.md`。
- **用户对激进设计犹豫**：退回提供 2-3 个收敛方向供选择，不强行坚持单一方向。
- **迭代失控**：用户连续多轮提修改时，每轮只改本轮要求范围，不顺手重构无关部分。

## 退出机制

用户输入「结束」或确认交付 → 停止，回复设计交付摘要；未获方向确认前不进入大段实现（第 2 步检查点）。

## 约束

- 输出真实可运行的代码，禁止伪代码或占位实现。
- 审美方向必须在第 2 步获得用户确认后才定稿。
- 复杂度与愿景匹配：极繁要足够丰富，极简要足够克制，不堆砌效果。
