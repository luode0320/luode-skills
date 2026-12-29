# 环境与 Mock — environment / variables / mock / database-connection

> 本模块覆盖环境配置、变量管理、Mock 规则及数据库连接。已从 SKILL.md 继承：写入标准流程、分支参数规则。

## 何时加载

- 创建/更新/查询/删除环境
- 管理环境变量、全局变量
- 配置 Mock 规则/期望/智能 Mock
- 配置数据库连接

## 命令入口

```bash
apifox environment --help
apifox variables --help
apifox mock --help
apifox database-connection --help
```

具体参数以当前 CLI help 为准。

## 环境管理

```bash
# 列出项目环境
apifox environment list --project <projectId>

# 获取环境详情
apifox environment get <environmentId> --project <projectId>
```

- 创建/更新前先通过 `cli-schema get` 获取结构定义
- 敏感变量（token、密码等）不要在回复中展示

## Mock 配置

Mock 是独立于环境的功能，需要在接口层级配置 Mock 规则或期望。完整规则见 `modules/mock.md`，这里只记录要点：

- 先确认接口已有响应定义，再配置 Mock
- 每个有测试用例的接口必须有**至少一个兜底 Mock**，否则接口测试可能返回 404 或异常响应
- Mock 数据必须与真实接口行为一致，测试用例跑通后应自动同步 Mock
- Mock 创建/更新/查询/删除入口在 `mock` 命令，完整流程见 `modules/mock.md`
- 区分：接口测试失败 ≠ 接口定义未保存，也可能是 Mock/环境未配置

## 运行环境建议

- 运行测试时建议显式带 `--environment`
- CI 场景 token 通过 secret 注入，不要写入仓库

## 被测服务本地启动（强制）

接口级测试（功能验证/回归/Bug 验证/上线门禁的接口部分）默认以本地服务为被测对象。

### Apifox 本地测试配置（config/yaml/config.apifox.yaml，强制）

接口测试按目标选择服务和 Apifox environment；MySQL 写操作连接信息默认允许来自 local、apifox、tmp 环境配置以及由用户授权提供的数据库环境，环境按 local → apifox → tmp → 由用户授权提供的数据库环境 顺序选择（local 已满足时优先 local，不满足时依次检查后续环境，用户指定环境优先），其他依赖可按任务需要连接。连接配置指向测试库或生产库时也可使用，不要求单独创建 apifox 库。

测试写入遵循任务授权和数据保护规则，须准备清理或回滚方案；外部有副作用的操作遵循独立授权边界。

### Apifox 三环境约定（开发/测试/正式）

开发、测试、正式环境可按目标和授权选择；环境名或 baseUrl 不是禁止调用的依据。显式指定 `--environment`，避免误选。

### 默认创建/确认开发环境（强制）

新项目接入 apifox 或项目无可用开发环境时：

1. **先查**：`apifox environment list --project <projectId>` 列出项目环境
2. **已有「开发环境」** → 修改其 baseUrl 为 `http://127.0.0.1:<项目端口>`（若 baseUrl 已是本机地址则跳过）
3. **无「开发环境」** → **默认创建**：环境名「开发环境」，baseUrl 固定 `http://127.0.0.1:<项目端口>`
4. **登记环境 ID**：`apifox environment get <environmentId>` 取 ID，回填到项目根 `PROJECT_TEST.md` 的「本地测试环境」表（环境名/环境ID/baseUrl/端口），后续运行测试显式指定
5. **配置环境变量（强制）**：在测试流程中同步补齐开发环境所需的环境变量（详见下节「开发环境环境变量（强制）」），保证用例运行时签名、登录、鉴权参数齐备
6. `<项目端口>` 按「本地服务端口探测（强制）」三级链确定（见下节），**以实际监听端口为最终裁决**，禁止凭 `PROJECT_TEST.md` 静态登记值直接开测
7. 测试前必须先确认被测服务已在本地启动且端口可访问（`curl http://127.0.0.1:<port>/health` 或等价可达检查）；连接拒绝（ECONNREFUSED）时按三级链重新探测真实端口并纠偏，不要在原端口上硬跑

### 硬动作 A2：创建/更新开发环境后立即探测端口（强制）

> 把端口三级链从"测试前"前置到"创建/更新环境时立即执行"——环境刚建好端口就错会导致后续所有用例必然失败，等到测试时才发现代价高。如图 5 显示的「环境 baseUrl 是 `127.0.0.1:18080` 与实际后端端口不一致」即为典型反面案例。

**触发时机**：

- **创建开发环境后立即**（步骤 3 默认创建 / 项目接入 apifox 第一次配置）
- **更新开发环境 baseUrl 时立即**
- **项目交付/调试切换不同服务实例时**

**执行命令**：按下节「本地服务端口探测（强制）」的三级链逐级执行（L1 读启动配置声明 → L2 实测监听端口 → L3 登记值兜底），命令与平台差异不在本节重复。

**通过标准**：L2 探测到的实际监听端口（必须属于本项目后端服务）→ 与计划写入 apifox「开发环境」的 baseUrl 端口一致。

**不通过则必须纠偏**（用户已确认"自动纠偏+回写"）：

- 探测到的真实端口 ≠ 准备写入 baseUrl 的端口 → 自动更新 apifox「开发环境」baseUrl + 回写 `PROJECT_TEST.md`「本地测试环境」表「项目端口」列 + 在回复中说明依据（如 `ss -tlnp` 输出）
- 纠偏后必须重跑端口可达检查（`curl http://127.0.0.1:<新端口>/health`）确认通
- 全部探测不到本项目服务 → 判定「服务未启动」：先启动本地服务再配环境，不要在错端口上硬跑

**WSL2 跨系统适配**：地址路径按上「WSL2 跨系统网络访问（环境适配）」小节表（WSL 内用 `127.0.0.1` / Windows 访问 WSL 用 `localhost` 或 WSL IP / WSL 访问宿主用网关 IP 或 `host.docker.internal`）。

**批量修复**：见 `project-onboarding-checklist.md` 「现有项目批量修复命令集」第 6 项。

### 本地服务端口探测（强制）

> `<项目端口>` 不能靠猜、也不能靠静态登记值。测试执行前必须按三级链确认**实际监听端口**；登记值与实际不一致时自动纠偏，否则测试必然不通或连错服务。

**三级探测链（逐级推进，实际监听为最终裁决）**：

| 级别 | 探测方式 | 说明 |
|------|----------|------|
| L1 启动配置声明 | 读 `config/yaml/config.apifox.yaml`（本地接口测试专用配置，优先）、`config_local*`、docker-compose、启动脚本（Makefile / package.json scripts / run.sh 等）中的端口声明 | 给出期望端口与端口名（如 backend/8000），作为第一候选 |
| L2 实际监听探测 | `ss -tlnp`（Linux/WSL）/ `netstat -ano \| findstr LISTENING`（Windows）/ `lsof -iTCP -sTCP:LISTEN`（macOS），按进程名/项目名/端口名过滤 | 找出**真实 LISTEN 端口**；同一进程监听多个端口时按 L1 声明优先匹配 |
| L3 已登记值兜底 | 项目根 `PROJECT_TEST.md`「本地测试环境」表登记的端口 | 仅作参考，**必须经 L2 验证**后才能用 |

**执行规则（强制）**：

1. 先按 L1 找声明端口 → 按 L2 验证该端口是否真实在听
2. L2 验证通过 → 以该端口为准；与 `PROJECT_TEST.md` 登记值一致则继续，不一致则走纠偏闭环
3. L1 无声明或 L2 探测不到 → 全量扫 LISTEN 端口（`ss -tlnp` / `netstat -ano`），按进程名/项目名归属被测服务
4. 全部探测不到被测服务 → 判定「服务未启动」：先启动本地服务再测，**不要改端口硬试**
5. 同一机器跑多个项目/多实例时，以**进程归属**（进程名/工作目录/启动参数）区分服务，不凭端口号猜测

**纠偏闭环（自动，强制）**：

- 实际监听端口 ≠ `PROJECT_TEST.md` 登记端口时：
  1. 更新 apifox「开发环境」baseUrl 为 `http://127.0.0.1:<实际端口>`
  2. 回写 `PROJECT_TEST.md`「本地测试环境」表「项目端口」列，更新登记时间
  3. 回复中说明「端口由 <旧值> 纠偏为 <新值>（依据：<探测证据，如 ss -tlnp 输出>）」
- **端口可达 ≠ 端口正确**：curl 通了但响应与预期不符（404/网关/像是别的服务），也要回到 L2 验证端口归属，确认端口上确实是本项目服务再测
- 纠偏后仍不通 → 按「WSL2 跨系统网络访问（环境适配）」（见下节）检查地址路径，不要只怀疑端口

### 服务重启与关停核验（强制）

> 规则权威在 `test-strategy-rules`「项目联调条件化规则」——联调启动的进程完成后必须关闭并核验进程状态。本节只补 apifox 域的执行细节：**为什么"重启过了"经常是假的**。
>
> 反面案例（2026-08-21 实测）：改完配置重启服务，端口照样通、10 个用例照样全绿，但改动其实**一次都没生效**——旧实例始终在跑。`go run main.go -env apifox` 的真实进程是编译产物 `/tmp/go-build*/exe/main -env apifox`，`pkill -f 'main.go -env apifox'` 只杀掉 `go run` 父进程，端口仍被子进程占用；新实例启动即 `bind: address already in use` 后退出，而日志在后台文件里没人看。用例之所以能读到新数据，是因为服务端缓存 TTL 到期自动回库，与"重启"毫无关系。

**包装式启动会派生子进程**——杀父进程不释放端口。常见形态：

| 启动方式 | 真实进程 | 只杀父进程的后果 |
|----------|----------|------------------|
| `go run main.go` | `/tmp/go-build*/exe/main` | 端口不释放，新实例静默退出 |
| `npm run dev` / `nodemon` | `node <entry>` | 同上 |
| `python -m uvicorn` / `--reload` | worker 子进程 | 同上 |
| `mvn spring-boot:run` | `java -jar` fork | 同上 |

**关停三步（缺一不可）**：

1. **按真实进程名结束**：`pkill -f '[e]xe/main -env apifox'`（方括号写法避免 pkill 匹配到执行它的 shell 自身）；拿不准就先 `ps -eo pid,cmd | grep <关键字>` 看真实命令行，或按端口反查 PID（`ss -tlnp | grep :<port>`）
2. **核验端口无监听**：`ss -tln | grep -E ':<主端口>|:<调试端口>'` 无输出（别漏掉 pprof / debug / metrics 等副端口，它们同样会让新实例启动失败）
3. **核验无残留进程**：`ps -eo pid,cmd | grep <关键字>` 无输出

**重启后必须验证改动真的生效**，不能只看"端口通了"：

- 看启动日志有没有 `address already in use`、`exit status 1`（后台启动时日志在重定向文件里，必须主动 `tail`）
- 端口上的 PID 是否是新进程（重启前后 PID 必须变化）
- 至少跑一个能体现本次改动的请求，确认响应符合新行为——若响应变化可以用缓存过期解释，就还不能算重启已生效（见 `modules/testing-pitfalls.md` 陷阱 18-1）

### 测试优先可重启授权（强制）

> 规则权威在 `test-strategy-rules`「项目联调条件化规则」。多会话共享同一被测服务时，**测试流程有最高重启优先权**：测试代码/配置有改动需要重新启动服务时，允许杀死并重启——**无论服务由谁启动**（用户手动启动、其他测试会话启动、本会话启动），都不构成重启阻碍。用户手动启动的服务被测试重启后，由用户自行发现与接受，不额外保护。

- **测试前快照服务指纹（强制）**：开始用例前记录被测服务指纹：`ps -eo pid,lstart,cmd | grep <真实进程>`（PID + 启动时间 + 真实命令行），作为「服务是否被重启过」的判定基准。
- **失败归因零绑定（强制）**：用例失败时先做服务一致性检查，判断是否因服务被重启导致——**只用 OS 事实**（PID/lstart/端口监听/服务日志），不依赖任何工具私有状态（如 `.workbuddy/` 目录或特定 AI 工具约定），所有工具会话与手动操作可见同一事实：
  - PID / lstart 与测试前快照不同 → 服务被重启过 → 归因 `ENV_RESTARTED`，**不写入缺陷**
  - 端口无监听（服务不可达）→ 判定重启窗口中 → 等健康恢复后 rerun
  - PID / lstart 未变且服务健康 → 真实失败，走正常 Bug 流程
- **重跑语义**：`ENV_RESTARTED` 失败等健康恢复（端口可达 + `/health` 通过 + 稳定 2-3 秒）后 rerun；**重跑通过以重跑为准**，测试文档记录「首轮失败因服务重启（旧PID→新PID），重跑通过」；重跑仍失败才走缺陷流程。
- **窗口最小化（推荐）**：重启顺序固定为 SIGTERM 优雅停机 → 等端口释放 → 立即启动 → 健康检查稳定 → 才算完成；把不可用窗口从分钟级压到秒级，降低对相邻会话测试的干扰。
- 归因分类见 `modules/test-data-and-judgement.md`（`ENV_RESTARTED`），陷阱场景见 `modules/testing-pitfalls.md` 陷阱 33。

### WSL2 跨系统网络访问（环境适配）

> WSL2 默认 NAT 网络下，`127.0.0.1` 只在单侧系统内自洽，跨系统（WSL ⇄ Windows 宿主）访问需按服务所在侧选择地址。apifox CLI 只是 HTTP 客户端，**跑在能直连被测服务的一侧**，不要从不可达侧硬跑再怀疑端口。

| 被测服务所在侧 | 从哪侧访问 | 可用地址 | 说明 |
|------|-----------|----------|------|
| WSL 内（如 `/home/luode/code/...`） | WSL 内跑 apifox CLI | `http://127.0.0.1:<端口>` | 同系统内直连，最稳，优先 |
| WSL 内 | Windows 侧跑 apifox CLI | `http://localhost:<端口>`（WSL 新版 localhost forwarding 自动转发）或 WSL IP（`wsl hostname -I`） | localhost forwarding 未生效时改用 WSL IP |
| Windows 宿主 | WSL 内跑 apifox CLI | `http://<网关 IP>:<端口>`（`ip route show \| grep default` 取网关）或 `http://host.docker.internal:<端口>` | WSL2 NAT 下不能从 WSL 直连宿主 `127.0.0.1` |

- **判定顺序**：先确认被测服务在哪一侧启动（`ss -tlnp` / `netstat` 查监听），再选对应地址；地址不通按上表换地址，**不要无脑改端口**
- apifox environment 的 baseUrl 应指向实际被测服务，按目标和授权选择。

### 开发环境环境变量（强制）

> 接口用例运行常依赖环境变量承载的鉴权/登录/签名参数。**开发环境创建或确认后，必须同步配置齐备的环境变量**，否则用例运行必失败（401/403/签名错误），再排查半天才发现是环境变量缺失。

**必须配置的变量类别**（按项目实际情况覆盖，缺一即视为开发环境未就绪）：

| 类别 | 典型变量 | 用途 |
|------|----------|------|
| **鉴权签名** | `apiKey` / `apiSecret` / `appId` / `nonce` / `signature` 等 | 请求头/参数签名（如 X-Api-Key、X-Signature、timestamp+sign），签名接口必需 |
| **默认测试登录** | `testUsername` / `testPassword`（或 `loginAccount` / `loginPwd`） | 登录接口取 token 用，登录后经 extractor 提取 token（`shareScope=PROJECT`）供后续用例；**测试默认用管理员账号**，权限最全 |
| **Token/会话** | `token`（登录后提取回写） | 鉴权头 `Authorization: Bearer {{token}}`；由登录用例 extractor 写入，不必手工填；**过期快时用前置脚本自动续期（见 `modules/test-auth.md` 方案 B）** |
| **登录地址** | `loginUrl` | 登录接口地址（如 `http://127.0.0.1:<端口>/api/v1/login`），供前置续期脚本调用 |
| **项目约定参数** | 租户 ID、商户号、环境标识等 | 业务请求的公共参数 |

**取值来源（强制）**：

- 签名密钥和登录账号按目标服务及授权选择来源，不得猜测或回显。
- 环境变量按目标服务和任务授权选择来源，MySQL 写操作连接信息默认允许来自 local、apifox、tmp 以及由用户授权提供的数据库环境。
- 所需凭据缺失时先检查可用配置或询问用户，不得猜测或编造。

**敏感变量处理（按 apifox 环境隔离等级分流，强制）**：

保密策略分两档，按目标 apifox 项目是否属于「apifox 测试专用隔离项目」（用户**单独为测试创建**的隔离团队/项目，判定见 SKILL.md「权限豁免」与知识库「apifox 测试专用项目权限边界」）决定：

- **默认档（共享/正式 apifox 项目）**：
  - `apiSecret`、密码、token 等敏感变量**值不得回显**：不出现在回复、日志、聊天摘要、`PROJECT_TEST.md` 中
  - `PROJECT_TEST.md` 只登记**变量名 + 用途 + 来源**，不登记值（见模板「环境变量登记」表）
  - **值由用户在 apifox 客户端自行填入，agent 不代填**（把密钥/token 输入任何字段属禁止操作，apifox 又是云端 SaaS）。agent 只负责：向用户说明需要哪个变量名与用途、在用例里写好运行时取值的脚本（`pm.environment.get("<变量名>")`）、把变量名登记进 `PROJECT_TEST.md`
- **隔离档（apifox 测试专用隔离项目，环境本身隔离、密钥低敏）**：**agent 可直接代填**，不要求用户手动操作——从项目 local 测试配置/用户提供取值，经 **Apifox 开放 API** 写入环境变量（见下「agent 代填通道」）；代填后回读核对变量名与用途，值可在必要输出中出现（如向用户确认已填入），但 `PROJECT_TEST.md` 登记表仍只登记名称/用途/来源（防文档漂移与 git 扩散）
- 两档通用：按目标服务选择变量来源；签名脚本不写死密钥，运行时读取。
- **CLI 读写不到环境变量（2026-08-21 实测 apifox-cli 2.2.9，两档都适用）**：`environment get` 只返回 `id/name/projectId/baseUrls/parameters`；带 `variables` 的 `environment update` 会返回 `success=true` 但回读恒为 `null`。**代填/核对统一走开放 API，不要用 CLI**，也不要因为回读为空就反复重试（详见 `modules/test-auth.md`「两条 CLI 事实」）

**agent 代填通道（Apifox 开放 API，仅隔离档；共享项目禁止）**：

- 写入：`PUT https://api.apifox.com/api/v1/projects/{projectId}/environments/{id}`；回读核对：`GET https://api.apifox.com/api/v1/projects/{projectId}/environments/{id}`（开放 API 可读写 `variables`，与 CLI 不同）
- 鉴权：`Authorization: Bearer <Access Token>`（账号设置 → API Access Token 生成，用户提供一次，agent 不打印 token 本身）+ `X-Apifox-Api-Version: 2024-03-28` + `Content-Type: application/json`
- Body（`variables` 是**序列化后的 JSON 字符串**）：
  ```json
  {
    "name": "<环境名，environment list 取>",
    "baseUrls": "{\"default\":\"http://127.0.0.1:<端口>\"}",
    "variables": "[{\"name\":\"apiSecret\",\"value\":\"<取值>\",\"description\":\"鉴权签名密钥\",\"isFixedValue\":true}]"
  }
  ```
- 返回 `{"data": null, "success": true}` 即成功；随后 GET 回读核对变量已写入；`projectId` 取 `PROJECT_TEST.md` 登记值，环境 `id` 用 CLI `environment list` 获取

**登记**：环境变量清单（名称/用途/来源）回填到项目根 `PROJECT_TEST.md` 的「环境变量登记」表，后续会话按表核对是否齐备。

**token 自动续期（强制，过期快的系统必读）**：token 过期快（分钟级/小时级）时，仅配置变量不够——必须在测试流程内**自动获取/续期**：登录用例 extractor 提取（方案 A）+ 前置脚本自动重登（方案 B，preProcessor customScript 检查 JWT exp 快过期则重登写回 token）+ 本地脚本构造（方案 C）+ 全局身份认证（方案 D）。完整方案、脚本模板与排查指引见 `modules/test-auth.md`。

### 运行环境红线

- MySQL 写操作连接信息默认允许来自 local、apifox、tmp 环境配置以及由用户授权提供的数据库环境；其他服务和官方接口按任务需要连接。
- 运行测试显式指定目标环境；有副作用的操作遵循独立授权和数据保护规则。

## 不可违反规则

1. 敏感变量（apiSecret/密码/token）值默认不出现在最终回复、日志、聊天摘要或 `PROJECT_TEST.md` 中，只登记名称/用途/来源；**apifox 测试专用隔离项目**（密钥低敏）agent 可代填并可在必要输出中出现，但 `PROJECT_TEST.md` 仍只登记名称/用途/来源（防 git 扩散）
2. 运行测试建议显式指定 `--environment`，避免默认环境变化
3. 不要在未确认环境的情况下执行有副作用的操作
4. 接口级测试 environment 按被测接口选择，MySQL 写操作默认允许 local、apifox、tmp 以及由用户授权提供的数据库环境。
5. 本地被测服务需要开发环境时可配置对应 baseUrl。
6. 测试和正式环境按任务目标和授权选择，避免误改已有配置。
7. 开发环境必须**配置齐备环境变量**（鉴权签名 apiKey/apiSecret、默认测试登录账号密码等），缺失即视为开发环境未就绪，用例运行失败先查环境变量而非只查接口；**变量值由谁填按隔离等级分流**——apifox 测试专用隔离项目 agent 经开放 API 代填（见「agent 代填通道」），共享/正式项目由用户在客户端填入；**CLI 两档都不能读写变量**（CLI 无此能力，代填/核对走开放 API）
8. 环境变量来源按目标服务确定，MySQL 写操作连接信息默认允许来自 local、apifox、tmp 以及由用户授权提供的数据库环境。
9. 测试前必须按「本地服务端口探测」三级链验证**实际监听端口**，禁止直接使用 `PROJECT_TEST.md` 静态登记端口开测
10. 登记端口与实际监听端口不一致时**必须自动纠偏**（更新 apifox 开发环境 baseUrl + 回写 `PROJECT_TEST.md`），不得带错端口继续测试
11. 端口可达 ≠ 端口正确：curl 通过但响应不像本项目服务时，必须回到监听探测验证端口归属
12. 被测服务使用的 MySQL 写操作连接信息默认允许来自 local、apifox、tmp 环境配置以及由用户授权提供的数据库环境，不要求独立 apifox 库。
13. 被测服务环境按目标选择，MySQL 写操作默认允许 local、apifox、tmp 以及由用户授权提供的数据库环境。
14. 数据按任务准备，写入须有清理或回滚方案。
15. 重启或关停被测服务必须按「服务重启与关停核验」三步核验（真实进程名结束 → 端口含副端口无监听 → 无残留进程），并确认改动真的生效；**"端口通了"不等于"新实例在跑"**，包装式启动（`go run` / `nodemon` / `--reload` / `mvn spring-boot:run`）杀父进程不释放端口，用例照样能全绿却测的是旧实例
16. 临时库按任务授权和数据保护规则创建与清理，正常库禁止删除。
17. 测试所需表结构缺失时，根据实际情况记录或修复，不假定一定存在独立 apifox 库。
18. apifox 测试项目内操作遵循任务授权、MySQL 配置来源、数据保护与凭据不回显规则。
19. **测试优先可重启（强制）**：测试代码/配置有改动需要重启被测服务时，允许杀死并重启——**无论服务由谁启动**（用户手动/其他会话/本会话）；测试前快照服务指纹（PID+lstart），用例失败先做服务一致性检查，服务被重启导致的失败归因 `ENV_RESTARTED`（可恢复型环境阻断，**不写缺陷**，健康恢复后 rerun 为准），禁止把重启窗口内的失败直接记 Bug（见「测试优先可重启授权」节）
