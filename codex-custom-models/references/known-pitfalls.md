# 已沉淀的坑（改动前先读）

> 归属 owner：`codex-custom-models`。
> 本文件从 `codex-custom-models/SKILL.md` 的《已沉淀的坑（改动前先读）》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

1. **`wire_api = "chat"` 已被废弃**（codex 0.153.x 起）：config 加载直接报 `no longer supported`，必须 `"responses"`。luode.vip 支持 responses 端点。
2. **引擎运行模式有两种，且 App 设置可切换**（config 中 `runCodexInWindowsSubsystemForLinux`）：WSL 引擎（Linux 二进制 `~/.codex/bin/wsl/<hash>/codex`）与 Windows 原生引擎（`codex.exe`）。磁盘 config.toml 中**文件系统路径必须匹配当前引擎视角**：
   - WSL 模式：`/mnt/c/...`（写成 `C:\...` → 桌面报 `无法加载 config.toml / No such file or directory (os error 2)`）；
   - Windows 原生模式：`C:\...`（写成 `/mnt/c/...` → 同样 os error 2，表现为"配置加载未成功"）。
   - App 在两种模式间切换后**不会自动改写 model_catalog_json**——排查"配置加载未成功"先查该键路径与引擎模式是否匹配。
3. **provider 认证随 App UI 改写**：apikey 模式下 App 可能把 `env_key` 替换为 `http_headers.Authorization` 内联 key（此时不依赖任何环境变量，最省心）；若仍是 `env_key = "OPENAI_API_KEY"`，则**只认该环境变量、不回退 auth.json**，且 **WSL 引擎默认拿不到 Windows 用户环境变量**（需 WSLENV 白名单，App 白名单不含它）→ 报 `Missing environment variable: OPENAI_API_KEY`。此时要么改回 http_headers 内联（推荐，让 App UI 管理），要么在 WSL Linux 侧持久化该变量。
4. **model_catalog_json 按进程 CWD/原样解析**：不支持相对路径、不 join CODEX_HOME（实测从别的 cwd 传 `model-catalog.json` 失败）。
5. **catalog 条目必须含指令**：`base_instructions` 或 `model_messages.instructions_template` 至少其一（见标准步骤 2）。
6. **catalog 解析是 eager 的**：文件缺失/格式错会直接 fatal（CLI/引擎启动即崩），不会静默降级——改完务必跑校验步骤 4。
7. **桌面 App 会重写 config.toml**（读-改-写、保留未知表、把部分路径规范化为 /mnt/c 或 \\?\ 前缀），但**不会主动补** model_catalog_json——改动 config 前先 `cp config.toml config.toml.bak-$(date +%Y%m%d-%H%M%S)`。
8. 曾尝试 `C:\mnt\c` junction→`C:\` 让 Windows CLI 也能解析 `/mnt/c`，但 `C:\mnt\c` 是桌面 App 在用的插件镜像目录，**不可动**，已弃用该路线。
9. **Windows 用户环境变量不自动进 WSL**（仅 WSLENV 白名单变量随 `wsl.exe` 传入；App 注入引擎的白名单只有 CODEX_* / SKY_* / NODE_REPL_* 等）——任何"给 Windows setx 了变量但 WSL 引擎说缺失"的现象都是这个原因。
10. App 切换引擎模式后可能出现一次性引导 **"完成 Windows 设置 / setup_failed"**——这是 **Elevated sandbox 提权安装**（引擎调 `~/.codex/bin/<hash>/codex-windows-sandbox-setup.exe`，需 UAC 点"是"；该 exe 是 base64 payload 的 helper，**不能裸跑**）。重试多次仍 failed 的官方降级路径：config.toml 追加 `[windows]` 表 + `sandbox = "unelevated"`（RestrictedToken 受限令牌模式，**无需提权**；等价于引导页"继续受限访问"的持久化；键名拼写 kebab-case，出自源码 `WindowsSandboxModeToml`）。设置后引导不再要求提权。要完整 elevated 沙箱则需在引导页点"重试"并确认 UAC"是"。
11. **第三方模型禁止使用 `tool_mode = "code_mode_only"`**（2026-09-21 验证）：官方 GPT-5/6 模型原生支持 Code Mode 的 raw JS `custom_tool_call` 协议；而第三方中转模型（DeepSeek、GLM、Kimi 等）返回的是标准 OpenAI `function_call`（如 `{"name": "exec", "arguments": "{\"input\": ...}"}`）。若将第三方模型设为 `code_mode_only`，Codex 桌面版内核在路由工具时会校验失败，报错 `Fatal error: tool exec invoked with incompatible payload` 并将命令执行全部立刻中止（aborted），表现为「工具通道整体不可用」。第三方模型必须配置 `tool_mode = null`、`use_responses_lite = false`、`multi_agent_version = null`，让 Codex 暴露标准的 `exec_command`、`apply_patch` 工具，走标准 `function_call` 通道。
12. **Codex 桌面版更新后 hash 路径变更**：App 更新后会在 `AppData/Local/OpenAI/Codex/` 生成新的哈希目录（如 `bin/<new_hash>/codex.exe`、`runtimes/cua_node/<new_hash>/`），若 `config.toml` 中硬编码了旧的 `notify` 或 CLI 路径，会导致组件执行失败。
