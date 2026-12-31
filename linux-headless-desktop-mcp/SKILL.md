---
name: linux-headless-desktop-mcp
description: |
  Run and drive a real desktop window (especially Tauri) on a headless Linux server using Xvfb plus the app's local MCP bridge WebSocket (`execute_js` / `capture_native_screenshot`) for runtime interaction and screenshot evidence. Use this skill when the user says "在 Linux 服务器打开真实桌面窗口", "验证桌面端交互", "没有显示器跑 GUI", mentions `xvfb-run` / `Xvfb` / `Tauri MCP bridge` / `ws://127.0.0.1:9223`, or when `mcp__tauri__` tools are unavailable and the app must be driven through `execute_js`. Do NOT use for ordinary browser/Playwright tests, for desktop apps with no MCP bridge, or to reach a user's local Windows desktop unless an explicit authorized SSH/port-forwarding path is requested.
---

# Linux Headless Desktop MCP

在 Linux 服务器上用 Xvfb 启动真实的桌面应用进程，再通过应用内 MCP bridge 的本机 WebSocket 驱动页面与截图。这里的“真实窗口”是 Linux 主机上的真实 GUI 进程与 WebView，不是用户本地 Windows 的桌面；向用户汇报时必须区分。

## Inputs to collect

- 项目工作目录、启动命令（优先项目自己的包装器，例如 `pnpm tauri dev` 或 `pnpm dev:app`）以及构建/运行所需的 PATH。
- 证据与日志目录（放到 git 忽略目录，例如项目的 `test-results/`）；MCP 端口来源（如 `pnpm dev:status`）与目标窗口 label（通常 `main`）。
- 是否存在写仓库历史、修改用户文件或连接远端环境的授权限制；缺少授权时只做只读验证与截图。

## Procedure

1. 先确认环境与已有实例
   - 检查 `command -v xvfb-run Xvfb node`，Node 需要 22+（脚本使用全局 `WebSocket`）；记录 `pnpm dev:status` 的当前 worktree 实例与 MCP 端口，避免重复启动或连到其他 worktree。
   - 如果已有实例且其二进制/前端包含本次改动，复用它；Rust 改动或旧构建需要重启。不要假定旧日志里的端口仍属于当前实例。
   - 确认 `test-results/` 之类的证据目录被 `git check-ignore -v <path>` 命中；截图禁止提交进仓库。

2. 在虚拟显示中后台启动应用
   - 使用项目包装器并保留独立会话；虚拟屏幕要给应用默认窗口留足尺寸（例如 1440×900 窗口使用 1600×1000 的 Xvfb 屏幕），便于最后按进程组精确停止：

     ```bash
     mkdir -p <evidence-dir>
     setsid env PATH="$HOME/.cargo/bin:$PATH" xvfb-run -a \
       -s "-screen 0 1600x1000x24" \
       <project-launcher> > <evidence-dir>/desktop.log 2>&1 < /dev/null &
     ```

     启动可能耗时数分钟，早期可能只有 `window_count: 0` 或 10×10 启动窗口；等待构建完成并检查日志/进程，不要只凭命令退出就认定窗口已就绪。若出现渲染/截图异常，可在确认应用启动方式后尝试 `GDK_BACKEND=x11`、`WEBKIT_DISABLE_COMPOSITING_MODE=1` 并重测。
   - 通过 `pnpm dev:status` 或应用状态接口确认返回的 `port`、`identifier`、`cwd`、窗口 label 且 `visible: true`、`focused: true`。端口可能是动态范围（例如 9223–9322），后续始终使用本次确认的端口；Tauri 可能创建多个独立窗口（如 `main`、`settings-main`），每个窗口有独立 label。

3. 连接 bridge 并确认目标页面
   - 使用本 skill 的脚本（以下 `<skill-dir>` 为加载 skill 时得到的绝对路径）：

     ```bash
     node <skill-dir>/scripts/mcp-bridge.mjs exec \
       'JSON.stringify({title:document.title,url:location.href,text:document.body.innerText.slice(0,3000)})' \
       --port <port> --window <label>
     ```

     确认 URL/标题/正文属于当前项目和窗口。协议是本地 WebSocket JSON：`{ "id": "...", "command": "execute_js", "args": { "script": "...", "windowLabel": "main" } }`，响应包含 `success`、`data`、`error`、`windowContext`。
   - 连接被拒绝或没有响应时，先检查应用进程、Xvfb、Vite/生产资源是否就绪，以及端口是否来自当前 worktree；不要盲猜端口。

4. 用真实界面路径完成交互
   - 先查询页面中的可交互元素（`button`、`input`、`label`、`[role=dialog]`、`aria-label`、`title`），优先真实 DOM 点击与用户可见路径。
   - 原生文件选择器/系统菜单通常无法由页面 JS 直接操作；优先使用应用已有 action、快捷键或可测试的页面入口。若使用开发服务器动态 import 应用模块，需取已加载的精确模块 URL 以避免重复实例；这属于辅助手段，不是替代真实 UI 验证。
   - 点击会新开/关闭独立窗口的操作后，用 `pnpm dev:status` 或 `mcp-bridge.mjs call list_windows '{}' --port <port>` 复核窗口列表，并把后续 `--window` 切到实际窗口 label。针对旧窗口或正在销毁窗口的 `execute_js` 超时不能直接判成操作失败，先重新枚举窗口。
   - 用户可见流程要逐步等待并取证：每一步后重新查询 DOM 和应用/底层状态（例如 `git status`、`git log`、文件内容、API 返回值），不要只看按钮点击成功。多步交互保存编号截图序列。
   - 开发模式下 CSS/模块编辑可能触发页面整页重载或组件重新挂载；重载后检查状态是否重置，必要时从持久化状态恢复后续步骤。

5. 截取真实窗口画面

   ```bash
   node <skill-dir>/scripts/mcp-bridge.mjs shot <evidence-dir>/01-state.png \
     --port <port> --window <label>
   ```

   脚本调用 `capture_native_screenshot`，从返回的 `dataUrl` 保存 PNG 并输出尺寸。截图黑屏或空白时先检查窗口聚焦/可见、页面是否加载完成及 Xvfb 进程是否存活；必要时通过 bridge 的窗口命令聚焦或调整窗口后再截。截图前可先读取窗口状态，避免把其他 worktree 的画面当成本次证据。

6. 收口与清理
   - 记录每个流程的通过/失败/未验证、实际界面操作、底层状态证据与截图绝对路径。
   - 只停止本会话启动的应用/dev 进程组与 Xvfb；Tauri CLI 可能另建子进程组，用 `ps -eo pid,ppid,pgid,sid,cmd` 检查本会话 session/PGID 及其子 PGID 后分别终止，不要使用按进程名的大范围 `pkill`，也不要动其他并行会话。清理后检查 `pnpm dev:status` 无当前 worktree bridge，且 bridge 端口与 Vite 端口已关闭。
   - 保留证据截图和必要日志，清理临时脚本；除非用户明确授权，不提交代码或仓库历史。

## Output contract

- 先给结论，再按流程列出：操作步骤、界面可见结果、底层状态断言（命令/文件/提交）、截图绝对路径。
- 若发现并修复了运行时缺陷，说明修复文件、修复前如何失败、修复后如何通过；未验证项和平台限制必须明说。
- 明确说明这是 Linux 虚拟显示中的真实桌面进程，不声称连接了用户本地 Windows 桌面。

## Failure handling

- `xvfb-run`/`Xvfb` 缺失：报告缺少的 Linux 显示依赖并停止，不要用普通浏览器 DOM 冒充桌面窗口。
- 构建失败或超时：读取并报告 `desktop.log` 尾部，继续等待或终止本次进程，不能宣称应用已运行。
- `execute_js` 超时：先重新枚举窗口，确认操作是否创建/销毁了独立窗口或页面是否重载；再把长步骤拆成多次短调用，把等待放到两个 Node 调用之间。窗口未聚焦时 WebKit 可能节流定时器。
- 连接成功但页面空白：确认 Vite/资源地址、窗口 label、应用是否刚重启；检查 bridge 返回的 `windowContext`。
- 截图失败/全黑：确认窗口 `visible`/`focused`、Xvfb 句柄存活并重试；仍失败则降级报告文字 DOM 证据并明确截图缺失。
- 遇到凭据、签名、原生弹窗或需要用户本人操作的门禁：交给用户，不伪造执行结果。

## Examples

输入：“在 Linux 服务器上用真实桌面窗口验证这个桌面应用的冲突继续流程并留截图。”

执行：检查 `pnpm dev:status` → `xvfb-run -a` 后台启动项目包装器 → 等到窗口就绪并取端口 → `mcp-bridge.mjs exec` 打开项目并操作界面 → 每到关键状态执行 `shot` 保存编号 PNG → 用底层仓库状态核对结果 → 停止本次进程组并报告截图绝对路径。

## Windows (win32) platform notes

- Xvfb 与 `xvfb-run` 仅适用于 Linux；Windows 不需要也不应伪造这一链路，直接在 Windows 交互桌面运行应用并用对应的本机 MCP 工具即可。
- 若 Linux 服务器要驱动 Windows 本机应用，必须由用户明确授权并自行配置 SSH/端口转发；bridge 默认只监听应用所在机器的 `127.0.0.1`，不要把调试端口暴露到公网。Windows 上使用本脚本时需 Node 22+，命令行引号规则按 PowerShell 处理。
