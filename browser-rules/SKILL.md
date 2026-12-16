---
name: browser-rules
description: '【适用】浏览器访问与自动化统一入口：任意 URL 打开与读取、复用用户真实 Chrome 登录态、本地 agent-browser 自动化、高级观测与 Browser Use Cloud 云端任务。【边界】只负责通道选择与安全闸门：TAPD 链接强制走 tapd-cli、本地调试域名走内置浏览器、Cloud 收费前必须确认并回读费用；凭据存知识库 60-Secrets/，不在聊天回显。【不负责】不负责 TAPD 数据操作本身（归 tapd-rules）、测试通道与证据判定（归 testing-rules）、页面视觉与组件设计（归 frontend-rules）。【触发】用户给出 URL 或网页链接要求打开、读取、截图、排查、操作页面，或需要自动化点击、HAR 记录、视觉 diff、录制 trace 与云端浏览器任务时使用。'
---

# 浏览器规则（路由 / 登录态 / 自动化 / Cloud）

## URL 通道选择（按顺序）

0. `tapd.cn` 域名 → 强制走 `tapd-cli`，禁止进入任何浏览器通道；即使要截图或页面操作也只做 CLI 覆盖的数据操作并说明页面操作不开放。凭据缺失、鉴权失败、页面已打开都不构成打开浏览器的理由。
1. 本地调试系统（`localhost`、`127.0.0.1`、local 配置声明的调试域名）→ 内置浏览器通道（Chrome DevTools MCP 或 `agent-browser`），登录凭据由调试侧提供注入；不因「需要登录」回退 Chrome Plugin。
2. 其余 URL 默认接管用户真实 Chrome：先查 `openTabs()`，有目标标签页就 `claimTab()`（不要重新 `goto`，避免刷新丢状态），没有再新建；会话开头 `nameSession`，结束 `finalize({ keep })`，用户还要继续看就保留为 `handoff`。用户说「已登录 / 默认浏览器能看」时照此执行，不再问。
3. 只有用户明确说公开网页可抓取，才走 `web` 搜索或抓取。
4. 用户明确确认页面不依赖真实 profile 时，才用非 profile 路由：Chrome DevTools MCP → `agent-browser` 核心或高级能力 → Browser Use Cloud（仅 Cloud 专属需求或用户点名，不作为故障后备）。
5. 所选通道不可用时记录阻断并说明恢复条件；依赖真实 profile 的页面停在「请修复 Chrome 连接 / 扩展 / 授权」。

## 页面读取与安全边界

- 先确认页面状态再分析内容：至少拿到当前 URL、标题与正文 / 截图 / 可访问状态；认领或打开后先读 `tab.url()` 与 `tab.title()` 作为最低证据。
- 正文被浏览器安全策略拒绝时，结论写成「路由验证成功、内容读取被策略阻断」，禁止用 raw CDP、截图 OCR、复制页面、下载、搜索引擎、第三方转载、另一个浏览器或无登录态抓取绕过；未读到正文不得补写正文摘要或结论。
- 登录页、权限页、验证码或人机验证：停在真实 Chrome，请用户完成后重新 `openTabs()` / `claimTab()`；不索取、不保存密码、验证码、cookie、token 或 localStorage。
- 文档、后台、管理类页面默认只读；写入、删除、提交、改权限、导出敏感数据必须另行取得用户明确授权。
- 页面跳转、弹窗、登录回调或异步刷新后重新读取状态；不跨域跳到无关站点；不用登录态执行破坏性操作；不把 state、profile、截图、HAR 等敏感临时产物提交到仓库。
- 登录墙提示（`🔐 NEEDS_HUMAN`）按场景分流：本地 / 自建服务 + 仓库自带测试账号 → 走项目已有登录通道直接取 token 继续；真实第三方站点、真实用户凭据、短信 / 2FA / 扫码 → 交还给人，不代填不伪造。

## agent-browser 本地自动化

- 核心循环：`open <url>` → `snapshot -i` 拿 ref → 用 ref 交互 → 页面变化后重新 `snapshot`。不需要读中间输出时用 `&&` 链式执行，需要解析输出再决定时拆开。
- 认证复用：一次性任务 `--auto-connect state save ./auth.json` 后 `--state`；重复任务用 `--profile <dir>`；自动保存 cookies/localStorage 用 `--session-name`；凭据加密保存用 `auth save` / `auth login`。state 文件是明文 token，须进 .gitignore 且用完删除。
- 高级观测：`network requests` / `network route` / `network har start|stop`、`diff snapshot|screenshot|url`、`record start|stop`、`profiler start|stop`、`proxy` 配置、`dashboard start`。观测产物（HAR、trace、diff 报告、profile）必须与本轮测试证据一起落盘，并标注覆盖的页面与操作路径，不能只交文件不给判定。

## Browser Use Cloud

- 只用于云端自主长链、托管并发、地域出口、托管代理、隐身或站点允许的合规验证码；不替换其他通道，不用来绕过权限或真实浏览器连接。
- 凭据 `BROWSER_USE_API_KEY` 由 `~/.browser-use/.env` 与环境变量自行控制，同时备份一份到知识库 `60-Secrets/`；只报告存在或缺失，不回显原值；聊天里不让用户粘贴 key。
- 流程：冻结任务摘要、目标域名、读写动作与业务副作用 → 从 MCP 工具描述取真实 schema（`run_session` / `send_task`，不猜参数）→ 运行 `python browser-rules/scripts/browser_use_cloud_preflight.py --action <动作> --schema-file <schema.json>` 查 Billing，状态 `ready_for_confirmation` 才进入费用确认。
- 收费确认：schema 有可写数值型 `maxCostUsd` 时设置用户确认的硬上限；没有硬上限默认 `blocked_hard_cap_unavailable` 并取消，除非用户当次明确接受无硬上限风险。每次 `run_session` 与每次 `send_task` 都要独立预检与确认，不复用上次硬上限、余额或授权。确认展示任务摘要、域名、副作用、模型、profile（默认不使用）、代理地域、录制（默认关闭）、`keep_alive=false`、脱敏余额与硬上限。免费额度或余额充足也不能跳过确认。
- 不传 `profile_id`，不上传 Cookie、localStorage、密码、本地 profile 或登录状态；默认关闭录制、计划任务与无关扩展。
- 收口：无论成功失败都 `get_session`；状态仍为 `created` / `idle` / `running` 时调 `stop_session(strategy="session")` 销毁整个 sandbox，再有限次回读直到 `stopped`；最后读取非负有限的 `totalCostUsd`（可用时分别报 llm / proxy / browser 费用）。缺总费用或无法确认已停止即失败关闭。
- 安全停止条件：key 缺失、401/403、余额不明或为零、schema 无法取得或无硬上限且未获风险接受、确认内容与实际参数不一致、需要上传登录态或绕过权限、遗留 session 无法确认停止。REST 通道用 `bash browser-rules/scripts/browser-use.sh`（提交 / `--no-wait` / `--balance` / `--check`），受同一套闸门约束。

## 失败回灌

- 执行失败或退出成功但正文不可信时，按 `ops-rules` 的失败分类恢复；新经验写成「触发条件 → 允许动作 → 禁止动作 → 收口证据」的通用模式，不带敏感页面正文、cookie 或 HAR 入库。
