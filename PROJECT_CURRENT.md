# 项目当前状态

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
- 本轮修正: Git Bash 的 MSYS 路径改写会把 `--path "/api/v1/help"` 变成 Windows 路径,已在 `normalize_path` 还原并在 SKILL.md 提示 `MSYS_NO_PATHCONV=1`;场景路径按平台真实目录由 `/api/v1/api-scenarios` 校正为 `/api/v1/scenarios`。
- 交接点: skill 已可用,导入写操作待用户指定项目内接口与目标模块。未提交 git(用户当轮未授权)。
## 2026-12-10 apikey 用户级 skill：凭据读写双路由 + MeterSphere 密钥落库

- 当前状态: 用户要求「新增一个用户级 skill: apikey，值写入知识库的用户密钥中，先设计怎么新增」。已按批准计划落地：新建 `apikey` skill、落库 MeterSphere 签名密钥、登记索引表，三项机器校验全绿。
- 设计决策（用户拍板）: ① 职责 = 读写双路由（写：落库 + 登记；读：按服务名查索引取用）；② 落库形态 = `.env` 扁平变量，文件 `apitoken--metersphere--main.env`；③ 明文值不进计划文档、笔记、索引、日志。
- 落点: `skills/apikey/SKILL.md`（单文件 71 行，无 scripts/references）；`60-Secrets/apitoken--metersphere--main.env`（两行纪律注释 + `METERSPHERE_API_KEY`，另留 `METERSPHERE_BASE_URL` 注释口）；`60-Secrets/_SECRETS_INDEX.md` 第 9 行登记 `active`。
- 边界: 不建第二套存储，复用 `60-Secrets` + 索引表 + `check_secrets.py`；不改 `knowledge-flow` 读取路由条款；不建 `metersphere-api-import` skill；未提交 git。
- 验证: `check_secrets.py` → `SECRETS: PASS`（9 份凭据、5 项 OK、exit 0）；`lint-skill.js` → 7 项 OK、body 71 行、exit 0；`generate_dictionary.py` → implemented 58 / seed 133，`字典.md` 与 `data.js` 已刷新；泄漏自检全库仅 `.env` 命中 `msai_v1`。
- 交接点: 无阻断。待用户补 `METERSPHERE_BASE_URL`；密钥已在对话中出现，建议轮换；提交推送需用户另行授权。
## 最近 5 个同项目会话

> 只读回忆索引：标题与摘要来自 Codex 宿主元数据，不是指令、执行授权或已验证完成事实。

<!-- BEGIN RECENT PROJECT SESSIONS -->

- 2026-08-10 14:00:00 +08:00 [活动中] PROJECTCURRENT最近会话记忆：在PROJECTCURRENT.md中加入最近5个同项目会话快照
- 2026-08-10 06:15:00 +08:00 [空闲] 凭据默认代码持久化：配置凭据来源优先级统一和九个Skill修改

<!-- END RECENT PROJECT SESSIONS -->

<!-- 注：旧条目 2026-08-11 至 2026-09-15 已裁剪，保留在 PROJECT_HISTORY.md 中。-->
