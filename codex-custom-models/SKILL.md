---
name: codex-custom-models
description: '维护 Codex Desktop 模型选择器里的 luode.vip 中转自定义模型目录，让 glm、kimi、deepseek、qwen、doubao 等非 OpenAI 模型可列出可切换。触发于模型列表缺失、需要新增或升级中转模型，或排查 model_catalog_json 注入失效时。只覆盖 Codex 模型目录与本机环境事实，不负责其他客户端的模型配置。'
---

# Codex Desktop 自定义模型目录（luode.vip 中转）

> 目标：让 Codex Desktop 的模型选择器列出并可切换 luode.vip 中转的全部模型（含非 OpenAI 的 glm/kimi/deepseek/qwen/doubao/hy4 等）。
> 本 skill 含**本机环境事实**（集中见文末"环境事实"段，未来路径变动只改该段）；代码/知识层为可迁移通用内容。

## 机制速览（避免重新考古）

- Codex 模型列表由 **active catalog** 驱动（源码 `codex-rs/models-manager`）；内置目录编译进二进制，无法直接改。
- config 顶层键 **`model_catalog_json`**（文件路径）注入自定义目录，供桌面与 CLI 共用。
- catalog 文件 schema = **`ModelsResponse`**：顶层 `{"models": [ <ModelInfo>... ]}`（与官方 `codex-rs/models-manager/models.json` 同构）。
- `ModelInfo` 大多数字段带 `serde(default)` 可省略，但**至少满足一条**：含 `base_instructions` 或 `model_messages.instructions_template`，否则加载报错 `model X is missing both base_instructions and model_messages.instructions_template`。
- `wire_api` 仅支持 `"responses"`；写 `"chat"` 会被直接拒绝加载。
- 第三方模型建议用中性 `base_instructions`（不要复制 GPT 的 `model_messages`，否则模型自认是 GPT）。

## 标准步骤
> 触发条件：新增、修改或排查 Codex 模型目录与 config.toml 时读这一节。
- 读源清单 `模型工作目录\models.json`，用 `GET {base_url}/v1/models` 比对真实可用 slug。
- 运行 `scripts/generate_catalog.py` 生成 catalog；第三方模型必须设 `tool_mode = null`。
- 写配置前先判定引擎模式：WSL 用 `/mnt/c/...`，Windows 原生用 `C:\...`，写错报 `os error 2`。
- 校验不可跳步：条目须含 `base_instructions` 或 `instructions_template`，并抽测第三方模型。
- 收尾提醒用户完全退出并重启 Codex Desktop。

细则（含完整步骤与校验命令）见 references/standard-steps.md，按需读取。

## 已沉淀的坑（改动前先读）
> 触发条件：改动 catalog、config.toml 或排查配置加载失败、工具通道异常前读这一节。
- `wire_api` 只支持 `"responses"`，写 `"chat"` 会被拒绝加载。
- 路径视角须匹配引擎模式：WSL 用 `/mnt/c/...`，Windows 原生用 `C:\...`，否则报 `os error 2`。
- 仍为 `env_key = "OPENAI_API_KEY"` 时只认环境变量、不回退 auth.json，WSL 引擎拿不到。
- 条目须含 `base_instructions` 或 `instructions_template`，格式错会让引擎启动即崩。
- 第三方模型禁止 `tool_mode = "code_mode_only"`，否则工具调用全中止。

细则（含全部 12 条坑与处置动作）见 references/known-pitfalls.md，按需读取。

## 环境事实（本机专属，改路径只动这段）

- 中转：`https://api.luode.vip/v1`（wire_api=responses，/v1/models 可列出真实支持模型）。
- API key：环境变量 `OPENAI_API_KEY`（用户级 setx 持久化）；也存在于 `~/.codex/auth.json`。
- 源清单：`<模型工作目录>\models.json`；生成脚本副本：`<模型工作目录>\gen_codex_catalog.py`；catalog 镜像：`<模型工作目录>\codex-model-catalog.json`（Windows 本机示例工作目录 `D:\谷歌云盘\workbuddy-model`,按实际目录替换）。
- 生效配置：`~/.codex/config.toml`（键 model_catalog_json、model_provider=custom、model_context_window=400000、model_auto_compact_token_limit=200000、model_reasoning_effort=xhigh）。
- **引擎模式现状（2026-09-06 确认）**：`runCodexInWindowsSubsystemForLinux = false`（Windows 原生引擎），`model_catalog_json` 用 Windows 路径 `C:\Users\<用户名>\.codex\model-catalog.json`；provider key 由 App 写为 `http_headers.Authorization` 内联，**不再依赖 OPENAI_API_KEY 环境变量**。若该开关被 App 切回 true，路径需同步改回 `/mnt/c/...`。
- **沙箱策略（用户已确认）**：用户默认给 Codex 全权限（`approval_policy=never` + `sandbox_mode=danger-full-access`），Windows 沙箱组件维持 `[windows] sandbox = "unelevated"`，**不追求 elevated 完整安装**——引导页 setup_failed 无需再处理。
- catalog：`~/.codex/model-catalog.json`。
- 桌面引擎：`~/.codex/bin/wsl/<hash>/codex`（Linux 二进制，hash 随版本变化）。
- 官方模型目录（基底来源，可选联网）：`codex-rs/models-manager/models.json` in github.com/openai/codex。

## 相关参考（References）

- `references/troubleshooting-tool-channel.md`：工具通道异常（`aborted` / `incompatible payload` / 路径哈希失效）的完整诊断与彻底根治指南。
- `references/source-notes.md`：技能内部调整与执行 Gap 回补历史记录。
