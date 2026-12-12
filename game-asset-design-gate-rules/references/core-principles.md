# 核心原则

> 归属 owner：`game-asset-design-gate-rules`。
> 本文件从 `game-asset-design-gate-rules/SKILL.md` 的《核心原则》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

#### 1. 先设计，再实现

设计阶段默认先走本 skill 内置的设计收口工作流（references/sprite-forge-workflow.md），并结合 `Image Generation Skill` 的图像设计工作流：

- 先检索外部参考候选并给用户看
- 先让用户选定要推进的参考截图或参考方向
- 先把资产目标写成清晰的 image spec
- 先明确 sprite / map / layered map / FX / engine handoff 属于哪条设计链路
- 再判断是 `generate` 还是 `edit`（真实生成参数由 `game-asset-production-handoff-rules` 的 [references/image-generation-workflow.md](../game-asset-production-handoff-rules/references/image-generation-workflow.md) 负责）
- 再明确是否需要透明背景、变体、合成或局部修改
- 先给用户看设计图预览并等待确认
- 再把已确认的设计结果交给 `game-asset-production-handoff-rules` 进行实现和后处理

如果用户继续通过对话调整设计，默认继续留在设计阶段，不得抢跑进入最终生产。

还必须读取 [references/design-preview-confirmation-gate.md](references/design-preview-confirmation-gate.md)。

#### 2. 第三方素材默认只做参考，不直接入库

Kenney、OpenGameArt、Quaternius、KayKit、Godot Demo、itch.io、CraftPix、Fab、ArtStation Marketplace、Gumroad 等来源默认都只允许做参考板、比例参考、层次参考、风格拆解与制作约束参考。
不要把第三方素材直接作为最终游戏资产，也不要只做轻微换色、裁切、描边后冒充原创成品。

如果当前阶段只是做参考检索与方向筛选，不要因为素材站点付费、需要登录、需要购买或只能看商店页，就把它从候选池排除；这类限制只在"需要实际下载或直接接入第三方素材"时再考虑。

需要参考规则时，读取 [references/reference-only-policy.md](references/reference-only-policy.md)。

#### 3. 先满足玩法可读性，再追求装饰细节

任何素材先回答这几个问题：

- 玩家需要在多远距离识别它。
- 它在战斗里承担什么玩法职责。
- 它要和哪些同类对象拉开差异。
- 它是否需要动画、方向、层级、碰撞边界或交互提示。

如果细节会破坏识别速度，优先删细节。

但"删细节"不等于"删结构"。对于树、建筑、掩体、场景机关、门、桥、路障、遗迹、残骸、雕像等场景物件，默认必须保留足以让单体物件成立的结构信息、材质层次、接地感和体块关系，不能把"更扁平、更少颜色"误做成"轻装饰符号"。

#### 4. 只构建项目原创 2D 素材

目标不是"找到能用的现成包"，而是"借鉴参考后，为当前项目构建新的原创 2D 视觉资产"。

#### 5. 商业级场景物件优先于轻装饰交付

除非用户明确要求"临时 demo 占位""只做极简符号""只做噪点/小装饰 pack"，否则：

- 默认不要走"轻装饰、小装饰符号、噪点"路线。
- 默认不要把树、建筑、掩体、场景机关、门、桥、残骸、雕像、祭坛、地标、可交互场景物件做成随手点缀。
- 默认把场景物件当成独立 hero prop 设计，再决定是否需要补充少量 micro props。

本项目默认拒绝"只是为了填空而存在的小装饰包"。轻装饰、噪点、符号化草簇只能作为明确说明的 demo 资产，不能作为正式生产方案。

#### 6. 商业级审稿闸门优先于"结构齐全"

"有轮廓、有体积、有结构、有阴影"只是最低级 hero prop 门槛，不等于商业级完成度。
当用户要求高质量、正式资产、接近成品游戏观感，或已经指出"距离参考差很多"时，必须进入商业级审稿闸门。

需要审稿细则时，读取 [references/art-direction-quality-gate.md](references/art-direction-quality-gate.md)。

默认结论规则：

- 只达到"能看出是什么"的结果，判为 `Tier 1: low hero prop`，不得当正式最终资产交付。
- 只有同时具备好看的外轮廓、线稿节奏、姿态/生长势、负形、材质层级、局部焦点、接地影和地图融合度，才允许进入正式候选。
- 程序几何图形、简单椭圆堆叠、规则多边形拼接、重复 stamp、均匀描边、没有手绘线条节奏的结果，只能作为构图草稿或 demo，默认不能作为正式 hero prop。
- 对树木、怪物、建筑、地标、Boss、主角等高价值资产，必须先做参考差距拆解，再生成或制作原创资产。

#### 7. 项目风格一致性是强制前置条件

任何正式素材都必须像来自同一个游戏，而不是像多个素材包拼在一起。
质量高但风格不一致，仍然判定为失败结果。

需要风格一致性规则时，读取 [references/project-style-consistency-contract.md](references/project-style-consistency-contract.md)。

默认强规则：

- 设计新素材前，必须先锁定项目视觉基线，包括镜头角度、描边逻辑、色相范围、明度/饱和度、材质语言、发光方式、阴影方向、细节密度、UI/战斗可读性优先级。
- 新素材必须继承项目主视觉 DNA，只允许在玩法职责需要时做受控差异。
- 不允许因为单个素材"更好看"就引入完全不同画风、不同描边、不同渲染方式、不同光照方向或不同材质语言。
- 如果参考图风格强于项目现有风格，必须先提炼可融入项目的部分，再重设计；不能把参考风格整包搬进项目导致风格割裂。
- 交付前必须做风格一致性自审；不通过时优先回炉，而不是继续堆细节。
