---
name: game-asset-design-gate-rules
description: 2D 游戏素材的设计确认闸门。当用户想要新建、重做、补齐、替换、迭代或统一 2D 游戏素材，需要先做参考候选筛选、判定质量阶梯、锁定项目视觉基线、写素材 brief、形成 image spec 或走设计预览确认时自动使用。设计尚未确认前不进入真实生成、后处理或 Godot 交付；已确认设计的生产、动画、地图、后处理和 Godot 交接请转交 `game-asset-production-handoff-rules`。正式素材任务默认先走本 skill 内置的设计收口工作流（references/sprite-forge-workflow.md）：先检索参考候选，再出设计图给用户确认。
---

# 2D 游戏素材设计确认闸门

## 作用

这个 skill 只负责 2D 游戏素材链路里的"设计"这一段：明确素材的玩法职责、视觉方向、风格边界与可读性目标，并在真实生成前完成参考筛选、质量阶梯判定、项目视觉基线锁定、素材 brief 和设计预览确认。生成、后处理和 Godot 交付由 `game-asset-production-handoff-rules` 负责，两者是同源拆分，设计闸门必须先通过，生产交接才能开始。

在进入实现前，默认先走本 skill 内置的设计收口工作流（references/sprite-forge-workflow.md）做美术设计收口：先检索外部参考候选给用户，再基于用户选定截图配合 `Image Generation Skill` 产出设计图预览；只有用户确认设计方向后，才把结果交给 `game-asset-production-handoff-rules` 进入正式生产。

## 自动触发范围

出现以下任一意图时，自动使用本 skill：

- 用户明确要求"做素材""设计素材""生成素材""换美术""补 2D 资源""重做角色/怪物/UI/地图素材"。
- 当前任务推进到某一步，发现缺少角色、怪物、子弹、道具、图标、地图、瓦片、场景道具、特效、HUD 等 2D 素材，需要先确定设计方向。
- 需要把第三方素材站、商店页、作品页或用户提供截图当成参考，再重新设计项目自己的原创素材。
- 需要先去素材网站检索候选、给用户看截图、再根据用户选中的参考做原创设计。
- 需要判定当前资产该走哪个质量阶梯（Tier 0~3），或需要锁定/核对项目视觉基线。
- 需要把设计方向写成素材 brief 或 image spec，交给生产组实现。

以下情况不要用本 skill：

- 3D 模型、3D 场景、骨骼动画、音效、配乐、文案、纯代码逻辑。
- 用户只是在问"这个素材授权是否可用"，但还没有进入素材设计或生产阶段。
- 设计已经确认，只需要真实生成、切帧、后处理或 Godot 交付：见 `game-asset-production-handoff-rules`。

## 核心原则

> 触发条件：处理 2D 游戏素材的设计确认环节时，按本节要点推进，确认未通过不进入生产。

- 设计阶段默认先走本 skill 内置的设计收口工作流（references/sprite-forge-workflow.md），先检索外部参考候选、让用户选定参考方向，再写 image spec，最后出设计图预览等待确认。
- 第三方素材站、商店页与用户提供截图默认只做参考，不直接入库；需要参考时先做差距拆解再重设计。
- 先满足玩法可读性，再追求装饰细节；商业级场景物件优先于轻装饰交付。
- 只构建项目原创 2D 素材，不允许混用不同画风、描边、渲染方式、光照方向与材质语言。
- 项目风格一致性是强制前置条件；交付前必须做风格一致性自审，不通过时优先回炉。

本节细则（七条核心原则全文与逐条补充）见 references/core-principles.md，按需读取。

## 设计确认流程

> 触发条件：处理 2D 游戏素材的设计确认环节时，按本节要点推进，确认未通过不进入生产。

- 默认顺序固定为：检索外部参考候选、给用户看候选、用户选定参考、锁定项目视觉基线、形成 image spec 或素材 brief、生成设计图预览、展示并等待确认。
- 第 1 步先识别资产任务类型，第 1.2 步做参考候选筛选，第 1.5 步判定质量阶梯，第 1.6 步锁定项目视觉基线。
- 第 2 步先写素材 brief，第 3 步处理外部参考素材；有参考图时必须做差距拆解，至少比较外轮廓、线条节奏、姿态生长势、负形、材质层次与局部焦点。
- 不要输出"就直接用这个包"作为结论；设计确认未通过前不进入真实生成、后处理与 Godot 交付。

本节细则（各步骤判定标准与确认闸门）见 references/design-confirmation-flow.md，按需读取。

## UI、图标、掉落物

- 优先强调识别速度。
- 小尺寸下先看大色块和轮廓，不要先堆细节。

## 设计输出模式

每次执行本 skill，优先按这个结构组织结果：

1. 资产目标
2. 参考提炼
3. 原创 brief
4. 设计预览方案
5. 用户确认状态

用户确认满意后，把以上 5 项交给 `game-asset-production-handoff-rules`，由对方接续"生成方案 / 后处理方案 / Godot 交付物"。

## 资源

- 资产模式判定： [references/asset-modes.md](references/asset-modes.md)
- 提示词规则： [references/prompt-rules.md](references/prompt-rules.md)
- 商业级审稿闸门： [references/art-direction-quality-gate.md](references/art-direction-quality-gate.md)
- 项目风格一致性合同： [references/project-style-consistency-contract.md](references/project-style-consistency-contract.md)
- 图像设计交接合同： [references/image-spec-contract.md](references/image-spec-contract.md)
- 设计预览确认闸门： [references/design-preview-confirmation-gate.md](references/design-preview-confirmation-gate.md)
- 参考与原创边界规则： [references/reference-only-policy.md](references/reference-only-policy.md)
- 设计收口工作流（吸收自 agent-sprite-forge）： [references/sprite-forge-workflow.md](references/sprite-forge-workflow.md)
