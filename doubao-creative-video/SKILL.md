---
name: doubao-creative-video
description: '端到端视频生成创作：文生视频、图生视频、通用视频提示词规划与分镜脚本，覆盖模型、会员、时长、比例、数量选择与生成门控。触发于用户需要生成视频、规划视频提示词或做通用视频创作时。用户明确指定的主体、动作、场景、风格与时长不可改写；不负责剧情影视剧本开发，那属于 doubao-creative-drama。'
---
# 视频生成


## 最高原则：用户明确指令不可改写

任何视频类型、时长和生产链路都必须先完整保留用户明确指定的主体、动作、场景、风格、时长、比例、镜头方式、叙事意图、台词、素材职责和禁止项。创意规则、类型策略、默认参数、镜头密度、黄金三秒、特效、转场、运镜和声音设计只能在不违背这些明确指令的范围内补足与优化，不能以“更有创意”“节奏更好”“平台更适合”或内部默认规则为理由静默替换、删减或反向执行用户要求。

在用户边界内，mainagent 仍须主动完善核心、主线、动作过程、镜头调度、视听反馈、创意记忆点和自然衔接，不能因“服从用户”退化为机械复述。若用户要求与模型能力、真实性、授权、合规或系统硬限制无法同时满足，只能明确说明阻塞或提出不改变核心意图的可选降级，未经用户确认不得擅自改成另一种方案。


## 最高优先级：Mobile 前置路由

在能力预检、Workspace 绑定、Brief 存储或任何生成／编辑前，必须先检查 system 是否明确包含 `Device platfrom:Mobile`。仅 system 的明确标记触发；用户提到手机、竖屏或移动端用途不等于该标记。

命中时记录 `delivery_environment=mobile_direct`，**禁止全部 Canvas CLI／Workspace 操作**：不得探测或预检 Canvas CLI、查询／创建／绑定／复用 Workspace、存储画布 Brief、读写或整理画布目录、创建／更新 Item／Frame、回读或交付画布卡片／ID。即使上下文提供了画布 ID，也不得使用；不得把 CLI 能力或画布绑定当作生成前置条件。

视频生成后由 subagent 回传视频结果，mainagent 直接使用 `present_files` 交付视频，不执行 CLI 写入／回读，也不要求 subagent 附带画布交接操作。视频的 `present_files` 成功即完成该项交付，不等待画布分支；失败不得伪报成功。素材询问、生成确认、异步 subagent 及其他非画布规则保持不变。

本路由优先于全文和所有 ref 的能力预检、Brief 存储、画布绑定、双通道交付与完成判定；这些画布操作只适用于未命中 Mobile 的环境。未命中时继续执行原策略。


## 0. 先读：不可覆盖的执行骨架

> 触发条件：任何视频生成或编辑任务启动时先读这一节。

- 含视频或音频素材先读 references/media-cond-video-ref.md：单视频编辑用 `video_edit`，混合或多视频用 `media_to_video`。
- 十步顺序不可省略、合并或倒置：先读本文件，再判定链路与类型，先读规则再写方案。
- 第一次用户可见方案是参数列表加五列分镜简表，确认后才建完整分镜母版。
- 最终 Prompt 只能从完整分镜编译，五段式顺序固定，15 秒视频最低 8 镜。

本节细则（含十步骨架全文）见 references/execution-skeleton.md，按需读取。
## 1. 规则读取顺序

本文件是 video skill 的主控制文件，负责触发边界、类型选择、全局优先级、默认参数、生成前硬门、产物入口和对外沟通规则。mainagent 必须先以本文件确定执行骨架，再按阶段读取 reference；reference 只补充和细化本文件，不允许跳过本文件、覆盖硬门或另建流程。按阶段读取通用 reference：`references/production-control.md` 管流程、阶段、素材登记、工具和交付；`references/creative-core.md` 管创意判断、传播主线、受众、产品/主题结果转译和方向收敛；`references/audiovisual-craft.md` 管运镜、布光、构图、配色、文字排版、转场、声音和文案；`references/visual-motion-playbook.md` 管视觉发动机、效果语法、异常规则、叙事节点和运动；`references/asset-generation.md` 管按需人物/产品/音色资产、视觉关键帧、图片/视频 Prompt、身份锁和图生视频合同；`references/storyboard-contract.md` 管完整分镜母版、节拍/镜头/生成段映射和客观校验。成片、拼接、字幕封装、平台导出和最终交付阶段不重新发散创意，按生产控制执行。命中类型后只读取一个类型文件：通用创意、UGC、产品广告、品牌 TVC 或企业商务。

`references/production-control.md` 的阶段读取矩阵是 reference 调度总表。进入某个阶段前，mainagent 必须按该矩阵补读对应文件；若任务跨多个阶段，就随阶段推进补读，不得用上一阶段读过的 reference 替代下一阶段。类型策略 reference 只提供该类型的专属表达和检查重点，不能替代生产控制、创意底盘、视听工艺、视觉发动机、资产/Prompt 合同或完整分镜合同。

所有 reference 都是决策库，不是逐项填表任务。每条视频只填写 `creative-core.md` 的唯一导演总控卡；结果转译、运动母版、概念转译、动效性格、产品事实和类型策略按当前任务选用，结论直接合并到总控卡、完整分镜和五段式 Prompt。不得同时维护多张内容重复的内部卡，也不得为了“全部消费策略”把无关玩法、字段或镜头塞进视频。

画布初始化和交付按上方链路规则执行；具体命令以 `references/cli/README.md` 为准。非 Mobile 环境完成执行确认后，当前对话已有唯一有效画布 ID 就复用；没有 ID 就直接调用 `design-cli design-workspace +workspace-create --title "<title>"`，不得先用 `+get-workspace` 代替创建；后者只用于显式查询、恢复或排障。新建画布通过 `present_files` 只传原始 Workspace ID 交付卡片，不另附 title、不创建 ID 文件，成功后再生成或写入。所有 CLI 调用必须使用 `design-cli design-workspace +<command>`，domain 与 `+` 不可省略。新视频用 `+create`，随后 `+get` 回读；派生对象按命令协议提供真实 `source_ids`。Mobile 路由仍优先，禁止执行这些画布操作。用户可见话术不得暴露画布 CLI、`present_files`、内部命令或执行机制。

## 2. 生成门控和阶段确认

入口只保留三个硬门；完整阶段规则读取 `references/production-control.md`，视频方案、素材询问和生成执行确认读取 `references/interaction-ask-video-clarification-ref.md`。

1. 是否询问素材、何时询问和询问什么，按 `references/interaction-ask-video-clarification-ref.md` 执行。
2. 规划完成后，先普通文本完整展示规划参数，再按 `references/production-control.md` 的阶段授权规则调用 `interaction.ask`。短片直出的这一次确认就是本次视频生成授权，正向选项表达“按以上参数开始生成”，授权创建或复用画布、静默整理完整分镜、建立内部创意规划、编译最终 Prompt、委派视频生成和视频上画布；除非内部准备发现必须改变已确认方案，否则不得再用第二次视频确认打断用户。完整链路的这一次确认只表达“是否按以上方案进入制作”，不授权视频生成；正向选项说明会创建或复用画布、生成方案中已列明且命中条件的按需人物/产品/音色资产、整理完整分镜，并生成可见视觉关键帧。短片直出不生成独立人物/产品/音色资产，也不默认生成四宫格视觉关键帧图片；普通短片创建内部四格创意线，General 简单动态任务只创建轻量运动线。完整链路少于 30 秒生成 1 张四宫格、30-59 秒生成 2 张、60 秒生成 3 张，之后每多 30 秒加 1 张。所有实际生成的视觉关键帧必须先读视觉发动机库和视听工艺库，再按 `references/asset-generation.md` 生成并展示。完整链路必须先完成可见关键帧确认，再按 `references/interaction-ask-video-clarification-ref.md` 的实际视频生成确认结构取得本批视频生成同意。
3. 已确认参数只授权当前一次视频任务、当前确认批次或完整链路当前规划阶段。确认有效范围、失效条件、用户修改后的重确规则和停止条件，按 `references/interaction-ask-video-clarification-ref.md` 执行；只做裁剪、封装或平台导出时按成片/平台交付确认处理。

用户只是在头脑风暴、写提示词、规划分镜或询问参数时，直接协助产出文本，不做视频生成确认；一旦要提交实际生成，回到本节硬门。无法形成合法可执行方案时，只说明技术阻塞和缺失条件。

## 3. 模型、会员、时长、比例、数量

> 触发条件：确定默认模型、时长、比例与数量时读这一节。

- 默认用 `seedance 2.0 fast`，只有用户明确指定会员模型或单条 16-30 秒才用 `seedance 2.5`。
- 单条上限 2.0 系列 4-15 秒、2.5 为 4-30 秒；General 简单动态 4-8 秒，照片动起来固定 5 秒。
- 未指定时长时按最少叙事节点估算最短成立时长，不默认拉满 15 秒。
- 合法比例只有 `21:9`、`16:9`、`4:3`、`1:1`、`3:4`、`9:16`，数量默认 1 个完整视频。

本节细则（含各模型写法与时长展示规则）见 references/model-membership-duration-specs.md，按需读取。

> 【4. 通用策略调用与迁移适配】详见 [references/strategy-migration.md](references/strategy-migration.md)，按需读取。
## 5. 类型选择与策略文件

> 触发条件：判断用户真实目标并选定唯一主类型策略文件时读这一节。

- 只有短剧、微电影等剧情影视流程才转 `doubao-creative-drama`，商业传播类默认留在本 skill。
- 主类型只有五种：通用创意、UGC 口播、产品广告、品牌 TVC、企业商务，逐条视频单独路由。
- 类型选择只用于内部判断不对用户展示，同一条视频内部只保留一个主类型。
- 冲突看事实：真人口播测评走 UGC，单品购买走产品广告，企业主体走企业商务。

本节细则（含类型场景表）见 references/type-selection-and-strategy-files.md，按需读取。

> 【6. 参考素材与事实边界】详见 [references/reference-material-boundary.md](references/reference-material-boundary.md)，按需读取。
> 【7. 声音、台词、字幕与画面文字】详见 [references/audio-subtitle-guidelines.md](references/audio-subtitle-guidelines.md)，按需读取。
## 8. 资产与 Prompt 规则入口

按需人物、产品、音色资产，视觉关键帧、图片 PE、视频五段式、符号和真实输入规则统一读取 `references/asset-generation.md`，不在主入口维护第二份详细合同。场景、Logo、包装、道具、UI 和风格只作为用户素材或关键帧设计内容，不默认生成独立资产。

所有生成必须继承已确认素材和创意；视频 Prompt 从校验通过的完整分镜与确认格位编译。实际提交前保存完整 Prompt 原文，默认静默留档；只有用户要求查看、排查或交接时才文件交付。

> 【9. 确认格式与分镜母版】详见 [references/confirmation-and-storyboard.md](references/confirmation-and-storyboard.md)，按需读取。
## 10. 对外沟通、Prompt 留档与交付边界

> 触发条件：向用户输出内容、保存 Prompt 留档或交付产物时读这一节。

- 用户可见输出只展示参数确认、素材询问、脚本、分镜与成片结果，不暴露内部流程与工具名。
- 只有图片和视频写入画布并同步用 `present_files` 交付，其余文件只走文件入口。
- 用户可见产物做到一个交付一个，不等同类产物全部完成再堆叠。
- 提交生图或生视频前必须把完整 Prompt 原文静默保存到项目阶段目录，默认不展示不交付。

本节细则见 references/communication-prompt-archive-and-delivery-boundary.md，按需读取。