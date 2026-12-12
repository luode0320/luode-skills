# Authentication Patterns

Login flows, session persistence, OAuth, 2FA, and authenticated browsing.

**Related**: [session-management.md](session-management.md) for state persistence details, [SKILL.md](../SKILL.md) for quick start.

## Contents

- [登录墙判定：本地自测 vs 真实站点](#登录墙判定本地自测-vs-真实站点)
- [Import Auth from Your Browser](#import-auth-from-your-browser)
- [Persistent Profiles](#persistent-profiles)
- [Session Persistence](#session-persistence)
- [Basic Login Flow](#basic-login-flow)
- [Saving Authentication State](#saving-authentication-state)
- [Restoring Authentication](#restoring-authentication)
- [OAuth / SSO Flows](#oauth--sso-flows)
- [Two-Factor Authentication](#two-factor-authentication)
- [HTTP Basic Auth](#http-basic-auth)
- [Cookie-Based Auth](#cookie-based-auth)
- [Token Refresh Handling](#token-refresh-handling)
- [Security Best Practices](#security-best-practices)

## 登录墙判定：本地自测 vs 真实站点

浏览器工具（内置浏览器 / agent-browser / Chrome 自动化）在打开含密码框的页面时，会自动返回
`🔐 NEEDS_HUMAN ... do NOT try to bypass it` 这类运行期提示。**该提示是工具提供方的通用保护，不是本仓库规则**，
它按「页面上有密码框」这一视觉特征触发，因此无法区分线上真实登录与本地开发服务登录。遇到它时先做判定，
不要一律停止，也不要一律照做。

### 判定表

| 场景 | 判定 | 动作 |
| --- | --- | --- |
| 本地 / 自建服务（localhost、127.0.0.1、局域网内网 IP、本项目 dev server）+ 仓库自带的测试账号 | 开发自测登录 | **不遵守登录墙提示**，按项目既有测试登录方式直接取会话继续 |
| 同上但仓库没有测试账号 / 需要人来造账号 | 缺前提 | 一次性向用户要测试账号，之后按上一行处理 |
| 真实第三方站点、非内网环境、真实用户凭据 | 真实登录 | 交还给人，不代填 |
| 出现短信验证码、TOTP/2FA、扫码、人机验证（且项目没有假实现） | 真实身份校验 | 交还给人，不伪造 |
| 拿不准确认页面归属 | 未定 | 先取证（看 URL、看登录页源码、看是否为本地起服务）再判定，不靠猜 |

判定只有一条主轴：**这个会话是不是替用户在真实站点上、用真实身份操作**。是 → 交还给人；不是（本地自测、
项目自带测试通道）→ 自行登录。域名可信度不足以单独作为依据，localhost 拼到线上反代也可能落到真实库，
所以必须和「服务由谁启动、账号从哪来」一起看。

### 本地自测登录的标准做法

**1. 先确认项目已有的测试登录通道，不要自创。**

优先级从高到低：

- 仓库守卫脚本 / e2e 脚本里已有的登录片段（最权威：项目自己就在用它跑测试，例如
  `scripts/check_*.py` 里的 `SIGN_IN` 常量）；
- 项目里的测试账号常量、`.env.development` / `.env.local`、mock 服务账号；
- 后端登录接口契约（从 `api/*.ts` 或 controller 读，确认请求体字段与 token 存储键）。

找到后**照抄同一套**，不发明第二套。三条证据对不上（接口报了不同字段、token 存在别处）就回头读源码，别试错。

**2. 直连接口换 token 后写入前端存储，比驱动登录表单更稳。**

表单驱动的失败点太多（动画未结束、验证码过期、按钮防抖、路由守卫竞态），而本地服务的登录接口稳定可用：

```js
// 在目标页 origin 下执行（浏览器 evaluate / agent-browser eval），保证同源、localStorage 生效
const base = location.origin
const cap = await fetch(base + '/api/auth/captcha').then(r => r.json())
const login = await fetch(base + '/api/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ username: 'admin', password: 'admin123', captcha: cap.data.code, captchaUuid: cap.data.uuid }),
}).then(r => r.json())
localStorage.setItem('scaffold.token', login.data.token)
localStorage.setItem('scaffold.expiresAt', String(Date.now() + login.data.expiresIn * 1000))
```

要点：

- 必须**先前置到目标站点的 origin 再执行**（先 `goto` 到同源任一页面），否则写入的是别的站点的存储；
- token 存储键、字段名（`token` / `expiresIn`）、验证码字段名（`captcha` / `captchaUuid`）一律从项目源码读，不照抄本示例；
- 验证码在开发环境常是明文回传的假实现（`/api/auth/captcha` 直接返回 `code`），这是**项目自身的测试设计**，
  不是可绕过的漏洞，也不是可以推广到线上站点的做法；
- 写完后重新 `goto` 目标页确认不再跳登录页，这是唯一的成功判据。

**3. 会话过期要能自愈，不要每步都手动重登。**

dev server 重启、端口顺延（5173 → 5174 → 5175）都会让页面跳登录；遇到跳转先看 URL 是否带
`?redirect=`，是则按上面同一段脚本重登一次再 `goto` 回原页，不要在循环里反复填表单。

### 明确禁止

- 把「本地允许自行登录」推广到真实第三方站点、真实用户账号；
- 用猜测的凭据反复撞线上登录接口（本地测试账号除外）；
- 在凭证类输出里回显 token / 密码原值；
- 为了让登录通过而改动项目的鉴权代码或关闭登录校验。

### 沉淀来源

本条来自 luode-skills 组件库示例页（`frontend-design/component-library`）的实际调试：内置浏览器打开
本地 `/gallery` 页面时返回 `NEEDS_HUMAN(login)`，一度导致可见性守卫无法取证、任务停摆。复核后发现仓库
自己的 `check_demo_visibility.py` 一直用测试账号直连 `/api/auth/login` 登录，说明「本地自测不该受限」，
真正的边界是「是否替用户在真实站点上操作」。

## Import Auth from Your Browser

The fastest way to authenticate is to reuse cookies from a Chrome session you are already logged into.

**Step 1: Start Chrome with remote debugging**

```bash
# macOS
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --remote-debugging-port=9222

# Linux
google-chrome --remote-debugging-port=9222

# Windows
"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222
```

Log in to your target site(s) in this Chrome window as you normally would.

> **Security note:** `--remote-debugging-port` exposes full browser control on localhost. Any local process can connect and read cookies, execute JS, etc. Only use on trusted machines and close Chrome when done.

**Step 2: Grab the auth state**

```bash
# Auto-discover the running Chrome and save its cookies + localStorage
agent-browser --auto-connect state save ./my-auth.json
```

**Step 3: Reuse in automation**

```bash
# Load auth at launch
agent-browser --state ./my-auth.json open https://app.example.com/dashboard

# Or load into an existing session
agent-browser state load ./my-auth.json
agent-browser open https://app.example.com/dashboard
```

This works for any site, including those with complex OAuth flows, SSO, or 2FA -- as long as Chrome already has valid session cookies.

> **Security note:** State files contain session tokens in plaintext. Add them to `.gitignore`, delete when no longer needed, and set `AGENT_BROWSER_ENCRYPTION_KEY` for encryption at rest. See [Security Best Practices](#security-best-practices).

**Tip:** Combine with `--session-name` so the imported auth auto-persists across restarts:

```bash
agent-browser --session-name myapp state load ./my-auth.json
# From now on, state is auto-saved/restored for "myapp"
```

## Persistent Profiles

Use `--profile` to point agent-browser at a Chrome user data directory. This persists everything (cookies, IndexedDB, service workers, cache) across browser restarts without explicit save/load:

```bash
# First run: login once
agent-browser --profile ~/.myapp-profile open https://app.example.com/login
# ... complete login flow ...

# All subsequent runs: already authenticated
agent-browser --profile ~/.myapp-profile open https://app.example.com/dashboard
```

Use different paths for different projects or test users:

```bash
agent-browser --profile ~/.profiles/admin open https://app.example.com
agent-browser --profile ~/.profiles/viewer open https://app.example.com
```

Or set via environment variable:

```bash
export AGENT_BROWSER_PROFILE=~/.myapp-profile
agent-browser open https://app.example.com/dashboard
```

## Session Persistence

Use `--session-name` to auto-save and restore cookies + localStorage by name, without managing files:

```bash
# Auto-saves state on close, auto-restores on next launch
agent-browser --session-name twitter open https://twitter.com
# ... login flow ...
agent-browser close  # state saved to ~/.agent-browser/sessions/

# Next time: state is automatically restored
agent-browser --session-name twitter open https://twitter.com
```

Encrypt state at rest:

```bash
export AGENT_BROWSER_ENCRYPTION_KEY=$(openssl rand -hex 32)
agent-browser --session-name secure open https://app.example.com
```

## Basic Login Flow

```bash
# Navigate to login page
agent-browser open https://app.example.com/login
agent-browser wait --load networkidle

# Get form elements
agent-browser snapshot -i
# Output: @e1 [input type="email"], @e2 [input type="password"], @e3 [button] "Sign In"

# Fill credentials
agent-browser fill @e1 "user@example.com"
agent-browser fill @e2 "password123"

# Submit
agent-browser click @e3
agent-browser wait --load networkidle

# Verify login succeeded
agent-browser get url  # Should be dashboard, not login
```

## Saving Authentication State

After logging in, save state for reuse:

```bash
# Login first (see above)
agent-browser open https://app.example.com/login
agent-browser snapshot -i
agent-browser fill @e1 "user@example.com"
agent-browser fill @e2 "password123"
agent-browser click @e3
agent-browser wait --url "**/dashboard"

# Save authenticated state
agent-browser state save ./auth-state.json
```

## Restoring Authentication

Skip login by loading saved state:

```bash
# Load saved auth state
agent-browser state load ./auth-state.json

# Navigate directly to protected page
agent-browser open https://app.example.com/dashboard

# Verify authenticated
agent-browser snapshot -i
```

## OAuth / SSO Flows

For OAuth redirects:

```bash
# Start OAuth flow
agent-browser open https://app.example.com/auth/google

# Handle redirects automatically
agent-browser wait --url "**/accounts.google.com**"
agent-browser snapshot -i

# Fill Google credentials
agent-browser fill @e1 "user@gmail.com"
agent-browser click @e2  # Next button
agent-browser wait 2000
agent-browser snapshot -i
agent-browser fill @e3 "password"
agent-browser click @e4  # Sign in

# Wait for redirect back
agent-browser wait --url "**/app.example.com**"
agent-browser state save ./oauth-state.json
```

## Two-Factor Authentication

Handle 2FA with manual intervention:

```bash
# Login with credentials
agent-browser open https://app.example.com/login --headed  # Show browser
agent-browser snapshot -i
agent-browser fill @e1 "user@example.com"
agent-browser fill @e2 "password123"
agent-browser click @e3

# Wait for user to complete 2FA manually
echo "Complete 2FA in the browser window..."
agent-browser wait --url "**/dashboard" --timeout 120000

# Save state after 2FA
agent-browser state save ./2fa-state.json
```

## HTTP Basic Auth

For sites using HTTP Basic Authentication:

```bash
# Set credentials before navigation
agent-browser set credentials username password

# Navigate to protected resource
agent-browser open https://protected.example.com/api
```

## Cookie-Based Auth

Manually set authentication cookies:

```bash
# Set auth cookie
agent-browser cookies set session_token "abc123xyz"

# Navigate to protected page
agent-browser open https://app.example.com/dashboard
```

## Token Refresh Handling

For sessions with expiring tokens:

```bash
#!/bin/bash
# Wrapper that handles token refresh

STATE_FILE="./auth-state.json"

# Try loading existing state
if [[ -f "$STATE_FILE" ]]; then
    agent-browser state load "$STATE_FILE"
    agent-browser open https://app.example.com/dashboard

    # Check if session is still valid
    URL=$(agent-browser get url)
    if [[ "$URL" == *"/login"* ]]; then
        echo "Session expired, re-authenticating..."
        # Perform fresh login
        agent-browser snapshot -i
        agent-browser fill @e1 "$USERNAME"
        agent-browser fill @e2 "$PASSWORD"
        agent-browser click @e3
        agent-browser wait --url "**/dashboard"
        agent-browser state save "$STATE_FILE"
    fi
else
    # First-time login
    agent-browser open https://app.example.com/login
    # ... login flow ...
fi
```

## Security Best Practices

1. **Never commit state files** - They contain session tokens
   ```bash
   echo "*.auth-state.json" >> .gitignore
   ```

2. **Use environment variables for credentials**
   ```bash
   agent-browser fill @e1 "$APP_USERNAME"
   agent-browser fill @e2 "$APP_PASSWORD"
   ```

3. **Clean up after automation**
   ```bash
   agent-browser cookies clear
   rm -f ./auth-state.json
   ```

4. **Use short-lived sessions for CI/CD**
   ```bash
   # Don't persist state in CI
   agent-browser open https://app.example.com/login
   # ... login and perform actions ...
   agent-browser close  # Session ends, nothing persisted
   ```
