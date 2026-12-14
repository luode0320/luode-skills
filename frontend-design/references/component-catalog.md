# 珍珠玻璃组件库 · 组件目录索引

> 本文件由 `scripts/build_component_catalog.mjs` 从组件源码自动生成，请勿手改；组件契约变化后重跑生成命令。
> 共 154 个组件。
> 物理目录：基础控件 27 · 业务组件 20 · 工作台版式（本地扩展） 9 · Arco 品类对齐（本地扩展） 84 · 自研图表 6 · 外壳布局 6 · 根级组件 2。
> 语义分类（对齐 Arco 组件菜单）：通用 12 · 布局 8 · 导航 16 · 数据输入 33 · 数据展示 32 · 反馈 12 · 图表 6 · 业务组件 20 · 工作台版式 8 · 外壳与系统 7。

## 速查表

| 组件 | 分类 | 物理目录 | 引入路径 | 必填 props | 说明 |
| --- | --- | --- | --- | --- | --- |
| Avatar | 通用 | 基础控件 | `@/components/ui/Avatar.vue` | — | — |
| Button | 通用 | 基础控件 | `@/components/ui/Button.vue` | — | — |
| Checkbox | 数据输入 | 基础控件 | `@/components/ui/Checkbox.vue` | modelValue | — |
| ConfirmHost | 反馈 | 基础控件 | `@/components/ui/ConfirmHost.vue` | — | — |
| DataTable | 数据展示 | 基础控件 | `@/components/ui/DataTable.vue` | columns, data | 表格外框由样式层的 .table-wrap 画，bordered=false 时只收起外框与单元格竖线， |
| DeltaPill | 数据展示 | 基础控件 | `@/components/ui/DeltaPill.vue` | value | 环比胶囊：上升青柠、下降红、持平中性；上一周期为 0（fresh）时显示「新增」中性态，不给出误导的百分比 |
| Drawer | 反馈 | 基础控件 | `@/components/ui/Drawer.vue` | open | 共享元素来处：传入选择器（如 'tr'），打开时从最近一次被点的该元素生长成抽屉 |
| EmptyState | 数据展示 | 基础控件 | `@/components/ui/EmptyState.vue` | — | — |
| Field | 数据输入 | 基础控件 | `@/components/ui/Field.vue` | — | 表单字段。默认根节点是 <label>，点标题即可聚焦输入； |
| HoverCard | 数据展示 | 基础控件 | `@/components/ui/HoverCard.vue` | — | 悬停名片：指针停留 300ms 或键盘聚焦时出现的轻玻璃预览卡。 |
| IconButton | 通用 | 基础控件 | `@/components/ui/IconButton.vue` | name, label | — |
| Metric | 数据展示 | 基础控件 | `@/components/ui/Metric.vue` | value | 显示级读数：等宽大数字 + 上标单位。size 对应 --fs-display-xl / l / m 三档 |
| Modal | 反馈 | 基础控件 | `@/components/ui/Modal.vue` | open | 点击遮罩是否关闭（表单弹窗默认不关，避免误触丢失输入） |
| Odometer | 数据展示 | 基础控件 | `@/components/ui/Odometer.vue` | value | 逐位滚动读数（结 Crystallize）：每一位是一条 0–9 的竖带，只有变化的位会滚。 |
| PageHeader | 导航 | 基础控件 | `@/components/ui/PageHeader.vue` | title | 页面头：大标题 + 说明；右侧放规格铭牌（#spec）与主操作（默认插槽）。位置信息由顶栏面包屑承担，不再放英文眉标 |
| Pagination | 导航 | 基础控件 | `@/components/ui/Pagination.vue` | total, page, pageSize | 控件档位：页码按钮与每页条数下拉同步收放，四档全走 --control-h-* |
| Panel | 布局 | 基础控件 | `@/components/ui/Panel.vue` | — | — |
| Ruler | 数据展示 | 基础控件 | `@/components/ui/Ruler.vue` | — | 刻度尺：细刻度 + 主刻度标签，marker 为 0–1 的当前位置（一根亮刻度） |
| SectionLabel | 数据展示 | 基础控件 | `@/components/ui/SectionLabel.vue` | — | 区块标题：横带分层与仪器化面板的中文小标题（不再使用英文眉标与编号） |
| Segmented | 导航 | 基础控件 | `@/components/ui/Segmented.vue` | modelValue, options | 容器或任一选项尺寸变化都重新对位：拉伸布局里网页字体加载完成只改选项宽度，不改容器宽度 |
| Select | 数据输入 | 基础控件 | `@/components/ui/Select.vue` | options | 树形选项的缩进层级 |
| SpecPlate | 数据展示 | 基础控件 | `@/components/ui/SpecPlate.vue` | rows | 规格铭牌：深色玻璃小板，等宽键值行。只读读数，不带可点的样子 |
| StatusTag | 通用 | 基础控件 | `@/components/ui/StatusTag.vue` | status | 状态仍在判定中：标签把圆点换成转圈，不先报一个可能翻转的状态 |
| Switch | 数据输入 | 基础控件 | `@/components/ui/Switch.vue` | modelValue | — |
| Tag | 通用 | 基础控件 | `@/components/ui/Tag.vue` | — | 控件档位：标签字号与内距随档位收放，高度仍由内容行高决定 |
| TextInput | 数据输入 | 基础控件 | `@/components/ui/TextInput.vue` | — | — |
| ToastHost | 反馈 | 基础控件 | `@/components/ui/ToastHost.vue` | — | 提示牌堆：最新一条在最前，较早的缩小叠在后面；悬停展开成列表并暂停计时。 |
| AskDock | 业务组件 | 业务组件 | `@/components/business/AskDock.vue` | — | 问答坞：输入问题或点预设，问题逐字打出（蓄 Charge）→ 答案卡级联浮现（结 Crystallize）。 |
| BoardView | 业务组件 | 业务组件 | `@/components/business/BoardView.vue` | columns, itemKey | 看板分列：按状态 / 部门 / 角色等分列展示卡片，列头着分类色。 |
| DeptSelect | 业务组件 | 业务组件 | `@/components/business/DeptSelect.vue` | modelValue | 部门下拉：按组织层级缩进，可搜索。exclude 用于编辑部门时排除自身及下级。 |
| DeptTree | 业务组件 | 业务组件 | `@/components/business/DeptTree.vue` | modelValue | 部门树：左栏筛选用。选中节点即 emit 部门 ID，再点一次取消。 |
| DictSelect | 业务组件 | 业务组件 | `@/components/business/DictSelect.vue` | type, modelValue | 字典下拉：选项来自「字典管理」中的字典数据，值统一为字符串。 |
| DictSwatchbook | 业务组件 | 业务组件 | `@/components/business/DictSwatchbook.vue` | types | 字典样本册：每个字典类型一张卡，直接渲染真实标签样式与色调分布条。 |
| DictTag | 业务组件 | 业务组件 | `@/components/business/DictTag.vue` | type, value | 字典值展示：按字典数据的标签文本与样式渲染，找不到时原样显示。 |
| FormDialog | 业务组件 | 业务组件 | `@/components/business/FormDialog.vue` | open, title | 表单弹窗：两列网格 + 取消 / 保存。页面只写字段与校验。 |
| GeneratorPipeline | 业务组件 | 业务组件 | `@/components/business/GeneratorPipeline.vue` | table | 代码生成流水线：① 表信息 → ② 字段映射 → ③ 代码预览，一个弹窗走完。 |
| InsightPanel | 业务组件 | 业务组件 | `@/components/business/InsightPanel.vue` | contentKey, kind, title | 分析栏：关系图 / 画布的右侧详情。头部分类 → 标题与状态 → 主读数 + 迷你柱 → |
| ListPage | 业务组件 | 业务组件 | `@/components/business/ListPage.vue` | title, list, columns | 统一列表页：页面头 → 查询区 → 表格面板（刷新 / 导出 / 批量条）→ 分页。 |
| MenuStarMap | 业务组件 | 业务组件 | `@/components/business/MenuStarMap.vue` | tree | 导航星系（图谱舞台，三层下钻）： |
| OrgCanvas | 业务组件 | 业务组件 | `@/components/business/OrgCanvas.vue` | tree, selectedId | 组织架构画布：整齐树布局铺满内容区，四角留给页面放浮动玻璃面板（#tl / #tr / #bl / #br）。 |
| PermissionButton | 业务组件 | 业务组件 | `@/components/business/PermissionButton.vue` | — | 权限按钮：没有权限码时不渲染（而不是禁用），与后端 @RequiresPermission 使用同一套编码。 |
| PermissionMatrix | 业务组件 | 业务组件 | `@/components/business/PermissionMatrix.vue` | menus, roles, grants, editable | 权限矩阵：行 = 菜单树（目录可折叠），列 = 角色。 |
| PermissionTrace | 业务组件 | 业务组件 | `@/components/business/PermissionTrace.vue` | — | 权限溯源（图谱舞台，三层下钻）： |
| PermissionTree | 业务组件 | 业务组件 | `@/components/business/PermissionTree.vue` | menus, modelValue | 菜单权限树：目录 / 菜单为树节点（勾选含全部下级），按钮权限渲染为节点下方的标签。 |
| PostLadder | 业务组件 | 业务组件 | `@/components/business/PostLadder.vue` | posts | 岗位阶梯（图谱舞台）：岗位按 sort 沿对角线自左下向右上等距铺满舞台， |
| SearchForm | 业务组件 | 业务组件 | `@/components/business/SearchForm.vue` | — | 查询区：字段放默认插槽，回车即查询。查询 / 重置按钮统一在右侧。 |
| UserSelect | 业务组件 | 业务组件 | `@/components/business/UserSelect.vue` | modelValue | 用户下拉：可搜索。valueKey 决定绑定的是用户 ID 还是昵称（部门负责人按昵称存储）。 |
| ActivityList | 工作台版式 | 工作台版式（本地扩展） | `@/components/workspace/ActivityList.vue` | items | 动态列表：头像 + 主文 + 时间 + 右侧标记，用于「最近登录」这类流水。 |
| AppearanceSettings | 外壳与系统 | 工作台版式（本地扩展） | `@/components/workspace/AppearanceSettings.vue` | — | 外观设置的正文：把四个正交维度放进同一个面板。 |
| Band | 工作台版式 | 工作台版式（本地扩展） | `@/components/workspace/Band.vue` | — | 横带分层容器：监控页与详情页的整块分区（Stacked Bands）。 |
| BentoCard | 工作台版式 | 工作台版式（本地扩展） | `@/components/workspace/BentoCard.vue` | — | 工作台卡片：主次布局的基本单元。span 决定栅格占位（复用 pages.css 的 bento-* 变体）， |
| BentoGrid | 工作台版式 | 工作台版式（本地扩展） | `@/components/workspace/BentoGrid.vue` | — | 工作台网格：12 列自适应栅格容器，卡片按 BentoCard 的 span 语义落位。 |
| KeyValueReadout | 工作台版式 | 工作台版式（本地扩展） | `@/components/workspace/KeyValueReadout.vue` | rows | 键值读数组：主卡与刻度环旁的「峰值 / 均值 / 范围」小表。 |
| ReadoutStrip | 工作台版式 | 工作台版式（本地扩展） | `@/components/workspace/ReadoutStrip.vue` | items | 读数条：一排并列的 Metric，带分隔线；用于概览统计。 |
| ShareList | 工作台版式 | 工作台版式（本地扩展） | `@/components/workspace/ShareList.vue` | items | 占比条列表：横向条形 + 数值，用于「数据权限分布」这类按数量排序的构成展示。 |
| ShortcutGrid | 工作台版式 | 工作台版式（本地扩展） | `@/components/workspace/ShortcutGrid.vue` | items | 快捷入口宫格：图标 + 标题 + 分组副标题，点击上抛 key 与路径。 |
| Affix | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/Affix.vue` | — | 固钉：让内容在滚动容器内吸附在顶部或底部，滚出后仍保持可见。 |
| Alert | 反馈 | Arco 品类对齐（本地扩展） | `@/components/extend/Alert.vue` | — | 提示条：页内静态提示，四型语义色 + 可关闭。 |
| Anchor | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/Anchor.vue` | items | 锚点导航：列出页内小节，点击平滑滚动，滚动时按可见性高亮当前小节。 |
| AutoComplete | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/AutoComplete.vue` | options | 自动补全：输入框敲字时在下方浮出匹配候选，上下键切换、回车落定。 |
| AvatarGroup | 通用 | Arco 品类对齐（本地扩展） | `@/components/extend/AvatarGroup.vue` | — | 头像组：多个头像叠压成一摞，超出 max 的部分收成末尾的 +N。 |
| BackTop | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/BackTop.vue` | — | 回到顶部：滚动超过阈值后浮出圆形按钮，点击平滑回顶。 |
| Badge | 通用 | Arco 品类对齐（本地扩展） | `@/components/extend/Badge.vue` | — | 徽标：挂在任意元素右上角的数字 / 圆点角标，数字超过 max 显示为 max+。 |
| Breadcrumb | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/Breadcrumb.vue` | items | 面包屑：展示层级路径，末项是当前页，前面的项只有给了 to 才可点。 |
| ButtonGroup | 通用 | Arco 品类对齐（本地扩展） | `@/components/extend/ButtonGroup.vue` | — | 按钮组：把若干个按钮拼成一条，相邻处只留一道描边、首尾各留一次圆角。 |
| Calendar | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Calendar.vue` | — | 日历：月 / 年两种粒度，月网格含上下月补白，今天与选中高亮。 |
| Card | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Card.vue` | — | 通用卡片：header / body / footer 三区，外加可选的顶部封面。 |
| CardGrid | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/CardGrid.vue` | — | 卡片网格：把若干张卡按固定列数排布，列宽等分、间距统一。 |
| CardMeta | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/CardMeta.vue` | — | 卡片元信息区：头像 + 标题 + 描述的一行横排，供 Card 主体或列表项复用。 |
| Carousel | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Carousel.vue` | — | 走马灯：CSS transform 位移切换，支持自动播放、循环、指示点与箭头。 |
| Cascader | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/Cascader.vue` | options | 级联选择：按层级逐列展开，每点一层同步回写路径，选到叶子即落定。 |
| CascaderPanel | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/CascaderPanel.vue` | options | 级联选择面板：Cascader 里被下拉触发器包住的那部分，抽出来后可独立嵌进页面 |
| CheckboxGroup | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/CheckboxGroup.vue` | options | 复选组的对外契约：子项靠 checkboxGroupKey 注入上下文，与组件的 setup 逻辑无关， |
| Collapse | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Collapse.vue` | — | 折叠面板：以 modelValue 数组承载展开项，accordion 下互斥展开。 |
| CollapseItem | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/CollapseItem.vue` | name | 折叠子项：标题行 + 内容区，展开态、图标位置全部从父级 Collapse inject 读取。 |
| ColorPicker | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/ColorPicker.vue` | — | 取色器：色块按钮点开面板，预设色板、原生取色盘与十六进制输入三路同源。 |
| Comment | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Comment.vue` | — | 评论：头像 + 作者 + 时间 + 正文，底部动作条可点或走 actions 插槽。 |
| ConfirmButton | 通用 | Arco 品类对齐（本地扩展） | `@/components/extend/ConfirmButton.vue` | — | 确认落定按钮：一次操作里走完「提交 → 收拢成圆 → 描环 → 画勾」。 |
| Countdown | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Countdown.vue` | — | 倒计时：按目标时间戳或剩余秒数逐秒倒数，按格式串渲染，走到零时派发 finish。 |
| DataList | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/DataList.vue` | data | 数据列表：一份 data 数组 + item 插槽渲染每行，支持分割线、加载骨架与空态。 |
| DatePicker | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/DatePicker.vue` | — | 日期选择：用原生 Date 自绘月历网格，支持上下月切换、选日、今天与选中高亮。 |
| Descriptions | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Descriptions.vue` | data | 定义列表（Descriptions）：详情页/订单页常见的「一组字段标签—值」只读卡片， |
| Divider | 布局 | Arco 品类对齐（本地扩展） | `@/components/extend/Divider.vue` | — | 分割线：横向分隔段落、纵向分隔并排区块，可带文字居中或靠左靠右。 |
| Dropdown | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/Dropdown.vue` | items | 下拉菜单：点或悬停触发区后浮出选项列表，选中即派发 key 并关闭。 |
| DropdownButton | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/DropdownButton.vue` | items | 下拉按钮：按钮主体点一下走默认动作，右侧小箭头单独点开菜单，两件事互不干扰。 |
| DropdownSubmenu | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/DropdownSubmenu.vue` | label, items | 下拉子菜单：把一组二级选项收在一个菜单项后面，指针悬停时在右侧浮出面板。 |
| Form | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/Form.vue` | model | 表单容器：把「数据模型 + 校验规则 + 错误态 + 提交」这一套编排收到一处。 |
| GridCol | 布局 | Arco 品类对齐（本地扩展） | `@/components/extend/GridCol.vue` | — | 栅格列：24 栅格制，span 决定占比，offset 前置留白，push / pull 做顺序视觉交换。 |
| GridRow | 布局 | Arco 品类对齐（本地扩展） | `@/components/extend/GridRow.vue` | — | 栅格行：24 栅格制的 flex 轨道容器，横纵两个方向各有一份间距。 |
| HelpTip | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/HelpTip.vue` | content | 图标式帮助：一个小图标按钮，悬停或键盘聚焦时浮出功能 / 字段 / 业务说明。 |
| Image | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Image.vue` | src | 图片：加载中显示骨架，失败回落 fallback 或占位图标；preview 时点击开全屏遮罩。 |
| ImagePreview | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/ImagePreview.vue` | src | 图片预览器：全屏遮罩里看单张大图，支持滚轮与按钮缩放、旋转、Esc / 点遮罩关闭。 |
| ImagePreviewGroup | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/ImagePreviewGroup.vue` | images | 图片预览组：一组图共用一个全屏预览器，底部缩略图导航，左右箭头或方向键切上下张。 |
| InputGroup | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/InputGroup.vue` | — | 输入组：把多个输入框 / 按钮横向或纵向拼成一条，整组读作「一个控件」而不是几个并排控件。 |
| InputNumber | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/InputNumber.vue` | — | 数字输入：左右步进按钮夹住中间输入框，越界钳制、按 precision 定小数位。 |
| InputPassword | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/InputPassword.vue` | — | 密码输入框：在输入框内自带一个「明文/密文」切换钮，点击即在 password 与 text 间切换。 |
| InputSearch | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/InputSearch.vue` | — | 搜索输入：把「填词 + 触发搜索」收成一个控件，回车与点右侧按钮完全等价。 |
| InputTag | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/InputTag.vue` | — | 标签输入：回车把当前文本收成标签，退格在空输入时删末尾，标签上的叉逐个移除。 |
| LinkText | 通用 | Arco 品类对齐（本地扩展） | `@/components/extend/LinkText.vue` | — | 链接文字：语义色 + 可选下划线，禁用态降级为纯文本，无 href 时退化为 span。 |
| Mention | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/Mention.vue` | options | 提及输入：textarea 里敲出 trigger（默认 @）即浮出候选，选中后把触发词替换成候选值。 |
| Menu | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/Menu.vue` | items | 菜单：纵向或横向的导航列表，支持子菜单递归展开与折叠态。 |
| MenuNode | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/MenuNode.vue` | item, depth, vertical | 菜单节点：菜单的递归单元，自身承载子项列表。 |
| MonthPicker | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/MonthPicker.vue` | — | 月份选择：一格一月共 12 格，头部只翻年不翻月，选完立即回写。 |
| Notification | 反馈 | Arco 品类对齐（本地扩展） | `@/components/extend/Notification.vue` | — | 通知卡片：单条展示型，只负责一条通知的排版与关闭。 |
| OverflowList | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/OverflowList.vue` | items | 溢出列表：按容器宽度逐项排布，放不下的项收进 +N 下拉，点开可看全部。 |
| Popconfirm | 反馈 | Arco 品类对齐（本地扩展） | `@/components/extend/Popconfirm.vue` | — | 气泡确认：点触发区浮出一个小气泡，确认或取消后收起。 |
| Popover | 反馈 | Arco 品类对齐（本地扩展） | `@/components/extend/Popover.vue` | — | 气泡卡片：比 Tooltip 更重的一块浮层，可放标题、正文与可点内容。 |
| Progress | 反馈 | Arco 品类对齐（本地扩展） | `@/components/extend/Progress.vue` | percent | 进度条：line 用宽度过渡、circle 用 SVG 描边偏移，两条实现共用一套状态色。 |
| QuarterPicker | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/QuarterPicker.vue` | — | 季度选择：一格一季共 4 格，头部只翻年。 |
| Radio | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/Radio.vue` | value | 单选框：优先读最近 RadioGroup 的上下文，独立使用时退回自身 props。 |
| RadioGroup | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/RadioGroup.vue` | modelValue | 单选组的对外契约：Radio 依赖 radioGroupKey 注入上下文，独立于组件的 setup 逻辑， |
| RangePicker | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/RangePicker.vue` | — | 日期区间选择：单个月历网格里两步连选，先点开始再点结束。 |
| Rate | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/Rate.vue` | — | 评分：五角星按整数或半星打分，hover 预览、点击定值、再点同一值得可清空。 |
| ResizeBox | 布局 | Arco 品类对齐（本地扩展） | `@/components/extend/ResizeBox.vue` | — | 伸缩框：拖动右下角把手把内容压成指定宽高，宽高直接落到容器尺寸上。 |
| Result | 反馈 | Arco 品类对齐（本地扩展） | `@/components/extend/Result.vue` | — | 结果页：一次操作或一个错误码的终态陈述。 |
| Skeleton | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Skeleton.vue` | — | 骨架屏：loading 为 true 时按 type / rows 渲染占位块，否则渲染 default 插槽。 |
| Slider | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/Slider.vue` | — | 滑块：原生 <input type="range"> 作无障碍底座，视觉轨道与滑块叠在其上。 |
| Space | 布局 | Arco 品类对齐（本地扩展） | `@/components/extend/Space.vue` | — | 间距：给一组子项之间垫出统一距离，方向与对齐由一行 flex 决定。 |
| Spin | 反馈 | Arco 品类对齐（本地扩展） | `@/components/extend/Spin.vue` | — | 加载中：只渲染一个转圈，或用 wrapper 在内容上叠一层遮罩。 |
| SplitPane | 布局 | Arco 品类对齐（本地扩展） | `@/components/extend/SplitPane.vue` | — | 分栏：一块区域按可拖动的分隔条切成两半，横向出左右、纵向出上下。 |
| Steps | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/Steps.vue` | current, items | 步骤条：横向或纵向的工序进度，已完成打勾、当前高亮、未开始置灰。 |
| StyledScrollbar | 布局 | Arco 品类对齐（本地扩展） | `@/components/extend/StyledScrollbar.vue` | — | 自定义滚动条：滚动容器保持原生 overflow / 键盘 / 触控板行为，只额外画一条浮动滑块压在上面。 |
| TabPane | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/TabPane.vue` | — | 标签面板：Tabs 内容区的单页容器。默认只切可见性不销毁内容， |
| Tabs | 导航 | Arco 品类对齐（本地扩展） | `@/components/extend/Tabs.vue` | modelValue, items | 标签页：横向切换一组视图，line 型用滑动下划线、card 型用底色切换。 |
| Textarea | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/Textarea.vue` | — | 多行文本域：在 TextInput 的 multiline 之外补两项真实能力——自动高度与字数统计。 |
| TimePicker | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/TimePicker.vue` | — | 时间选择：触发区 + 下拉面板，面板里时 / 分两列滚动选择，底部提供「此刻」快捷。 |
| Timeline | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Timeline.vue` | items | 时间轴：由 items 数据派生节点，左侧 / 右侧 / 交替三种排布，可反向。 |
| TimelineItem | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/TimelineItem.vue` | — | 时间轴节点：圆点 + 竖线 + 时间 / 标题 / 内容，可单独使用也可被 Timeline 批量渲染。 |
| Tooltip | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Tooltip.vue` | — | 提示气泡：hover / focus 时在目标旁浮出说明，位置自动避让视口边缘。 |
| Transfer | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/Transfer.vue` | data | 穿梭框：左「待选」右「已选」两栏，中间箭头把勾选项推过去。 |
| Tree | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Tree.vue` | data | 通用递归树：只认 key/label/children 这套通用结构，不绑定任何业务数据模型， |
| TreeNode | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/TreeNode.vue` | node, depth, parentKey | 树的递归单元：一行 = 展开箭头 + 可选复选框 + 图标 + 标签，下方按需渲染子级。 |
| TreeSelect | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/TreeSelect.vue` | data | 树选择：触发区点开一个下拉树面板，支持层级缩进、展开折叠、单选与多选。 |
| Trigger | 反馈 | Arco 品类对齐（本地扩展） | `@/components/extend/Trigger.vue` | — | 触发器：通用「定位 + 显隐」底层原语，Dropdown / Popover 这类浮层都由它派生。 |
| Typography | 通用 | Arco 品类对齐（本地扩展） | `@/components/extend/Typography.vue` | — | 排版：按 type / heading 决定语义标签，叠加加粗、高亮、下划线、删除线、行内代码、省略、复制等修饰。 |
| Upload | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/Upload.vue` | — | 上传：前端文件选择、列表管理与进度推进，不发起真实网络上传。 |
| VerificationCode | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/VerificationCode.vue` | — | 验证码输入：定长数字格，逐格输入自动跳格，退格回跳，支持整串粘贴。 |
| Watermark | 数据展示 | Arco 品类对齐（本地扩展） | `@/components/extend/Watermark.vue` | — | 水印：用 canvas 把文字 / 图片绘成 dataURL，作为背景图平铺在内容之上。 |
| WeekPicker | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/WeekPicker.vue` | — | 周选择：列出 ISO 周（周一开头，第 1 周含当年首个周四），每行显示周序号与起止日期。 |
| YearPicker | 数据输入 | Arco 品类对齐（本地扩展） | `@/components/extend/YearPicker.vue` | — | 年份选择：一页 12 年（十年跨度加前后各一年的缓冲），头部显示跨度并整页翻。 |
| BarChart | 图表 | 自研图表 | `@/components/charts/BarChart.vue` | values, labels | 柱状图：柱子从基线生长（结 Crystallize），highlight 柱用斜线填充表示「当前」。 |
| HeatGrid | 图表 | 自研图表 | `@/components/charts/HeatGrid.vue` | cells | 星期 × 小时热力格：格子按分位分 5 级（青柠由浅到深），失败占比高的格子叠斜线（--hatch）。 |
| RelationGraph | 图表 | 自研图表 | `@/components/charts/RelationGraph.vue` | nodes, links | 关系图：节点与连线由页面按当前层级算好目标坐标，本组件负责「活起来」—— |
| Swimlane | 图表 | 自研图表 | `@/components/charts/Swimlane.vue` | lanes | 时间轴泳道：泳道 × 时间轴。默认聚焦到 [首条 −1h, 现在 +1h]（至少 6 小时），可切回全天。 |
| TickRing | 图表 | 自研图表 | `@/components/charts/TickRing.vue` | value | 刻度环：60 根径向刻度按顺时针逐根点亮（导 Conduct）， |
| TrendChart | 图表 | 自研图表 | `@/components/charts/TrendChart.vue` | values, labels | 纯 SVG 趋势图：按容器真实宽度计算路径，线宽不被拉伸。 |
| AppShell | 外壳与系统 | 外壳布局 | `@/components/layout/AppShell.vue` | — | — |
| AppearanceDialog | 外壳与系统 | 外壳布局 | `@/components/layout/AppearanceDialog.vue` | open | — |
| CommandPalette | 导航 | 外壳布局 | `@/components/layout/CommandPalette.vue` | open | 命令面板：最近访问 / 页面 / 用户 / 快捷动作 四组结果， |
| PasswordDialog | 外壳与系统 | 外壳布局 | `@/components/layout/PasswordDialog.vue` | open | — |
| Sidebar | 外壳与系统 | 外壳布局 | `@/components/layout/Sidebar.vue` | — | — |
| Topbar | 外壳与系统 | 外壳布局 | `@/components/layout/Topbar.vue` | — | — |
| Icon | 通用 | 根级组件 | `@/components/Icon.vue` | name | — |
| NeuralNet | 外壳与系统 | 根级组件 | `@/components/NeuralNet.vue` | — | 神经网络画布：能力模块节点缓慢呼吸，脉冲沿连线往返（导 Conduct）。 |

> 组件契约（props 明细）见 component-catalog.json 与组件源码。
