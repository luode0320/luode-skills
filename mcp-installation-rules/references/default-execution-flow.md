# 默认执行流程

> 归属 owner：`mcp-installation-rules`。
> 本文件从 `mcp-installation-rules/SKILL.md` 的《默认执行流程》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

1. 扫描仓库根目录和常见子目录，识别前端标记与 Godot 标记。
2. 若命中前端标记：
   - 若用户使用了“谷歌浏览器 MCP / Google Chrome MCP / Chrome MCP / Chrome DevTools for agents”等叫法，先统一解释为官方当前名称 `Chrome DevTools MCP`
   - 结论写为“需要安装 Chrome DevTools MCP”
   - 检查项目级 `./codex/config.toml` 与 `./.codex/config.toml`；若目标配置不存在，则默认补齐对应 MCP 配置
   - 后续浏览器工具选择按 `references/tool-priority.md` 的矩阵执行：用户真实 profile 中**已有**的标签、登录态、Cookie 或扩展由 Chrome Plugin 接管；独立页面调试与验证优先 Chrome DevTools MCP；**本地调试系统（`localhost` / `127.0.0.1`）的登录凭据可自行注入，不因「需要登录」回退 Chrome Plugin**；隔离 profile / session 等核心自动化需求使用 `browser-session-automation-rules`；HAR / route、视觉 diff、录制 / trace、代理或多引擎需求使用 `browser-advanced-testing-rules`；云端自主长链、托管并发、地域出口、托管代理、隐身或合规验证码等 Cloud 专属需求使用 `browser-use-cloud-rules`
   - 若仅需不依赖用户 profile 的基础自动化，且 Chrome DevTools MCP 不可用，可按矩阵条件后备到 `browser-session-automation-rules`；不满足能力或安全边界时明确阻断
3. 若命中 Godot 标记：
   - 结论写为“需要安装 Godot AI MCP”
   - 检查项目级 `./codex/config.toml` 与 `./.codex/config.toml`；若目标配置不存在，则默认补齐对应 MCP 配置
   - 后续 Godot 编辑器控制优先级写为“Godot AI MCP > 其他本地兜底方式”
   - 若同时命中场景编辑、节点调整、运行项目、抓取编辑器状态场景，要求优先让位给 Godot AI MCP
4. 若两类标记都命中：
   - 结论写为“两类 MCP 都需要安装”
   - 浏览器相关工作按 `references/tool-priority.md` 的 Chrome Plugin / Chrome DevTools MCP / `browser-session-automation-rules` / `browser-advanced-testing-rules` 条件矩阵执行
   - Godot 编辑器相关工作由 Godot AI MCP 主导
   - 若项目级 Codex 配置缺失任一 MCP，对缺失项默认补齐
5. 若两类标记都未命中：
   - 明确写“当前没有足够证据要求安装这两个 MCP”
   - 不得机械推荐安装
6. 若已确认需要某个 MCP 且项目级 Codex 配置缺失：
   - 默认补齐 `./codex/config.toml` 或 `./.codex/config.toml` 中对应 MCP 配置；两者都不存在时按 `references/config-bootstrap.md` 约定创建项目级配置文件
   - 不需要、也不得等待用户额外确认
7. 若已确认需要某个 MCP 但当前环境尚未安装或配置补齐后仍不可用（仍属于 provisioning 阶段）：
   - 先阻断对应工具类执行
   - 提醒先按该 MCP 的当前官方或项目主页说明完成安装，不要沿用过期博客或第三方转述里的旧命名、旧参数
   - 安装完成后再回到对应主域 skill
8. 若 MCP 已完成配置并在任务期间出现 timeout、EOF、连接断开或不可用：
   - 记录组件标识、失败分类和最小脱敏证据后，转交 `agent-runtime-recovery-rules` 的 `mcp_runtime_transport` owner
   - 由运行期 adapter 自行探测 `reconnect`/`reload`/`restart`/`resume` 能力；本 skill 不执行安装流程来代替运行期恢复

> MCP 分支安装细节已下沉到 references，按需读取：
>
> - 代码图谱 MCP（CodeGraph + codebase-memory-mcp）的配合规则、安装与配置详见 `references/codegraph-mcp.md`。
> - TAPD 技能包（tapd-skills）安装方式、环境变量配置与使用路由详见 `references/tapd-skills-install.md`；强约束：`TAPD_TOKEN` / `TAPD_WORKSPACE_IDS` 默认来源为项目代码/项目配置/普通维护文档，运行时可适配到环境变量；agent 不得代填，任何输出 / 日志 / 提交不得回显 Token 明文，TAPD 相关技能名称统一归一为"TAPD 技能包"。
> - 平台判定与 Claude Code MCP 配置分支详见 `references/claude-code-branch.md`；强约束：`./codex/config.toml` / `./.codex/config.toml` 仅指 Codex CLI 项目级配置，Claude Code 不通用，不得混用同一份配置文件语义。
> - Chrome DevTools MCP 安装流程详见 `references/chrome-devtools-codex.md`；强约束：该流程专属 Codex CLI 环境，`codex mcp add / list / get` 在 Claude Code 环境不存在，不得照搬。
