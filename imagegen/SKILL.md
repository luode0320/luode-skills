---
name: "imagegen"
description: "用于生成或编辑位图图片，例如插画、照片、纹理、精灵图、UI 图、概念图、透明底抠图等。当用户要“生图”“改图”“参考图出新图”“做图片素材”时使用；覆盖文生图、图生图、图片编辑、电商图、广告图、详情页、带货种草等图片场景。优先使用宿主内置出图工具；内置工具不可用或用户要求 CLI/API/模型参数控制时，使用本 skill 捆绑的双模 CLI 通道（唯一模型 gpt-image-2，支持多Key并发池与OpenAI/AI Hive兼容端点）出图。不要用于更适合直接修改 SVG、矢量资源或代码原生图形的任务。"
---

# Image Generation Skill（imagegen）

> 本目录（仓库根目录 `imagegen/`）是本仓库维护的权威版本，仅使用 `gpt-image-2` 单一模型，吸收 OpenAI 兼容端点、多 Key 并发密钥池与 AI Hive CLI 通道后独立成稿；不依赖任何单一 agent 宿主。

用于为当前项目生成或编辑位图图像：网站素材、游戏素材、UI 预览图、产品图、线框图、Logo 探索图、照片风图像、信息图、角色动作帧等。

## 模型梯队与优先级原则

本 skill 只允许使用 `gpt-image-2` 一个模型，不再提供任何其它候选模型；所有通道的默认值、优先级链与示例配置都必须收敛到它：

- **`gpt-image-2`（唯一模型）**：
  - **画质特质**：色彩自然均衡，标准写实光影。
  - **耗时**：单张约 45 秒。
  - **选型建议**：全场景唯一选择，不按画质或速度做模型切换。
- **禁止事项**：不得再引入、回退或透传其它模型名（包含历史版本的 `gpt-image-2.5-sunburst`、`gpt-image-2.5-flare`）；用户在请求里点名其它模型时，明确说明本 skill 只支持 `gpt-image-2`，由用户决定是否按该模型继续。

## 顶层模式

本 skill 只有两条真实出图路径，其余（程序绘制、脚本拼图、SVG/HTML/CSS/canvas 合成、占位图）一律不算出图：

1. **内置模式（默认优先）**：使用当前宿主提供的内置位图生成工具（不同宿主名称不同，如 WorkBuddy 的 ImageGen、Codex 的 `image_gen`）。零配置，普通生图、改图、简单透明底需求直接用它。
2. **CLI fallback 模式**：使用捆绑的 `scripts/imagegen.py` 或 `scripts/image_gen.py`。支持 OpenAI 兼容接口（如 `https://api.luode.vip/v1` 等中转平台）与 AI Hive OpenAPI 接口。固定使用 `gpt-image-2`，支持多 Key 轮换与限流故障切换。当内置工具不可用、需要一次并发生成多张不同图、或需要参数控制时走本路径。

判定优先级：内置可用 → 用内置；内置不可用 → 验证 CLI fallback 后出图；两条都不可用 → 明确标记 blocked（尚未生成最终图片），不伪造。

## 全局用户配置体系与多 Key 并发池

> 触发条件：需要写入或排查 `~/.imagegen/config.json`、处理多 Key 并发与 429 降级时，按本节定位后再读细则。

- 配置目录固定 `~/.imagegen/`，主配置固定 `config.json`，所有通道共用一份，不按通道分文件。
- 加载优先级：CLI 入参 → `IMAGEGEN_*` 环境变量 → `~/.imagegen/config.json` → Windows 用户级 `PROJECT_IMAGE_*` → 系统兜底 `gpt-image-2`。
- 长期配置只写回 `config.json`；环境变量只做运行时覆盖。
- 多 Key 池按 Round-Robin 轮询派发，遇 429 或配额不足自动切下一个 Key 并指数退避；单 job 失败不影响其它 job。
- agent 不得代填 Key，不得在过程性输出中回显 Key 原值。

本节细则（配置文件结构、并发与限流实测数据、串行开关）见 references/config-and-key-pool.md，按需读取。

## 核心规则

- 只要用户请求语义属于生图相关，即使没说"请用 imagegen"，也必须自动触发本 skill。
- 两条真实路径都不可用时才允许 blocked；blocked 状态下不得假装图片已生成、不得输出"最终 PNG/WebP"，只能给出明确标注的中间产物（prompt 草稿、image brief、环境检查结果、修复步骤等）。
- 不允许因为"有脚本能画个差不多的图"就绕开真实生成链路，也不允许把设计草图、占位图说成已完成素材。
- 不要因为用户只是改尺寸、质量、输出路径就主动切 CLI；只有确实需要 CLI 控制或内置不可用时才切。
- 用户显式要求 CLI 时用捆绑的 `scripts/imagegen.py`，不要自建一次性 SDK 脚本。
- 模型固定使用 `gpt-image-2`，不按画质或速度做模型切换；用户点名其它模型时先说明本 skill 只支持 `gpt-image-2`。
- **【生成后符合度自检铁律（Post-Generation Compliance Self-Check）】**：**出图不等于任务完成**。每次生成或编辑后，必须拿用户原始提示词与本轮约束逐条比对，对每一条要求给出 `符合 / 不符合 / 无法判定` 的验收结论；只要存在任何**不符合**项，就**不得交付**，必须按不符合项定向修改提示词并**重新生成新图**（版本号递增、不覆盖旧版），直到全部要求符合才允许进入保存与汇报。连续 3 轮仍未达标时停止自动重试，改为向用户说明差距、已尝试的修改与候选方向，不得把"生成成功但不符合提示词"的图当成完成结果。
- **【游戏素材默认非像素铁律（Default Anti-Pixel Rule for Game Assets）】**：凡是处理 2D 游戏资产（角色、怪物、英雄、NPC、Boss、地图地砖、场景组件、技能特效、道具、UI 图标、Sprite 精灵图）的生图或改图请求，**除非用户显式要求“像素风 / pixel art / 8-bit / 16-bit / 点阵 / 复古像素”**，否则**一律默认采用现代 2D 高清微立体手绘矢量卡通风格（Modern 2D High-Definition Stylized Vector Cartoon Art）**，且底层必须默认自动注入黄金反像素负向词库（`pixel art, pixelated, 8-bit, 16-bit, retro sprite, mosaic, dithering, low resolution, aliasing, jagged lines, photo, photorealistic, noise, 3d render artifacts, blurry edges, compression artifacts, dirty textures, sketch lines`）。严禁在用户未显式要求像素时默认生成像素画或粗糙点阵图。

## 什么时候用 / 什么时候不用

- 用：生成全新图片、基于参考图生成新图、编辑现有图片、生成一批位图素材、透明底抠图。
- 不用：明显更适合直接改 SVG/矢量图标系统；更适合用 HTML/CSS/canvas 画的简单图形；已有可编辑原生源文件；用户明确要确定性的代码原生输出。

## 判定思路

1. **意图**：`generate`（无图或图仅作风格/构图参考）vs `edit`（保留原图主体、修改局部）。本地文件走内置 edit 时先把它读进上下文；需要文件路径控制、mask 等 CLI 专属参数时走 CLI。
2. **数量**：默认并发。需要多张**不同**图时，走 CLI 的 `generate-batch` 一次提交，默认 `--concurrency 5`（已于本机单 Key 实测 5 路并发稳定、无 429）；内置通道实测并列调用仍会排队串行，因此多图不走内置。`--batch N` 仍然只表示同一 prompt 出 N 张变体，与"多个不同 prompt 并发"是两件事。
3. **批量策略**：
   - **多张不同内容（默认并发）**：写一份 JSONL（每行一个 `{"prompt": "...", "out": "name.png"}`），用 `generate-batch --input jobs.jsonl --out-dir <dir>` 一次跑完；默认并发 5，上限 25。
   - **同一 prompt 多张变体**：用 `--n N`（生成接口的 `n` 参数）或 AI Hive 通道的 `--batch N`。
   - **内置通道**：内置工具没有批量 API；实测同一轮并列发起 3 次内置生图仍是依次执行（完成时间戳间隔约 11s），不构成真并发。多张不同图且数量 ≥ 2 时，默认切 CLI `generate-batch`。
   - **降级为串行**：`--concurrency 1`。仅在并发出现持续 429、配额冲突或显式要求可复现顺序时使用。

## 工作流

> 触发条件：执行生图或改图任务时读这一节。
- 先定顶层模式（内置优先，否则 CLI fallback）与 `generate` / `edit` 及输入图角色。
- 多图（≥ 2 张且内容不同）拆独立 job 一次写 JSONL 走 `generate-batch`。
- 出图后逐条打勾自检，任一项 `不符合` 即定向重做，版本按 `v1`、`v2` 递增，3 轮不达标即停。
- 交付先展示再给路径：宿主可视化通道、`data:` 内联、宿主本地协议依次试，Qoder CN 走 `present_visualization`。

本节细则（含自检清单与嵌入通道口径）见 references/imagegen-workflow.md，按需读取。

## 透明底规则

- 默认流程是"纯色抠图背景 + 本地去底"，不依赖模型原生透明通道：
  1. 生成铺满纯色背景（默认 `#00ff00`，绿色主体用 `#ff00ff`，避免与主体撞色）、无阴影/渐变/地面/反射的主体图。
  2. 用 `scripts/remove_chroma_key.py` 本地去底（仅依赖 Pillow）：

  ```bash
  python "<skill-dir>/scripts/remove_chroma_key.py" --input <source> --out <final.png> \
    --auto-key border --soft-matte --transparent-threshold 12 --opaque-threshold 220 --despill
  ```

  3. 校验 alpha 与边缘（无绿边/紫边），正式资产存入项目目录。
- `<skill-dir>` = 本 SKILL.md 所在目录（脚本路径解析规则见下）。
- 复杂透明主体（毛发、皮毛、羽毛、烟雾、玻璃、液体、半透明/反光材质、软阴影）本地抠图效果差，或用户明确要真透明时：说明当前通道不支持原生透明，回到内置工具尝试或与用户对齐处理方式，不擅自承诺透明结果。

## Prompt 增强

- 允许补：构图提示、预期用途、必要布局约束、合理的场景具体化。
- 禁止补：用户没提过的额外角色/物体、品牌文案、故事设定、没依据的左右位置要求。
- 图片内文字必须逐字出现时用引号包围，指定语言、大小写、换行、位置；交付前人工复核。
- 参考图角色要逐张说清（图 1 提供商品、图 2 提供材质、图 3 提供构图），不要让模型猜冲突关系。
- 详细技巧、use-case taxonomy、共享模板见 `references/prompting.md`；可直接复制的样例见 `references/sample-prompts.md`。

## 保存规则

- 内置模式生成文件默认落在宿主默认位置；不要依赖内置工具的目标路径参数，需要特定位置时先生成再移动/复制。
- 图片是当前项目正式资产时，统一存到项目根目录 `images/<YYYYMMDDHHMMSS>/`；同一批次的正式资产放同一时间戳目录。
- 保存优先级：用户指定路径 > 项目 `images/<YYYYMMDDHHMMSS>/` > 仅预览（留在默认位置即可）。
- 不要把项目实际依赖的图片只留在宿主默认目录。
- 同一张图多轮优化默认递增版本号（`hero-v1.png`、`hero-v2.png`…）；从无版本起步的第一版直接用 `v1`；用户明确要替换时才覆盖。
- **落盘与展示是两个独立交付项**：落盘保证资产可复用，展示保证用户当场看得见；两者都要做，不得用其中一个替代另一个。

## CLI 通道与并发批量通道

> 触发条件：内置生图通道不可用、需要走 CLI fallback，或需要一次提交多张不同 prompt 的批量任务时，按本节选择通道。

- 内置可用时优先内置；内置不可用时先验证 CLI fallback 再出图；两者都不可用才标记 blocked，不伪造产物。
- CLI fallback 走 `scripts/imagegen.py`（固定 `public_model_gpt_image_2`），支持文生图、参考图、批量与参数透传。
- 多张不同图默认走 `scripts/image_gen.py generate-batch`，asyncio + Semaphore 真并发，默认 5 路、上限 25 路。
- 单 Key 下并发同样有效，只是共享同一条限流额度；串行只作限流兜底，不再是默认。

本节细则（JSONL 输入、关键参数表、实测耗时、AI Hive 子命令速查与示例）见 references/cli-channels.md，按需读取。

## 环境自检（CLI fallback）

> 触发条件：换机器、干净环境首次跑 CLI fallback，或 CLI 通道报依赖缺失时，按本节逐项自检。

- 运行时依赖：Python 3 + `requests`；透明底去底额外需要 Pillow。
- API Key 由 `~/.imagegen/config.json`（权限 0600）、环境变量与 `--api-key` 自行控制，同时备份一份到知识库 `60-Secrets/`（按 `knowledge-flow` 凭据路由经索引表取备份）。
- 自检三步：先 `init` 配置 Key，再跑一次带 `--no-download` 的最简 `generate` 拿到 `taskId`，最后确认去底场景 `import PIL` 可用。

本节细则（依赖表全文、凭据口径、换机恢复步骤）见 references/env-selfcheck.md，按需读取。

## 错误处理

出现非预期失败、退出码为 0 但结果不可信、参数被拒、鉴权失败、限流等，先按参数 / 环境 / 鉴权 / 网络限流 / 模型能力 / 输出校验分类，读取 `references/error-casebook.md` 匹配案例；同一失败假设最多无变化重试一次。禁止在输出中回显 API key、token 等凭据原值。

## 参考文件

- `references/prompting.md` — prompt 结构、specificity、use-case taxonomy、共享模板
- `references/sample-prompts.md` — 可直接复制的 prompt 样例
- `references/cli.md` — AI Hive CLI 通道完整参考（generate/task/upload/init 参数与模型说明）
- `references/error-casebook.md` — 已验证错误案例库（active/candidate 状态演进）
- `references/config.example.json` — API 配置示例
- `references/config-and-key-pool.md` — 全局配置体系、加载优先级与多 Key 并发池
- `references/cli-channels.md` — CLI fallback 与并发批量通道完整参考（JSONL、参数表、实测耗时、子命令速查）
- `references/env-selfcheck.md` — CLI fallback 环境依赖与三步自检
- `scripts/imagegen.py` — AI Hive CLI 通道（固定 `public_model_gpt_image_2`）
- `scripts/remove_chroma_key.py` — 透明底本地去底（纯 Pillow，通道无关）
- `workbuddy-absorption-map.md` / `references/source-notes.md` — 吸收登记（gpt-image-2 → imagegen）
