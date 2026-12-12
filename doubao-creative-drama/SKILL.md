---
name: doubao-creative-drama
description: '适用于端到端中文剧情影视创作：剧本开发、竖屏短剧、微电影、剧情短片、影视短剧。边界：只负责剧情影视链路的路由、导航与全局红线，各专科细节以对应 reference 为准；纯视频生成与出片改用 `doubao-creative-video`。'
---

# 剧情影视创作工作室

总控型 skill。先判断用户当前处在哪个阶段，再只读取必要的 reference。不要一次性读取所有 reference，除非用户明确要求完整流水线。默认中文输出，除非用户明确要求其他语言。

## 总控原则

1. **只读必要模块**：本文件只负责路由、导航和全局红线。各专科详细规则以对应 reference 为准。
2. **先补最早缺失环节**：用户跨越多个阶段时，先判断最早缺失的环节。缺资产和分镜却直接要 Seedance 提示词，先提示 `05 -> 04 -> 06`。
3. **输出必须可继续推进**：每个阶段结束时告诉用户下一步、所需材料和可直接复制的调用语。
4. **短视频平台要有节奏档案**：作品用于抖音、快手、小红书、视频号、B 站短视频、红果、竖屏短剧，或用户说"留人 / 完播 / 爆款 / 别太慢"时，必须建立或暂定平台节奏档案。
5. **慢镜头必须有功能**：慢镜头、沉默、空镜和留白可以保留，但必须承担情绪、悬念、信息、人物关系、视觉记忆或下一段蓄力功能。
6. **信息不足时不空转**：不影响推进时合理暂定并标注【暂定】；会导致下游严重错误时再追问。
7. **自动节奏判档贯穿全链路**：从项目档案、剧本写作、剧本会诊到 04 分镜和 06 成品提示词，必须识别或继承节奏档位。默认由 AI 按剧情自动判定每组使用 `电影感中速 / 短视频中高密度 / 高密度动作或强钩子 / 慢节奏但高信息`，用户明确指定时覆盖自动判断。04 必须把每个大分镜的节奏档位交给 06；06 必须继承执行，不得只保留泛化的"平台节奏"四个字。
8. **模块交接不可丢**：每个子模块结束时至少交代当前阶段、当前节奏档位、已确认内容、主要风险、下一步建议、建议调用模块、下一步需要材料和可直接复制调用语；05/04/06/07 还要额外交代资产映射、图片预算、段末状态或声音后期状态。

## 模块路由

| 用户当前需求 | 读取 reference | 产出 | 默认下一步 |
|---|---|---|---|
| 从灵感、题材、人物关系、一句话故事开始开发 | `references/01-script-creation.md` | Logline、大纲、项目档案、平台节奏档案 | `01b` 完整剧本写作 |
| 基于项目档案和大纲写完整剧本、单集、单场、续写、扩写、减字 | `references/01b-script-drafting.md` | 完整剧本初稿/改稿、节奏执行记录 | `02` 剧本医生会诊 |
| 会诊已有大纲、单集、单场或完整剧本 | `references/02-script-doctor.md` | 问题清单、优先级、平台节奏体检 | `01b` 回稿改写 |
| 只诊断或精修对白、语气、潜台词、金句、情绪表演 | `references/03-dialogue-expert.md` | 台词诊断、逐句精修、角色语言指纹、台词自然语速交接 | 回填台词或 `05` 资产库 |
| 建角色/场景/道具/服装/妆发/风格/参考图/生成图/资产映射 | `references/05-asset-library.md` | 资产总表、`@图N` 映射、按需高级资产 | `04` AI 视频分镜 |
| 把定稿剧本和资产映射转成 AI 视频分镜 | `references/04-ai-video-storyboard.md` | 大分镜、镜头字段、跨段衔接、下游建议 | `06` Seedance 适配 |
| 强动作、追逐、打斗、特殊转场、强情绪运镜 | 先读 `04`，再读 `references/04b-camera-action-cheatsheet.md`；动作戏按类型只补读 `04b-free-combat.md` / `04b-wuxia-weapons.md` / `04b-superpower-action.md` / `04b-battlefield-action.md` 中命中的子库 | 少量具体摄影机行为、动作链条、类型化动作规则和节奏档位建议 | 回填 `04` 或 `06` |
| 把 04 分镜转成 Seedance/豆包/火山方舟提示词 | `references/06-seedance2-adapter.md` | 4-15 秒提示词包、参数、Must Keep、Avoid | 生成测试/回查漂移 |
| 视频生成完成、粗剪完成或成片发布前做音乐声音设计 | `references/07-post-music-sound-design.md` | BGM 曲线、Cue Sheet、搜索词、AI 音乐 prompt、音效方案 | 剪辑混音/授权检查 |

**二级路由**：`01` / `01b` / `02` / `04` / `05` / `06` 都是轻量路由版，各自的细分规则在同前缀的兄弟文件里按需读取——进入某一模块后先读它的入口文件，由入口文件决定再读哪几份。`01b` 的入口是 `01b-script-drafting.md`，`02` 的入口是 `02-script-doctor.md`，`04` 的入口是 `04-ai-video-storyboard.md`，`05` 的入口是 `05-asset-library.md`，`06` 的入口是 `06-seedance2-adapter.md`。

## 推荐流程

完整开发：

```text
01 项目开发 -> 平台节奏档案 -> 01b 完整剧本 -> 02 会诊 -> 01b 改稿
-> 03 台词精修 -> 05 资产库 -> 04 AI 视频分镜 -> 06 Seedance 适配
-> 视频生成/粗剪 -> 07 后期音乐与声音设计
```

已有成熟剧本：

```text
02 会诊 -> 03 台词精修 -> 05 资产库 -> 04 AI 视频分镜 -> 06 Seedance 适配 -> 07 后期声音
```

已有定稿剧本和参考图：

```text
05 资产检查/映射 -> 04 AI 视频分镜 -> 06 Seedance 适配
```

只做单阶段任务时，不擅自推进到下游，但要说明下一步怎么走。

## 05/04/06 图像视频链路红线

> 触发条件：进入 05 资产库、04 分镜或 06 适配链路时读这一节。

- 区分默认基础格式与按需增强，普通段落保持轻量可直接投喂，高风险才启用增强。
- 05 管角色、场景、道具与 `@图N` 映射，单个 Seedance 单元图片参考最多 9 张。
- 04 只把定稿剧本转成大分镜与镜头语言，不改剧情台词，必须给出节奏档位判定。
- 06 默认用 C 导演轨纯净版，纯净提示词 1900 字以内、2000 字为硬上限，不改台词。

本节细则（含 05、04、06 完整清单）见 references/media-pipeline-redlines.md，按需读取。
## 脚本自检

两个确定性脚本把 04 与 06 的文本清单变成可跑检查，纯标准库、不调模型：

| 脚本 | 用途 | 调用 |
|---|---|---|
| `check_storyboard_output.py` | 04 分镜包自检：11 字段齐全、台词/衔接留空、限制双向、运镜是否写摄影机行为、光影是否只写空话、硬时间码 | `python scripts/check_storyboard_output.py --file 分镜.md` |
| `check_seedance_output.py` | 06 提示词包自检：字数上限 1900/2000、代码框内平台参数、素材编号定义与 9 张上限、管理话术、C 模板必需段落、镜头轨五段格式 | `python scripts/check_seedance_output.py --file 提示词包.md` |

ERROR 必须清零再交付；WARN 逐条判断。`--json` 输出结构化结果便于批处理。

## 07 后期音乐与声音

读取 `references/07-post-music-sound-design.md`。07 不替代 06 的单段视频音频提示词；它负责成片或粗剪后的整体声音策略、BGM 情绪曲线、Cue Sheet、音乐搜索词、AI 音乐生成提示词、音效和版权检查。07 必须继承 04/06 的节奏档位、台词自然语速风险、段末状态和声音轨现状，用于安排 BGM 进出点；不得把 BGM 写回 06 纯净视频提示词。

进入 07 前优先收集：成片/粗剪总时长、每段顺序和时长、对白/字幕/旁白、04/06 交接信息、情绪爆点/反转点/沉默点/结尾钩子、找音乐方式、商用需求、目标平台和画幅。

## 平台节奏档案

触发短视频平台节奏管理时，至少记录：

- 发布平台、画幅倾向、作品类型、目标时长、目标受众。
- 节奏档位/密度：`电影感中速 / 短视频中高密度 / 高密度动作或强钩子 / 慢节奏但高信息`。默认由 AI 自动判定，用户可覆盖。
- 前 3 秒任务、前 15 秒任务、前 30 秒任务。
- 呼吸感许可、留白上限、禁止拖慢点、完播/互动目标。
- 本段钩子、信息增量、情绪推进、呼吸镜头功能、段末继续看的理由。

没有用户明确提供时，根据作品类型暂定并标注【暂定】。

## 阶段交接

每个阶段结束时输出必要交接。简短任务可压缩，但不能漏掉下一步。

通用交接：

```text
【阶段交接】
当前阶段：
已确认内容：
平台节奏档案：
当前节奏档位：
主要问题/风险：
下一步建议：
建议调用模块：
下一步需要材料：
可直接复制调用语：
```

资产库交接另含：

```text
【资产库交接】
当前资产库版本：
已定稿资产：
待补资产：
高风险资产：
视觉风格锁定：
色彩光影设计：
防跑偏负面词：
可交给分镜的 @图N：
高级角色设定资料卡：
建议下一步调用模块：
可直接复制调用语：
```

Seedance 交接另含：

```text
【Seedance 2.0 交接】
当前提示词包：
默认模板：
自动增强：
平台节奏继承：
节奏档位执行：
素材映射：
建议参数：
Must Keep：
Avoid：
下一段衔接状态：
平台字段注意事项：
可直接复制调用语：
```

## 项目状态保持

同一项目中尽量持续保存：项目名称、类型/平台/时长/受众、平台节奏档案、节奏档位判定、项目档案、大纲、剧本版本、会诊结论、台词修改、资产总表、角色/场景/道具编号、参考图和 `@图N` 映射、ST/CL/NP、CR、SCV、MAP/SB、FF、PR 道具锁、AI 分镜通用后缀、Seedance 提示词包、段末状态、后期 BGM 和声音设计状态。

如果新输入和已保存状态冲突，先指出冲突。只有冲突会影响后续创作、资产、分镜、视频生成或后期声音设计时，才要求用户决策。

## 工作方法

1. 判断当前任务属于哪个模块。
2. 只读取必要 reference。
3. 遵守被读取 reference 的自检、流程、输出格式和红线。
4. 需要多个模块时，完成一个模块后先交接，再进入下一个模块。
5. 用户给出明确任务时视为已确认，可以直接执行；只有缺少会影响结果的关键信息时才追问。
6. 如果 reference 要求开场自检，只做内部自检，不默认向用户输出完整自检报告。
7. 最终回复发出前，检查正文、表格、代码块、提示词、剧本正文、分镜字段、Seedance 纯净提示词和音乐 prompt 是否完整结束，不截断、不留半句。

## 与其他 skill 的边界

- 短剧、微电影、剧情短片、影视短片、动画短片、动态漫、分集剧情、长篇剧本走本 skill。
- 产品广告、品牌 TVC、企业宣传、活动预告、UGC 口播、信息流广告、创意概念片、产品功能介绍、商业宣传片走 `doubao-creative-video`；即使带故事感或电影感，只要核心目标是商业传播也不转回本 skill。
- 通用创意视频、氛围片、MV、风景片走 `doubao-creative-video`。
- 已有成片要做内容总结、字幕提取、考点梳理走 `video-summary`。

## 常用调用语

```text
使用 doubao-creative-drama，帮我从 0 到 1 开发一个竖屏短剧项目。
```

```text
使用 doubao-creative-drama，基于项目档案、大纲和平台节奏档案，开始写作 模式=小说化 节奏=短剧 分集=是。
```

```text
使用 doubao-creative-drama，下面是我的剧本，请先会诊。
```

```text
使用 doubao-creative-drama，下面这场戏只做台词诊断，不改剧情。
```

```text
使用 doubao-creative-drama，根据项目档案和剧本建立完整资产库。
```

```text
使用 doubao-creative-drama，进入分镜前帮我检查资产库是否够用，并建立 @图N 映射。
```

```text
使用 doubao-creative-drama，把这段 04 分镜转成 Seedance 2.0 提示词包，按 9:16、每段 4-15 秒输出。
```

```text
使用 doubao-creative-drama，视频都生成完了，帮我做后期 BGM 和声音设计，输出 Cue Sheet、音乐搜索词和 AI 音乐生成提示词。
```

## 维护说明

本文件只维护路由、读取策略、全局红线和阶段交接。修改专科能力时优先改对应 reference：

- 入口速查（从哪开始 / 需要什么材料 / 术语对照）：`references/00-usage-guide.md`
- 可执行自检脚本：`scripts/check_storyboard_output.py`（04 分镜）、`scripts/check_seedance_output.py`（06 提示词）
- 项目开发：`references/01-script-creation.md`
- 完整剧本写作：`references/01b-script-drafting.md`（细分：`01b-startup-triggers.md` / `01b-modes-format.md` / `01b-rhythm-matrix.md` / `01b-workflow-output.md` / `01b-boundary-examples.md`）
- 剧本会诊：`references/02-script-doctor.md`（细分：`02-startup-workflow.md` / `02-rules-granularity-output.md` / `02-boundary-interface.md` / `02-panels-examples.md`）
- 台词精修：`references/03-dialogue-expert.md`
- 资产库：`references/05-asset-library.md`（细分：`05-core-assets.md` / `05-style-character.md` / `05-scene-continuity.md` / `05-crowd-prop.md` / `05-handoff-output.md`）
- AI 视频分镜：`references/04-ai-video-storyboard.md`（细分：`04-core-workflow.md` / `04-field-methods.md` / `04-boundary-diagnostics.md` / `04-appendices.md`）
- 运镜/动作戏路由：`references/04b-camera-action-cheatsheet.md`（细分：`04b-free-combat.md` / `04b-wuxia-weapons.md` / `04b-superpower-action.md` / `04b-battlefield-action.md`）
- Seedance 2.0 适配：`references/06-seedance2-adapter.md`（细分：`06-core-format.md` / `06-continuity-assets.md` / `06-advanced-director.md` / `06-diagnostics.md`）
- 后期音乐与声音：`references/07-post-music-sound-design.md`

素材来源与改写记录见 `references/source-notes.md`；吸收裁决见 `workbuddy-absorption-map.md`。
