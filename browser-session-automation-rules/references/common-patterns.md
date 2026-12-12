# 常见模式

> 本文件从 browser-session-automation-rules/SKILL.md 下沉；内部路径均相对本文件所在的 references/ 目录，按需读取。

### 表单提交
```bash
agent-browser open https://example.com/signup
agent-browser snapshot -i
agent-browser fill @e1 "Jane Doe"
agent-browser fill @e2 "jane@example.com"
agent-browser select @e3 "California"
agent-browser check @e4
agent-browser click @e5
agent-browser wait --load networkidle
```

### 使用 Auth Vault 进行认证（推荐）
```bash
echo "pass" | agent-browser auth save github --url https://github.com/login --username user --password-stdin
agent-browser auth login github
agent-browser auth list
agent-browser auth show github
agent-browser auth delete github
```

### 使用 State 持久化认证
```bash
agent-browser open https://app.example.com/login
agent-browser snapshot -i
agent-browser fill @e1 "$USERNAME"
agent-browser fill @e2 "$PASSWORD"
agent-browser click @e3
agent-browser wait --url "**/dashboard"
agent-browser state save auth.json
agent-browser state load auth.json
agent-browser open https://app.example.com/dashboard
```

### Session 持久化
```bash
agent-browser --session-name myapp open https://app.example.com/login
agent-browser close  # 状态自动保存到 ~/.agent-browser/sessions/
agent-browser --session-name myapp open https://app.example.com/dashboard
export AGENT_BROWSER_ENCRYPTION_KEY=$(openssl rand -hex 32)
agent-browser state list
agent-browser state show myapp-default.json
agent-browser state clear myapp
agent-browser state clean --older-than 7
```

### 处理 Iframe
Iframe 内容会自动内联到 snapshot 结果中，iframe 里的 refs 会自带 frame 上下文，可以直接交互。
```bash
agent-browser open https://example.com/checkout
agent-browser snapshot -i
agent-browser fill @e3 "4111111111111111"
agent-browser fill @e4 "12/28"
agent-browser click @e5
agent-browser frame @e2   # 若要把快照范围限制到某个 iframe
agent-browser snapshot -i
agent-browser frame main  # 返回主 frame
```

### 数据提取
```bash
agent-browser open https://example.com/products
agent-browser snapshot -i
agent-browser get text @e5
agent-browser get text body > page.txt
agent-browser snapshot -i --json
agent-browser get text @e1 --json
```

### 并行 Session
```bash
agent-browser --session site1 open https://site-a.com
agent-browser --session site2 open https://site-b.com
agent-browser --session site1 snapshot -i
agent-browser --session site2 snapshot -i
agent-browser session list
```

### 连接到已运行的 Chrome
```bash
agent-browser --auto-connect open https://example.com
agent-browser --cdp 9222 snapshot
```
`--auto-connect` 通过 `DevToolsActivePort`、常见调试端口（9222、9229）自动发现 Chrome，HTTP 发现失败时回退到直接 WebSocket 连接。

### 配色方案（暗黑模式）
```bash
agent-browser --color-scheme dark open https://example.com
agent-browser set media dark
```

### 视口与响应式测试
按不同尺寸依次 `set viewport <w> <h>` 或 `set device "<name>"` 后截图对比：桌面 `1920 1080`、移动 `375 812`、`2` 倍视网膜（devicePixelRatio 不改 CSS 布局）、具名设备如 `"iPhone 14"`。

### 可视化浏览器（调试）
```bash
agent-browser --headed open https://example.com
agent-browser highlight @e1          # 高亮元素
agent-browser inspect                # 打开当前页面的 Chrome DevTools
```
可通过环境变量 `AGENT_BROWSER_HEADED=1` 启用 headed 模式。录制视频（`record start`）和性能 profiling（`profiler start/stop`）属于高级验证能力，见 `browser-advanced-testing-rules`。

### 本地文件（PDF、HTML）
```bash
agent-browser --allow-file-access open file:///path/to/document.pdf
agent-browser --allow-file-access open file:///path/to/page.html
agent-browser screenshot output.png
```

### iOS 模拟器（Mobile Safari）
在常规命令前加 `-p ios --device "iPhone 16 Pro"`（或已连接真机的 `--device "<UDID>"`，UDID 来自 `xcrun xctrace list devices`），其余 `open`/`snapshot`/`tap`/`fill`/`swipe`/`screenshot`/`close` 用法与常规命令一致。**要求：** macOS + Xcode + Appium（`npm install -g appium && appium driver install xcuitest`）。
