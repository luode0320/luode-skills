# 标准步骤

> 归属 owner：`codex-custom-models`。
> 本文件从 `codex-custom-models/SKILL.md` 的《标准步骤》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

#### 1. 读源清单
- 源 = `<模型工作目录>\models.json`（用户维护的真源；Windows 本机示例 `D:\谷歌云盘\workbuddy-model\models.json`,按实际目录替换；字段含 id/name/vendor/url/apiKey/supportsToolCall/maxInputTokens/reasoning.supportedEfforts）。
- 比对中转实际可用模型：`GET {base_url}/v1/models`（带 key）——catalog 只应含中转真实支持的 slug，防止选到 404 模型。

#### 2. 生成 Codex catalog
- 运行 `scripts/generate_catalog.py`（默认读上述 models.json，输出 `~/.codex/model-catalog.json` 并镜像回云盘 `codex-model-catalog.json`）。
- 转换要点：
  - slug / display_name 用中转模型 id（与 `/v1/models` 一致）。
  - `context_window` / `max_context_window`：第三方按用户 models.json 的 `maxInputTokens`（通常 262144）；GPT 系（luna/sol/terra/astra）可用官方条目基底 + 用户要求的窗口（如 400000，见环境事实）。
  - `default_reasoning_level` = 用户 models.json `reasoning.defaultEffort`（当前 high）；`supported_reasoning_levels` 与用户 `supportedEfforts` 集合对齐（low/medium/high/xhigh/max）。
  - **第三方模型工具模式**：第三方模型必须设置 `tool_mode = null`、`use_responses_lite = false`、`multi_agent_version = null`。切勿继承 GPT-5.6 的 `tool_mode = "code_mode_only"`（第三方模型返回标准 `function_call`，若开 code_mode 会被报 `Fatal error: tool exec invoked with incompatible payload` 导致所有工具调用 aborted，见坑#11）。
  - 能力标记（verbosity/websocket/reasoning summary/apply_patch 等）**以官方 gpt-5.6-luna 条目为基底**——它是 luode.vip 全链路实测兼容的配置；不要凭空捏造字段。
  - `visibility = "list"`（出现在 picker）、`supported_in_api = true`、`priority` 决定排序。
  - 4 个 GPT slug（gpt-6-astra / gpt-5.6-sol / gpt-5.6-terra / gpt-5.6-luna）官方条目可直接复用（从现 catalog 或官方 models.json 抽取）。

#### 3. 写入配置
- 先判定引擎运行模式（**决定 catalog 路径写法，写错必 os error 2**）：
  ```bash
  grep runCodexInWindowsSubsystemForLinux ~/.codex/config.toml
  ```
  - `= true`（WSL 引擎）：路径必须 **WSL 视角** `/mnt/c/Users/<用户名>/.codex/model-catalog.json`；
  - `= false`（Windows 原生引擎）：路径必须 **Windows 视角** `C:\\Users\\<用户名>\\.codex\\model-catalog.json`。
- 确认 `~/.codex/config.toml` 顶层含（**路径按上面判定写，不要照抄**）：
  ```toml
  model_catalog_json = "<按引擎模式选定的路径>"
  ```
- 若该行缺失/被桌面 App 重写掉，追加即可（App 重写 config 时保留未知表，实测不丢）。
- **provider 认证由桌面 App UI 管理**：App 在 apikey 模式下会把 custom provider 的 key 改写为 `http_headers = { Authorization = "Bearer sk-..." }` 内联（此时**不需要** OPENAI_API_KEY 环境变量）；若 App 未改写、配置仍是 `env_key = "OPENAI_API_KEY"`，则 Windows/WSL 引擎都**只认该环境变量**且不回退 auth.json——此时必须保证进程环境里有它（WSL 引擎默认没有，见坑#9）。
- 全局窗口/压缩键（如 `model_context_window`、`model_auto_compact_token_limit`）是 override，会作用于所有模型，改模型窗口时注意同步。

#### 4. 校验（不可跳步）
```bash
# a) 语法与结构
python -c "import tomllib,os; c=tomllib.load(open(os.path.expanduser(r'~/.codex/config.toml'),'rb')); print(c['model_catalog_json'])"
python -c "import json,os; d=json.load(open(os.path.expanduser(r'~/.codex/model-catalog.json'),encoding='utf-8')); print('models:',len(d['models']))"
# b) 必填字段（缺 base_instructions/model_messages 会报错）
python -c "
import json,os; d=json.load(open(os.path.expanduser(r'~/.codex/model-catalog.json'),encoding='utf-8'))
bad=[m['slug'] for m in d['models'] if not m.get('base_instructions') and not (m.get('model_messages') or {}).get('instructions_template')]
assert not bad, bad; print('instructions-ok')"
# c) WSL 引擎连通（模拟桌面引擎视角，最接近真实）
#    引擎二进制 ~/.codex/bin/wsl/<hash>/codex（hash 会变，动态取最新）
WSLCODEX=$(ls -d /mnt/c/Users/<用户名>/.codex/bin/wsl/*/ 2>/dev/null | sort | tail -1)
wsl.exe -e bash -lc "export CODEX_HOME=/mnt/c/Users/<用户名>/.codex; export OPENAI_API_KEY='<key>'; $WSLCODEX/codex exec --skip-git-repo-check --sandbox read-only --dangerously-bypass-approvals-and-sandbox -m glm-5.3 -c model_reasoning_effort=low 'Reply OK'"
```
- 抽测至少一个第三方模型（glm/deepseek 等）；返回正常即 catalog 被引擎正确加载。

#### 5. 收尾
- 提醒用户**完全退出并重启 Codex Desktop**（旧引擎进程不重读 config，是"改了没生效"的第一嫌疑）。
