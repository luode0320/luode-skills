# 本地环境配置发现与连接（强制）

本节是 MySQL 配置来源与环境连接规则的单一真相源；测试、需求和 Bug skill 引用本节。

### 发现本地环境配置

- 需要本地环境连接信息时，必须先到项目约定的「本地配置文件」位置读取，不要凭空假设连接串、也不要直接要求用户重复提供已在配置里的信息。
- 接口测试场景（接口功能验证/回归/Bug 验证/上线门禁的接口部分）**优先读取 `config/yaml/config.apifox.yaml`**（本地接口测试专用配置，无则从 `config.local.yaml` 复制生成）；被测服务以 `-env apifox` 启动。
- 通用发现方式：在仓库内按命名模式搜索本地 / 开发环境配置，常见命名含 `local` / `dev` / `.env`，例如 `*config*local*`、`*local*config*`、`config.local.*`、`*_local_*`、`.env.local`、`.env.development`。
- MySQL 连接信息只允许来自 local 配置；其他服务可使用任务需要的配置。
- 典型示例（仅示例，具体以各项目实际为准）：`backend/configs/config.local.yaml`、`go-admin/config/config_local_yaml.go`。
- 在某业务项目里确认到真实本地配置位置后，必须按 `project-memory-rules` 回写到「该业务项目」的 `PROJECT_MEMORY.md`，作为长期记忆，后续直接复用，避免每次重新搜索。

### 连接真实环境的隔离安全约束（强制）

- 环境隔离只针对 MySQL：Agent 连接 MySQL 时只能使用项目已有的 local 配置（如 `config_local*`、`.env.local`、`.env.development`），不得直接使用 test / prod 等非 local 配置中的 MySQL 连接信息。
- 只要 MySQL 已配置在 local 中就允许使用，即使该数据库同时用于测试或生产；不以地址或数据库标签判断。
- 其他数据库、缓存、消息队列、HTTP/RPC、前后端服务和外部官方接口无需环境隔离，可按任务需要连接。
