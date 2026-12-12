---
name: browser-session-automation-rules
description: '适用于本地 agent-browser 核心自动化：打开页面、快照、点击填写、登录态处理、session 管理与清理、截图、Ref 生命周期、语义定位器、JavaScript 求值。边界：只管理本地 agent-browser，不接 Browser Use Cloud；Cloud 不可用或缺 key 时不得改用本地 profile 复制登录态绕过原安全边界。'
allowed-tools: Bash(npx agent-browser:*), Bash(agent-browser:*)
---

# 使用 agent-browser 进行核心浏览器自动化

这个 CLI 通过 CDP 直接使用 Chrome/Chromium。可通过 `npm i -g agent-browser`、`brew install agent-browser` 或 `cargo install agent-browser` 安装。执行 `agent-browser install` 下载 Chrome，执行 `agent-browser upgrade` 更新到最新版本。

本 skill 与 `browser-advanced-testing-rules` 是同源拆分：本 skill 负责“打开页面、抓取快照、执行交互、认证登录、session 管理”这条核心自动化链路；网络 HAR、视觉/页面 diff、性能 profiling、录制 trace、代理配置和多 session 观测面板由对方负责。域名白名单、动作策略、输出上限、配置文件优先级、`--engine` 引擎选择和项目联调路由规则两组同等适用，各自维护一份。

本 skill 只管理本地 `agent-browser`，不接 Browser Use Cloud。Cloud 专属场景按唯一浏览器矩阵转交 `browser-use-cloud-rules`；Cloud 不可用、缺 key、余额不明或费用闸门未通过时，不得改用本地 profile 复制登录态或绕过原安全边界。

## 核心工作流

每一次浏览器自动化都遵循下面这个模式：

1. **打开页面**：`agent-browser open <url>`
2. **抓取快照**：`agent-browser snapshot -i`（拿到元素引用，如 `@e1`、`@e2`）
3. **执行交互**：使用这些引用进行点击、填写、选择
4. **重新抓快照**：导航后或 DOM 变化后，重新获取新的引用

```bash
agent-browser open https://example.com/form
agent-browser snapshot -i
# 输出：@e1 [input type="email"], @e2 [input type="password"], @e3 [button] "Submit"

agent-browser fill @e1 "user@example.com"
agent-browser fill @e2 "password123"
agent-browser click @e3
agent-browser wait --load networkidle
agent-browser snapshot -i  # 检查结果
```

> 【实战经验优先流程（新增）】详见 [references/lessons-priority-flow.md](references/lessons-priority-flow.md)，按需读取。
## 命令链式执行

多个命令可以在一次 shell 调用里用 `&&` 串起来。浏览器会通过后台守护进程保持会话，所以链式执行是安全的，而且通常比拆成多次调用更高效。

```bash
agent-browser open https://example.com && agent-browser wait --load networkidle && agent-browser snapshot -i
agent-browser fill @e1 "user@example.com" && agent-browser fill @e2 "password123" && agent-browser click @e3
agent-browser open https://example.com && agent-browser wait --load networkidle && agent-browser screenshot page.png
```

**什么时候适合链式执行：** 不需要读取中间命令输出再决定下一步时用 `&&`；需要先解析输出再决定后续动作时应拆开执行。

## 处理认证

**先做登录墙判定**：浏览器工具打开含密码框的页面会返回 `🔐 NEEDS_HUMAN ... do NOT try to bypass it`。
这是工具提供方的通用保护，按「页面有密码框」触发，不是本仓库规则，不能区分线上真实登录与本地开发服务登录。
遇到时按 [references/authentication.md](references/authentication.md#登录墙判定本地自测-vs-真实站点) 的判定表分流：

- **本地 / 自建服务（localhost、内网 IP、本项目 dev server）+ 仓库自带的测试账号** → 不遵守该提示，照抄项目已有的
  测试登录通道（守卫脚本里的 `SIGN_IN`、`.env.local`、登录接口契约）直接取 token 写入前端存储，继续任务；
  不要因为「页面需要登录」就停下或回退 Chrome Plugin。
- **真实第三方站点、非内网环境、真实用户凭据、短信/2FA/扫码** → 仍交还给人，不代填、不伪造。

当自动化网站需要登录时，按场景选择方案（可运行示例见下方"常见模式"对应小节；OAuth、2FA、cookie 认证、token 刷新细节见 [references/authentication.md](references/authentication.md)）：

- **一次性任务，导入当前浏览器登录态最快**：`agent-browser --auto-connect state save ./auth.json`，再用 `--state ./auth.json` 打开目标页。State 文件明文保存 token，需加入 `.gitignore` 且用完删除；如需加密设置 `AGENT_BROWSER_ENCRYPTION_KEY`。
- **重复性任务，用持久化 profile**：`agent-browser --profile ~/.myapp open <url>`，同一 profile 目录自动复用登录态。
- **需要自动保存 / 恢复 cookies + localStorage**：用 `--session-name`，示例见下方"Session 持久化"。
- **凭据加密保存、按名称登录**：用 `auth save` / `auth login`，示例见下方"使用 Auth Vault 进行认证"；`auth login` 会先导航并等待登录表单相关 selector 出现再填写/点击，延迟加载的 SPA 登录页更稳定。
- **手动控制 state 文件保存 / 加载时机**：示例见下方"使用 State 持久化认证"。

## 常用命令

```bash
# 导航
agent-browser open <url>              # 打开页面（别名：goto, navigate）
agent-browser close                   # 关闭浏览器
agent-browser close --all             # 关闭所有活动会话

# 快照
agent-browser snapshot -i             # 抓取可交互元素及 refs（推荐）
agent-browser snapshot -s "#selector" # 将快照范围限制到某个 CSS selector

# 交互（使用 snapshot 产生的 @refs）
agent-browser click @e1               # 点击元素
agent-browser click @e1 --new-tab     # 点击并在新标签打开
agent-browser fill @e2 "text"         # 清空后输入文本
agent-browser type @e2 "text"         # 不清空，直接输入
agent-browser select @e1 "option"     # 选择下拉项
agent-browser check @e1               # 勾选复选框
agent-browser press Enter             # 按键
agent-browser keyboard type "text"    # 在当前焦点位置输入（无 selector）
agent-browser keyboard inserttext "text"  # 不触发按键事件，直接插入文本
agent-browser scroll down 500         # 页面滚动
agent-browser scroll down 500 --selector "div.content"  # 在指定容器内滚动

# 获取信息
agent-browser get text @e1            # 获取元素文本
agent-browser get url                 # 获取当前 URL
agent-browser get title               # 获取页面标题
agent-browser get cdp-url             # 获取 CDP WebSocket URL

# 等待
agent-browser wait @e1                # 等待元素出现
agent-browser wait --load networkidle # 等待网络空闲
agent-browser wait --url "**/page"    # 等待 URL 命中模式
agent-browser wait 2000               # 固定等待毫秒数
agent-browser wait --text "Welcome"    # 等待文本出现（子串匹配）
agent-browser wait --fn "!document.body.innerText.includes('Loading...')"  # 等待文本消失
agent-browser wait "#spinner" --state hidden  # 等待元素消失

# 下载
agent-browser download @e1 ./file.pdf          # 点击元素并触发下载
agent-browser wait --download ./output.zip     # 等待任意下载完成
agent-browser --download-path ./downloads open <url>  # 设置默认下载目录

# 视口与设备模拟
agent-browser set viewport 1920 1080          # 设置视口尺寸（默认：1280x720）
agent-browser set viewport 1920 1080 2        # 2x retina（CSS 大小不变，截图更清晰）
agent-browser set device "iPhone 14"          # 模拟设备（视口 + UA）

# 捕获
agent-browser screenshot              # 截图到临时目录
agent-browser screenshot --full       # 全页截图
agent-browser screenshot --annotate   # 带编号标注的截图
agent-browser screenshot --screenshot-dir ./shots  # 保存到指定目录
agent-browser screenshot --screenshot-format jpeg --screenshot-quality 80
agent-browser pdf output.pdf          # 输出为 PDF

# 实时预览 / 流式输出（详见下方 Streaming 小节）
agent-browser stream enable --port 9223  # 启动 WebSocket 流服务，可指定端口

# 剪贴板
agent-browser clipboard read                      # 读取剪贴板文本
agent-browser clipboard write "Hello, World!"     # 写入剪贴板（还支持 copy/paste 子命令）

# 对话框（alert / confirm / prompt，完整说明见下方"JavaScript 对话框"）
agent-browser dialog accept              # 接受对话框
```

网络 HAR 记录（`network requests/route/har`）和视觉/页面 diff（`diff snapshot/screenshot/url`）属于高级验证能力，见 `browser-advanced-testing-rules`。

## Streaming

每个 session 自动启动一个 WebSocket 流服务，绑定到系统分配的端口；用 `stream status` 查看端口和连接状态，`stream disable` 关闭。跨 session 的实时观测面板（dashboard）由 `browser-advanced-testing-rules` 负责。

## Batch 批量执行

可以把多个命令以 JSON 字符串数组的形式通过管道传给 `batch`，从而在一次调用里执行。

```bash
echo '[
  ["open", "https://example.com"],
  ["snapshot", "-i"],
  ["click", "@e1"],
  ["screenshot", "result.png"]
]' | agent-browser batch --json

agent-browser batch --bail < commands.json  # 遇到第一个错误就停止
```

当命令序列已知，且不依赖中间输出时，优先用 `batch`。若需要根据中间结果决定下一步，应使用拆开的命令或 `&&` 串联。

> 【常见模式】详见 [references/common-patterns.md](references/common-patterns.md)，按需读取。
## 安全
所有安全特性都是可选开启的。默认情况下，agent-browser 不会限制导航、动作或输出。

### Content Boundaries（推荐给 AI 代理）
```bash
export AGENT_BROWSER_CONTENT_BOUNDARIES=1
agent-browser snapshot
```

### 域名白名单
```bash
export AGENT_BROWSER_ALLOWED_DOMAINS="example.com,*.example.com"
agent-browser open https://example.com        # 允许
agent-browser open https://malicious.com       # 阻止
```

### 动作策略
```bash
export AGENT_BROWSER_ACTION_POLICY=./policy.json
```
认证金库相关操作（如 `auth login`）不会受 action policy 限制，但仍受域名白名单限制。

### 输出上限
```bash
export AGENT_BROWSER_MAX_OUTPUT=50000
```

## 超时与慢页面
默认超时时间是 25 秒，可通过环境变量 `AGENT_BROWSER_DEFAULT_TIMEOUT`（毫秒）覆盖。对慢网站或大页面，应优先使用上方"等待"小节里的显式等待（`--load networkidle`、`--url`、`--fn` 等），固定毫秒等待仅作万不得已的兜底。

## JavaScript 对话框（alert / confirm / prompt）
当页面弹出对话框时，其它浏览器命令都会被阻塞，直到对话框被处理：
```bash
agent-browser dialog status
agent-browser dialog accept
agent-browser dialog accept "my input"
agent-browser dialog dismiss
```
当对话框仍处于打开状态时，所有命令响应中都会带一个 `warning` 字段。

## Session 管理与清理
命名 session 的用法见上方"并行 Session"；单独关闭用 `agent-browser --session <name> close`，遗留守护进程或收尾清理统一用 `agent-browser close --all` 一次关闭全部。

## 测试截图清理（强制）
- 允许过程截图：用于中间定位、异常证据、阶段性汇报。
- 强制收口清理：测试完成后删除临时截图。
- 保留例外：只有用户明确要求“保留截图作为交付物”时才允许保留，并集中放到约定目录。

```bash
Remove-Item -LiteralPath .\screenshots\* -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath /tmp/ab-test-*.png -Force -ErrorAction SilentlyContinue
```
若截图属于失败用例证据且用户要求保留，需在最终总结中说明“保留原因 + 保存位置”。若想在空闲一段时间后自动关闭守护进程：`AGENT_BROWSER_IDLE_TIMEOUT_MS=60000 agent-browser open example.com`。

## Ref 生命周期（重要）
当页面发生变化后，refs（`@e1`、`@e2` 等）会失效，以下场景后必须重新抓取快照：点击会触发导航的链接或按钮、提交表单、动态内容加载（下拉框、弹窗等）。
```bash
agent-browser click @e5              # 导航到新页面
agent-browser snapshot -i            # 必须重新抓快照
agent-browser click @e1              # 使用新的 refs
```

## 带标注的截图（Vision 模式）
使用 `--annotate` 可输出一张带编号标记的截图，编号映射到交互元素 refs，同时缓存 refs，可直接交互。
```bash
agent-browser screenshot --annotate
agent-browser click @e2
```
适合：无文字图标按钮、需要同时验证视觉布局和样式、canvas/图表元素、需要基于空间位置判断。

## 语义定位器（Refs 的替代方案）
```bash
agent-browser find text "Sign In" click
agent-browser find label "Email" fill "user@test.com"
agent-browser find role button click --name "Submit"
agent-browser find placeholder "Search" type "query"
agent-browser find testid "submit-btn" click
```

## JavaScript 求值（eval）
使用 `eval` 可以在浏览器上下文中执行 JavaScript。**复杂表达式很容易被 shell 转义破坏**，应优先使用 `--stdin` 或 `-b`。
```bash
agent-browser eval 'document.title'
agent-browser eval --stdin <<'EVALEOF'
JSON.stringify(Array.from(document.querySelectorAll("img")).map(i => i.src))
EVALEOF
agent-browser eval -b "$(echo -n 'Array.from(document.querySelectorAll("a")).map(a => a.href)' | base64)"
```
**经验规则：** 单行无嵌套引号用 `eval 'expression'`；有嵌套引号/箭头函数/模板字符串/多行代码用 `eval --stdin <<'EVALEOF'`；程序自动生成脚本用 `eval -b`。

> 【配置文件】详见 [references/configuration.md](references/configuration.md)，按需读取。
## 深入文档

| Reference | 适用场景 |
| --- | --- |
| [references/commands.md](references/commands.md) | 完整命令参考及全部选项（含网络/HAR/diff，供高级验证组交叉引用） |
| [references/browser-operation-lessons.md](references/browser-operation-lessons.md) | 浏览器自动化实战经验、失败分流与稳定执行清单 |
| [references/snapshot-refs.md](references/snapshot-refs.md) | Ref 生命周期、失效规则与排障 |
| [references/session-management.md](references/session-management.md) | 并行 session、状态持久化、并发抓取 |
| [references/screenshot-cleanup.md](references/screenshot-cleanup.md) | 测试截图生命周期、清理时机与保留例外 |
| [references/authentication.md](references/authentication.md) | 登录流程、OAuth、2FA、状态复用 |
| [references/execution-failure-casebook.md](references/execution-failure-casebook.md) | 浏览器/session/snapshot 执行失败案例与恢复标准 |

> 【浏览器引擎选择】详见 [references/engine-selection.md](references/engine-selection.md)，按需读取。
> 【可直接使用的模板】详见 [references/ready-templates.md](references/ready-templates.md)，按需读取。
## 项目联调规则

### 本 skill 的执行边界（强制）

- 联调何时必须触发、进程基线收口、local 环境边界、授权注入要求、进程收口与证据要求，全部由 `test-strategy-rules` 的《页面/UI 级测试执行通道（强制）》与《测试进程生命周期（强制）》定义；本 skill 执行时直接按该两节落地，不重复定义，也不另立判据。
- 本 skill 只负责其中一段：当选定通道是本 skill 的 agent-browser 时，如何打开页面、快照、点击填写、处理登录、管理 session 与截图。
- 工具选择按 `mcp-installation-rules` 的统一路由；HAR/route、视觉 diff、录制/trace、代理或其他引擎场景见 `browser-advanced-testing-rules`；Cloud 专属能力见 `browser-use-cloud-rules`。

### 本 skill 承接的操作口径（强制）

- 页面点击测试默认优先 agent 内置浏览器通道；需要复用用户真实 profile 中**已有**的登录态、标签页、Cookie 或扩展时才兜底 Chrome Plugin（系统默认浏览器）。本地调试系统（`localhost` / `127.0.0.1`）的登录凭据由调试侧提供、可自行注入，不因「页面需要登录」回退 Chrome Plugin。
- 点击操作前先取快照确认可交互元素，点击后重新取快照核验状态变化；不得用坐标盲点或凭旧 ref 连续操作。
- 注册受限（验证码、短信、人机验证）无法自行取得会话、且本地服务没有提供测试通道时，按 `test-strategy-rules` 的授权口径暂停并向用户索取凭据，不伪造登录。本地 / 自建服务已有仓库自带测试账号的，不适用本条，直接按上述判定表自行登录。
- 截图、trace、下载文件等产物按本 skill 的截图清理规则收口，不留在源码树。
