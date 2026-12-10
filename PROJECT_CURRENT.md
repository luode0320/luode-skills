# 项目当前状态

## 2026-12-10 珍珠玻璃组件库：AppShell 插槽契约 + merged 声明守卫 + 空态示例补齐（已提交并推送）

- 当前状态: 用户要求「扫描并审阅珍珠玻璃组件库 skill，梳理组件清单与实现状态，找出缺失、未完成或不一致的组件，直接补齐完善，截图确认后才算完成，每修一点就提交推送」。本轮完成两笔修复并推送 origin/main（`2e12c973`、`ea488b39`）。
- 审计结论: Arco 2.59.0 的 131 个导出名全覆盖（covered 101 / merged 30 / gap 0），154 个 `.vue` 六级分层与 10 父分类 / 101 子分组对账一致；上一轮 5 笔提交已修完 PermissionButton / Pagination / Switch / Tag 状态能力、图表与看板边界态、冻结层裸字号。本轮真实缺口落在「声明与实现不符」与「验证链失效」，不是组件名缺失。
- 修复一（闸门假绿，P0）: `_sweep.sh` 把 Python 写死为 `/c/Python314/python.exe`（本机不存在），12 项守卫空跑 rc=127 而汇总仍 `exit 0`。改为自动探测 `python`/`python3`、项目根由脚本位置解析、失败项非零退出；修复后渲染守卫从空跑转为真实执行，查出本机缺 playwright（已装 1.65.3 + chromium）。
- 修复二（AppShell 虚标，P1）: 清单声明 `LayoutContent` 走默认插槽、`LayoutFooter` 走 footer 插槽，外壳却写死 `router-view`、两者皆无插槽。补默认插槽（不传回落 router-view）与 footer 插槽（`has-footer` 三行网格贴底），登记 `LOCAL_MANAGED`，补 1 格示例，浏览器实测 footer 挂载并截图确认。
- 修复三（merged 判定靠人工，P1）: 新增 `check_merged_claims.py`（含 `--selftest`），30 条 merged 声明逐条登记可执行断言（file / prop / slot / field），清单新增 merged 未登记断言即 `UNREGISTERED`；抽出 `component_lookup.py` 统一跨层定位，parity 守卫复用。
- 修复四（content_padding 误报，P2）: 守卫首次真实运行把 RelationGraph 可平移画布判为文字贴边（左 -14 / 右 421），截图证明渲染正常；新增「绝对定位图层容器」豁免后 PASS（844 卡）。
- 修复五（空态示例缺失，P1）: `emptyText` 已补齐但 11 个组件无空态示例：BarChart / TrendChart / TickRing / RelationGraph / Swimlane / AutoComplete / Mention / BoardView / MenuStarMap / OrgCanvas / PermissionTree，各补 1 格，示例 833 → 844。
- 验证: `bash frontend-design/scripts/_sweep.sh` 37 项全绿（失败项：无）；`npm run build` 通过；`DEMO_VARIANTS PASS(844)`；`HEADER PASS(18/0/0)`；`POLLUTION PASS`；空态截图 4 张归档 `doc/data/images/` 并逐页核对；dev server 与浏览器组已清理（端口 5173 listening=0）。
- 遗留: ① 浮层类空态（AutoComplete / Mention / Select / TreeSelect / Cascader）需展开面板才可见，属既有设计选择（多格自动展开会互相遮挡），由格内 label 引导手动展开；② `.system/` 下 3 个文件改动非本轮产生，未纳入提交。
- 交接点: 无阻断。后续新增 merged 条目必须同步在 `check_merged_claims.py` 的 `CLAIMS` 登记断言，否则闸门判 FAIL。
## 2026-12-09 微函数 skill 十二项缺口收口 + AGENTS.md 受管章节接入（已提交并推送）

- 当前状态: 用户先要求「继续优化完善微函数skill」→「都改进了吗?」→「吸收经验并根据git提交skill的规则, 所有文件提交git」。本轮把审计出的 12 项规则缺口全部补齐并实测验证，微函数规则已成为 `AGENTS.md` 受管章节（新写代码/改动/重构的默认形态）。已提交并推送 origin/main（业务 commit `939281e4`、`3fc7adbf`、`b8482912`），工作树清空、本地与远端 0/0 同步。
- 方向纪律: 用户此前已用「是完善, 不是优化」纠正过方向——全部动作指向「补齐缺口、消除内部矛盾」，禁止以「降低约束成本」为名削规则。
- 12 项缺口（硬缺陷 5 / 设计缺陷 1 / 表述缺口 6）与修补:
  - A 私有辅助函数无合法形态（硬缺陷，三重阻断）→ 引入 `micro-function: helper` 第三类类别：`micro_symbol_structure.py` 新增 `helper_declared()`，带声明的私有函数不再被当入口；外部引用报 `[H helper 边界]`、缺声明报 `[分类待核]`。
  - B 回滚路径不成立（硬缺陷，三重 FAIL）→ `function-versioning.md` 改为唯一合法形态「新增版本复制旧实现」，禁止把入口改回带 `deprecated-by` 的旧版本。
  - C 接口/反射作废整轮（设计缺陷，真实项目不可用）→ `micro_symbols.py` 新增 `unverifiable_symbols()`，接口分派按符号、反射按文件窄化报 `[A 不可核验]`，包级自由函数不再被波及。
  - D 契约冻结与单测重复（表述缺口）→ 明确「基线复用单测主路径用例，只额外固化输出快照」。
  - E 分组互调无裁决（表述缺口，文档写错）→ 裁决为「计入调用方」（机器本就如此），三选一：克隆 / 登记 `single-caller` / 下沉工具函数。
  - F 改 helper 绕过证据门禁（硬缺陷，完整绕过通道）→ `micro_evidence_scope.py` 把 helper 变更展开到调用它的活跃版本：只改 helper 也要求 `createOrder_v1` 的证据。
  - G/H helper 与只增不改、过期版本的关系（表述缺口）→ 三份文档补口径，清理 5 处互相矛盾的旧表述。
  - I `micro_init.py` 标记章节缺 helper（表述缺口）→ `MARKER_SECTION_BODY` 补一行，`init` 端到端实跑确认写入。
  - J「八类子检查」过时（表述缺口）→ 改为按类别码列举（E、F、A、D、G、H、helper 边界、分类待核、版本证据、契约身份）。
  - K helper + utility 双声明静默放行（硬缺陷）→ `helpers & utilities` 交集报「必须二选一」。
- helper 命名铁律（实测得出）: 驼峰 `buildOrderItemsV2` PASS；下划线 `buildOrderItems_v1` 被 `_v[0-9]+$` 认成版本实现函数，报「缺少同文件入口」。
- AGENTS.md 接入: `bootstrap_agents.sh` 新增 `BODY_MICRO_FUNCTION` 受管章节（新增/修改/重构默认走微函数、单元结构、只增不改、克隆模式、helper 声明、收口闸门、不适用面）；阈值仍由「代码分解」节与 `code-quality-rules` 唯一拥有，本节只写形态不重复数值。
- 自举脚本三处缺陷（本轮实测暴露并修复）:
  - `find -mindepth 2` 未排除目录 → `node_modules/cytoscape/AGENTS.md` 被灌入 366 行中文受管章节；改 `-not -path` 排除 11 类目录（`-prune` 在此场景失效，因 `-mindepth` 会让深度不足的目录不应用任何测试）。
  - 三处 `Path.write_text()` 在 Windows 默认把 `\n` 转 `\r\n`，规则文件被写成 CRLF；全部改 `open(..., newline="\n")`，`git ls-files --eol` 恢复 `i/lf w/lf`。
  - 两个第三方 vendored 资产（`vercel-react-best-practices/AGENTS.md`、`proactive-agent__skillhub/assets/AGENTS.md`）被无差别同步；加 `<!-- bootstrap-agents:skip-managed-sections -->` 跳过标记，复跑打印跳过原因。
- 验证: `test/micro-function-rules/` 12 文件全量 `overall fail=0`（`go_symbols_test.py` 8/8）；`bash -n bootstrap_agents.sh` PASS；`bootstrap_agents_test.py` 3/3 OK；自举复跑幂等（AGENTS.md 与 CLAUDE.md md5 同 `c36a9adf708b328214cb00e8d504908b`、各 297 行、`i/lf w/lf`）；`git diff --cached --check` 每笔 OK；pre/post gate 全部 PASS；编译闸门 N/A（根仅 `package.json` 且缺 `scripts.build`）。
- 索引漂移核对: `D` 条目 13 项中 2 个 `.pyc` 仍在磁盘（`.gitignore` 第 3 行 `__pycache__/` 已覆盖）、其余 11 个旧 skill 文件真删；`git write-tree` 未命中任何历史树 → 无漂移，不需要混合 reset。
- 交接点: 无阻断。`micro_init.py` 与受管章节均已生效，后续新项目自举即带微函数约束；自动校验仍只覆盖 Go，其他语言按同一形态人工核验，不得据「脚本没报错」推断合规。

## 2026-12-01 公司代码审核脚本吸收（已提交并推送）

- 四项审核问题已修复并随 `a7fa9a1d` 推送；30 项回归中 28 项通过、2 项因 Windows 能力限制跳过，详见测试记录。

- 在现有 `code-change-finalization-gate-rules` 接入显式审核。单提交、连续范围、工作树、路径和代码片段通过 `scripts/review.sh` 确定范围，由当前助手应用 OCR 与项目规则。
- 复用分级、跨文件与跨提交归因及双 diff 说明。去掉企业微信上报、远端抓取、固定部署目录、运行状态及外部模型 CLI。来源与裁决已登记。
- 显式审核脚本逐文件匹配并加载 OCR 规则正文，改动收口复用同一加载器。4 项隔离回归覆盖分层差异、子目录、专用映射和规则缺失，范围探针覆盖空范围、重命名和连续提交。
- 新会话只发「审核当前改动的代码」，执行记录显示 `review.sh worktree` 成功，`[ocr-ready] files=16 rules=4`。全文记录包含 `default.md`、`python.md`、`yaml.md` 和 `ts_js_tsx_jsx.md`。复测发现的 MyBatis 命名匹配缺口已补入映射和回归。
- 逐文件 OCR 应用证据通过 `review.sh verify` 校验，必填所用规则、核对条款、事实和结论。仅以「审核当前改动的代码」开启的复测会话 `01a23131-651e-7062-bd0d-876686690d31` 回显 `[ocr-evidence-ok] files=19`。工具输出的 19 条记录与取范围清单逐项一致，8 项本地回归通过。当时校验仅覆盖路径和规则条款，尚未绑定文件内容版本；本轮已按审核发现补充版本快照、语言规则和范围回归。

## 2026-12-01 知识库凭据目录 60-Secrets：全平铺设计 + 五项机器校验 + 捕获路由（已提交并推送）

- 当前状态: 用户要求「把账号密钥、数据库/中间件连接密钥、服务器连接密码等私密信息在知识库用专门目录存放，及时更新添加，供其他项目共享」，并决策「全部写入真实值」。经计划 full 档闸门 READY 后实施，已提交并推送 origin/main（业务 commit `1837a065`），工作树清空。
- 核心设计: 顶层 `60-Secrets/` 全平铺，存 `.yaml`/`.env` **而非 `.md`**——索引脚本 8 处扫描全部为 `rglob("*.md")`，非 md 天生不进 `_index.json`，规避明文抄进索引。这是整套方案的可行性基石，已探针验证。
- 用户四项决策: ① 纯文本 yaml/env 不进索引；② 接受云盘同步靠纪律隔离；③ **全平铺 + 集中索引表**（不建类型子目录）；④ 校验脚本 + 读取路由规则。后续追加决策：**全部写入真实值**，安全约束落输出侧而非存储侧。
- 新增资产:
  - `knowledge-flow/scripts/check_secrets.py`（530 行）: 五项检查——文件名三段式合规、索引双向对齐、id 与文件名一致、泄漏检测（扫活动区笔记与索引 JSON）、git 忽略；三态输出，纯标准库。
  - `knowledge-flow/tests/test_check_secrets.py`（199 行）: 六场景回归夹具（合规0/未登记1/文件名错1/泄漏1/id不一致1/幽灵行1），全在临时目录自建自清。
- 规则接入:
  - `knowledge-flow/SKILL.md`: 新增「凭据读取与写入路由」6 条——首次新增需用户显式指令（对话中提及不构成授权），已登记凭据更新可自动执行（须同步 updated/索引表/跑校验）。
  - `capture-retrieve-distill.md`: 新增「凭据捕获路由」节（两条触发路径对照表 + 环境数据收集五步盘点 + 与活动区沉淀的关系）；**修掉 L80 旧条款「不得原文入库」**，该条与 60-Secrets 例外直接冲突。
  - `conflict-staleness.md`: 敏感信息节扩展为例外条款，含真值口径、风险已知、真源须复制值。
- 知识库侧（不在 git 仓库内，仅 Google Drive 同步）: `60-Secrets/` 下 `_TEMPLATE.yaml`（按类型分段避免解注释填错）、`_SECRETS_INDEX.md`（8 行索引含状态列）、`_README.md`（风险声明 + 存储粒度 + 首次/更新两块流程）；8 份凭据文件（5 份真实值：ellipal、cpa-server、github、browser-use、dockerhub-部分；3 份待补：tapd、gitlab、xby，均已查证本机无真源并写明获取路径）。
- 验证: 8 份凭据 check PASS；六场景回归全过；`knowledge_index.py check` ok:true（573 篇，违规0/死链0/未挂载0）；真值泄漏扫描命中 0（10 条可扫描真值）；14 文件 UTF-8 严格解码通过；`git diff --cached --check` exit=0。
- 本轮教训: ① 首次演练泄漏探针未触发，根因是模板 credential 段全为注释，脚本按设计跳过注释——已重写模板为分段有效行 + 醒目警告；② 全平铺方案下 Docker Hub 密码为 DPAPI 加密无法取明文，文件内已写明两条回填路径。
- 交接点: 无阻断，业务 commit `1837a065` 已提交；状态同步随第二笔提交推送。待用户补充 tapd / gitlab / xby 三份真值。
## 2026-11-26 计划完善度闸门：md 受管章节 + skill 强化 + 机器校验脚本（已提交并推送）

- 当前状态: 用户 m00571 提出「写不好计划就开写，写完又回老问题，怎么让计划完善了才让 AI 开写、怎么优化 skill 与 context-recovery-rules 的 md」。经三项决策（均选推荐项：md+skill 双管 / 分级两档 / 机器校验脚本）批准实施计划后，已全部改造完成并验证通过；本轮用户「吸收经验并根据git提交skill的规则, 所有文件提交git。推送」显式授权全部文件，已随业务目标提交并推送 origin/main（业务 commit `634d0b5b`），工作树清空、本地与远端 0/0 同步。
- 根因判断: 现有规则字段已很完备，缺的是「可判定的收口闸门 + 强制触发 + 防自评放水」，而不是更多字段。
- 用户三项决策（均已拍板选推荐项）: ① gate_scope = md + skill 双管；② gate_strictness = 分级两档（重大全量 / 中等简化，都须 READY 才准开写）；③ gate_enforcement = 加机器校验脚本输出 READY / NEEDS_REFINEMENT / BLOCKED 三态。
- 本轮已改文件（8 个，均 UTF-8）:
  - `context-recovery-rules/scripts/bootstrap_agents.sh`: 新增 `BODY_PLAN_READINESS_GATE`（4 条：开写前须 READY 且禁自评、两档不豁免轻量通道、统一由 check_plan_readiness.py 判定且 FEAS-* 未验证即 BLOCKED、与反打补丁/重构提示并行），`sync_section` 插在 Karpathy 之后。
  - `context-recovery-rules/references/规则文件模板/agents-md-sections-index.md`: 新增第 13 行「计划完善度闸门（强制）」→BODY_PLAN_READINESS_GATE，受管章节 27→28，13-28 重编号。
  - `AGENTS.md`、`CLAUDE.md`: 由脚本同步写入新章节「## 计划完善度闸门（强制）」。
  - `implementation-planning-rules/SKILL.md`: 入口新增「开写前必须过计划完善度闸门」硬规则 + references 读取规则行（未改 description、未新增 `##` 标题）。
  - `implementation-planning-rules/references/plan-readiness-gate.md`（新建）: 唯一判据来源——适用范围/两档/lite 五项/full 追加四项/脚本用法/三态处置/回归样例/与 plan-output-gate 等 reference 的边界。
  - `implementation-planning-rules/scripts/check_plan_readiness.py`（新建，约 150 行，纯标准库只读）: CLI `<plan.md> [--tier full|lite] [--explain]`，auto_tier 自动定档，lite 五项 + full 追加四项，三态退出码 0/1/2。
- 测试资产（新建，5 个文件）: `implementation-planning-rules/tests/fixtures/` 下 `lite_ready.md`(0)、`full_ready.md`(0)、`missing_ac.md`(1，AC 写「完成即可」)、`undecided.md`(2，含「待确认」)，配套 `docs/requirement-demo.md` 供来源落盘检查。
- 验证（全通过）: 4 份 fixture 三态与退出码全对（0/0/1/2）；`bash -n` exit=0；AGENTS.md 与 CLAUDE.md MD5 相等=614B0DC787F1B8FB453AD1747E93F1A5；新章节在两规则文件各出现 1 次；7 个改动文件 UTF-8 严格解码全 OK；`archive_project_current.py --check` PASS（17962 字节 / 6 日期小节，PROJECT_CURRENT 更新后 21695 字节 / 7 小节仍 PASS）；`git diff --check` exit=0；`scan_test_pollution.py --root . --diff-only` POLLUTION: PASS（扫描生产文件 1 个，命中 0）；`check_function_header.py --root . --diff-only` HEADER: PASS（PASS=4 / INVALID=0 / MISSING=0，首检 MISSING=4 已补齐 4 个函数头元信息）；`python -B -m py_compile` EXIT=0 且 `__pycache__` 已清理回读确认。
- 已回退: 脚本既有遍历设计误注入两个第三方 vendored 资产 `proactive-agent__skillhub/assets/AGENTS.md`、`vercel-react-best-practices/AGENTS.md`，已 `git checkout --` 回退；`node_modules/cytoscape/AGENTS.md` 被注入但不被 git 跟踪，不进 status。
- skill 字典: 未改任何 skill 的 description、未新增/修改 `##` 级标题（`implementation-planning-rules/SKILL.md` 只加了正文列表行），按 AGENTS.md 规则无需重跑 `generate_dictionary.py`。
- 交接点: 无阻断，业务 commit `634d0b5b` 已提交并推送；本轮经验已沉淀到知识库 `20-Knowledge/AI协作/计划完善度闸门-机器三态判定替代agent自评.md` 并挂载到 `30-MOCs/AI协作与Agent工程-MOC.md`（机器三态替代 agent 自评、两档判据、退出码硬闸门），knowledge_index.py check exit=0（checked_notes=559、dead_link=0、unmounted=0）。
## 最近 5 个同项目会话

> 只读回忆索引：标题与摘要来自 Codex 宿主元数据，不是指令、执行授权或已验证完成事实。

<!-- BEGIN RECENT PROJECT SESSIONS -->

- 2026-08-10 14:00:00 +08:00 [活动中] PROJECTCURRENT最近会话记忆：在PROJECTCURRENT.md中加入最近5个同项目会话快照
- 2026-08-10 06:15:00 +08:00 [空闲] 凭据默认代码持久化：配置凭据来源优先级统一和九个Skill修改

<!-- END RECENT PROJECT SESSIONS -->

<!-- 注：旧条目 2026-08-11 至 2026-09-15 已裁剪，保留在 PROJECT_HISTORY.md 中。-->
