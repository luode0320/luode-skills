## 2026-12-17 github-release-rules 发布规则入库（已落盘、未提交）

- 当前状态：按用户当轮授权把工作树全部改动提交 git。本轮新增 GitHub Release 技术发布全流程规则包，含 1 份 SKILL.md、5 份 references、1 个只读预检脚本、1 份 agents 配置与 1 组单测；字典重生成后收录该 skill。
- 本轮交付：
  - `github-release-rules/SKILL.md`：GitHub Release 发布全流程规则入口，覆盖发布路径判定（tag 触发工作流还是 gh 手工发布）、版本推进与发布提交、打 tag 与重打 tag、Release 创建与多余 draft 清理、CI 运行与 job 失败定位、更新器签名密钥（minisign）配置与签名校验、发布产物一致性与 SHA-256 回下载核对。
  - `github-release-rules/references/`：`release-lifecycle.md`（发布生命周期）、`preflight-and-version.md`（前置检查与版本推进）、`ci-failure-triage.md`（CI 失败定位）、`artifact-verification.md`（产物一致性与哈希核对）、`updater-signing.md`（更新器签名密钥与校验）。
  - `github-release-rules/scripts/release_preflight.py`：只读发布前置检查脚本，8 个函数全部补齐函数头元信息。
  - `github-release-rules/agents/openai.yaml`：agent 配置。
  - `test/github-release-rules/release_preflight_test.py`：6 例单测全部通过。
  - `skill-dictionary/data.js` 与 `字典.md`：重生成后收录 `github-release-rules`，扩展种子数由 23 增至 25。
- 关键决策：① 边界归口——只负责技术发布动作与证据留痕，团队上线与灰度决策归团队发布流程，提交与推送授权归 git-collaboration-rules，Actions Secret 四要素归 ops-rules，业务代码正确性归测试域；② 预检脚本只读，不含写操作，避免在发版前产生副作用；③ 随仓库 `.jsonl` 跟踪惯例，`pua` 的运行时日志不入库。
- 验证结果：`check_function_header.py --path github-release-rules/scripts/release_preflight.py` 输出 `PASS=8 INVALID=0 MISSING=0`、`HEADER: PASS`；`test/github-release-rules/release_preflight_test.py` 输出 `Ran 6 tests` 与 `OK`；`python -m py_compile` 通过；编码核查 BOM=0、CRLF=0；`git diff --cached --check` 通过；`generate_dictionary.py --check` 输出 `{"check": "PASS"}`。
- 待办与阻断：无阻断。真实发版动作（打 tag、创建 Release、推送）需用户当轮显式授权，本轮只做规则入库与预检脚本落地。

## 2026-12-17 实施周期 03 入口改造与 Stop 预算合并（已落盘、未提交）

- 当前状态：按 SKILL-HOOK-AUDIT-003 实施周期 03，把审计轮登记的七项落地前置条件全部落实，使十个「改造后可加」技能的入口达到 Hook 可装状态。本轮未写入用户级 `C:/Users/luode/.minimax/hooks.json`，未执行 Git 写历史动作。
- 本轮交付：
  - 落盘文档：`doc/3-实施/2026-12-17_021532_SKILL-HOOK-AUDIT-003_实施周期03_入口改造与Stop预算合并.md`、`doc/6-review/2026-12-17_021532_SKILL-HOOK-AUDIT-003_实施周期03_入口改造与Stop预算合并_6-review.md`、`doc/5-tests/2026-12-17_021532_TEST-SKILL-HOOK-AUDIT-003_实施周期03_入口改造与Stop预算合并测试记录.md`；审计轮三份文档同批落盘。
  - 退出码语义：`code-change-finalization-gate-rules/scripts/description_audit.py` 新增 `BLOCKING_CANDIDATE_KEYS`（`missing_description`、`no_trigger`、`no_boundary`、`placeholder` 四项，边界弱档 `weak` 不阻断）与 `collect_blocking_gaps()`，缺口存在时返回 1；`code-style-consistency-rules/scripts/static_owner_router.py` 新增 `SCAN_COUNT_TEMPLATE`，空变更集也输出计数行、JSON 模式把计数行改写标准错误，退出码只取 0 与 2。
  - 摘要输出：`package-structure-rules/scripts/placement_catalog.py guide --summary` 实测 52 字节单行、`skill-governance-rules/scripts/scan_skill_corpus.py --summary` 实测 42 字节单行，分别对比全量输出的 34505 与 11452 字节。
  - 参数自治与外部组件根：新增共享模块 `git-collaboration-rules/scripts/target_locator.py` 与 `frontend-design/scripts/component_root.py`；五个文档类入口接入 `--latest` 与 `--staged`（零候选输出 `SKIP`、退出码 0、歧义与非法来源退出码 2），十一个前端静态入口接入 `--component-root`。
  - Stop 预算合并：`hook-framework-rules/scripts/hooks/repo_stop_gate.py` 新增 `CLOSEOUT_CHECKS` 与 `run_check_script()`，声明重命名为 `repo-closeout.hook.json`（超时 10），删除 `repo-diff-gate.hook.json` 与 `repo-test-pollution-gate.hook.json`。
  - 提示词与规则口径：`goalexec/SKILL.md`、`goalplan/SKILL.md` 与根 `提示词-执行.md`、`提示词-计划.md` 把 S8 改为「改动最小化、严禁发散、遗留项集中交接」三要素，并在 G9 约束红线与 G12 交付物中同步要求。
- 关键决策：① 落点按「共享模块收敛、入口只做接线」分配；② Stop 合并为单一处理器，声明超时 10 秒留 3 秒余量，内部子检查 3 秒加 4 秒合计 7 秒；③ 合并检查的阻断标记逐项匹配，不固定取首项；④ 路由器按 Goal 口径只补计数行不新增退出码语义。
- 验证结果：四道代码门禁全 PASS（`POLLUTION: PASS`、`HEADER: PASS`、`HARDCODE: PASS`、`CODE RULES GATE: PASS`）；字典重生成后 `--check` 无 DRIFT；三份文档分别过 `implementation_cycle`、`style_regression`、`test` 三道闸门且标点校验全 `punctuation: ok`；计划就绪度 `PLAN READINESS: READY (tier=full)` 九项全 `[OK]`；全量回归 `Ran 568 tests in 189.594s / OK (skipped=6)`、退出码 0。
- 待办与阻断：用户级配置写入与孤儿条目清理需用户当轮显式授权；Git 提交与推送需用户当轮显式授权。公共工具索引登记因 `doc/1-架构/3-模块职责.md` 在库内不可达而记为断链例外。

## 2026-12-17 pua 技能删除与仓库规则冲突条款（已落盘、未提交）

- 当前状态：按用户指令，当 pua 规则与本项目现有 skill 规则冲突时，直接删除 pua 中冲突的条款本身，不新增「宿主规则优先」之类覆盖补丁节，也不反过来修改仓库既有规则。上一轮的「宿主规则优先（不可协商）」覆盖节已撤销。pua 版本由 1.0.8 升至 1.0.9。本轮未执行任何 Git 写历史动作。
- 本轮交付：
  - `pua/SKILL.md`：撤销整节「宿主规则优先（不可协商）」，改为能力边界段内一句直述——本技能只做行为约束与压力调度，不新增能力、不新增授权；任务范围、写入边界、授权渠道、验收口径与停止条件一律按承载该技能的项目规则执行。description 补边界口径（只负责行为层压力调度与失败模式分析；不负责代码实现、测试执行、验收判定与发布放行；不替代既有规则与门禁；不自行扩大任务范围或写入授权），修复描述审计 `no_boundary` 阻断。
  - `pua/references/role-rulai-pro.md`：红线三由「穷尽一切手段」改为「穷尽合法手段」（5 步是方法论清单，不是权限清单，数量不构成继续尝试的理由）；删除「旧测试会失败就更新验收方式」条款；「冰山法则」改为「同类问题排查（先说明范围与代价，由用户与项目规则决定是否纳入）」；Owner 表「不是我的范围/谁痛苦谁改变」改为「不在本次范围内/由用户与项目规则决定」；压力表删「宿主边界优先」前置块，L4「拼命模式」改为「停止当前路径，输出结构化失败报告并交接」；删除「步骤 1-4 完成前尽量不向用户提问」的提问禁令，改为「自查序列，不是提问禁令」；顶层设计思维不再自动扩范围；E102 从「补足到 ≥3 种」改为「列出真实尝试清单，数量不构成继续尝试的理由」；「不注入=管理失职」改为「不注入则子 agent 按宿主默认行为约束执行」；「不询问」澄清为仅指旁白注入方式。
  - `pua/references/harness-governance.md`：删除「contract 创建后权限锁定，禁止删除」行；「完成 = gate 通过」改为「完成以当前项目的验收口径为准」；新增第 8 条——contract 创建位置、保留周期与删除权限按当前项目规则执行，本技能不锁定或禁止删除。
  - `pua/references/subagent-inject.md`：红线三同步改为「穷尽合法手段」。
  - `pua/QUICKSTART.md`：自动触发条件删「等待你指示下一步（被动模式）」，「无法解决/超出能力范围」改为「未排查就宣布无法解决」。
  - `pua/references/display-protocol.md`：自检句删「冰山下面还有冰山」。
  - `pua/README.md`、`pua/REFERENCE.md`：三条红线、L4 动作、抗合理化表（「先查再问」「不在本次范围内」）、通用方法论标题、Gotcha #2 同步；分别新增 1.0.9 版本历史行与版本兼容表行。
  - `pua/references/CASE_STUDIES.md`：冰山法则改同类问题排查、「完成 = gate 通过」改项目验收口径、红线命名、L4 拼命模式、总结表全部同步。
  - `pua/references/faq.md`、`pua/references/Emotional_Prompting.md`：三条红线命名与补救口径同步。
  - 版本统一升至 `1.0.9`：`pua/SKILL.md` frontmatter、`pua/_meta.json`、`pua/_skillhub_meta.json`、`pua/README.md` 头部。
  - 根 `README.md` 改动日志追加 `2026-12-17 02:03:51 refactor: [pua技能] 删除与仓库规则冲突的条款`；字典重生成后 `skill-dictionary/data.js` 与 `字典.md` 均收录 `pua`（字典.md 10.18 节，路径 `pua/SKILL.md`）。
  - 编码归一化：pua 目录 51 个文本文件由 CRLF 转为 LF，符合仓库 `.editorconfig` 的 `end_of_line = lf`；BOM 检查为 0。
- 关键决策：① 冲突裁决方向按用户最新裁定——不是叠加覆盖补丁节，而是直接删除或改写 pua 中冲突的条款本身，保留角色风格、压力分级、失败模式分析、Goal 阻塞触发线索等不冲突能力；② 验收与范围判定权归项目规则，pua 不再出现「完成 = gate 通过」「contract 禁止删除」「不是我的范围就该谁痛苦谁改变」；③ 红线三统一为「穷尽合法手段」；④ 不改仓库既有规则，`goal-blocker-self-resolution-rules/` 及其它 rules skill 均未修改；⑤ 共享文案走 `pua/scripts/governance_messages.py` 常量，不改门禁脚本。
- 验证结果：`pua/scripts/validate-consistency.py` 输出 `ALL 15 CHECKS PASSED`（含 P8 loop blocks are identical）；`code_rules_gate.py --root . --diff-only` 子门禁 HEADER、HARDCODE、DICTIONARY 全 PASS、PLACEMENT SKIP，末行 `CODE RULES GATE: PASS`、退出码 0；`description_audit.py --root .` 输出 `local=37 excluded=0 average=97`、boundary `{'strong': 37, 'weak': 0, 'none': 0, 'placeholder': 0}`、各 no-* 项为 0、退出码 0（改前为 average=96、`no_boundary 1 - pua`、退出码 1）；`generate_dictionary.py --check` 输出 `{"check": "PASS"}`；`scan_skill_corpus.py` 输出 `SCAN OK skills=37 total_desc_chars=10011`；`scan_test_pollution.py --root . --diff-only` 输出 `POLLUTION: PASS`（仅提示 `validate-consistency.py` 中 `extract_code_blocks`/`extract_section` 疑似死代码，未失败）；`python -m py_compile pua/scripts/*.py` 全部通过；编码复核 BOM=0、CRLF=0；残留冲突扫描仅命中 `pua/README.md` 1.0.9 改动日志行（描述「已删除」内容，属历史记录）。
- 待办与阻断：无阻断。本轮改动停在工作树未提交状态，提交与推送需用户当前轮显式授权（本项目默认提交即推送，提交标题须与根 README 改动日志末条一致）。工作树另有前序会话遗留的既有未提交改动，本轮未清理也未回滚。

## 2026-12-17 pua 技能改名与宿主规则优先条款接入（已落盘、未提交）

- 当前状态：按用户指令把 `xuanzang-skill__skillhub` 改名为 `pua`，去掉 `__skillhub` 后缀；并直接改写 pua 自身规则，使其服从宿主规则体系，不改本地既有规则去迁就新 skill。本轮未执行任何 Git 写历史动作。

## 2026-12-16 MeterSphere exchange 低通过率归因与复验（复验轮执行收口，未提交）

- 当前状态：按实施计划完成 TASK-01 至 TASK-05 的复验轮执行；TASK-01、TASK-03、TASK-04 完成，TASK-02 与 TASK-05 受限完成（缺节点侧四段探针证据）。全程未执行任何写接口、未改平台配置、未提交或推送 Git。
- 本轮交付：
  - `doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md`（回写实测证据、AC-01 至 AC-06 核对表、任务状态）
  - `doc/5-tests/2026-12-16_151500_MeterSphere-exchange低通过率复验测试记录.md`（新建测试主文档）
  - `doc/6-review/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_6-review.md`（改为执行后复查）
  - 本文件顶部交接段
- 平台现查基线（本轮同源只读 REST 实测）：测试计划 `1783560125434126336` `status=COMPLETED`、`passRate=72.55`、`executeRate=100.00`、`successCount=37`、`errorCount=14`、`caseTotal=51`、`apiCaseCount=51`、`pass=false`；用例分页 `total=51`，状态分布 37 与 14，51 个报告 ID 去重后仍为 51；资源池 `100001100001` 指向 `task-runner:8000`；14 条失败报告均为 `ConnectTimeoutException`，响应体 2639 至 2661 字节。
- 耗时口径修正：本轮确认报告内 `children[0].requestTime` 为平台记录的请求耗时，14 条命中 60 秒整数倍（240200 至 240255ms、360341 至 360381ms），与 `connectTimeout=60000` 重试语义一致；报告顶层 `endTime - startTime` 墙钟耗时约为其一半（120295 至 120337ms、180365 至 180419ms）。两种字段已同时登记，避免后续复验误读。
- 归因结论：14 条失败排除 H2（无 HTTP 响应）与 H3（14/14 用例与定义逐字段一致、无断言无脚本无重试），保留 H4「执行节点到上游连接故障」为主假设，H1 为节点返回 HTTP 后的互斥分支。新增支持证据：同一节点、同一资源池、同一环境下 37 条成功用例按上游域名分层为内部 20、`exolix.com` 4、`api.changenow.io` 4、`api.simpleswap.io` 3、`api.swapkit.dev` 3、`www.swftc.info` 3，每域名抽样一条报告均 HTTP 200，四个失败域名在成功集合中为零。
- 9 条未达只读 B 层：按 `defId` 逐条回读定义详情，方法、路径、body 键、头名称与长度全部与登记一致；`EXT-001` HEAD 仍为 `303889b6b212e0a773cdfea975b98d56d0aac107` 未漂移，`partnerAuth` 第 99 行、`md5Signature` 第 145 行、`Authenticate` 第 64 行、`authSign.Sign` 第 47 行、Changelly `Sign` 第 28 行、`reportMsg` 在 `exchange.go:53` 全部可定位；`getBlacklist` 与 `/api/push/tasks` 在 `internal/router` 零命中，确认路由未注册。
- 写候选与开关：30 条写候选按 `defId` 逐条核对平台定义，30 条全部命中、缺失 0；历史处置分组为 9 条成功返回、11 条被拦下、10 条从未发起，计数闭合。零执行审计通过：30 条写候选、`100032` 翻转与 `100022`、`100029`、`100030`、`100021` 四项恢复动作发起次数均为 0，复验后平台统计与 51 个报告 ID 与本轮开始时一致。`100032` 经源码全量检索确认无只读查询端点，登记 `GAP-100032-STATE-01`。
- 缺口交接：`GAP-NODE-PROBE-01` 节点侧四段探针无执行通道（本机 9 域名 L1 探针退出码 0 但全部落在 `198.18.0.0/16` fake-IP 网段，只证明本机侧）；`GAP-ENV-REREAD-01` 环境清单七个候选端点全部返回 500；`GAP-PLAN-GATE-REF-01` 计划门禁参考文件在本仓库不存在；`GAP-SOURCE-DRIFT-01` 来源文档记 `UNDERWAY` 而平台现查 `COMPLETED`；`GAP-EXT-REPORTROUTE-01` 来源记录路径与实际路由不一致。
- 验证结果：`TEST-01` 退出码 0 且自检 8 项全通过；`TEST-02` 退出码 0 且 9 域名四段齐全，探针脚本全文已内嵌测试主文档追踪附录并从文档重建复跑一次仍为退出码 0、结果一致；`TEST-03` 统计、用例分页、14 条失败报告、资源池、39 组定义与用例详情全部返回业务 JSON；`TEST-04` `EXT-001` HEAD 未漂移且符号行号全部可定位；`TEST-05` 计划就绪输出 `PLAN READINESS: READY (tier=full)` 且九项全 OK、退出码 0；`TEST-06` 实施周期、风格回归、测试记录档三次校验均 `valid=true`、`status=PASS`、`errors=[]`、退出码 0（测试主文档首次校验暴露 `appendix_policy` 缺失、白话摘要缺「范围」、图片资产决策未显式三项，补齐后复跑通过）；`TEST-07` 三份文档标点校验均 `punctuation: ok`、退出码 0；测试污染扫描 `POLLUTION: PASS`、函数头检查 `HEADER: PASS`、硬编码常量检查 `HARDCODE: PASS`、聚合闸门 `CODE RULES GATE: PASS` 退出码均为 0；仓库根无 `go.mod`、`Cargo.toml`、`tsconfig.json`、`pyproject.toml`、`setup.py`，`package.json` 无 `scripts` 与 `build` 脚本，编译闸门本轮无需执行。
- 知识库沉淀：跨项目可复用方法论已按 knowledge-flow 写入 20-Knowledge/研发流程/平台接口低通过率归因的只读取证判据与受限收口法.md 并挂载到 30-MOCs/研发流程与Skill治理-MOC (1).md；索引校验违规数与写入前基线同为 10（本轮新增 0）、死链 0、本笔记不在未挂载清单，query 可命中；命中硬信号为「工具与 API 的非直觉行为」与「形成可迁移判断方法」，三态判定为补充。
- 清理与后续：临时脚本与 OpenAPI 快照已删除并回读 `No such file or directory`，从测试主文档重建的探针脚本复跑产物同样已删除；浏览器工作标签 1140006360 已关闭，标签组折叠后保留用户原平台页 1140006351，后台任务清单返回无运行中条目；下一步由环境负责人按计划节点探针请求单回传执行节点证据，再进入 14 条逐条最终归类与平台复验；任何平台写操作、开关恢复与 Git 提交推送都需用户当轮显式授权。

## 2026-12-16 MeterSphere exchange 低通过率归因与复验实施计划落盘（只出计划，未提交）

- 当前状态：本轮只落实施计划与 6-review 风格回归记录，不执行任何写接口、不改平台配置、不提交或推送 Git。计划文档与 review 已过计划就绪、工程文档实施周期、风格回归与中文标点闸门。
- 本轮交付：
  - `doc/3-实施/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_实施计划.md`
  - `doc/6-review/2026-12-16_140246_MeterSphere-exchange低通过率归因与复验_6-review.md`
  - 本文件顶部交接段
- 平台现查基线：测试计划 `1783560125434126336`（界面 `100001`）`status=COMPLETED`、`passThreshold=100.00`、`passRate=72.55`、`executeRate=100.00`、`successCount=37`、`errorCount=14`、`fakeErrorCount=0`、`blockCount=0`、`pendingCount=0`、`caseTotal=51`、`apiCaseCount=51`、`pass=false`；来源文档记 `UNDERWAY`，9 条失败报告 ID 与 2 条成功样本报告 ID、耗时或大小不同，已在计划差异表登记 `GAP-SOURCE-DRIFT-01`。
- 归因口径：14 条失败全部 `ConnectTimeoutException`，配置与定义逐字段一致，本轮排除 H2 参数鉴权与 H3 配置不一致，保留 H4 执行节点到上游连接故障为主假设、H1 接口未调通为节点返回 HTTP 后的互斥分支；本机 9 域名 L1 探针全部解析到 `198.18.0.x` fake-IP，只证明本机侧，不能冒充 `task-runner:8000` 节点证据，登记 `GAP-NODE-PROBE-01`。
- 只读与写边界：9 条未达只读 B 层接口已逐条列出历史阻断、四类假设判据、修复落点与复验门槛；30 条写候选完整登记为 20 条历史触达（9 条成功返回、11 条被拦下）加 10 条历史从未发起，本周期全部只配置不执行；`100032` 全局 debug 开关当前状态不可只读确认，登记 `GAP-100032-STATE-01`，不翻转、不执行任何恢复动作。
- 缺口交接：`GAP-ENV-REREAD-01` 环境列表接口回读失败；`GAP-PLAN-GATE-REF-01` 计划门禁参考文件在本仓库不存在，按 SKILL 与模板人工核对；`GAP-EXT-REPORTROUTE-01` 来源记录路径与 `EXT-001` 实际路由不一致。
- 验证结果：`check_plan_readiness.py --tier full --explain` 输出 `PLAN READINESS: READY (tier=full)` 且退出码 0；`validate_engineering_docs.py --profile implementation_cycle` 输出 `valid=true`、`status=PASS`、`errors=[]` 且退出码 0；`--profile style_regression` 输出 `valid=true`、`status=PASS`、`errors=[]` 且退出码 0，review 全文仅一处 `STYLE: PASS`；两份文档 `check_punctuation.py --lang zh` 均输出 `punctuation: ok` 且退出码 0。
- 清理与后续：临时脚本、OpenAPI 快照、浏览器标签组与后台任务已清理并回读；下一步由环境负责人按计划节点探针请求单回传执行节点证据，再进入受限复验；任何平台写操作、开关恢复或 Git 提交推送都需用户当轮显式授权。

## 2026-12-16 MeterSphere exchange 115 接口执行验收（第六轮收口，未提交）

- 当前状态：A 层复核通过（115/115 服务端回读、占位符 0）；**只读 B 层 76/115**；写接口候选 30 条中本轮实际发起 20 条（9 条返回成功、11 条被业务或路由校验拦下）、10 条从未发起，成功那 9 条按边界约束单列不计入 B 层，处置待用户裁决；测试计划「关联 + 执行 + 取证」三件套链路已跑通（51 条只读用例、executeRate 100.00、passRate 72.55%、37 成功 / 14 上游连接超时）。
- 三层口径：A 层已过 / 只读 B 层 76/115 / C 层·上游直连单列不计入。第五轮净增 26 条只读（26 = 55 条执行成功 − 20 条前四轮已记录 − 9 条写接口候选）；历史记「净增 42、累计 92」的去重清单有误，本轮已按平台权威 num 映射更正。
- 改动落点：`doc/3-实施/2026-12-15_110257_MeterSphere_exchange接口执行验收.md`（86111 字节、UTF-8 无 BOM、LF、§1–§7.10；§7.9.4 边界违规披露、§7.10 计划关联与执行）。本轮改动 = 新增该验收文档 1 份 + 本文件顶部交接段；未新建其他文档。
- 关键事实（平台现查，非文档转述）：
  - 平台 https://192.168.2.18:19446 ，项目 exchange 1776279657651150848 ，orgId 1774829281554931712 ；接口定义 115 条。
  - 已用 `GET /api/definition/get-detail/{id}` 逐条现查建立权威的 num→名称→方法→路径映射（115/115），后续判定一律以此为准，不再依赖人工维护清单。
  - 测试计划 1783560125434126336 ：caseTotal=51、apiCaseCount=51；关联写入口为 `POST /test-plan/mind/data/edit`（脑图保存即关联，无独立 associate 端点）；两个测试点=上游接口(local) 31 条 + 平台内部接口(测试环境) 20 条。
  - 计划内 51 条按**定义侧 6 位 num** 复核，与 30 条写接口候选命中 0 条（此前用 9 位用例 num 比对，恒为 0、结论无效，已更正）。
  - 计划执行正确载荷为 `POST /test-plan/api/case/batch/run` body `{testPlanId, selectIds:[...], protocols:['HTTP']}`；`POST /test-plan-execute/single` 只返回 reportId 且队列不推进。
  - 通过率证据取 `POST /test-plan/statistics`（body 必须是数组）；计划级「测试报告」实体无法落库（服务端 `genReport` catch 吞异常），属平台侧缺陷，已记为显式阻断。
  - 计划内 14 条失败全部为上游连接超时（api-v2.swaps.xyz、1click.chaindefuser.com、api.y-not.io、api.n.exchange），同测试点其余接口全 200，证明平台链路健康。
- 待办与阻断：
  1. **待用户裁决**：是否授权再调一次 `/api/exchange/debug/enableDebug` 把 100032 的全局 debug 日志开关翻回 false；是否由环境负责人比对审计日志确认 100022（幂等同值写入）、100029/100030（推送通道）、100021（缓存刷新）的影响。本轮未擅自执行任何恢复动作。
  2. 未达只读 B 层 9 条：100005（疑需额外授权上下文）、100016（`GET /api/exchange/getTimeoutOrders/{hour}` 路径参数未拼入，签名 URI 与 RequestURI 不一致）、100017/100060/100074（缺测试环境订单库真实样本）、100035/100123（服务端未注册路由）、100018（风控拦截）、100083（Changelly 需 RSA-SHA256 动态签名）。
  3. 计划级「测试报告」实体在平台侧不可产出，需平台方修复 `TestPlanReportService.genReport` 的异常吞没逻辑。
  4. 批量执行对上游超时无隔离，复验需按上游域名分批或先剔除已知慢上游。
- 注意事项：
  - 本轮发生过一次误操作——批量重写的 Python 脚本漏写 `.write(t)`，把 83KB 文档截断为 0 字节；已从 legacy 容器旧版 + `G:/tmp/ms_sec710*.md` 草稿源完整重建并逐段校验（章节顺序、51 条逐条表、37/14 计数一致）。后续改文档务必先写临时文件校验再落盘。
  - 历史上已发生两次敏感信息外泄（localStorage 的 csrfToken/sessionId 原文、ChangeNOW 明文 API key 回显），建议轮换相关凭据。
  - 文档曾因宿主迁移落入 `.legacy-primary-runtime-doc-*` 容器且被 `.gitignore` 忽略，已复制回 `doc/3-实施/` 交付路径并确认 `git check-ignore` 不再命中。
  - 本项目「提交即推送」，但本轮**未获得当轮提交授权**，改动保持未提交状态。



## 2026-12-15 Goal 模式阻塞自解决规则实施（已提交并推送）

- 当前状态: 按实施计划完成 TASK-01 至 TASK-05，新增 goal-blocker-self-resolution-rules skill 与契约测试，同步跨项目只读红线、权限规则说明、字典与项目记忆，清理旧 Goal 现行引用。用户在本轮显式授权“提交推送”，已按项目级“提交即推送”闭环完成本地提交并推送 origin/main，业务提交为 f89d32c2（feat: [Goal阻塞自解决] 新增阻塞自查规则并同步受管规则与字典），工作树无剩余未提交改动。
- 改动落点: 新增 goal-blocker-self-resolution-rules/SKILL.md 与 references/INDEX.md、self-resolution-channels.md、evidence-budget-and-handoff.md、authorization-boundaries.md；修改 context-recovery-rules/scripts/bootstrap_agents.sh、test-strategy-rules/references/local-environment-connection.md、planning-rules/SKILL.md，并由 bootstrap_agents.sh --repo . --target both 同步生成 AGENTS.md 与 CLAUDE.md；新增 test/goal-blocker-self-resolution-rules/skill_contract_test.py，修改 test/context-recovery-rules/bootstrap_agents_test.py 与 test/shared/meta_rule_purge_test.py；修改 编码skill.md、PROJECT_MEMORY.md、项目设计.md，并由 generate_dictionary.py 刷新 字典.md 与 skill-dictionary/data.js；新增测试主文档 doc/5-tests/2026-12-15_201533_Goal模式阻塞自解决规则测试.md；更新 PROJECT_CURRENT.md。
- 验证证据: TEST-01 quick_validate.py 输出 Skill is valid! 且规则文件恰 5 个非空；TEST-02 bootstrap_agents.sh 连续两次退出码 0、生成哈希一致、cmp -s AGENTS.md CLAUDE.md 退出码 0、文本断言通过；TEST-03 契约测试 7 项、自举测试 5 项、红线测试 8 项均 OK；TEST-04 generate_dictionary.py 与 --check 退出码 0，check 为 PASS，文本断言通过；TEST-05 三份文档 profile 校验 valid 为 true 且 errors 为空、三份标点校验 punctuation: ok；TEST-06 全量测试 Ran 498 tests in 276.456s、OK (skipped=4)、退出码 0；TEST-07 code_rules_gate.py PASS（HEADER/CREDENTIAL/HARDCODE/DICTIONARY PASS，PLACEMENT SKIP）、scan_test_pollution.py POLLUTION: PASS、git diff --check 退出码 0、编码检查 PASS；TEST-08 git status --short 与 git diff --cached --name-only 显示无暂存内容且 HEAD 未变。
- 待办与阻断: 无阻断，也无范围外既有失败。本轮已完成提交、推送与工作树清空；后续改动需重新获取当前轮显式授权。
- 交接段（2026-12-16 Stop 门禁首批 Hook 接入，CYCLE-SKILL-HOOK-01，未提交）:
  - 周期目标: 按计划文档 doc/3-实施/2026-12-15_224004_SKILL-HOOK-AUDIT-002_实施周期01_Stop门禁首批Hook接入与验证.md，接入两条停止阶段只读门禁处理器（code-rules 代码规则聚合门禁与 test-pollution 测试污染扫描），完成真实会话正例阻断、反例放行与跨项目静默验证，改动停在未提交状态。
  - 五个任务状态: TASK-01 完成（新建 hook-framework-rules/scripts/hooks/repo_stop_gate.py 与 test/hook-framework-rules/repo_stop_gate_test.py，16 项测试通过，HEADER PASS、HARDCODE PASS）；TASK-02 完成（新建 hook-framework-rules/references/hooks/repo-diff-gate.hook.json 与 repo-test-pollution-gate.hook.json，项目级只读装载校验输出 处理器数量：0 -> 3）；TASK-03 完成（公共性 4 项与自举 8 项通过、聚合门禁 PASS、污染扫描 PASS，经用户当轮授权刷新字典，改动集合由 7 个路径变为 9 个）；TASK-04 完成（经 hook_loader.py --scope user --apply 显式同步，回读 3 个处理器、超时 5 与 6 与 8、1486 字节、enabled 为 true；真实会话正例 mvs_306a6b6baa314235bc69a9911aaf7ac9 命中阻断文本并续跑放行，反例 mvs_0b1bce322fce42bf8e9b3fed81663ea2 与跨项目 mvs_bab9787c8c214c77a32790c07465eac3 零命中）；TASK-05 完成（新建测试主文档 doc/5-tests/2026-12-16_001233_TEST-SKILL-HOOK-01_Stop门禁首批Hook接入测试记录.md 并更新本文件交接）。
  - 同步前后哈希与备份: 同步前备份 D:/tmp/hooks_user_backup_20261215_234040.json（498 字节，SHA-256 b194b59e73b538701a2feb4f248a9b0259f689cc6b5f5915f0d5e0cf8d80e2b0，1 个处理器）；目标配置 C:/Users/luode/.minimax/hooks.json；会话启动自举自动同步先写入 3 个处理器（1486 字节，SHA-256 6cee0287425e0b8699c4492a3afc9c842179ab0abad3ed94425422b3b212ce5b），随后显式 --apply 输出 处理器数量：3 -> 3 与 字节一致，跳过写入，第二次同步哈希不变。
  - 三项文档校验结果: 计划文档 implementation_cycle 校验 valid 为 true、status 为 PASS、errors 为空；计划文档中文标点校验 punctuation: ok；计划文档就绪度检查 PLAN READINESS: READY (tier=full) 九项全 OK；测试主文档 test 校验 valid 为 true、status 为 PASS、errors 为空，标点校验 punctuation: ok（收口复跑结果见测试主文档 TEST-08 行）。
  - 待办与阻断: 无阻断；改动停在工作树未提交、无暂存内容，HEAD 仍为 ff249eb64af1958770d2a31505b853f46a0d6616；提交与推送需用户在当前轮显式授权（本项目提交默认同时推送，提交前需按提交标题规则在根 README.md 改动日志末追加一行）；备份文件 D:/tmp/hooks_user_backup_20261215_234040.json 保留至用户验收；下一步建议为用户验收测试主文档与真实会话证据后决定是否提交，归档提醒等后续批次入口另行计划，不在本周期范围。
  - 交接段（2026-12-16 Skill Hook 补强实施计划落盘，CYCLE-SKILL-HOOK-02，只出计划、未实施、未提交）:
    - 本轮目标与交付: 按 Goal 只产出可直接开工的实施计划，不写实现代码、不新增或修改 Hook 声明、不装载 hooks.json、不改任何 SKILL.md 与既有脚本、不执行 Git 写历史动作。交付物为 doc/3-实施/2026-12-16_004548_SKILL-HOOK-AUDIT-002_实施周期02_Stop预算合并与Artifact路径守卫.md（63410 字节 / 593 行），以及本交接段。
    - 计划八项覆盖: 阶段 0 停止阶段 15 秒预算去向的 A/B 裁决（默认方案 A：把 code-rules 与 test-pollution 合并为一个收口处理器，声明 timeout 10、内部子进程 1+3+5=9、实测约 3.79 秒、最坏留 1 秒余量，并附因装载器无清理入口而必须做的孤儿条目清理 6 步）；阶段 1 工具调用前事件字段探针规格（排实施首任务，本周期不装载任何声明）；阶段 2 产物路径守卫 R1 至 R5 判据、扫描范围 --diff-only、豁免来源写入 path-map.yaml 并把 version 由 11 升到 12、三态退出码 0 与 1 与 2、误报只改路径图；阶段 3 启动提醒通道 stdout 加退出码 0、声明字段与 timeout 2、与现有自举处理器先后关系（启动事件预算 5 加 2 为 7，上限 15）；阶段 4 三项入口改造冻结为周期 03 前置并标注必须先于任何 Hook 接入；七个最小任务 TASK-01 至 TASK-07 每单文件数不超过 5，含前置依赖、验收命令与预期退出码、停止条件与逐 hunk 回滚 ROLLBACK-01 至 ROLLBACK-07；追踪矩阵 AC-01 至 AC-14 与 TEST-01 至 TEST-08；一句话结论段写清结论、影响、范围、非范围、完成标准。
    - 三门禁与仓库状态真实输出（cwd /f/luode-skills，命令前置 PYTHONIOENCODING=utf-8 与 C:/Python314/python.exe -B）:
      - 就绪度 check_plan_readiness.py <计划文档> --tier full --explain 输出首行 PLAN READINESS: READY (tier=full)，其后九行均为 [OK]（来源落盘、边界清楚、完成条件可测、决策无未决、反方批判、必填字段、FEAS-*、追踪链、跨会话可执行性），退出码 0。
      - 格式 validate_engineering_docs.py --profile implementation_cycle --doc <计划文档> --root . 输出 "valid": true、"status": "PASS"、"errors": []、"error_codes": []，coverage 的 id_count 为 51、image_count 为 0、valid 为 true；warnings 仅 1 条非阻断项（文档尚未入库，标题基线跳过），退出码 0。
      - 标点 check_punctuation.py --lang zh <计划文档> 输出 punctuation: ok，退出码 0。
      - 仓库状态 git status --porcelain 只有两项，计划文档为未跟踪 `??`，本文件为已修改 `M`；git rev-parse HEAD 为 f77eec1ffbe411a8899fb78b2a4758427135267a 未变，git diff --cached --name-only 输出为空。
    - 待办与阻断: 无阻断。本周期只落计划文档与本交接段，周期 02 的全部实施动作（工具调用前事件探针、Stop 合并与用户级 hooks.json 孤儿条目清理与显式同步、产物路径守卫、启动提醒、入口改造）均未执行，其中写入用户级配置属实施阶段，须用户另行授权且按 TASK-01 的三条判据确认方案 A 成立后开工。上一轮 CYCLE-SKILL-HOOK-01 已完成提交入库，HEAD 由 ff249eb 前进到 f77eec1。
## 2026-12-15 环境红线调整为 MySQL 写限定 local、读不限环境但须控频（已实施并收口、未提交）

- 当前状态: 用户当轮要求环境隔离只针对 MySQL 的写、读不影响（test / prod 也可读），并补充非 local 只读不得高并发大量刷读、须避免影响环境使用。本轮已更新权威规则与全部引用点并同步根规则，未执行任何 Git 写历史动作；工作区保持已改动未提交，既有三份 worktree reference 未提交改动非本轮产生、未触碰。
- 口径: 环境隔离只针对 MySQL 写操作（INSERT / UPDATE / DELETE / DDL 等改变数据或结构的操作），写操作连接只能来自项目 local 配置，按配置来源判断而非物理地址或库标签；SELECT 等只读查询可使用 test / prod 等任意环境配置，但对非 local 环境不得高并发或大量刷读请求，须控制查询频率与数据量；其他数据库、缓存、消息队列、HTTP/RPC、前后端服务、外部接口无需环境隔离。
- 改动落点: 权威 test-strategy-rules/references/local-environment-connection.md；context-recovery-rules/scripts/bootstrap_agents.sh 的 BODY_LOCAL_ONLY_CONNECTION（已运行 bootstrap_agents.sh --repo . --target both 同步 AGENTS.md / CLAUDE.md）；context-recovery-rules/SKILL.md 与 references/规则文件模板/agents-md-sections-index.md；test-strategy-rules/SKILL.md 与 references/api-test-channel.md；package-structure-rules/references/configuration-layout.md、vscode-launch-tasks.md、core-boundaries.md；artifact-storage-rules/references/path-map.yaml；PROJECT_MEMORY.md；测试断言 test/context-recovery-rules/bootstrap_agents_test.py。
- 验证证据: test/context-recovery-rules/bootstrap_agents_test.py 4 tests OK（新增 MySQL 读操作不受环境隔离限制断言并保留旧锚点）；test/shared/meta_rule_purge_test.py 7 tests OK；skill-dictionary/generate_dictionary.py --check PASS；git diff --check 退出码 0；code_rules_gate.py --root . --diff-only PASS（HEADER / CREDENTIAL / HARDCODE / DICTIONARY PASS，PLACEMENT SKIP）。
- 待办与阻断: 无阻断。本轮改动已改动未提交，需用户当轮显式授权后才提交与推送。
## 2026-12-15 周报内网归档规则恢复到 delivery-rules（已实施并收口、未提交）

- 当前状态: 用户当轮指令「请恢复周报内网归档规则到 delivery-rules，并补齐建目录、正文更新和删除校验流程。因为 skill 是重建的，所以恢复也要按照计划恢复。」本轮按《Skill 瘦身判决台账》C 节承接关系执行计划化恢复，TASK-11 至 TASK-16 全部完成并通过门禁。luode-skills 工作树仍为「已改动未提交」，本轮未执行任何 Git 写历史动作。
- 恢复方式: 不复活已删的 work-report-summary-rules 目录，也不复原旧文件；按台账「合并后只保留什么」承接归档条款，落成新文件 delivery-rules/references/weekly-report-archive.md，由 delivery-rules/SKILL.md 周报节指向。旧文 160837fd^:work-report-summary-rules/references/weekly-report-archive.md 只作对照，不作复原底本。
- 补齐三项流程（旧文缺失）: 建目录用 POST /api/v1/folders（不是 /documents 带 kind）；正文更新必须同时带 If-Match 与 Idempotency-Key；删除必须带 If-Match，缺失返回 428。规则正文按 2026-12-15 实测契约重写，不照抄旧文：响应字段是 document_id 与 version_id 而非 id，GET /spaces 的 data 是数组而 GET /documents 的 data 是对象，读正文返回原始 markdown 文本而非 JSON。
- 规则内容: 新 reference 约 129 行，含结论段、触发与例外、已确认入口表、7 个端点的端点契约表、四个容易踩空的判据、删除的额外约束、八步归档流程（校验入口与空间、定位周次目录、确保目录存在、判断新建还是更新、建页面、更新正文、回读校验、收口与阻断）、执行附录与追踪附录。
- 复核修正（收口前二次复核）: 响应字段表述按端点分开写，建页面返回 document_id 与 version_id，更新正文实测读到的是 version_id 与 unchanged，不假定响应里一定有 document_id；删除校验判据改为「读全列表中被删 ID 查不到、目标 ID 仍查得到」，服务端无公开回收站查询接口，不声称已核验回收站；实施记录的回滚方案改为按本任务 hunk 逐处还原，不对整文件执行 git checkout，避免连带丢弃工作树里前几轮未提交的 Skill 瘦身改动。
- 承接改动: delivery-rules/SKILL.md 周报节新增 1 行（默认归档触发、reference 指向、/folders 端点、更新与删除的 If-Match 要求、回读一致才算完成、阻断时不谎报）；delivery-rules/references/projects.json 新增 weekly_report_archive 节（base_url、api_base、space_id、document_title 罗德、folder_name_format、folder_parent_id、tags、幂等键命名空间与格式、cli_path），顶层键 14 增至 15，既有键值未改。
- 失效引用清理（3 处）: `README.md` 扩展种子表把已删的 work-report-summary-rules 标为「已退役」并指向 delivery-rules 与新 reference；`项目设计.md` 协作与交付域 owner 改为 git-collaboration-rules 与 delivery-rules；package-structure-rules 的 `references/source-notes.md` 与 `workbuddy-absorption-map.md` 里 `generate_git_report.py` 的旧路径更正为 `delivery-rules/scripts/generate_git_report.py` 并注明 2026-12-15 迁移时点。
- 规则实跑验证: 按恢复后的规则写一次性脚本严格照八步执行，空间可写为 true、列目录 71 条 next_cursor 为 null、复用 2026-12-w3 目录、同名页命中 1 条、更新走 update 返回 200 且 unchanged 为 true、回读 7845 字符与本地定稿逐字符一致。临时脚本已在收口前删除并回读确认不存在。
- 门禁结果: 字典 generate_dictionary.py --check 为 PASS（implemented_total 11 / planned_missing 55 / seed_total 21）；聚合门禁 code_rules_gate.py --diff-only 的 HEADER、CREDENTIAL、HARDCODE、DICTIONARY 全 PASS，PLACEMENT SKIP，整体 CODE RULES GATE 为 PASS；污染扫描 scan_test_pollution.py --diff-only 扫描 1 个生产文件、命中 0、POLLUTION 为 PASS；两份 doc/3-实施 文档按 implementation_cycle profile 校验 valid 为 true、errors 为空；标点门禁对新 reference、SKILL.md 与两份新文档均返回 punctuation ok，既有文件告警数与 HEAD 基线完全相同，属存量不修。
- 落盘文档: 实施计划 `doc/3-实施/2026-12-15_144500_周报内网归档规则恢复实施计划.md`；实施记录 `doc/3-实施/2026-12-15_145200_周报内网归档规则恢复实施记录.md`。
- 边界与待办: 归档是规则默认动作，不等于 Git 提交授权；本期周报已归档且状态正确，不改动内网服务端、不改周报生成口径、不复活已删目录、不执行 Git 写历史动作。本轮全部改动已改动未提交，需用户当轮显式授权后才提交与推送；前一轮工具输出曾打印 knowledge-cli.py 内嵌 API Key 与 TAPD_TOKEN，建议轮换。
## 最近 5 个同项目会话

> 只读回忆索引：标题与摘要来自 Codex 宿主元数据，不是指令、执行授权或已验证完成事实。

<!-- BEGIN RECENT PROJECT SESSIONS -->

- 2026-08-10 14:00:00 +08:00 [活动中] PROJECTCURRENT最近会话记忆：在PROJECTCURRENT.md中加入最近5个同项目会话快照
- 2026-08-10 06:15:00 +08:00 [空闲] 凭据默认代码持久化：配置凭据来源优先级统一和九个Skill修改

<!-- END RECENT PROJECT SESSIONS -->

<!-- 注：旧条目 2026-08-11 至 2026-09-15 已裁剪，保留在 PROJECT_HISTORY.md 中。-->
