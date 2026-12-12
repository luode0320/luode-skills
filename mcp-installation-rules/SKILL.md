---
name: mcp-installation-rules
description: '适用于用户要求分析项目、检查是否需要安装 MCP、决定浏览器或 Godot 编辑器由哪个工具接管时。边界：只做安装与接管决策；单纯前端实现、浏览器自动化执行或 Godot 代码修改不代替对应主域 skill，运行期 timeout、EOF 与断连转交 `agent-runtime-recovery-rules`。'
---

# MCP 安装判定规则

只在“当前项目需不需要安装 MCP，以及后续浏览器 / Godot 编辑器由谁优先接管”这个问题上使用本 skill。
如果当前只是单纯做前端实现、浏览器自动化执行或 Godot 代码修改，不代替对应主域 skill。

## Skill 作用与适用场景

- 在整项目分析、环境准备或工具选型阶段，先判断当前项目是否需要补装 MCP。
- 识别前端项目标记，并要求优先接入 Chrome DevTools MCP。
- 对“谷歌浏览器 MCP”“Google Chrome MCP”“Chrome MCP”“Chrome DevTools for agents”等浏览器 MCP 说法做统一收口，避免同一工具被误当成多个候选。
- 识别 Godot 项目标记，并要求优先接入 Godot AI MCP。
- 当一个项目同时包含前端与 Godot 子项目时，允许两个 MCP 同时成为推荐安装项。
- 覆盖 Codex 本地配置缺口：若项目级 `./codex/config.toml` 或 `./.codex/config.toml` 缺少目标 MCP 配置，默认补齐而不是只停留在口头建议。以上 `./codex/config.toml` / `./.codex/config.toml` 特指 Codex CLI 的项目级 MCP 配置文件；Claude Code 的项目级 MCP 配置机制另见下方"平台判定与 Claude Code MCP 配置分支"，两者不通用，不得混用同一份配置文件语义。
- 为后续浏览器控制和 Godot 编辑器控制建立清晰的优先级，避免同类工具抢主导权。
- 仅负责 provisioning：安装、注册、配置补齐和首次可用性检查。已配置 MCP 在任务执行期间发生的 timeout、EOF、断开、失活或宿主异常，统一转给 `agent-runtime-recovery-rules`，不在本 skill 内猜测 reload/restart 命令。
- 浏览器路由唯一以 `references/tool-priority.md` 为准：Chrome Plugin（用户真实 profile 中**已有**的登录态、标签、Cookie、扩展）与 Chrome DevTools MCP（独立调试 / 验证）是不同能力；**「页面需要登录」本身不构成回退 Chrome Plugin 的理由**，本地调试系统（`localhost` / `127.0.0.1`）的凭据由调试侧提供、可自行注入，仍走内置浏览器通道；`browser-session-automation-rules` 仅在矩阵命中隔离 profile / session 自动化能力时使用，或作为不依赖用户 profile 的条件后备；`browser-advanced-testing-rules` 仅在矩阵命中 HAR / 视觉 diff / trace / 代理 / 多引擎等高级验证能力时使用；`browser-use-cloud-rules` 仅接收 Cloud 专属需求，并在任何收费动作前提醒 `BROWSER_USE_API_KEY`、检查 Billing 和硬费用上限、取得当次确认。

## 自动触发信号

- 用户明确说“检查项目是否需要安装 MCP”“看下这个项目要不要装 MCP”“帮我判断该装哪个 MCP”。
- 用户明确提到“谷歌浏览器 MCP”“Google Chrome MCP”“Chrome MCP”“Chrome DevTools for agents”“浏览器 MCP”之类说法，希望接入或统一浏览器侧 MCP 规则。
- 用户要求先分析项目，再决定浏览器、前端验证或 Godot 编辑器要由什么工具接管。
- 当前任务即将涉及前端页面验证、浏览器联动测试、真实页面交互，但仓库中尚未明确 MCP 接管策略。
- 当前任务即将涉及 Godot 编辑器联动、场景编辑、运行项目、抓取编辑器状态，但仓库中尚未明确 MCP 接管策略。

## 进入后先做什么

1. 先读 `references/project-signals.md`，按项目结构判断是否存在前端或 Godot 标记。
2. 再读 `references/tool-priority.md`，确认“需要安装什么”与“浏览器 / Godot 后续谁优先执行”的条件路由关系；不得把 Chrome Plugin 与 Chrome DevTools MCP 合并成同一工具。
3. 再读 `references/config-bootstrap.md`，确认 `./codex/config.toml` / `./.codex/config.toml` 的检查顺序与默认补齐动作。
4. 只有在需要给出当前可参考安装来源时，再读 `references/current-sources.md`。
5. 输出结论时必须明确三件事：
   - 是否命中前端项目标记
   - 是否命中 Godot 项目标记
   - 对应 MCP 的安装建议、配置补齐结论、别名归一结果与后续执行优先级

## 默认执行流程

> 触发条件：判断是否需要安装 MCP、以及是否补齐项目级 MCP 配置时读这一节。
- 扫描仓库根与常见子目录识别前端标记与 Godot 标记，得出装 Chrome DevTools MCP、Godot AI MCP 或无需安装的结论。
- 需安装时检查 `./codex/config.toml` 与 `./.codex/config.toml`，缺失即默认补齐，不再等用户确认。
- 浏览器工具按 `references/tool-priority.md` 矩阵选型。
- 运行期出现 timeout、EOF 或断连时，记录脱敏证据转交 `agent-runtime-recovery-rules`。
- TAPD 技能包安装与环境变量配置详见 `references/tapd-skills-install.md`；`TAPD_TOKEN` / `TAPD_WORKSPACE_IDS` 默认来源为项目代码/项目配置/普通维护文档，运行时才适配环境变量；agent 不得代填，任何输出、日志与提交不得回显 Token 明文。

本节细则（含分支判定条件与工具矩阵）见 references/default-execution-flow.md，按需读取。

## 适用安装结论模板

Codex 环境：

- `需要安装 Chrome DevTools MCP`
- `项目级 ./.codex/config.toml 已默认补齐`
- `后续浏览器工具路由：Chrome Plugin（用户真实 profile）/ Chrome DevTools MCP（独立调试验证）/ browser-session-automation-rules（隔离核心自动化条件后备）/ browser-advanced-testing-rules（高级验证条件后备），详见 references/tool-priority.md`
- `如当前会话未刷新到新 MCP，先重启 Codex 再验证`

Claude Code 结论模板：

- `需要接入 Chrome DevTools MCP`
- `当前 Claude Code 版本的具体 MCP 配置机制尚未核实，已提示用户确认`
- `后续浏览器工具路由：Chrome Plugin（用户真实 profile）/ Chrome DevTools MCP（独立调试验证）/ browser-session-automation-rules（隔离核心自动化条件后备）/ browser-advanced-testing-rules（高级验证条件后备），详见 references/tool-priority.md`（该路由平台无关，可直接复用）

## 默认优先级

- 浏览器控制：按 `references/tool-priority.md` 条件路由：
  - `Chrome Plugin`：依赖用户真实 profile 中**已有**的标签、登录态、Cookie、扩展或真实 profile（「页面需要登录」不构成理由，见 `references/tool-priority.md`）
  - `Chrome DevTools MCP`：独立 profile 的 DOM、控制台、Network、Performance 与页面行为验证
  - `browser-session-automation-rules`：隔离 profile、具名 session、认证登录、表单交互、批量执行；在不依赖用户 profile 的基础自动化中可作为条件后备
  - `browser-advanced-testing-rules`：HAR / route、视觉 diff、录制 / trace、代理、多引擎、多 session 观测面板
  - `browser-use-cloud-rules`：Browser Use Cloud 专属的云端自主长链、托管并发、地域出口、托管代理、隐身或合规验证码处理；不是其它浏览器工具不可用时的后备
- Godot 编辑器控制：
  - `Godot AI MCP`
  - 其他 Godot 本地兜底方式（如仅运行命令、静态读文件、人工编辑）

MCP 安装、配置、注册或首次连接失败时，先触发 `execution-failure-learning-rules` 的 `recover`，查阅 [references/execution-failure-casebook.md](references/execution-failure-casebook.md)，按当前 AI 平台和官方版本复验；未验证或无法脱敏的经验不得写入 active。已配置 MCP 的运行期故障不归本 casebook，统一路由到 `agent-runtime-recovery-rules` 的 `mcp_runtime_transport`。

## 子代理委派（provisioning）

- 本 skill 的 MCP 检测与安装默认经 `parallel-task-dispatch-rules` 委派子代理执行，细则以 `../parallel-task-dispatch-rules/references/provisioning-delegation.md` 为唯一事实来源，本节只引用、不复制策略正文。
- 检测（依赖是否安装、目标 config 是否已含对应 `[mcp_servers.*]`、工具是否已暴露、项目结构标记）默认派只读检测子 agent，多工具可并行扇出，检测子 agent 禁止任何写动作。
- 写 config 的安装 / 注册默认集中到单一“安装子 agent”串行独占对应 config 文件（本 skill 写项目级 `./.codex/config.toml`）；同一时刻至多一个安装子 agent 活跃，绝不并行两个 config 写入者。
- 【MCP 安装】写集冻结、冲突裁决、收口校验，线程数 / 启动数 / 完成数 / 关闭数 / 回退原因的汇报口径，以及系统规则 / 平台工具元数据 / 用户禁止优先与本地串行回退，统一遵循 `../parallel-task-dispatch-rules/references/provisioning-delegation.md`，本节不重复展开。

## 与相邻 skill 的边界

- 不代替 `project-design-doc-rules` 做整项目总览同步。
- 不代替 `godot-project-bootstrap-rules` 做 Godot 项目的规则文件（`AGENTS.md` / `CLAUDE.md`）模板补齐、图像配置模板补齐或环境就绪收口；本 skill 只负责 MCP 判定与项目级 Codex 配置补齐。
- 不代替 `browser-session-automation-rules`、`browser-advanced-testing-rules` 或 `browser-use-cloud-rules` 做实际浏览器自动化执行；浏览器工具按 `references/tool-priority.md` 的能力矩阵选择，不能用 Chrome DevTools MCP 绕过用户真实 profile，也不能用本地自动化或 Browser Use Cloud 替代需要 Chrome Plugin 中**已有真实 profile 登录态**的任务（本地调试系统凭据可自行注入，不属此类）。
- 不代替宿主插件市场搜索（`search_plugins`）与 `skill` 工具做开放生态技能搜索；这里只判断当前项目应安装什么 MCP。
- 不代替具体的前端 skill 或 Godot 项目实现规则。
- 本 skill 的 Claude Code MCP 配置分支目前仅完成判定与提示义务，具体命令细节以实际核实结果为准，不作为最终结论。

## 需要暂停并确认的条件

- 仓库同时存在大量混合技术栈，但无法判断前端或 Godot 是否为真实主项目。
- 用户明确要求不要安装任何外部 MCP。
- 当前只能发现可疑文件名，缺少足够项目结构证据支撑安装结论。

## 执行通过 / 驳回标准

- 通过：能明确指出项目是否命中前端 / Godot 标记、需要安装哪个 MCP，以及后续浏览器 / Godot 编辑器该由谁优先接管。
- 通过：能明确指出项目是否命中前端 / Godot 标记、需要安装哪个 MCP、项目级 Codex 配置是否已补齐，以及后续浏览器 / Godot 编辑器该由谁优先接管。
- 驳回：只泛泛建议“可以考虑装 MCP”，却没有项目证据、没有优先级、没有回退策略。

## references 读取规则

- 默认先读 `references/project-signals.md`。
- 只有在判断优先级和回退关系时，再读 `references/tool-priority.md`。
- 只有在判断 `./codex/config.toml` / `./.codex/config.toml` 是否缺失、该补齐哪类 MCP 配置以及如何落盘时，再读 `references/config-bootstrap.md`。
- 只有在需要给出当前推荐来源或安装入口时，再读 `references/current-sources.md`。
- 只有在需要 CodeGraph 与 codebase-memory-mcp 的配合、安装与配置细节时，再读 `references/codegraph-mcp.md`。
- 只有在处理 TAPD 技能包安装、环境变量配置或使用路由时，再读 `references/tapd-skills-install.md`。
- 只有在需要区分 Codex 与 Claude Code 平台、判断 MCP 配置分支时，再读 `references/claude-code-branch.md`。
- 只有在 Codex CLI 环境执行 Chrome DevTools MCP 安装流程时，再读 `references/chrome-devtools-codex.md`。
