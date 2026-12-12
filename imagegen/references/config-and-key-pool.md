# 全局用户配置体系与多 Key 并发池

> 本文件从 imagegen/SKILL.md 下沉；原二级节降为一级、原三级节降为二级，内容逐字保留。

## 全局用户配置体系与多 Key 并发池

为了让开发机上所有项目（前后端、独立脚本、不同工作区）无需重复配置即可调用这套 API，本 skill 建立了分层解析与容灾机制：

## 1. 统一配置目录（唯一写入源）

- **配置目录固定为 `~/.imagegen/`**，Windows 即 `C:\Users\<用户名>\.imagegen\`。所有生图配置只放这里，不再使用 `~/.ai-hive/` 等其它目录。
- **主配置固定为 `~/.imagegen/config.json`**：`base_url`、`model`、`model_priority`、`api_key`、`api_keys` 等全部字段都写在这一份文件里；多条通道（OpenAI 兼容端点、AI Hive 端点）共用同一份配置，不按通道分文件。
- **`imagegen.py init` 写入该文件**，并在覆盖前保留已有的 `api_keys`、`model`、`model_priority` 等字段，不会把多 Key 池冲掉。
- **未配置时**：提示用户自行创建或运行 `init`；agent 不得代填 Key，也不得回显 Key 原值。

## 2. 配置加载优先级
1. **CLI 运行时入参**（最高优先级）：`--model`、`--api-key`、`--base-url`
2. **专用环境变量覆盖**：`IMAGEGEN_MODEL`、`IMAGEGEN_BASE_URL`、`IMAGEGEN_API_KEYS`
3. **统一配置文件（核心单一真理源）**：`~/.imagegen/config.json`（跨所有项目通用，优先读取避免 Windows 进程环境变量缓存漂移）
4. **Windows 用户级注册表环境变量**：`PROJECT_IMAGE_MODEL`、`PROJECT_IMAGE_BASE_URL`、`PROJECT_IMAGE_OPENAI_API_KEY`
5. **系统默认兜底**：模型 `gpt-image-2`

> 仅运行时覆盖可走环境变量；任何需要长期保存的配置一律写回 `~/.imagegen/config.json`。

## 3. 多 Key 并发密钥池架构（Multi-Key Pool）
- **配置文件结构 (`~/.imagegen/config.json`)**：
  ```json
  {
    "base_url": "https://api.luode.vip/v1",
    "model": "gpt-image-2",
    "model_priority": ["gpt-image-2"],
    "api_key": "sk-primary...",
    "api_keys": [
      "sk-account-1...",
      "sk-account-2...",
      "sk-account-3..."
    ]
  }
  ```
- **并发与限流应对**：
  - **默认并发批量**：`scripts/image_gen.py generate-batch` 使用 asyncio + Semaphore 真并发，默认 5 路、上限 25 路；多张不同 prompt 一次性提交，不再逐张串行等待。本机单 Key 实测：3 张串行 78.3s → 并发 3 路 33.1s（约 2.4×）；5 张并发 5 路 36.5s，全程无 429。
  - **Round-Robin 负载均衡**：并发请求按 Key 队列轮询派发，多 Key 时突破单个 Key 的 QPS/并发上限；单 Key 场景下并发仍有效，只是共享同一条限流额度。
  - **429 自动降级与切换（Rate-Limit Failover）**：当某个 Key 遇到限流（HTTP 429）或配额不足时，捕获异常后自动切换至密钥池中的下一个可用 Key 并执行指数退避重试，无须中断生成任务；单 Key 时同 Key 退避重试，`--max-attempts` 默认 3。
  - **失败隔离**：单个 job 失败不会中断其它 job；只有显式加 `--fail-fast` 才在首个失败时中止全部。
  - **串行开关**：`--concurrency 1` 恢复串行；仅在持续限流、配额冲突或需要可复现顺序时使用。
