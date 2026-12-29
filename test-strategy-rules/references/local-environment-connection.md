# 本地环境配置发现与连接（强制）

本节是 MySQL 配置来源与环境连接规则的单一真相源；测试、需求和 Bug skill 引用本节。

### 发现本地环境配置

- 需要本地环境连接信息时，必须先到项目约定的「本地配置文件」位置读取，不要凭空假设连接串、也不要直接要求用户重复提供已在配置里的信息。
- 接口测试场景（接口功能验证/回归/Bug 验证/上线门禁的接口部分）**优先读取 `config/yaml/config.apifox.yaml`**（本地接口测试专用配置，无则从 `config.local.yaml` 复制生成）；被测服务以 `-env apifox` 启动。
- 通用发现方式：在仓库内按命名模式搜索本地 / 开发环境配置，常见命名含 `local` / `dev` / `.env`，例如 `*config*local*`、`*local*config*`、`config.local.*`、`*_local_*`、`.env.local`、`.env.development`。
- MySQL 写操作的连接信息默认允许来自 local、apifox、tmp 环境配置，以及由用户授权提供的数据库环境，按 `local` → `apifox` → `tmp` → 由用户授权提供的数据库环境 顺序选择（见下文隔离安全约束）；MySQL 只读查询及其他服务可使用任务需要的配置。
- 典型示例（仅示例，具体以各项目实际为准）：`backend/configs/config.local.yaml`、`go-admin/config/config_local_yaml.go`。
- 在某业务项目里确认到真实本地配置位置后，必须按 `memory-rules` 回写到「该业务项目」的 `PROJECT_MEMORY.md`，作为长期记忆，后续直接复用，避免每次重新搜索。

### 连接真实环境的隔离安全约束（强制）

- 环境隔离只针对 MySQL 的写操作：Agent 对 MySQL 执行写操作（INSERT / UPDATE / DELETE / DDL 等任何会改变数据或结构的操作）时，默认允许使用项目已有的 local、apifox、tmp 环境配置（如 `config_local*`、`.env.local`、`.env.development`、`config.apifox.yaml`、`tmp` 标识临时测试库），以及由用户授权提供的数据库环境；不得默认使用 test / prod 等未授权环境配置中的 MySQL 连接信息。用户明确指定目标连接和操作范围并授权时，才可在该范围内使用其他指定连接；仅持有凭据或连接信息不构成授权。
- MySQL 写操作环境选择顺序为 `local` → `apifox` → `tmp` 环境配置 → 由用户授权提供的数据库环境：当前操作在 `local` 已能满足（含权限足够）时使用 `local`；`local` 不满足时（如需要新增临时库但 `local` 权限不足）依次检查 `apifox`、`tmp` 环境配置与由用户授权提供的数据库环境，使用第一个能满足需求的环境；用户明确指定环境时优先使用用户指定的环境（如用户要求在 `apifox` 测试则使用 `apifox`）。
- MySQL 读操作不受环境隔离限制：SELECT 等只读查询可以使用 test / prod 等任意环境配置中的 MySQL 连接信息；但对 test / prod 等非 local 环境不得高并发或大量刷读请求，须控制查询频率与数据量，避免影响环境正常使用。
- 只要 MySQL 写操作使用的连接来自上述允许环境或由用户授权提供的数据库环境即允许，即使该数据库同时用于测试或生产；不以地址或数据库标签判断；连接处于上述允许环境也不免除对实际生产数据的安全约束。
- 其他数据库、缓存、消息队列、HTTP/RPC、前后端服务和外部官方接口无需环境隔离，可按任务需要连接。
- Goal 模式阻塞自解决场景的跨项目只读连接按 `goal-blocker-self-resolution-rules` 的渠道、预算与只读授权边界执行；该场景仅限用户显式开启 `/goal` 或已确认且处于 `active` 的 Goal，可读取其他项目配置并按只读边界连接 MySQL、Redis、MongoDB 的 local、test、prod，目标项目、环境、数据集与只读身份须事前已有用户明确授权或已登记的范围限定只读授权，只允许使用经批准的最小范围只读身份，发现凭据本身不构成使用许可，未授权目标只能记为 UNVERIFIED 并纳入集中交接，不得自行扩大授权，不得将其他项目配置中的凭据用于写操作、范围外访问或回显；普通任务不得套用该例外，向其他项目写入仍需会话级跨项目写入授权。
