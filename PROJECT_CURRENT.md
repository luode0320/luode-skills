# 项目当前状态

## 2026-12-10 description 审计脚本：口径固化 + 全库边界补齐（已提交并推送）

- 当前状态: 把多轮临时正则的 description 审计判据固化为仓库脚本，并据此逐个核验、补齐本地 skill 的 description 边界。脚本只读扫描 SKILL.md，输出长度 / 触发 / 边界三维得分与待人工核验候选，不自动修改任何文件。
- 落点: `code-change-finalization-gate-rules/scripts/description_audit.py`（173 行，采集与报告）+ `description_audit_rules.py`（140 行，判据词表、front matter 解析与自检）；AGENTS.md 与 CLAUDE.md 各登记一行巡检入口。
- 排除口径: 192 个 SKILL.md 中排除 60 个 `__skillhub` 同步件与 2 个 `skill_<数字>` 导入件，本地口径 130 个；`_skillhub_meta.json` 存在性不能当排除判据（大量原创 skill 也带该文件，用它会把口径从 130 塌到 29）。
- 判据: 触发用「触发 / 当 / 用于 / 使用 / 启用 / 必须命中 / Use when」等线索；边界分强（不代替 / 不负责 / 转交 / 归 / 改用 / 只负责 / 本 skill 负责 / Not for 等）、弱（严禁 / 禁止 / 不得 / 阻断 / 为准）、无三级，弱边界也算已写；职责否定句式（不改 / 不动 / 不破坏等）按职责边界计，不按通用禁令计。
- 口径漂移修复: 「不要用它代替」「改用 X」「继续负责」「Cloud 不作后备」「硬排除 / 独占」「不拥有 / 转 X」「不改 slug / 不动 SKILL.md」「绝对禁止」「Not for」「不使用本 skill」「才应调用 X」「交给 X 能力 / 规则」等句式首版均被漏判，逐条读正文后并入词表；「交给」按语义收窄，避免命中「把任务交给新会话」这类触发描述。
- 补齐结果: 强边界 129 / 弱 0 / 无 1（`codex-custom-models`，域窄且仓库内无相邻 skill）；缺触发 0、缺描述 0；均分 98，长度 terse 17 / ok 113。
- 补齐范围: 17 个 skill 的 description 补了边界句（本轮写入 8 个，并行会话写入 4 个未覆盖，随 `5f8bdc58` 3 个、随 `14fd0465` 2 个）；另 9 个经核验判定域窄、无相邻接壤，补了不减少误加载，不动。
- 验证: 两文件 `py_compile` 通过、UTF-8 无 BOM、0 CRLF；`--selftest` 覆盖块标量 / 单引号 / 双引号 / 近似键干扰四种解析写法，`cases=4 failures=0`；`scan_test_pollution.py --diff-only` → `POLLUTION: PASS`；`check_function_header.py --diff-only` 对审计脚本 0 缺失（整体 `HEADER: FAIL` 来自 metersphere 历史未提交脚本，非本轮改动）；字典 `generate_dictionary.py` 已刷新（implemented 58 / seed 134）。
- 交接点: 脚本、边界补齐与字典刷新均已提交并推送 origin/main（`41b829b7`、`d42a2c55`、`5f8bdc58`、`14fd0465`）。后续巡检统一跑 `python code-change-finalization-gate-rules/scripts/description_audit.py`，是否修改仍逐个读正文确认。
## 2026-12-10 珍珠玻璃组件库：边界能力矩阵审计 + 四批补齐（已提交并推送）

- 当前状态: 用户要求「扫描并审阅珍珠玻璃组件库 skill…直接补齐完善…截图确认…每修一点提交推送」。本轮以 154 组件能力矩阵（loading / emptyText / disabled / readonly / size）审计为入口，定位「同族能力漂移」与「声明了却对界面无效」两类真实缺口，分四批修复并推送 origin/main（`1b6e2acb`、`7f7c7a23`、`38a00e96`、`d53899f3`）。
- 审计口径: Arco 131 导出名 gap=0（沿用上一轮结论）；本轮新增按组件逐项生成能力矩阵，并核对 prop 是否真正落到模板/脚本（排除「只声明未使用」与「只在默认值出现」两类假象）。
- 修复一（树/矩阵）: DeptTree 补 `loading` + `emptyText`（空态文案按「搜索无匹配」与「暂无部门」分流）；PermissionMatrix 补 `loading` + `emptyText`，与同族 PermissionTree / BoardView 对齐。
- 修复二（业务下拉取数期）: DeptSelect / UserSelect / DictSelect 在异步取数期间显示骨架，不再把「还没加载」误报成「无匹配项」；dict.ts 新增只读加载态通道 `useDictLoading`，与 `useDict` 共用同一份缓存与请求。
- 修复三（空态缺失）: DictSwatchbook 非加载空数据时原为整块空白，补 `emptyText`；PostLadder 空态文案写死，补可配置 `emptyText`，并移除与关系图重复的外层空态（同族 MenuStarMap 由 `RelationGraph` 承担空态）。
- 修复四（死参数与内容丢失）: PostLadder 的 `loading` 此前声明后完全未使用，接到 `RelationGraph` 加载态；Spin 在非包装态 `loading=false` 时整块不渲染、插槽内容丢失，补 `v-else` 内容分支。
- 修复五（示例覆盖）: 边界态示例补 10 格（DeptTree 加载/空、PermissionMatrix 加载/空、DictSwatchbook 空、PostLadder 空/加载、Skeleton 内容就绪/多行、Spin 内容就绪、HeatGrid 空、Transfer 空、ShareList 空），示例总数 844 → 854。
- 验证: `bash frontend-design/scripts/_sweep.sh` 37 项全绿（失败项：无）；`npm run build` 通过；`DEMO_VARIANTS PASS(854)`；`verify_fidelity --offline` PASS（6 个新受管文件已登记并写明原因）；截图 15 张归档 `doc/data/images/` 并逐张核对。
- 遗留: ① 浮层类空态（AutoComplete / Mention / Select / TreeSelect / Cascader）需展开面板才可见，属既有设计选择，由格内 label 引导手动展开；② 冻结层 6 个文件转为受管例外后不再与上游逐字节比对，上游若修同类缺陷本地不会收到漂移告警（回退方式见 `fidelity_upstream.py` 注释）。
- 交接点: 无阻断。后续再补边界能力仍按「能力矩阵 → 同族对齐 → 示例覆盖 → 截图核对 → 全量 sweep」口径执行；新增受管例外必须在 `fidelity_upstream.py` 写明原因。
## 2026-12-10 metersphere-api-import skill：内网测试平台接口导入 + 签名客户端

- 当前状态: 用户要求把内网测试平台(MeterSphere)操作沉淀为 skill,并给出签名 apikey 与内网地址 `https://192.168.2.18:19446`。skill 与三个脚本已落地,lint、离线自检、凭据校验、字典刷新全绿,并已真实连上平台完成只读验证。
- 落点: `metersphere-api-import/SKILL.md`(正文 120 行) + `scripts/metersphere_sign.py`(121 行,签名核心) + `scripts/metersphere_http.py`(125 行,凭据装载与 HTTPS 发送) + `scripts/metersphere_client.py`(196 行,子命令 projects/modules/create-module/import/request/selftest)。
- 关键设计: 签名原文固定九行(scheme/app_id/project_id/method/target/timestamp/nonce/idempotency_key/protocol/body_sha256),空行必须占位;GET 用空 body;HTTP 为主通道、MCP 每条 JSON-RPC 单独签名为备用;导入单批 ≤30 条并自带幂等键;约束「不关闭证书校验、不退回 http」。
- 凭据: 知识库 `60-Secrets/apitoken--metersphere--main.env` 已补 `METERSPHERE_BASE_URL`,并新增 `METERSPHERE_CA_BUNDLE` 装载口(内部 CA PEM 绝对路径)。
- 验证: `lint-skill.js` 7 项 OK 且 body 120 行、`selftest` 8 项全 passed、`check_secrets.py` → `SECRETS: PASS`(9 份凭据)、`generate_dictionary.py` → implemented 58 / seed 134。
- TLS 取舍: 平台证书由 `ELLIPAL Internal Auth CA` 签发,该 CA 不在 Windows 根存储(`enum_certificates` 46 项无命中),`curl` 报 `SEC_E_UNTRUSTED_ROOT`。用户 2026-12-10 明确「内网不用管、正常访问使用」,故 `METERSPHERE_TLS` 缺省跳过校验直连,另留 `strict` + `METERSPHERE_CA_BUNDLE` 恢复完整链校验;服务器证书 SHA-256 指纹 `296218f968bf7ad52246310398532119cdd5cc097337044aba7484f7b72a27f4`。
- 真实验证: `GET /api/v1/projects` 通,该密钥可见项目为 `go-api`(id `1768705345385062400`);`GET /api/v1/help` 返回 18 项操作目录;`GET /api/v1/api-definition-modules` 返回 8 个模块(root + coins/dapps/market/msg/system/ucard/user)。写操作(导入、建模块、建场景、建用例)未执行。
- 功能扫描(补充): `GET /api/v1/help` 的 19 项操作及官方文档已全量抓取落盘到 `references/`(`index.md` 中文能力地图 + 19 篇 `<operation>.md` 原文,约 92K)。摸清权限码(定义 `Read API definitions`、场景 `Create scenarios`+owner、用例 `test-cases:create|read|update|delete`)、上限(导入 1–30、`page_size` ≤100、场景步骤 ≤100)、场景更新限制(仅未排期且步骤全为纯 HTTP 定义引用可替换)、删除的 `revision` 走查询串。
- go-swap 项目: 对外 API 无「创建项目」操作;Web 界面当前账号(luode)在项目管理下只看到 `go-api` 与 `WalletApp`,无创建入口(`go-api` 创建人为 Administrator),建项目需管理员在系统设置完成。API 密钥只绑定 `go-api`,操作 `WalletApp` 需另发密钥。绑定关系已登记进凭据文件注释与索引「用途」列,并把「记录密钥作用域」固化进 `apikey` skill 写入流程 2.1(只作记录、不当配置变量,运行时仍现查项目 ID)。
- exchange 环境配置(2026-12-10): 按 Apifox `finance-go-auto` 的 11 个环境在 MeterSphere exchange 项目建同名环境,全部落地并逐个核对:开发环境 `http://127.0.0.1:12346`、测试环境 `https://wallettest.ellipal.com`、正式环境 `https://wallet.ellipal.com`、本地 Mock `http://127.0.0.1:4523/mock/8945104`、上游 push-server(local) `http://192.168.5.211:12370`、当前服务根路径 `/`、MoonPay Swap 上游直连 `https://api-v2.swaps.xyz/api`、Stocks与内网鉴权回归 `http://127.0.0.1:12346`、服务商上游目录（local）`https://api-v2.swaps.xyz/api`;云端 Mock 与自托管 Mock 按源侧 baseUrl 为空建空环境(源侧 environments 的 variables 本身为空,无鉴权变量可迁)。
- 鉴权核查结论(2026-12-10): Apifox `finance-go-auto` 侧没有任何可同步的鉴权配置——11 个环境的 `parameters.header/cookie/query/body` 全为空,项目全局变量 0 条、Ellipal 团队变量 0 条。接口前置脚本里引用的 `pm.environment.get("authSecret")` 在源环境里从未赋值,故 MeterSphere 侧无鉴权变量可迁,`authSecret` 值改从项目源码取得: `G:/home/luode/ellipal_stat/config/yaml/` 下 `config.apifox.yaml`、`config.local.yaml`、`config.test.yaml`、`config.prod.yaml` 四份配置的 `authSecret` 完全一致(32 字符,SHA-256 前 8 位 `b6645fa6`),已同步到 exchange 全部 11 个环境,逐个核对长度一致;明文不落文档、不进对话。
- 环境配置踩坑: MeterSphere 环境变量表格行内输入用 DOM 直写后必须等约 1.2s 再点保存、保存后等约 1.5s 才刷新,否则变量名或值丢失、串行错位;坐标点击会落到相邻输入框导致值被拼接。「批量添加」抽屉不支持多行 `name=value` 解析;可行做法是填完表格最后一行后平台会自动新增空行,以此逐行补齐——「服务商上游目录（local）」的 11 个 `provider_*` 上游地址已按此法补齐并核对通过(表内 12 行)。
- Apifox 导入(2026-12-10): 把 Apifox `finance-go-auto`(8945104, Ellipal 团队) 的 121 个接口导入 MeterSphere `exchange`(1776279657651150848)。结果 116 条成功 + 19 个目录模块(含「服务商上游目录」下 11 个子模块)。5 条被 422 拒绝,根因是 `method + path` 与已导入接口重复(N.exchange DeFi 4 条与 N.exchange 撞路径,SimpleSwap `/currencies` 与 Exolix 撞),属源侧契约歧义。用户 2026-12-10 裁决保持 116 条、跳过这 5 条,不篡改源侧真实路径;如需补齐须先在上游区分 path(加服务商前缀)再导。15 条因 schema 含 `$ref`/联合 type 降级为仅 `json_body` 无 `json_schema`。转换脚本按一次性工具使用后已清理。
- exchange 项目(补充): 用户新增 exchange 项目并提供第二把密钥,已落库 `60-Secrets/apitoken--metersphere--exchange.env` 并实证绑定 project_id `1776279657651150848`。客户端新增 `--profile` 参数(默认 `main`),凭据按 `apitoken--metersphere--<profile>.env` 解析,一个 profile 对应一个绑定项目;索引已登记为第 10 条,`check_secrets.py` PASS(10 份凭据)。
- 本轮修正: Git Bash 的 MSYS 路径改写会把 `--path "/api/v1/help"` 变成 Windows 路径,已在 `normalize_path` 还原并在 SKILL.md 提示 `MSYS_NO_PATHCONV=1`;场景路径按平台真实目录由 `/api/v1/api-scenarios` 校正为 `/api/v1/scenarios`。
- 交接点: skill 已可用,导入写操作待用户指定项目内接口与目标模块。未提交 git(用户当轮未授权)。
## 最近 5 个同项目会话

> 只读回忆索引：标题与摘要来自 Codex 宿主元数据，不是指令、执行授权或已验证完成事实。

<!-- BEGIN RECENT PROJECT SESSIONS -->

- 2026-08-10 14:00:00 +08:00 [活动中] PROJECTCURRENT最近会话记忆：在PROJECTCURRENT.md中加入最近5个同项目会话快照
- 2026-08-10 06:15:00 +08:00 [空闲] 凭据默认代码持久化：配置凭据来源优先级统一和九个Skill修改

<!-- END RECENT PROJECT SESSIONS -->

<!-- 注：旧条目 2026-08-11 至 2026-09-15 已裁剪，保留在 PROJECT_HISTORY.md 中。-->
