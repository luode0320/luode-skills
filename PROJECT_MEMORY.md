## 阻塞停止必须说明问题并给出后续方案（2026-12-30 固化）

- 稳定决策：**阻塞停止禁止静默结束**。因任何阻塞无法继续而停止（含 Goal 模式提交 `blocked`、提问或确认卡结束回合、直接结束回合）时，必须在面向用户的回复中说明：① 阻塞点与根因（根因未能确认时写「根因未确认」并给出已观察现象与下一步诊断动作，不得猜测）与已确认事实 / 证据（区分已验证、未验证与未完成项）；② 需要用户补充或裁定的最小事项；③ 具体可执行的后续方案、推荐项与理由（存在真实备选时给 A/B 选项，无备选时说明为何只有这一条路）；④ 恢复重入点。不得只调用工具、只写状态参数或只回「阻塞 / 无法继续 / 需要确认」就结束，不得只抛问题不给方案。
- 稳定决策：**阻塞停止说明必须在面向用户回复中完成**。任何结束回合的动作前必须先输出面向用户的阻塞说明与后续方案并确保完整可见，禁止只调用工具、只写工具参数或状态字段就结束回合。
- 入口接入：`context-recovery-rules/scripts/bootstrap_agents.sh` 的 `BODY_DELIVERY_OUTPUT`（AGENTS.md「工程产物与收口」受管章节内新增硬规则，受管章节仍为 17 节）、`goal-blocker-self-resolution-rules/SKILL.md` 与 `references/evidence-budget-and-handoff.md`、`goalexec/SKILL.md` 与 `提示词-执行.md`（G11/X/Y4/P5）、`goalplan/SKILL.md` 与 `提示词-计划.md`（G11/T/Z）、`test/goal-blocker-self-resolution-rules/skill_contract_test.py` 与 `test/context-recovery-rules/bootstrap_agents_test.py`。
- 本次规则改动未提交 Git。
- 来源：用户反馈 Goal 模式阻塞时没有面向用户的阻塞说明与后续方案（2026-12-30）。
- 更新时间：2026-12-30。

## 解耦与独立变化轴规则（2026-12-27 固化）

- 稳定决策：**新增独立规则 skill `decoupling-rules`，作为「可独立变化的功能维度先解耦再实现」的唯一 owner**。在需求拆分与方案设计阶段先识别独立变化轴，用反事实四问（变化隔离 / 共享本质 / 改动收敛 / 独立交付）区分合理内聚与偶然耦合；解耦边界取最小够用，与 `planning-rules` 最简方案优先一致，不为假想需求提前抽象；按变体取值的条件判断集中在唯一入口、不散落到多个调用点，不逐层透传模式参数，不把变体专属字段塞进公共结构；需求主文档与计划需写明变化轴、扩展点与可验证的解耦验收。规则保持通用，不绑定任何具体会话、业务或字段。
- 入口接入：`requirement-rules/SKILL.md` 拆分段、`planning-rules/SKILL.md` 最简方案段、`requirement-rules/references/requirement-structure-template.md`、`planning-rules/references/plan-structure-template.md` 方案选择、`planning-rules/references/lite-plan-template.md` 方案与主落点字段说明；受管章节经 `context-recovery-rules/scripts/bootstrap_agents.sh` 新增 `BODY_DECOUPLING` 写入 `AGENTS.md`（受管章节 16 → 17 节），同步 `context-recovery-rules/SKILL.md` 与 `agents-md-sections-index.md`；`README.md` 与 `项目设计.md` 统计口径 41 → 42。
- 本次规则改动未提交 Git。
- 来源：用户要求新增通用解耦 skill 规则（2026-12-27）。
- 更新时间：2026-12-27。

## 同分支多会话协作规则（2026-12-26 固化）

- 稳定决策：**新增 `git-collaboration-rules/references/same-branch-multi-session.md` 作为同分支多会话协作协议的唯一 owner**。适用同一物理工作区、同一分支、同一 `--git-dir` 的多会话协作，不建 worktree、不切分支；写集必须互不相交、同一文件同一时刻只有一个写者；已登记 peer 的已知提交或写集内增量按协议更新基线、不触发规则 5 隔离，未知来源、越界或写集重叠仍按规则 5 隔离或硬停；跨会话消息不构成用户授权，协助会话默认不提交不推送；本规则构成同分支协助会话自动派发的常驻授权，任务可拆分且写集不相交时父会话可直接自动新建协助会话、无需用户逐次确认，默认只由父会话派发一层。
- 入口接入：`git-collaboration-rules/SKILL.md`（description、1.2/1.3、阻断条件、通过标准与参考清单）、`references/worktree-isolation.md`、`references/worktree-lifecycle.md`、`references/worktree-independent-session.md`、`references/INDEX.md`、`agents/openai.yaml`。
- 补充修复：已停止/已退出/空闲/状态不明或仅未归档会话禁止再发送任何跨会话消息（含「不要改动」等暂停提示、探测、释放与收口通知）；每次发送前核对 peer 状态，收到停止信号或用户告知后立即移出活跃 peer 集合并停发，不回复、不等待确认；其未提交写集保留为受保护区。
- 本次规则改动未提交 Git；不新增 skill、脚本、hook 或仓库内状态文件。
- 来源：用户确认的同分支多会话协作实施计划（2026-12-26）。
- 更新时间：2026-12-26。

## 反 demo 充数提示级子门禁（2026-12-22 固化）

- 稳定决策：**`no-reinvent-rules` 已接入 `code_rules_gate.py` 聚合门禁，登记为 `NO-REINVENT` 提示级子门禁（`hint_only`）**。脚本 `no-reinvent-rules/scripts/check_no_reinvent.py` 只识别可机械判定的反 demo 充数信号：本轮新增行命中 demo/mock/example 式实现写法（如 `mock_data`、`fake_response`、`unittest.mock`、`Mock()`、`demo_mode`）或明确的占位交付语句（如「以后再接真实接口」「占位实现」「TODO 待接入真实」）；文件名是否含 demo 不作为判据；跳过测试资产、示例/夹具/文档目录与脚本自身，只看新增行口径复用 `check_hardcode_constants.changed_lines`，扫描范围复用 `scan_scope`；命中退出码 1 由聚合器归一化为 `HINT`（不阻断提交），行内 `no-reinvent-allow: <理由>` 豁免；是否重复造轮子等语义判断不在脚本内，仍走复用阶梯人工或模型评审。
- 来源：用户确认方案 A；`no-reinvent-rules/scripts/check_no_reinvent.py`、`git-collaboration-rules/scripts/code_rules_gates.py`、`test/no-reinvent-rules/check_no_reinvent_test.py`、`no-reinvent-rules/SKILL.md`。
- 更新时间：2026-12-22。

## 企业微信生态 skill 下线（2026-12-21 固化）

- 稳定决策：**企业微信生态 6 个 skill 已整体删除，不再保留在仓库**。`wecom-unified` 及其 5 个业务域子 skill（`wecom-smartsheet-rules`、`wecom-smartpage-rules`、`wecom-calendar-meeting-rules`、`wecom-email-task-rules`、`wecom-doc-sheet-rules`）由 2026-08-26 从 WorkBuddy 技能市场安装、2026-08-28 随批量同步进仓库，因本机未安装 `wecom-cli`、无授权与真实使用记录，按用户指令整体删除；`tapd-rules/references/wecom-notify.md`（TAPD Webhook 发企业微信群消息）与 `wecom-unified` 无关，继续保留。
- 来源：用户指令（2026-12-21）、`wecom-unified/_skillhub_meta.json` 安装记录、本机 `wecom-cli` 检测结果。
- 更新时间：2026-12-21。

## SKILL.md frontmatter 白名单与 metadata 迁移口径（2026-12-19 固化）

- 稳定决策：**`quick_validate.py` 只允许五个顶层 frontmatter 键：`name`、`description`、`license`、`allowed-tools`、`metadata`**。`version`、`display_name`、`display_name_en`、`description_zh`、`description_en`、`category`、`author`、`disable-model-invocation`、`user-invocable`、`title`、`runtime`、`tags`、`dependencies`、`agent_created`、`visibility` 等扩展字段必须整块迁入 `metadata:` 下；`metadata:` 顶格写在 `description:` 行之后，`name` 与 `allowed-tools` 留顶层不动。
- 稳定决策：**迁移 `version` 进 `metadata` 前必须全仓检索下游读取正则**。`pua/scripts/validate-consistency.py` 的 `extract_version` 原先按 `^version:` 读取，迁入缩进后读不到值，已同步放宽为 `^[ \t]*version:`；同类字段位置变更一律先查消费者再迁移。
- 稳定决策：**校验器存在不等于门禁生效**。`quick_validate.py` 长期未接入 `code_rules_gate.py` 聚合门禁，是 5 个 SKILL.md frontmatter 不合规长期漏检的根因；本轮按用户范围只修复不合规文件，不擅自把 `quick_validate` 接入聚合门禁。
- 稳定决策：**统计口径必须拆开写，不写易误读的加号形式**。仓库顶层 skill 41 个 = 本地规则 40 个 + 扩展种子 1 个（`apifox-cli__skillhub` 归第 11 领域）；2026-12-22 新增 `no-reinvent-rules` 后由 40 更新为 41，`README.md` 清单与 `项目设计.md` 4.2/4.3 同步该口径。
- 稳定决策：**`description` 禁止尖括号（`<` `>`）**，占位符改为自然语言表述（既有条目见「项目级 Skill 自动沉淀落点规则」）。
- 来源：`knowledge-flow/SKILL.md`、`pptx/SKILL.md`、`pua/SKILL.md`、`rea/SKILL.md`、`pua/scripts/validate-consistency.py`、`README.md`、`项目设计.md`、`.system/skill-creator/scripts/quick_validate.py`；知识库笔记 `20-Knowledge/研发流程/SKILL.md顶层白名单只有五键-扩展字段迁入metadata与下游正则失效.md`。
- 更新时间：2026-12-22（统计口径同步为 41）。

## Hook 入口可装化的三段式改造口径（2026-12-17 固化）

- 稳定决策：**入口要达到 Hook 可装状态，必须同时满足三条能力线，缺一条都不算可装**。第一条是退出码语义，入口的退出码必须就是结论，审计出缺口不能只体现在输出文本里；第二条是参数自治，目标必须能由命令行常量或自动定位参数决定，不能依赖运行时上下文；第三条是体积，输出必须压到 1KB 以内，否则会污染模型上下文。三条线各自对应 AUDIT-003 的 F5、F2、F4。
- 稳定决策：**同类改造先收敛到共享模块，再让各入口只做接线**。本周期新增 `git-collaboration-rules/scripts/target_locator.py` 承载五个入口的目标定位，新增 `frontend-design/scripts/component_root.py` 承载十一个入口的组件根解析；各入口不再各写一份实现，避免同一语义在多个文件里漂移。共享模块落点按「被谁消费」决定：跨 skill 复用的放 git-collaboration-rules，单 skill 内复用的放该 skill 自己的 scripts 目录。
- 稳定决策：**同一事件的多个处理器必须合并，且内部超时之和要留出余量**。宿主对同一事件的所有匹配处理器共享 15 秒预算，处理器数越多越早触顶；合并后内部子检查超时之和要比声明超时少 3 秒以上，用于改动状态读取与进程启动。本周期 Stop 事件仍只有 `repo-closeout` 一个处理器，声明超时 10 秒，九项内部超时 1.3 秒加 0.9 秒加 0.25 秒加 0.25 秒加 0.3 秒加 0.4 秒加 0.7 秒加 0.4 秒加 2.0 秒合计 6.5 秒，分别对应 `code-rules`、`test-pollution`、`skill-corpus`、`description-audit`、`pua-consistency`、`owner-router`、`punctuation`、`frontend-static`、`markdown-links` 九个子检查；2026-12-20 按实测耗时重排过两次，原先 9.95 秒与声明 10 秒几乎没有余量，第二次是在 test-pollution 与 markdown-links 改为剪枝遍历后把富余转给贴边的 code-rules、punctuation 与 frontend-static。合并后的阻断判定必须逐项匹配各子检查的阻断标记，固定取首项会漏判后续项。
- 稳定决策：**宿主 `timeout` 硬上限是 10 秒，15 秒只在事件级共享预算上存在，不能写进 handler 声明**（2026-12-20 实证）。`@mavis/plugin-hooks/dist/parser.js` 的 `MAX_TIMEOUT_MS = 10_000` 且 `timeoutValue()` 对 `value < 1 || value > 10` 返回 `undefined`，上层随后丢弃该 handler；`hook-config-document.js` 的 `requireValidTimeout()` 用同样的闭区间；宿主文档 `hooks.md` 与 `local-plugin-hooks.md` 都写 `1 through 10 seconds`。事件级预算是 `runner.js` 的 `ORDINARY_EVENT_BUDGET_MS = 15_000`（`SessionEnd` 为 3 秒）。把 `repo-closeout` 声明从 10 秒改成 15 秒，加载器会报「handler.timeout_seconds 越界：15，范围 1 到 10」并跳过该声明，处理器整个失效而不是变成 15 秒。
- 稳定决策：**Stop 门禁按改动范围短路，不改子脚本自身逻辑**。`repo-closeout` 的 `CLOSEOUT_CHECKS` 每项带范围谓词：代码类后缀（`.py/.go/.js/.ts/.tsx/.jsx/.vue/.java` 与 `.gitattributes/.editorconfig`）才跑 `code-rules`、`test-pollution`；`owner-router` 取代码或 Markdown 并集；`punctuation` 只看 `.md`；`skill-corpus`、`description-audit` 只看仓库根单层 `<目录>/SKILL.md`；`pua-consistency` 只看 `pua/` 前缀；`frontend-static` 恒执行（自带 SKIP 门控）。改动路径由 `changed_paths()` 解析 porcelain 得出，未跟踪目录展开为实际文件；解析失败仍返回 `None` 走告警，不当作干净放行。
- 稳定决策：**声明标识必须与文件名一致，且与命令语义自洽**。本周期把 `repo-diff-gate` 改名为 `repo-closeout`，因为合并后的命令已同时做差异门禁与测试污染检查，沿用旧标识会让装载后的处理器名与实际行为不符。
- 稳定决策：**自动定位参数要区分「最新」与「暂存」两种语义，并各自失败关闭**。最新按修改时间取，一秒内同刻判歧义并失败关闭，静默挑选会让用户以为选中了目标文档；暂存只认 `git -c core.quotepath=false diff --cached --name-only --diff-filter=ACMR`，不得复用混合暂存与未暂存的扫描结果。零候选时输出 `SKIP` 且退出码为 0，不算失败。
- 稳定决策：**路由器类入口不引入违例退出码语义**。`static_owner_router.py` 的职责是输出风格回归的检查步骤，退出码只取 0 与 2；需要让「空变更集也输出计数行」来消除假绿灯，但不因路径越界等输入问题新增退出码 1，否则会与既有契约冲突。
- 稳定决策：**组件根类参数要区分缺省根与外部根的判定阈值**。外部组件根的规模由调用方决定，阈值必须放宽到 1；缺省根沿用各入口原有基线。参照清单与冻结基线仍归提供方 skill，不随外部根改变，否则判据对象会从「目标仓库」滑回「自带库」，形成假绿灯。
- 来源：`doc/3-实施/2026-12-17_021532_SKILL-HOOK-AUDIT-003_实施周期03_入口改造与Stop预算合并.md`（历史记录，已随 `doc/` 删除而不可达）、`doc/5-tests/2026-12-17_021532_TEST-SKILL-HOOK-AUDIT-003_实施周期03_入口改造与Stop预算合并测试记录.md`（历史记录，已随 `doc/` 删除而不可达）。
- 更新时间：2026-12-17。

## 环境连接边界（2026-12-09）

- MySQL 写操作的连接信息默认允许来自项目已有的 local、apifox、tmp 环境配置，以及由用户授权提供的数据库环境；MySQL 只读查询可使用 test / prod 等任意环境配置，但不得对 test / prod 高并发或大量刷读，须控制查询频率与数据量以免影响环境使用；写操作只要连接来自上述允许环境或用户授权提供的数据库环境，即使指向测试或生产共用数据库也允许使用，按配置来源而非物理地址或库标签判断。写操作环境选择顺序为 local → apifox → tmp 环境配置 → 由用户授权提供的数据库环境：当前操作 local 已满足（含权限足够）时优先使用 local，local 不满足（如无权限新增临时库）时依次检查 apifox、tmp 与用户授权提供的数据库环境并使用第一个满足需求的，用户明确指定环境时优先用户指定环境（如用户要求在 apifox 测试则使用 apifox）。
- 缓存、消息队列、HTTP/RPC、前后端服务和外部官方接口不受 MySQL 允许环境来源限制；涉及副作用仍遵循独立授权与数据保护规则。
- 权威规则：`test-strategy-rules/references/local-environment-connection.md`；根规则和生成模板同步维护。

## 目录用法索引规则

- 稳定决策：package-structure-rules 是目录用法索引的唯一 Owner，通过 Catalog 条目的 related_skills、usage_recipes、package_alias、example_scope 字段关联专业 skill 和 recipe 示例。
- 稳定决策：guide 子命令按 --category、--technology、--language 查询目录用法，支持 category 别名映射（如 json -> serialization、log -> logging、convert/conversion、message/mq、scheduler/cron）。
- 稳定决策：Go recipe 示例统一存放在 package-structure-rules/references/usage-recipes-go.md，首批覆盖 convert、time、cache/redis、json、log、http；Java/Node/Python 后续按需扩展。
- 稳定决策：新增 recipe 时按流程更新 usage-recipes-go.md、Catalog 条目的 usage_recipes 字段、directory-usage-routing.md 索引表，并运行 guide 子命令验证。
- 来源：package-structure-rules/SKILL.md、package-structure-rules/references/placement-catalog.yaml、package-structure-rules/scripts/placement_catalog.py、package-structure-rules/references/directory-usage-routing.md、package-structure-rules/references/usage-recipes-go.md。
- 更新时间：2026-08-08。

# 项目长期记忆

## doc/ 流程减负与根目录总架构唯一组合文档（2026-12-17 固化）

- 稳定决策：**取消项目 `doc/` 下保存需求、实施、测试、review 等过程文档的强制要求**。过程记录默认留在会话内，由用户当轮指定落点时才落盘；不再要求在 `doc/1-架构/`、`doc/2-需求/`、`doc/3-实施/`、`doc/4-bugs/`、`doc/5-tests/` 等历史目录新建文档。
- 稳定决策：**只保留根 `test/` 下的单元测试规则**。根 `test/` 仍是唯一活动测试代码根，测试证据与结论默认留在会话回复。
- 稳定决策：**根目录只保留一份总架构与目录树文档**，默认改写现有 `项目设计.md` 为唯一组合文档；本仓库 `doc/` 目录已于 2026-12-17 经用户确认物理删除（29 个文件），不再重建；其他项目的历史 `doc/` 默认只读保留、不新建、不强制校验、不自动批量迁移或删除。
- 稳定决策：**跨项目 doc/ 已按会话级 WRT 授权物理删除（2026-12-17）**。用户当轮选择「全部删除（含未跟踪）」后，13 个项目与 3 个 worktree 的根 `doc/` 已物理删除；删除前复核过各自分支与 HEAD 无漂移，删除后逐个回读为无 `doc/` 目录；已跟踪文件在各仓库呈未暂存 `D`，未执行任何 `git commit`/`git push`。当时未删的两项（`EllipalFinance-go/test/codex_local_order_ggdahi02/doc` 与 `luode-skills/code-change-finalization-gate-rules/doc`）已于同日后续清理（见下条）。各项目 `AGENTS.md` 的 doc/ 强制条款已于同日经用户确认修正（13 个项目与 3 个 worktree 共 22 个文件；EllipalNodeSync、WalletFlutter、ellipal_go_api 无此类条款未改），统一改为不强制写 `doc/` 的减负口径；指向 `doc/` 的 Markdown 断链已于同日后续处理（见下条）。
- 稳定决策：**跨项目 Markdown 断链已清理（2026-12-17）**。对 13 个项目与 3 个 worktree 全量扫描 Markdown 指向已删 `doc/` 的断链，共 33 个文件 440 条链接：23 个文件 421 条按规则自动改写（句末引用改为「（历史记录：…）」，行内死链去链接语法保留可读名称，泛化 label 展开为文档标题；其中 `ellipal_hyperliquid/skills/project-ellipal-hyperliquid-micro-function-rules/references/source-notes.md` 含 230 条），另 1 条目标含空格的链接（同文件）由宽松复扫补获并同规则改写，10 个文件 18 条手动改写（`cpa-workbuddy-plugin/README.md` 删除 4 行死链表格行，`ellipal_stat/项目设计.md` 架构入口句与 8 个内部 README 改写为明确的「已随 `doc/` 删除」表述）；16 个文件在首个 H1 后插入一行历史说明 banner。改后以严格扫描器与宽松扫描器（覆盖引用式定义、HTML 链接、含空格/括号地址）复扫 16 个目标均为 0 断链；未改非链接的 `doc/` 历史文本提及。当时保留未动的两项（`EllipalFinance-go/test/codex_local_order_ggdahi02/doc/`、`luode-skills/code-change-finalization-gate-rules/doc/open-code-review-absorption-plan.md`）已于同日按用户指令清理（见下条）。改动未提交 Git。
- 稳定决策：**三项残留项已清理（2026-12-17）**。按用户「需要留意的 3 个问题都清理掉」指令：
  - ① 删除外部会话新出现在 `EllipalFinance-go/doc/` 的 4 个未跟踪文档（`3-实施/` 1 个、风格回归阶段目录 3 个，文件名前缀 `WORKTREE-CLEANUP-20261217`）及空目录；
  - ② 删除 `EllipalFinance-go/test/codex_local_order_ggdahi02/doc/`（228 个文件，gitignored 临时副本的 doc 子树，其余副本文件未动）与 `luode-skills/code-change-finalization-gate-rules/doc/open-code-review-absorption-plan.md`（已跟踪文件，删除后呈未暂存 `D`，空 `doc/` 目录一并移除）；
  - ③ 改写 `ellipal_stat/项目设计.md` 中残留的非链接 `doc/` 描述（frontmatter `current_slice`/`updated_at`、结论变化句、可信度说明、根目录清单、目录核对命令、文档体系说明、同步记录），保持纯 CRLF。
  - 删除前确认无代码/测试引用，删除后复读目录不存在；未提交 Git。
- 稳定决策：**本仓库 doc/ 物理删除与测试同步（2026-12-17）**。`doc/` 目录（`3-实施/` 11 个、`5-tests/` 9 个、风格回归阶段目录 9 个，共 29 个文件，其中 13 个 git 已跟踪）已删除；依赖真实 `doc/` 的测试改为隔离临时仓库夹具（`test/shared/target_argument_contract_test.py`、`test/delivery-rules/validate_engineering_docs_test.py`），全量测试 537 个无失败。删除与改动尚未提交，须等用户当轮 Git 授权。
- 稳定决策：**现役审查阶段名已统一改为「风格回归」（2026-12-18）**。按用户点名 `planning-rules/SKILL.md` 第 7 条「审查阶段旧名属旧 doc/ 规则残留」的指令，全仓 45 个活跃文件 130 行把现役阶段名改为「风格回归」：`planning-rules` 全部模板与清单、`code-style-consistency-rules`（SKILL、`openai.yaml`、三个 reference、`static_owner_router.py`）、`delivery-rules`（模板、profile、契约、`validate_engineering_docs.py`）、`artifact-storage-rules`、`code-change-finalization-gate-rules`、`code-conventions-rules`、`test-strategy-rules`（含 `scan_test_pollution.py` 的 ORPHAN 文案）、`goalplan`/`goalexec`/`提示词-计划/执行.md`、`README.md` 与 `PROJECT_STYLE.md` 的活跃描述、三处测试样例与注释；`document-quality-profiles.yaml` 的 `style_regression` 章节名与 `style-regression-template.md`、`validate_engineering_docs_test.py` 夹具同步改为「风格回归结论」。保留未改：所有历史 `doc/` 阶段目录路径，`README.md` 改动日志与 `PROJECT_STYLE.md` 变更记录中的阶段旧名，`PROJECT_MEMORY.md` 旧记录，`source-notes.md`、`.legacy-*` 备份，`frontend-design/scripts` 中残留的历史阶段旧名行，以及 `static_owner_router.py`/`delivery-residue-self-check.md` 的既有「最近修改时间」历史说明行；本轮已统一清除旧阶段名。`STYLE: PASS / FIX_REQUIRED` 与阻断语义未变。顺带补齐 `test/test-strategy-rules/scan_test_pollution_test.py` 10 个测试函数的函数头元信息（改注释后被 HEADER 子门禁拦下），并把 `validate_engineering_docs.py:1743` 注释改为「历史 TEST/STYLE 证据只读保留」。改动未提交 Git。
- 稳定决策：**减负不减红线**。真实测试、Git 当轮授权、跨项目写入授权、测试污染、凭据脱敏、MySQL local 写隔离与提交前编译闸门全部保持；`AGENTS.md` 的 6 条红线锚点与 9 个 Goal 只读例外锚点不变。
- 来源：用户指令（2026-12-17，对 `doc/` 流程整体减负）+ `AGENTS.md` 受管章节「工程产物与收口」+ `artifact-storage-rules/SKILL.md`、`delivery-rules/SKILL.md`、`testing-rules/SKILL.md`、`test-strategy-rules/SKILL.md`。
- 更新时间：2026-12-18。

## README 改动日志追加规则退役（2026-12-18 固化）

- 稳定决策：**取消「提交前必须在项目根目录 `README.md` 追加改动日志行」的规则**（用户当轮指令）。提交留痕的唯一来源是 git 提交消息本身；仓库根目录 `README.md` 的历史「改动日志」段落按只读历史记录保留，不再追加新行，也不再回插历史位置。
- 稳定决策：**机械门禁同步退役该校验**。`git-collaboration-rules/scripts/pre_commit_gate.sh` 删除原第 3 步 README 校验（缺 `README.md` 退出码 13、日志末条与标题不一致退出码 14 一并退役、不复用），其余步骤重新编号（编译闸门由第 6 步变为第 5 步、代码规则子门禁由第 9 步变为第 8 步），`references/pre-post-gates.md` 的退出码索引同步删除 13 / 14。
- 稳定决策：**hook 语义按实际执行口径描述**。`commit-msg` hook 取到标题后执行的是完整提交门禁（标题格式、空白错误、测试落点、服务层落点、编译与代码规则子门禁），不再描述为「只校验标题与 README 日志」。
- 稳定决策：**历史 README 日志不删不改**。本仓库 `README.md` 的「改动日志」段落内容保持原样，只在该段前加一句「历史记录，不再追加」的说明，避免被误读为现行强制规则。
- 稳定决策：**回归覆盖同步补齐**。`test/git-collaboration-rules/pre_commit_gate_fixture.py` 不再自动生成或暂存 README；`pre_commit_gate_scope_test.py` 新增三个用例：仓库无 `README.md` 放行、README 无改动日志段放行、标题格式非法仍以退出码 12 阻断。
- 来源：用户指令（2026-12-18「README.md 中追加改动日志的规则可以去掉了，我们 skill 中的规则不再需要这个了」）+ `git-collaboration-rules` 的 `SKILL.md`、`references/`、`scripts/`、`agents/openai.yaml` + `github-release-rules/references/preflight-and-version.md` + `code-change-finalization-gate-rules/references/script-inventory.md`。
- 更新时间：2026-12-18。

## Skill 治理体系升级：任务规模分级（2026-12-14 固化）

- 稳定决策：**条件门禁必须以 `target_root` 与 `rules_root` 是否同源作为适用判据，并给显式 skip 原因**。判据写作 `target_root.resolve() != context.rules_root.resolve()`，命中时给 `skip_reason` 并把 `args` 置空，与 `PLACEMENT` 的不适用处理保持一致；不适用不得静默放行，也不得从结论列表整体消失。
- 稳定决策：**文档 profile 表新增顶层键时，必须先实跑既有校验器证伪「未破坏」**。`document-quality-profiles.yaml` 由 v4 递增到 v5 并新增 `task_grades:` 后，用同一份现存文档在新旧两版 yaml 下对照跑 `validate_engineering_docs.py`，两次报出的既有错误完全一致才算未被破坏；只靠读 `load_profiles()` 只强校验 `profiles` 为推论，不作为证据。
- 稳定决策：**规则映射不得只落数据而无消费者**。`task_grades` 原唯一消费者是已退役的 `artifact-delivery-gate-rules/SKILL.md` 的「任务规模分级与最小文档集合」一节（判定顺序 S0 → S1 → S2 → S3、最小文档集合口径、人工回放方法、死配置警告）；2026-12-17 doc 流程减负后过程文档默认留会话，该映射保留在 `delivery-rules/references/document-quality-profiles.yaml` 作为历史分级口径，不再作为现行强制消费入口；不为它新建脚本——预留脚本属于提前抽象，脚本化列入未决决策。
- 稳定决策：**任务规模分级只减重型文档，不减红线**。S0 / S1 只减少需求、实施总览、测试记录、风格回归等重型产出（2026-12-17 起这些过程文档已默认留在会话，分级仅作历史参考），`red_lines_unchanged` 六项（Git 写历史授权、跨项目写入、测试污染、凭据脱敏、local 连接、编译闸门）在全部等级一律不减免；`downgrade_forbidden: true` 表示不得为降级而改写档位定义。
- 稳定决策：**description 审计的候选口径以排除判据为准，不以 glob 计数为准**。`description_audit_collect.py` 的排除只按目录名判断（`__skillhub` 后缀 45 个加 `^skill_\d+$` 2 个合计 47），所以 `local=128` 与「130 本地 + 45 hub = 175」差 2 项属口径差异而非遗漏；两套数字并存时必须能逐项对账。
- 来源：本轮《Skill 治理体系升级 · 实施计划（v2）》用户批准稿 + `git-collaboration-rules/scripts/code_rules_gates.py`、`gate_context.py` + `delivery-rules/references/document-quality-profiles.yaml`、`code-change-finalization-gate-rules/scripts/description_audit_collect.py`；实施记录 `doc/3-实施/2026-12-14_213415_Skill治理体系升级_G1字典门禁与G3规模分级.md`（历史记录，已随 `doc/` 删除而不可达）。
- 变更记录（2026-12-17）：字典体系按用户决定整体下线，`编码skill.md`、`字典.md`、`skill-dictionary/` 与字典门禁槽位一并移除，本节保留与字典无关的任务规模分级决策。
- 更新时间：2026-12-14。
## 代码实现规则机器门禁与拆分门槛（2026-12-14 固化）

- 稳定决策：代码实现类规则的首要修复手段是「把软约束转成机器强制点」，而不是拆分 Skill。2026-12-13 实测「大 Skill 混合导致命中降低」的假设不成立（description 稀释与混合假设经实测均被否证），因此确立「先补门禁、再选择性拆分」的顺序。
- 稳定决策：代码实现规则的主要机器强制点已固定——注释规则 `code-conventions-rules/scripts/check_function_header.py`、静态属性硬编码与公共工具复用 `code-conventions-rules/scripts/check_hardcode_constants.py`、代码目录落点 `package-structure-rules/scripts/placement_catalog.py`；微函数形态门禁已随 2026-12-15 瘦身退役，业务函数结构改为人工核验，判据归 `code-conventions-rules` 与 `package-structure-rules/references/structure-general.md`；凭据由项目自行控制并备份知识库 `60-Secrets/`，不设提交阻断门禁。
- 稳定决策：唯一聚合入口是 `git-collaboration-rules/scripts/code_rules_gate.py`，它是 `pre_commit_gate.sh` 第 8 步的内部实现，不作为第二个顶层门禁编排器暴露；提交前失败退出码 20，聚合器脚本缺失同样按 20 阻断。
- 稳定决策：Git hook 强制点按 git 语义拆成两个：`pre-commit` 跑代码规则子门禁（git 不传参），`commit-msg` 取出标题并执行完整提交门禁（git 传信息文件路径）。单 hook 方案取不到提交标题，会拦死所有提交。
- 稳定决策：Skill 拆分必须同时满足三条门槛（实测过载 + 触发词互斥 + 独立门禁或唯一判据源），缺一不拆；已按此评估 `code-quality-rules`、`comment-rules`、`package-structure-rules`、`micro-function-rules` 均不满足，均不拆（`code-quality-rules`/`comment-rules`/`micro-function-rules` 已随 2026-12-15 瘦身并入 `code-conventions-rules` 并退役）。
- 稳定决策：不新建「硬编码 Skill」「凭据 Skill」——硬编码收归既有 `code-conventions-rules`，凭据判据源保留在 `AGENTS.md` 受管章节「凭据与服务器信息由项目自行控制并备份知识库」。
- 稳定决策：门禁异常原则上失败关闭；不适用场景必须显式输出 SKIP 原因，不得把「无扫描范围」当成通过。
- 稳定决策：凭据由项目代码、配置、环境变量或普通维护文档自行控制，可有意持久化真实凭据并随项目 Git 提交；知识库 `60-Secrets/` 只作集中备份，不再作为默认落点或唯一真源；备份口径为「没有就备份、有变化就更新」（值没有变化时不重复写），项目自身使用不依赖知识库可读。
- 稳定决策：原有的 `CREDENTIAL` 凭据落点提交阻断门禁（`check_credential_placement.py` / `credential_findings.py` / `credential_patterns.py`及对应旧回退留痕豁免）随旧口径一并退役删除；过程性输出永不回显凭据原值仍是红线。
- 稳定决策：测试资产判定口径统一在共享模块 `git-collaboration-rules/scripts/scan_scope.py` 的 `is_test_asset()`，供增量门禁共用，避免各门禁对同一目录给出不一致结论；该排除带来的漏检风险必须在对应门禁的已知限制中写明。
- 稳定决策：子门禁不适用时必须显式出现在结论列表里并带 SKIP 原因，不得从报告里整体消失——落点门禁在非代码项目仓库也要输出 SKIP 原因，与微函数门禁口径一致。
- 稳定决策：微函数门禁的「范围问题」与「违规」必须分开——非 Go 文件（业务目录内或目录外）不属本检查器覆盖范围，只列入「需人工核验」提示，不得按「未分类」阻断提交；只有 Go 文件未明确归类才阻断。否则任何含脚本目录的 Go 仓库都会被门禁拦死。
- 稳定决策：机器门禁上线后必然暴露存量缺口（如函数头三要素缺失），发现即补齐——注释头门禁判 FAIL 时必须先把被拦文件修到 PASS，不能靠加豁免绕过，否则 hook 会拦死所有提交。
- 稳定决策：门禁脚本自身必须保证「跑一次不污染工作树」——凡 import 同目录本地模块的门禁脚本，在 import 之前设置 `sys.dont_write_bytecode = True`；测试调起门禁脚本的 subprocess 一律带 `-B`。上一轮只补了三个测试文件就宣称「残留归零」属于未验证的过早结论；必须覆盖全部入口逐一隔离实测才可确认归零。
- 稳定决策：仓库的 `doc/` 目录可能被**宿主运行时**整体迁移到 gitignore 备份目录 `.legacy-primary-runtime-*-*`，表现为工作树里几百项 `D` 删除而非「被别的会话删了」。判定方法：`git status` 显示大量 `D` 且 `git check-ignore` 命中 `.legacy-primary-runtime-*/` 时即属此类，属宿主本地备份、不属仓库内容；历史 `doc/` 只读保留，不重建、不补建活动目录。
- 稳定决策（2026-12-17 更新）：风格回归结论默认留在会话回复，不再要求写入历史风格回归目录；门禁类改动仍须真实执行风格回归并在会话中给出 `STYLE: PASS` 或 `STYLE: FIX_REQUIRED`。仅当用户当轮明确要求落盘时才写指定路径，并按需运行 `validate_engineering_docs.py --profile style_regression --doc <路径>`（参数名是 `--doc` 不是位置参数，可选工具）确认 `style_regression.result` 为 PASS、`error_codes` 为空。
- 来源：本轮「代码实现规则弱约束优化升级」用户批准的 C 方案（先补门禁、再选择性拆分）+ `git-collaboration-rules` + `code-style-consistency-rules` + `AGENTS.md` 受管章节「代码实现规则机器门禁」。
- 更新时间：2026-12-14。

## 编码后验证发散与最小改动的分工边界（2026-09-29 固化）

- 稳定决策（历史记录，`verify-brainstorm-rules` 已随 2026-12-15 瘦身退役，无承接方）：**编码收敛、验证发散，两个阶段两种取向**——`code-conventions-rules` 在编码期执行最小改动（收缩改动范围、阻断顺手重构、拒绝发散无关项）；`verify-brainstorm-rules` 在编码完成后执行发散式验证（放开联想、多维度挑刺、主动找更多问题）。二者不是矛盾，而是同一条流水线的前后两个阶段。
- 稳定决策（历史记录）：**发散只发生在“发现问题”这一步（强制铁律）**——`verify-brainstorm-rules` 对代码库只读，**绝不顺手改码**（含“只改一行”的一眼可见问题）；修复动作一律回流 `code-conventions-rules` 的最小改动收敛，确认为真缺陷的转 `bug-rules`（`verify-brainstorm-rules` 已随 2026-12-15 瘦身退役，`bug-intake-rules` 已并入 `bug-rules`，本节机制描述保留为历史决策）。
- 稳定决策：**裁决权始终在用户手上**——该 skill 只负责“捞问题”，不决定修哪些；报告必须把“建议优先级”与“用户裁决结论”分开呈现，不得把建议写成既定计划。
- 稳定决策：**发散有界 + 维度穷举**——发散起点为本轮改动点，允许沿调用关系与数据流外扩一层（用户已确认口径），单轮问题上限 15 条并按严重度截断；必须逐维度走完 13 维矩阵（安全、性能、逻辑正确性、边界与空值、并发与竞态、异常与错误处理、数据精度与类型、资源与生命周期、兼容性、可观测性、配置与依赖、业务与用户视角、代码格式与风格），“无问题”也必须写出依据。
- 稳定决策（历史记录）：**代码格式与风格纳入发散，但判据不搬家（2026-09-29 补）**——`verify-brainstorm-rules` 的第 13 维覆盖代码格式与风格偏离（命名、缩进、换行、导入顺序、注释颗粒度、文件落点、无关格式化混入 diff），但风格**判据权威与 `STYLE: PASS / FIX_REQUIRED` 判定仍归 `code-style-consistency-rules`**；该 skill 只做偏离发现、默认 P2（仅当直接导致构建 / CI / 工具链失败时才升 P1），不重新定义风格规则、不发起全仓统一格式化。
- 稳定决策：**先收敛后发散**——顺序固定为“功能验证 / Bug 验证 / 回归验证（收敛判据）→ 验证发散（广度挖掘）”；收敛结论缺失时不得用发散结果替代或据此宣称功能可用。
- 稳定决策：**触发口径**——用户提出“验证功能”“验证这个功能”“验证刚刚改动的代码”“验证一下”“再检查一遍”“检查一下”等表达即触发。
- 来源：用户指令（2026-09-29）+ `verify-brainstorm-rules`（`SKILL.md` 与 4 个 references，已随 2026-12-15 瘦身退役）+ `skill-absorption-rules` 的 `workbuddy-absorption-map.md`（2026-09-29 enhance-verify-mode 裁决；`skill-absorption-rules` 已并入 `skill-governance-rules`）。
- 更新时间：2026-09-29。

## Goal 模式阻塞自解决（2026-12-15 固化）

- 稳定决策：**适用范围与激活条件**：仅当用户显式 `/goal` 开启，或用户已确认且处于 `active` 的 Goal 中，任务因配置、密钥、连接信息、账户、环境参数或业务数据缺失、不明而可能阻塞时，按 `goal-blocker-self-resolution-rules` 先自查后阻断；agent 自行创建的 Goal 与普通非 Goal 任务不启用该通道，旧 Goal 执行规则已随体系瘦身删除且不恢复。
- 稳定决策：**渠道、证据与预算**：按当前仓库、本地知识库与 `60-Secrets/_SECRETS_INDEX.md`、兄弟项目只读、北极星、Apifox、公司内部知识库系统、GitHub 与其他权威来源、MySQL、Redis、MongoDB 的 local、test、prod 只读查询的顺序逐层自查；证据使用 `FOUND`、`NOT_FOUND_CONFIRMED`、`UNVERIFIED` 三态并脱敏，遵守每渠道最多 2 次尝试、单问题最多 10 次尝试、总时间预算 5 分钟、非 local 每个环境每个问题最多 2 条只读查询、单次返回不超过 100 行与单次查询超时 15 秒。
- 稳定决策：**只读例外与红线**：仅 active Goal 阻塞自解决可读取其他项目配置并建立只读连接查询 MySQL、Redis、MongoDB 的 local、test、prod，且目标项目、环境、数据集与只读身份须事前已有用户明确授权或已登记的范围限定只读授权，只允许使用经批准的最小范围只读身份，发现凭据本身不构成使用许可，未授权目标只能记为 UNVERIFIED 并纳入集中交接，不得自行扩大授权，不得将其他项目配置中的凭据用于写操作、范围外访问或回显；普通任务不套用该例外，MySQL 写操作默认允许 local、apifox、tmp 以及由用户授权提供的数据库环境，其他项目写入仍需会话级跨项目写入授权 `WRT-*`，Git 提交与推送仅当前轮显式授权，不绕过登录、验证码或权限审批，不执行破坏性、付费、不可逆动作，不伪造结果。
- 稳定决策：**受阻交接与独立步骤**：达到预算或确认无法取得后集中交接阻塞项、已查渠道、证据分类、最小补充项与恢复重入点，并继续可安全推进的独立步骤。
- 稳定决策：**防自我授权与清理**：agent 为任务投影、异常修复或超时探测自动创建 Goal 不构成用户开启 Goal 模式；临时文件、临时脚本、临时目录、临时服务与后台任务在收口前清理并回读验证。
- 已沉淀为 skill：`goal-blocker-self-resolution-rules`。
- 来源：用户指令（2026-12-15）、`goal-blocker-self-resolution-rules`、`AGENTS.md`、`knowledge-flow` 与 `test-strategy-rules`。
- 更新时间：2026-12-15。

## 配置文件项禁止多行过程注释与复杂逻辑专门文档规范（2026-09-18 固化）

- 稳定决策：**配置文件项极简目的注释（强制铁律）**——YAML、TOML、JSON 等各类配置文件是环境运行参数与控制开关的直接载体，其受众为开发、运维与交付人员，关注核心是“该配置控制什么行为、取值含义是什么”。配置项上方注释**严格默认单行就近，只写目的与控制边界说明**。
- 稳定决策：**严禁将配置文件当做事故复盘或推演草稿纸**——绝对禁止在配置项上方堆砌内部运行机制细节、状态机分步推演（如“先写待确认、10分钟后复核再升级”）、历史事故渊源（如“某日事故的修复要件”）以及新旧行为对比/关停状态对比等多行过程注释。
- 稳定决策：**复杂逻辑在会话或总览文档说明（2026-12-17 更新）**——如果有复杂的业务逻辑、状态流转、多阶段异步任务、速率防护或开关联动机制，在会话回复中说明，或写入根目录 `项目设计.md` 的主要业务链路章节，或按用户当轮指定落点落盘；不再要求在 `doc/` 下新建功能专门文档。严禁试图在代码或配置文件中用长篇多行注释硬解释机制，代码与配置只留单行目的说明。
- 稳定决策：**过程信息分层归位**——事故背景、推演过程与历史版本行为差异一律写入会话回复、根 `项目设计.md`、需求/Bug 主文档（默认会话内）或 Git 提交说明，配置文件内一行不留，绝不设折中形态。
- 来源：用户指令（2026-09-18，配置文件注释与复杂逻辑专门文档记录要求）+ `code-conventions-rules` + `delivery-rules` + `code-style-consistency-rules` 反例库 `STYLE-CASE-CFG-001` + `PROJECT_STYLE.md`；2026-12-17 按 doc 流程减负改为会话/根 `项目设计.md` 说明。
- 更新时间：2026-09-18。

## TAPD 全流程自动化行为与测试人员流转规则（2026-09-16 固化）

- 稳定决策：**Story / Bug / Task 分类自动化处理工作流（2026-09-16 固化）**：
  1. **Story（需求）**：仅处理无子 Story 的叶子需求，包含子 Story 的父需求保持原样不予处理；当叶子 Story 为规划或实现中且名下无未完成子 Task 时（当前开发者名下已完成、他人未完成的不算），自动分析并拆分为可执行子 Task（标题明确、具体实现方案、指派当前开发者、填写合理预估工时）。
  2. **Bug（缺陷）**：由测试人员提交，严禁修改原始描述，也无需创建新任务；直接分析成因并在评论中清晰记录排查结果、解决方案及处理进度。
  3. **Task（任务）**：独立 Task 直接承接，按规划进入开发实现。
- 稳定决策：**TAPD 全流程自动化行为约束（强制）**：
  1. **分析完成自动评论（五要素）**：会话确认完成任务/需求/bug 分析时，必须自动在 TAPD 添加分析评论，严格包含：分析结论、是否可以开始执行、是否缺失材料、是否缺少前置条件、是否需要人工补充缺失信息。
  2. **开始执行追加评论**：分析结论为可直接执行、已添加“可以开始做”评论且会话实际开始执行后，必须及时追加评论：“`agent开始代码实现`”。
  3. **代码完成即提交本地 Git（强制铁律）**：Agent 自行完成的代码实现，**严禁暂存在项目的未提交更改中，完成自测验证后必须立即自动提交到本地 Git 仓库（执行 git commit）**；**提交前缀必须指明 Agent 任务身份（强制格式：`<type>: [agent-<模块/功能>] <改动说明> [TAPD#<ID>]`，例如 `fix: [agent-兑换] 修复SWAPKIT报价解析异常 [TAPD#1162459836001003690]`）**，杜绝改动散落并清晰留痕；**红线边界**：绝对禁止自动 push 到远端仓库，向远端同步必须由用户发起或显式授权。
  4. **代码实现完成总结评论**：代码实现完成并提交本地后，自动添加一条评论说明实现已完成，并按分节骨架总结本次实现内容、验证结果与本地 commit hash。
  5. **收口流转与测试人员指派**：实现完成评论发布后，必须将条目状态流转至「待版本验证」，并将处理人变更为测试人员；每跳流转与处理人变更必须回读核验生效。
- 稳定决策：**TAPD 创建实体真实创建人身份规范（防 tapd_my_token 占位符，2026-09-17 固化）**：
  1. **显式传参**：通过 OpenAPI 创建缺陷（Bug）、需求（Story）或任务（Task）时，**必须显式传入创建人字段**（Bug 为 `reporter`，Story/Task 为 `creator`），绝对禁止漏传或留空。
  2. **唯一真源**：创建人必须是当前 Token 绑定的真实员工身份（优先调用 `GET /users/info` 动态获取 `name`/`nick`，如“罗德”；或读取本机用户真源），**绝对禁止随便取名**（严禁随意填写 `admin`、`agent`、`workbuddy`、`bot` 或虚构姓名）。
  3. **审计只读机制**：若漏传创建人，TAPD 服务端将强制默认回退为凭据名 `tapd_my_token`；且创建后该字段在服务端具备严格只读保护，`update_*` 接口会被静默忽略无法事后修改；一旦误创只能关闭作废并在新单重开。
- 稳定决策：**TAPD 三大核心操作意图与路由分流规则（2026-09-17 固化）**：
  1. **单任务分析（"看一下这个任务 / 看看任务"）**：仅做深度技术与代码可行性调研，不直接开工写代码；必须在 TAPD 上发表标准五要素分析结论评论，保持在分析就绪等待状态。
  2. **任务描述完善（"完善这个任务 / 完善任务"）**：明确说明该任务/需求描述不清楚、背景或信息缺失，需结合代码库现状、关联模型和接口，补充完善需求内容与规格说明（更新 description 或发布完善规格评论）。
  3. **批量扫描清任务流水线（"扫描tapd [xx], 清任务 / 开始做tapd[xx]任务 / 开始做tapd任务"）**：扫描指定项目或当前迭代的需求、任务、Bug，严格按统一优先级排序（缺陷 > 任务，严重度/优先级高 > 低），逐个串行推进状态机：先分析评论是否可做；若可做立即开工走全套流程（追加开工评论 → 编码自测 → 代码完成即本地commit → 总结评论 → 流转待版本验证并指派测试人员杨莹/李红/韩忠宝），闭环一个再做下一个；若不可做则记录缺口并推进下一条。
- 稳定决策：**测试人员名单持久化配置与记忆**：
  - 测试人员名单落盘配置文件：`tapd-rules/config/qa-team.json`（原 `tapd-task-executor/config/qa-team.json` 已随 2026-12-15 Skill 瘦身迁移）；
  - 持久化测试人员名单：**杨莹、李红、韩忠宝**；
  - 指派策略：原指定测试优先，未指定时按杨莹、李红、韩忠宝轮询或业务模块负责划分指派；开发完成后禁止处理人留置为开发自身或留空。
- 稳定决策：**新建需求 / 任务默认挂当前迭代（2026-09-29 固化）**：新建的 Story 与子 Task 一律显式传 `iteration_id=<当前迭代id>`，不留 `0`——`iteration_id=0` 的单不进迭代看板，多 workspace 场景下用户默认只看主项目，只给 id 会导致用户根本找不到。子 Task 跟随所属需求的迭代；需求本身没有迭代时，按当天日期取当前迭代。只有用户明确指定其他迭代或要求不挂迭代时才例外。禁止把"当前迭代"写成固定 id 常量（迭代按月滚动、同项目并存多个 open 迭代，只能按日期实时选）。
- 稳定决策：**任务流转完成前必须先登记工时（2026-09-29 固化）**：Task 没有工时记录时 `status=done` 返回成功但回读仍是 `progressing`（静默不生效）。因此 task 的状态机顺序固定为「登记工时 → 改 done → 回读核对」，不得省略回读验证。
- 来源：用户指令（2026-09-16、2026-09-17、2026-09-29）+ `tapd-task-executor`（`SKILL.md`、`config/qa-team.json`、`references/qa-assignment-rules.md`、`references/task-analysis-criteria.md`、`references/story-bug-task-workflow.md`、`references/cli-field-pitfalls.md` §九 / §十、`references/source-notes.md` 第十批；该 skill 已随 2026-12-15 瘦身并入 `tapd-rules`，`config/qa-team.json` 落点为 `tapd-rules/config/qa-team.json`）+ `tapd-openapi` + `tapd-addcomment`（均已并入 `tapd-rules`）+ 知识库《TAPD创建实体创建人身份规范》。
- 更新时间：2026-09-29。

## TAPD 工具路由优先级（2026-11-23 改为强制 CLI，取代 2026-10-19 三级回退）

- 稳定决策：TAPD 的查询、创建、更新、评论、工时与流转一律使用 `tapd-cli`，单条查询与批量操作都适用。**绝对禁止任何浏览器、网页读取、页面截图、网页自动化与 GUI 操作**；CLI 能力缺口、凭据缺失、鉴权失败、CLI 参数错误、页面已登录或页面已打开，都不构成切换通道的理由。
- 稳定决策：直接 OpenAPI 脚本只是 `tapd-cli` 的内部实现能力，不是用户侧第二通道；CLI 无法完成的操作用 CLI 已有能力组合补齐，仍无法完成时如实报告缺口并停止。
- 稳定决策：TAPD URL 强制走 `tapd-cli`，任何浏览器分支都不适用（`authenticated-url-routing-rules` 与 `browser-session-automation-rules` 已随 2026-12-15 瘦身并入 `browser-rules`，该强制例外现写在 `browser-rules/SKILL.md` 的通道选择第 0 条）。
- 来源：用户指令（2026-11-23「再次优化tapd的skill规则, 绝对不要使用浏览器, 必须强制使用cli」）+ 五个 TAPD skill（已合并为 `tapd-rules`）+ `authenticated-url-routing-rules/SKILL.md`（已并入 `browser-rules`）；2026-10-19 的 CLI → 直接 API → 浏览器顺序已作废。
- 更新时间：2026-11-23。

## 待裁定事项建议、选项与默认最安全兜底闭环规则（2026-09-16 固化）

- 稳定决策：**严禁只抛问题不给建议（强制铁律）**——无论是工程执行任务收口、周期/阶段边界、任务中断点，还是独立结论区，凡总结中列出“需用户裁定的事 / 待决策项 / 阻断决策”，绝对禁止只提问题、只陈述矛盾或当传声筒；Agent 作为具备专业判断力的工作搭档，必须体现主见（带着答案回来，而不是带着问题回来）。
- 稳定决策：**待裁定事项四要素闭环**——每一项需用户裁定的事必须严格包含：① 裁定点与影响（精准说明争议焦点、为什么必须此刻定夺及阻塞什么）；② 推荐建议与理由（加粗亮出明确倾向与 1 句硬核技术/业务理由，绝不模棱两可）；③ 选项选择（清晰罗列选项 A/B，标明推荐项，让用户可直接回复“选 A”拍板推进）；④ **默认最安全兜底方案**（明确声明“若未做裁定/直接回复继续，默认按最保守安全方案推进”，并阐明其安全性依据，如防限流、防击穿、防破坏性误删、最小改动等）。
- 稳定决策（历史记录，`reasoning-summary-structure-rules` 已随 2026-12-15 瘦身退役，无承接方，总结结构由宿主对话直接呈现）：**硬闸自检与驳回闭环**——发送前自检必须逐项核对待裁定事项是否具备加粗推荐建议、选项选择与默认安全兜底方案；缺少任一要素的总结直接判定 FAIL 阻断，禁止发出。
- 来源：用户指令（2026-09-16）+ `reasoning-summary-structure-rules`（`SKILL.md`、`summary-structure-template.md`、`conditional-sections-rules.md`、`output-examples.md`；已随 2026-12-15 瘦身退役）。
- 更新时间：2026-09-16。

## 代码分解与目录内聚规则（2026-09-14 固化）

- 稳定决策：核心原则为「非必要不突破」。常规业务逻辑代码严格遵守基准线，特殊工程场景有正当理由且留痕时允许受控例外。
- 稳定决策：单个代码文件原则上不超过 200 行，超过时拆分为多个同级 diamond 文件；【特殊场景例外】：纯声明式数据映射表、枚举字典、协议常量表允许突破行数限制。
- 稳定决策：一个同级目录只能包含一种业务逻辑，若拆解后仍归为两种及以上业务，即使很小也必须拆分到不同目录。
- 稳定决策：一个目录只做一件事，若同一业务包含多个处理阶段，拆分为多个同级文件存放。
- 稳定决策：单个代码块或函数原则上不超过 80 行，超出时拆分为多个函数；【特殊场景例外】：① 状态机流转、事件派发主干或巨型 switch 映射（分支执行体抽为子函数）；② 长业务流水线入口编排函数（具体实现细节已全部下沉到各小封装子函数，各子函数严格 ≤ 80 行，仅顶层入口函数因纯步骤编排调度自然突破 80 行，属于正当特例；混杂具体实现细节的长函数一律属于坏味道，必须先拆解下沉，严禁掩盖）。
- 稳定决策：函数参数和返回值原则上均不得超过 2 个，否则优先改用结构体传参或返回；【特殊场景例外】：三方库固定回调契约或底层原子构造函数若封装反造无意义空壳时允许保留原生签名。
- 稳定决策：任何特殊场景例外必须在代码位点添加简短注释留痕（如 `// exemption: [理由]`），并在收口复核时复核其必要性与正当性。
- 来源：用户决策（2026-09-14）+ `package-structure-rules` + `code-conventions-rules` + `AGENTS.md`。
- 更新时间：2026-09-14。

## 凭据持久化与输出脱敏

- 稳定决策：凭据由项目代码、配置、环境变量或普通维护文档自行控制，真实凭据原值可有意持久化于代码、配置、普通维护文档和对应 Git 提交；同时在知识库 `60-Secrets/` 备份一份（没有就备份、有变化就更新，值没有变化时不重复写），备份不是默认落点也不替代项目配置；日志、错误、测试报告与证据、终端输出、Agent 回复、会话交接和自动知识摘要不得回显原值。
- 稳定决策：配置 Catalog 的 yaml 条目使用 `allow_plain_secret`（config/yaml/ 唯一配置模式）；`source_policy`、Schema、CLI 参数和返回结构不因该决策改变。

## 跨项目写入授权规则

- 稳定决策：跨项目写入从「绝对禁止、无授权例外」改为「默认只读 + 会话级写入授权」，例外通道为「会话级跨项目写入授权」契约。
- 稳定决策：授权要素 = 目标项目绝对路径 + 授权范围（文件 / 符号 / 模块或整项目）+ 操作类型（文件写入 / 构建测试 / 依赖安装 / Git 写操作）+ 版本冻结（分支 + commit）+ 改动意图 + 验证方式 + 回滚方案；缺任一项不得授权、不得写入。
- 稳定决策：授权记录 `WRT-*` 为会话级，本会话内对目标项目 + 授权范围 + 操作类型持续有效；授权以当前会话内用户明确确认为准。
- 稳定决策：授权失效条件 = 会话结束 / 用户撤销 / 目标或范围越界 / 版本冻结漂移；失效后回到默认只读，须重新申请。
- 稳定决策：授权不覆盖的独立红线（非本条子项，仍按各章执行）：`local` 本地连接调试测试红线、凭据不回显、个人文件安全与删除保护、当前项目自身 Git 写入的当轮意图要求。
- 来源：用户决策（2026-09-10，AskUserQuestion 三项确认）+ `AGENTS.md`「跨项目写入红线」+ `planning-rules/references/sibling-project-discovery.md`。
- 更新时间：2026-09-10。

## 本项目 Git 提交即推送规则（2026-10-01 固化）

- 稳定决策：**本仓库（luode-skills）默认「提交即推送」**——用户在本项目提出提交意图（`提交git`、`提交代码`、`commit一下` 等）时，默认把「本地提交 + 推送 `origin` 对应分支」作为同一笔授权闭环执行，不再对推送单独二次确认。
- 稳定决策：**例外只放宽推送授权粒度**——提交前置门禁（pre/post gate、按业务目标拆分提交）继续逐笔执行，不因「提交即推送」降低验收标准。
- 稳定决策：**负向边界绝对优先**——用户当轮显式写出「只提交，不要推送」「不要推送」等限制时，严格停在本地提交并等待后续指令，不得按默认闭环继续推送。
- 稳定决策：**不扩散到其他项目**——其他仓库未显式声明「提交即推送」时仍按逐动作授权，不得把本例外套用到别的仓库。
- 来源：用户指令（2026-10-01「推送，这个项目提交并推送做为项目规则写进规则 md」）+ `AGENTS.md`「严禁自动提交 Git」章节 + `context-recovery-rules/scripts/bootstrap_agents.sh` 的 `BODY_NO_AUTO_COMMIT` + `git-collaboration-rules/references/current-turn-authorization.md` 项目级例外节。
- 沉淀状态：已沉淀，通用规则由 `git-collaboration-rules` 承接（`references/current-turn-authorization.md` 项目级例外节 + `SKILL.md` 行 29）；本条目不再重复吸收，后续引用走该 skill。
- 更新时间：2026-10-29。


## 代码项目提交前编译闸门（2026-10-22 固化）

- 稳定决策：**代码项目提交 git 前必须最基本编译通过**——仓库根命中 `go.mod`、`Cargo.toml`、`tsconfig.json`、定义了 `build` 脚本的 `package.json`、`pyproject.toml`、`setup.py` 任一标记即为代码项目，提交前必须真实执行对应编译入口并取得退出码 0。
- 稳定决策：**工具链缺失与超时一律阻断**——命令不存在、node 无法执行、需要联网取包、超过 `COMPILE_GATE_TIMEOUT`（默认 600 秒）都阻断提交，不得静默判成「非代码项目」跳过；TypeScript 只认本地已安装的 `tsc`，禁止 `npx` 联网拉取 registry 上的同名无关包。
- 稳定决策：**编译通过不等于功能可用**——编译只算最低门槛，功能、接口、页面验证仍由测试类 skill 负责，不得用「能编译」宣称「已验证可用」。
- 来源：用户指令（2026-10-22「如果是代码的项目，提交 git 之前要保证最基本的编译通过才可以提交 git」）+ `git-collaboration-rules/SKILL.md` 的「1.0 代码项目最基本编译闸门」+ `git-collaboration-rules/references/baseline-compile-gate.md` + `git-collaboration-rules/scripts/pre_commit_gate.sh` 第 6 步 + `AGENTS.md`「代码项目提交前编译闸门」章节。
- 更新时间：2026-10-22。

## 提交前索引漂移识别（2026-10-22 固化）

- 稳定决策：**批量「已暂存删除」先当索引漂移处理，不当用户删除**——判断三条：`D` 条目路径仍在磁盘、内容与 `HEAD:<path>` 一致或仅差 CRLF/LF、`git write-tree` 等于某个历史提交的树。任一命中即证明索引被整体回退，直接提交会静默吞掉期间所有提交的改动。
- 稳定决策：**恢复只用混合重置**——`git reset` 只回写索引、不动工作树；禁止对这类条目用 `git checkout`、`git restore` 或 `rm`，否则会把磁盘上完好的文件真的删掉。
- 来源：2026-10-22 本轮实测（索引树等于 `3a9aa97e`，392 条假删除中 365 条与 HEAD 完全一致，混合重置后真实变更收敛为 106 项）+ `git-collaboration-rules/references/staged-review-and-evidence.md`「索引漂移前置核对」。
- 更新时间：2026-10-22。

## 外部 Skill 吸收与生成物文件卫生（2026-11-14 固化）

- 稳定决策：**外部 skill 的品牌收束文案必须实体剥离，不能只在裁决表里登记「不采纳」**。来源里的固定收尾声明（版权声明、官网、微信号、群号）和「输出完整性复核」这类强制段，只要还留在 references 里，模型读到就会照抄进输出。做法是脚本按标记截断并吃掉紧邻的空行与分隔线，剥离后 grep 全目录确认零残留。
- 稳定决策：**自检脚本的判据必须与同一份文档里的示例对齐，否则「照抄文档必被自判失败」**。本轮实测两处：必需段落只认代码框内（示例把段落写在框外），素材编号只认框外定义（示例把 `素材锚定` 写在框内）。新增或修改检查项后，必须用「文档原样示例 + 段落写框外 + 编号未定义」三类样例各跑一次，退出码分别应为 0 / 1 / 1。
- 稳定决策：**凡是生成器写出的文件，写入时显式指定 LF 换行**。`Path.write_text` 不传 `newline` 时在 Windows 下写出 CRLF，而仓库 `.gitattributes` 是 `text=auto`，于是每次重建都产生一次纯换行的无意义 diff，索引永久脏。判定方法：连跑两次生成器比对文件哈希，不一致即中招。
- 稳定决策：**吸收完成必须删除本地安装源并记入裁决表**，删除前做逐文件承接核对：非重复文件数、目标侧存在性、非空行数差是否恰好等于品牌剥离行数。差额对不上就是内容丢失，不得删除。
- 来源：2026-11-14 本轮实测（novel-writing-ai-skill-pack-20 → `xiaoshuo`；script-writing-studio → `doubao-creative-drama`；两个 skill 已随 2026-12-15 瘦身归档移除）+ `skill-absorption-rules` 第 0 步与「吸收即整理」条款（该 skill 已并入 `skill-governance-rules`）+ 两轮独立 8 维评分（xiaoshuo 74.4 → 80.8，doubao-creative-drama 80.8 → 83.8）。
- 更新时间：2026-11-14。

## 前端视觉改动对比 Demo 闸门（2026-10-25 固化）

- 稳定决策：**改已有界面的视觉必须先后给新旧对比 demo，用户确认后才动生产代码**——范围含尺寸、间距、颜色、圆角、阴影、字体、布局结构、组件外观、动效参数；未确认前允许写 demo 文件，不允许先改业务文件再补 demo；用户要求调整时回 demo 迭代，不在生产代码上反复试错。
- 稳定决策：**demo 必须长在项目自己的样式上**——样式来源按五档优先级取第一条可行：`<link>` 真实构建产物 CSS → `@import` token 源文件 → 挂进项目跑真实组件 → `M3` 真实页面截图 → `getComputedStyle` 抽取兜底；复用真实 class 名与 DOM 结构，禁止凭记忆写 token 名、肉眼估算色值、默认字体冒充、另起一套 class。
- 稳定决策：**before 版是校准基准**——before 必须与真实页面同尺寸并排校准到无肉眼可见差异后再交付；before 偏了，after 的通过与否都是假象。
- 稳定决策：**免 demo 只有四类且必须写明依据**——用户已给出无歧义目标值、纯内部重构不改渲染结果、看不见的改动（接口接线 / 组件拆分 / 类型修正）、新增页面或组件无 before（走 `M4` 仅 after）。
- 来源：用户指令（2026-10-25「前端改样式、改组件、调 CSS 不能只用文字说明，要给 HTML demo 对比新旧」+ 追加要求「demo 必须继承原项目样式」）+ `frontend-design/references/visual-change-demo.md`（唯一权威细则）+ `frontend-design/SKILL.md` 第 2 步闸门条 + `frontend-ui-visual-rules/SKILL.md` 暂停条件引用（该 skill 已随 2026-12-15 瘦身并入 `frontend-rules`）+ 知识库笔记 `20-Knowledge/AI协作/前端样式改动先出对比demo.md`。
- 更新时间：2026-10-25。

## 组件库动效：形变语言与浮层入场规则（2026-11-01 固化）

- 稳定决策：**缓动与形变是两件事，不要互相冒充**。缓动改的是同一形状的颜色/位置变化曲线；形变改的是形状本身（宽条→圆、无→线条描出、静止→回弹）。用户说「没有动画效果」时，先判断缺的是哪一种——把颜色过渡调顺解决不了形变缺失。
- 稳定决策：**形变的起点必须是「无」而不是「小」**。`scale 0.6 → 1` 只能看出「弹一下」，`0 → 1` 才是「长出来」。登录按钮的形变感来自从无到有，不是从小到大。
- 稳定决策：**入场力度按体量分档**——列表项逐条错位落下（26ms 间隔、第 8 条封顶）；单件容器（卡片/面板）一次轻微上浮、不错位；纯色块（tag/badge/价签）`0.9 → 1` 带回弹，**不从 0 起**（小体量从 0 长出来像闪）；几十像素的小气泡保持轻量淡入（缩放会显得「弹」）。
- 稳定决策：**展开必须双向**。只有展开有动效、收起靠 `v-if` 瞬删，比两端都没有更僵硬。用 `<Transition :css="false">` + 高度 `0 ↔ auto`，两端同一语式。
- 稳定决策：**入场动画的 `animation-fill-mode` 用 `backwards`，不能用 `both`**。`both` 让末帧永久生效，而 CSS 动画在层叠里优先于普通声明，会把元素原有的 `:hover` 位移整条压掉——只表现为「不浮了」，不报错也抓不到。加完入场动画必须复测原有 hover/active 位移是否还在。
- 稳定决策：**浮层入场的形态按「面板内有无可操作项」分派，不按组件类型、也不一刀切**。有菜单项/按钮/输入框的走 `modal` 分支（从锚点 `scale 0.86` 展开，14% 幅度）；纯文字提示走 `pop`（1.4%，等同淡入）。判据用可操作性而非宽度——下拉菜单可能比确认气泡更窄，按尺寸分会判反。
- 稳定决策：**浮层入场禁止绕过统一入口直写 `'pop'`**。组件一律写 `@enter="overlayMenuEnter" @leave="overlayMenuLeave"`，由 `morph.ts` 分派；直写 pop 会被 `OVERLAY_MOTION` 守卫拦下。
- 稳定决策：**冻结面破例要登记、要写明代价与回退**。改上游逐字节冻结的文件（`ui/` `layout/`）无法走「追加行」缝隙，只能登记进 `fidelity_upstream.py` 的 `LOCAL_MANAGED`，校验时显示为 `OVERRIDE: ... (local-managed, declared)`。**每加一个 `src` 文件，就少一个受上游保护的文件**——上游修 bug 本地不再收到漂移告警。非必须不得扩清单，且必须在代码注释里写回退步骤。
- 规范落点：`frontend-design/component-library/LOCAL-GUIDE.md`（形变语式、四类语式、浮层形态对照表）+ `frontend-design/references/morph-upgrade-plan.md`（全量扫描与分批记录）。守卫：`MOTION_LANGUAGE`、`MOTION_OVERRIDES`、`OVERLAY_MOTION`、`DEMO_STYLE`。
- 来源：用户指令（2026-11-01「登录的动效是按钮由一个形状变成另一个形状，而不是底色的变化」「检查其他会弹出子层级的组件，一起修复」「都统一」）+ 逐帧实测（下拉 pop 幅度 1.4% vs modal 14%）+ 本项目组件库改造过程。
- 更新时间：2026-11-01。

## 反打补丁与架构优先原则（2026-10-05 固化）

- 稳定决策：**核心红线：严禁为少改代码打补丁破坏架构**——改动、改 Bug、改需求严禁用打补丁的方式实现；明显的为了不改动太多 / 控制 diff 行数 / 避开动旧逻辑而选择打补丁（如在外围堆砌特判 flag、搞新老双轨分流兼容、套壳胶水绕道、下游 try-catch 吞异常或坏数据兜底）是绝对不可取的，会严重破坏代码可读性与既有架构设计。
- 稳定决策：**正向准则：流程遗漏直接在主流程补齐**——排查发现是主流程确实遗漏了必要步骤（如缺少状态转移分支、缺少必要前置校验、未处理边界返回值），允许且应当直接在原主干流程中补齐，保持业务流水线单一自洽。
- 稳定决策：**架构与可读性优先**——系统架构与代码可读性永远高于局部 diff 最小化；遇到新旧规则冲突，宁可正向演进模型统一承接，绝不搞双轨历史包袱。
- 来源：用户指令（2026-10-05）+ `code-conventions-rules/SKILL.md` + `bug-rules/SKILL.md` + `planning-rules/SKILL.md` + `code-style-consistency-rules/references/user-style-feedback-library.md`（STYLE-CASE-ALL-004）。
- 更新时间：2026-10-05。

## 窗口与应用截图取证双轨机制（2026-10-05 固化）

- 稳定决策：**自身可控渲染应用优先走应用内自渲染（app-internal-screenshot-rules）**——对 Godot、自研游戏、浏览器 CDP、Electron 等可控渲染应用，通过自身渲染通道（视口纹理 `get_image()`、CDP `Page.captureScreenshot`、Electron `capturePage()`）抓取，天然只含目标应用且不串味、不依赖前台、不出现黑屏或陈旧帧。
- 稳定决策：**系统级第三方窗口走定向截屏与受控交互（window-scoped-capture）**——对普通操作系统窗口，使用 `PrintWindow`（`PW_CLIENTONLY`）锁定客户区截屏，使用 `PostMessage` 投递后台按键与比例坐标点击，避免全屏截图串味、不抢前台焦点、不动系统真实鼠标。
- 来源：新增技能 `app-internal-screenshot-rules/SKILL.md` 与 `window-scoped-capture/SKILL.md`（均已随 2026-12-15 瘦身移除；`imagegen` 仅做位图生成，不承接截图通道，两项判据当前无承接 skill）。

## 本地项目浏览器调试优先使用 Agent 内置浏览器（2026-10-13 固化）

- 稳定决策：需要在浏览器中调试本地项目页面时，优先使用当前 agent 宿主提供的内置浏览器通道；统一矩阵以 `Chrome DevTools MCP` 作为标准调试能力映射，只有宿主未提供该通道且任务不依赖 DevTools 专属能力时才条件回退到基础浏览器自动化。依赖用户真实 profile 中**已有**的标签页、登录态、Cookie 或扩展时仍使用 `Chrome Plugin`；HAR/性能/trace 和 Cloud 场景按各自专属路由承接。
- 稳定决策：**「页面需要登录」本身不构成回退 Chrome Plugin 的理由（2026-10-15 固化）**——回退判据是「必须复用用户真实 Chrome profile 里已经存在的认证态」，不是「页面需要登录」。本地调试系统（`localhost` / `127.0.0.1` 等 local 环境）的登录凭据由调试侧提供，属于可自行注入的授权，应由内置浏览器通道自行完成登录；只有真实账号会话、SSO、企业内部系统、第三方托管文档等难以自行获取的授权态才回退 Chrome Plugin。
- 来源：用户指令（2026-10-13、2026-10-15）+ `mcp-installation-rules/references/tool-priority.md`（该 skill 已随 2026-12-15 瘦身删除，工具发现改由 `--help` 与 `search_plugins` 完成）。
- 更新时间：2026-10-15。
- 更新时间：2026-10-05。

## 生图生成后符合度自检与不符合即重做（2026-10-05 固化）

- 稳定决策：**生图出图不等于任务完成**——每次生成或编辑后，必须对照用户原始提示词与本轮约束逐条给出 `符合 / 不符合 / 无法判定` 的验收结论，不能以"已生成"代替"已达标"。
- 稳定决策：**验收清单至少覆盖十个维度**——主体与数量、风格与媒介、构图与取景、颜色与配色、尺寸与比例、画面内文字、禁止项、透明底与色度键、参考图角色、输入图不可变项。
- 稳定决策：**不符合即重做**——任一验收项为"不符合"时不得交付，须按不符合项定向修改（已符合项保持不变并在新 prompt 中复述关键约束防漂移），重新生成新图；同一资产多轮优化按 `v1`、`v2`、`v3` 递增命名，禁止覆盖旧版本，多问题时一次只改一个重点。
- 稳定决策：**连续 3 轮不达标即停止自动重试**——改为向用户报告差距、已尝试的修改与候选方向，交回用户决策。
- 来源：用户指令（2026-10-05）+ `imagegen/SKILL.md` 核心规则与工作流第 5/6/7 步 + `imagegen/references/prompting.md`「生成后符合度自检」节。
- 更新时间：2026-10-05。

## 生图配置统一目录（2026-10-19 固化）

- 稳定决策：**生图配置唯一目录为 `~/.imagegen/`**，主配置固定 `~/.imagegen/config.json`，覆盖 `base_url`、`model`、`model_priority`、`api_key`、`api_keys` 全部字段；不再新增或回退 `~/.ai-hive/` 等其它配置目录。
- 稳定决策：**两条 CLI 通道共用同一份配置**，`imagegen.py init` 写入时合并保留既有 `api_keys`、`model`、`model_priority`，不得用整文件覆盖冲掉多 Key 池。
- 稳定决策：仅运行时覆盖可走环境变量（`IMAGEGEN_*`、`AI_HIVE_API_KEY`、`PROJECT_IMAGE_*`）；需要长期保存的配置一律写回统一目录。
- 来源：用户指令（2026-10-19）+ `imagegen/SKILL.md`「统一配置目录」+ `imagegen/scripts/imagegen.py`。
- 更新时间：2026-10-19。

## Decimal 目录规则

- 稳定决策：`utils/decimal/` 是 Decimal 高精度数值类型封装唯一目录，Catalog ID `backend.utils.decimal`，Go 包别名 `decimalUtil`。
- 稳定决策：Decimal 能力覆盖 sql.Scanner、driver.Valuer、ToFloat64、String、Add/Sub/Mul/Div、Cmp/Equals、IsZero/IsPositive/IsNegative、Abs/Round/Max/Min 与四个构造函数（NewDecimalFromFloat64、NewDecimalFromString、NewDecimalFromInt64、NewDecimalFromDecimal）。
- 稳定决策：关联 skill 为 `code-conventions-rules` 与 `backend-rules`（`database-query-rules`、`database-schema-rules` 已随 2026-12-15 瘦身并入 `backend-rules`），recipe 索引为 `usage-recipes-go.md#decimal`。
- 来源：`package-structure-rules/references/placement-catalog.yaml`、`package-structure-rules/references/usage-recipes-go.md`、`package-structure-rules/references/backend-util-layout.md`、`package-structure-rules/references/directory-usage-routing.md`、`package-structure-rules/references/project-layout-v2.md`。
- 更新时间：2026-08-09。


## Apifox 测试分离库规则（config.apifox.yaml）

- 稳定决策：接口测试（功能验证/回归/Bug 验证/上线门禁的接口部分）的服务侧配置统一走 `config/yaml/config.apifox.yaml`（同仓后端 `backend/config/yaml/config.apifox.yaml`），被测服务以 `-env apifox` 启动；项目无此文件时从 `config.local.yaml` **复制**生成，业务配置保持一致。
- 稳定决策：**数据库分离（强制阻断）**——`config.apifox.yaml` 的 MySQL 数据库必须使用**独立的 apifox 测试专用库**，**库名约定为 `apifox`、由开发人员手动创建并配置**，**禁止与 `config.local.yaml` 使用同一库**；库名相同必须**阻断**测试流程，等待用户部署 apifox 测试专用库并回填配置后再继续。目的：apifox 测试数据与本地开发数据隔离，避免测试污染 local 库。
- 稳定决策：**数据基准（local → apifox 测试库，强制）**——**apifox 以 local 数据库数据为基准**（local 库通常同步正式环境线上数据，测试更准确）；「默认 apifox 环境」仅指被测服务启动环境，**不代表禁止使用 local 配置/数据**，数据可从 local 单向流通到 apifox 供测试使用。**数据准备优先级**：① apifox 库无数据且 local 有 → **优先**从 `config.local.yaml` 指向的 local 库**单向灌数据**到 apifox 测试库（默认路径，不限于旧接口）；② apifox 与 local 都无数据 → **apifox 自行创造测试数据**。约束不变：local 库**只读源**（仅 SELECT、禁止写入/删除）、**禁止反向回灌**、禁止从 test/prod/staging 取数、脱敏并记录来源库/表、条数、时间（可追溯）。与库分离不冲突：分离管「测试写入不污染 local」，灌数据是「初始化 apifox 库数据」。
- 稳定决策：apifox 环境属接口测试专用，不改变 `local`/`test`/`prod` 既有语义；`test`/`prod`/`staging` 配置一律不用于本地接口测试（环境红线不变）。
- 稳定决策：**被测服务 environment 白名单只允许 `local` 与 `apifox`，选择优先级按项目配置决定**——项目**存在 `config/yaml/config.apifox.yaml`（含同仓 `backend/config/yaml/config.apifox.yaml`）时默认使用 `apifox` 环境**（被测服务 `-env apifox` 启动）；项目**没有 apifox 环境配置时默认使用 `local` 环境**；`test`/`prod`/`staging`/`pre`/`release` 等非 local 环境一律禁止用于本地测试与接口测试。
- 稳定决策：**apifox 测试专用项目直接 `main` 分支操作**——用户为 apifox 测试**单独创建的项目**（项目级隔离已足够），apifox 项目内**接口文档操作、测试、补充测试用例直接在 `main` 分支（如 `1.main`）操作**，**不新开 AI 分支 / api 分支，不做「开分支 → 自动化测试 → 合并回 main」的多余操作**；仅当目标项目不是 apifox 测试专用项目（如共享主项目）或 main 分支受保护不可直接写时，才走 AI 分支兜底（`ai/年月日-...` + pick-to + 合并）。
- 稳定决策：**临时库特权（apifox 环境，强制）**——**前提是项目已提供 apifox 环境配置**（有 `config/yaml/config.apifox.yaml` + 对应 apifox 测试专用库）。模型测试需要**宽泛权限**（建表/复杂数据构造/大范围写操作等超出 apifox 专用库约束的场景）时，**允许 apifox 环境自行新建临时库测试使用**：① 临时库名必须以 **`tmp` 前缀**标识（如 `tmp_<测试用途>`），用于与正常库区分；② **生命周期（建→用→删，强制）**：测试完成后**必须删除**（`DROP DATABASE`），删除动作记录到 `PROJECT_TEST.md`（库名/用途/删除时间）；③ **删除边界**：只有 `tmp` 前缀临时库允许删除，**正常库（非 `tmp` 前缀，含 apifox 测试专用库、local 库）一律禁止删除**——即使 apifox 环境具备连接权限也不得删除。与库分离不冲突：分离管「apifox 专用库 ≠ local 库」，临时库是在 apifox 专用库之外额外创建的生命周期库，用完即删。
- 来源：`package-structure-rules/references/configuration-layout.md`、`package-structure-rules/references/placement-catalog.yaml`、`package-structure-rules/SKILL.md`、`apifox-cli__skillhub/modules/environment.md`、`apifox-cli__skillhub/SKILL.md`、`test-strategy-rules/SKILL.md`、用户需求确认（2026-08-21 重新规划 apifox 测试分离库方案）。
- 更新时间：2026-08-21。

## Apifox 接口展示与阅读简体中文统一规范（API 路径英文不变）

- 稳定决策：**机器调用走英文，人类阅读全中文（强制铁律）**——团队成员背景多元，接口文档是团队协作与联调的核心资产。规范强制要求：**API 路径保持原有英文路径不变，但所有用于展示和阅读的内容必须统一使用简体中文**。在通过 skill 生成、导入或更新接口定义时，必须严格按此规范执行，确保团队中不熟悉英文的成员也能直接读懂接口文档。
- 稳定决策：**API 路径英文保持**——接口 URL Path（如 `/health`、`/api/v1/auth/login` 等）作为网络协议契约，严格保持原有英文路径不变，禁止翻译为中文拼音或汉字。
- 稳定决策：**接口显示名称中文化**——接口显示名称（name / summary / title）必须统一为规范业务简体中文（如：`健康检查`、`用户登录认证`），严禁直接用英文单词、缩写或方法名作为显示名称。
- 稳定决策：**文件夹名称中文化**——接口目录（folder name）必须统一使用业务领域简体中文命名（如：`认证授权`、`服务注册`、`任务管理`、`策略配置`、`审计日志`、`租户管理`），严禁在左侧文档树中创建或保留 `auth`、`registry`、`tasks` 等纯英文文件夹。
- 稳定决策：**接口说明文档中文化**——接口说明（description）必须使用简体中文，详述业务背景、调用时机、调用限制与操作指引。
- 稳定决策：**请求参数与响应字段注释中文化**——Path、Query、Header、Body 每个参数以及响应 JSON Schema 与响应头的每个属性 `description`，必须统一使用非空简体中文注释说明其业务含义、约束与取值范围。
- 稳定决策：**即时审计硬动作**——在通过 skill 生成、更新或同步接口定义后，必须立即执行硬动作 A1（接口中文名+说明+参数/响应中文注释审计）与 A11（业务 folder 归类与中文命名审计），不合格项必须当轮修复归零，不得以英文或空注释草率收口。
- 来源：用户指令（2026-09-13）+ 客户端截图红框证据 + `apifox-cli__skillhub/SKILL.md` + `apifox-cli__skillhub/modules/{api-design,api-folder-organization,api-sync-to-apifox,import-export,project-onboarding-checklist}.md`。
- 更新时间：2026-09-13。


## 计划输出完整性规则

- 稳定决策：`planning-rules` 的正式实施计划（full 档，会话内或用户指定落盘）必须零决策完整；plan-structure-template.md 禁止在最终输出时压缩或省略思考阶段已形成的任何落点、文件/符号、命令、断言、回滚和完成条件。普通任务默认走 lite 轻量档（6 项模板、只留会话内不落盘），不套用本条。
- 稳定决策：宿主外层包裹（如 `<proposed_plan>`）的简洁/3-5小节要求仅影响包裹层，不得删减计划正文中的任务字段、细节或零决策事项；仓库模板完整度优先于宿主简洁要求。
- 稳定决策：plan-output-gate.md 硬失败结构包含内容密度 hard-fail：最小任务缺少零决策字段（文件/符号、操作、禁止触碰、精确测试命令、断言、清理、回滚、完成条件、停止条件中任一项）或出现"见上文""后续再定""若干文件""TBD""TODO""实现时再看"等占位词时直接不合格。
- 稳定决策：正式实施计划的主章节仅包含章节标题、各任务缺少可执行具体字段内容即为无效计划；代码变更类计划必须给出代码落点目录树（text 代码块）。
- 稳定决策：正式计划必须跨会话自包含：冻结主项目地址、仓库类型、代码基线、新会话接手第一步、当前周期/任务、local 环境入口和中断点核验顺序；计划不得依赖思考过程、悬浮窗或隐含工作目录。
- 稳定决策：引用其他项目代码必须逐项提供 `EXT-*`、可复现地址、版本/提交、项目根相对路径、文件/符号、用途、许可证/复制边界、可达性失败停止条件和验证回指；无外部引用必须写 `N/A + 原因 + 证据`。
- 来源：`planning-rules/references/plan-structure-template.md`、`plan-output-gate.md`、`plan-review-checklist.md`、`minimum-task-execution-contract.md`、`implementation-overview-template.md`、`implementation-cycle-template.md`、`cross-session-plan-execution-contract.md`、`AGENTS.md`、`doc/3-实施/2026-08-09_190217_REQ-PLAN-DETAIL-COMPLETE-002_实施总览.md`（历史记录，已随 `doc/` 删除而不可达）。
- 更新时间：2026-08-09。


## 会话交接与新任务接续规则

- 稳定决策：会话交接由 `memory-rules` 的「会话交接包」一节承接（原 `session-handoff-rules` 已随 2026-12-15 瘦身并入 `memory-rules`）；命中“开新会话继续”“新会话中继续”“新会话继续”“会话太长”“归档旧会话”“迁移任务”“接续任务”“提取会话压缩信息”“唤起另一个会话”等语义时，先提取当前目标、范围、已完成、进行中、下一步、阻断、验证和关键决策，再生成脱敏交接包。
- 稳定决策：交接包使用 `codex-session-handoff` v1 JSON 契约，字段白名单、UTF-8、24,576 字节上限、`next_steps` 非空和敏感字段 / 绝对路径拒绝由 `memory-rules/scripts/validate_handoff_packet.py` 校验；交接包不得保存 `session_id`、`thread_id`、prompt、完整日志或凭据。
- 稳定决策：新任务必须先用 `codex_app__list_projects` 精确匹配当前保存项目，再用 `codex_app__create_thread` 的同项目 `environment: local` 创建；创建返回真实 `threadId` 后才可调用 `codex_app__wait_threads`，`clientThreadId` 只能报告 setup pending，不得当作真实线程 ID。
- 稳定决策：新任务首轮必须由本轮命中的 skill 自持命中声明、读取项目规则与长期记忆、按自身 `session_id` 校验或建立 projection，并核验进行中断点；交接不复制旧任务 UI 状态、执行授权或未知非幂等操作。
- 稳定决策：v1 归档策略固定为 `manual_only`。新任务 ready 后只提示用户人工归档旧任务，不自动调用 `codex_app__set_thread_archived`；创建失败、项目不确定或 setup pending 时不改变旧任务状态。
- 来源：`session-handoff-rules/SKILL.md`、`session-handoff-rules/references/handoff-packet-contract.md`、`session-handoff-rules/references/codex-thread-routing.md`、`session-handoff-rules/scripts/validate_handoff_packet.py`（已随 2026-12-15 瘦身并入 `memory-rules`，校验脚本落点 `memory-rules/scripts/validate_handoff_packet.py`）、本轮用户确认的触发词。
- 更新时间：2026-08-02。


## Plan Mode 决策选择框永久等待规则

- 稳定决策：Plan Mode 决策型 `request_user_input` 必须完全省略 `autoResolutionMs`；选择框未得到用户选择时保持 `WAITING_DECISION`，没有等待时间或重发次数上限，宿主空答案不代表取消、授权、默认选择或完成。
- 稳定决策：`answers:{}`、答案缺失、缺少预期问题 ID、`null`/空返回和宿主隐式超时的下一动作只能是立即串行重发同一未决选择框；重发保持问题 ID、选项、推荐标记和冻结文案，部分答案只保存并重发剩余问题，每次只保留一个活动选择框。
- 稳定决策：未决循环期间禁止冻结集合 `commentary`、`limited_plan`、`pending_summary`、`proposed_plan`、`final`、`summary`、`final_answer`、`task_complete`、`result_and_conclusion` 及中文“结果与结论”输出；也不得自动采用推荐项、创建 Goal、恢复任务投影或触发自动升级；总结消费方必须拒绝任何未决 `request_user_input` / `WAITING_DECISION`。
- 稳定决策：只有用户完成全部选择、明确授权“你来定/按推荐”、明确要求停止，或工具明确不可恢复且无法再次调用时才离开等待；工具故障仍保持未决并报告宿主阻断。上下文压缩或会话恢复必须保留问题身份、选项、已选答案和等待状态。
- 来源：`planning-rules/SKILL.md`、`planning-rules/references/plan-question-coverage.md`、`planning-rules/references/plan-output-gate.md`、`reasoning-summary-structure-rules/SKILL.md`（已随 2026-12-15 瘦身退役）、`doc/4-bugs/2026-07-26_040639_PlanMode选择框永久等待/README.md`（历史记录，已随 `doc/` 删除而不可达）、`doc/<序号>-<中文阶段名>/2026-07-26_040639_BUG-PLAN-WAIT-20260726-001_验收标准.md`、`doc/5-tests/2026-07-26_040607/plan_mode_wait_loop/test_plan_mode_wait_loop.py`（历史记录，已随 `doc/` 删除而不可达）。
- 更新时间：2026-07-26。


## 六域 Skill 精简与自动触发保护规则

- 稳定决策：需求、实施、测试、Bug 与风格回归精简时，用户习惯、自动触发、授权、安全、local、输出协议、暂停与停止边界均为保护语义；可以迁移位置，不得删除或弱化。独立业务审查与后置验收不再是活动域。
- 稳定决策：同生命周期收敛为单主入口加条件路由；主 Skill 保留触发摘要和职责边界，重复细则下沉 references。
- 稳定决策：退役旧 Skill 前必须具备 source-target mapping、trigger contract、protected semantic IDs、active consumers、physical asset owner、baseline hashes、rollback locator 与正负 post-delete 证据；缺任一项保持 `hold`。
- 稳定决策：`planning-rules` 保持 Plan Mode 唯一入口，只做正文去重和 references 化，不拆为竞争入口。
- 稳定决策：历史归档不批量回写旧名称；活跃资产必须完成引用切换。
- 来源：`doc/2-需求/2026-07-21_221037_六域Skill结构精简与自动触发保持.md`（历史记录，已随 `doc/` 删除而不可达）、`doc/<序号>-<中文阶段名>/2026-07-21_221037_六域Skill结构精简与自动触发保持_验收标准.md`。
- 更新时间：2026-07-21。


## 白话文档与附录分层规则

- 需求、实施、Bug、测试、风格回归、架构、交付和工作报告采用同一信息分层：H1 后单段正文固定说明结论、影响、范围、非范围、变化、完成标准、术语说明和验证状态；文件、命令、稳定 ID、追踪矩阵和证据分别进入执行附录或追踪附录。
- 新活动文档不再使用 `review_acceptance_gates`；完成条件写入实施计划，真实测试产生 `TEST` 证据，风格回归只产生 `STYLE: PASS/FIX_REQUIRED`。历史审查和验收文件保留该字段时只读兼容。
- 新文档以 `reader_level: business_general`、`writing_style: plain_chinese`、`appendix_policy: preserve_existing_or_one_terminal_appendix` 启用机器门禁；受管模板由 `plain-language-template-registry.yaml` 统一登记并逐项测试；未修改历史文档不批量迁移。
- 功能验证、浏览器联调和第三方验证按各自测试规则处理；后置审查和最终验收不再构成活动放行分支。

## 配置环境来源契约

- 稳定决策：`package-structure-rules` 的 loader 条目必须记录统一环境来源优先级 `-env > APP_ENV > ENV > local`；reference 正文、Catalog、Schema 和活动契约测试必须保持同一表达。该契约只描述配置 loader 的来源识别，不改变 yaml/ 私密边界或真实项目迁移授权。
- 稳定决策：`config/yaml/` 是唯一配置模式，只存放配置数据，允许有意持久化真实密钥、密码、token、私钥原值、默认不依赖环境变量，但 Agent 输出、日志、README、错误和测试报告不得泄露原值。`config/embedded/` 已废弃：strict 下存在即报错，adoption 下须登记 `legacy_source_roots` 才能继续维护。环境配置文件统一使用点中缀命名 `config.<env>.yaml`（Go 生态主流，如 `config.local.yaml`，兼容 `.yml`）。Go 项目由 `config/load.go` 通过 `//go:embed yaml/config.*.yaml` 编译期嵌入并按环境读取；非 Go 语言从文件系统读取 `yaml/config.<env>.yaml`。YAML 条目标记 `yaml_mutually_exclusive` 字段保留（元数据，脚本不消费）。该模型取代旧的“embedded/YAML 二选一互斥、推荐 embedded”口径。
- 来源：`package-structure-rules/references/configuration-layout.md`、`package-structure-rules` Catalog/Schema 改动和配置契约测试。
- 更新时间：2026-08-13。
- 来源：`delivery-rules/references/plain-language-document-contract.md`、`delivery-rules/references/review-acceptance-gate-contract.md`、`delivery-rules/scripts/validate_engineering_docs.py`（历史记录）。
- 更新时间：2026-07-14。

## WorkBuddy 官方市场规则吸收整理补充

- 稳定决策：吸收官方市场同类 skill 时以「整理补充」为原则，不是无限制累加，也不是整套复制。本地规则已经更完整的方向只做归纳；官方真正更优的少量动作才吸收进既有 skill 的 `references/`；不新建同类 skill，不复制官方工作流、问答链或目录结构。
- 稳定决策（历史记录）：需求域吸收官方 100 分质量门、实施域吸收「编码前先探索代码库」、Bug 域吸收「修复前先分级风险并确认」、测试域吸收「风险分层后给出明确测试结论」；对应旧 skill 已随瘦身并入 `requirement-rules`、`planning-rules`、`bug-rules`、`test-strategy-rules`，测试域结论判据仍见 `test-strategy-rules/references/risk-based-test-conclusion.md`。
- 来源：WorkBuddy 官方市场规则吸收历史记录（对应文件多数已随瘦身并入现行 skill）、`doc/2-需求/2026-08-13_110000_WorkBuddy官方市场规则吸收整理补充.md`（历史记录，已随 `doc/` 删除而不可达）。
- 更新时间：2026-08-13。

## 项目级 Skill 自动沉淀落点规则

- 稳定决策：项目级 skill 统一落地用户级 `~/.workbuddy/skills/project-<项目slug>-<topic>-rules/`（junction 与 luode-skills 仓库物理同址），不再使用项目根 `skill/`（非标准加载路径、不会被自动命中、历史零落地）。
- 稳定决策：项目级 skill 自动沉淀归 `skill-governance-rules` 的「项目本地 skill 落点」一节（原 `project-local-skills-rules` 已随 2026-12-15 瘦身并入该 skill），description 语义命中双通道触发（任务收口主动评估 + 用户明确点名）；自动评估聚焦项目写操作，触发条件为 5+ tool call / 踩坑解法 / 用户纠正 / 复用 workflow；不沉淀一次性任务、用户拒绝、纯闲聊。
- 稳定决策：quick_validate.py 要求 description 不得含尖括号（< >），模板占位符用自然语言描述。
- 来源：`project-local-skills-rules/SKILL.md`、`project-local-skills-rules/references/auto-trigger-and-evaluation.md`、`references/dedup-and-update.md`、`references/workbuddy-absorption-map.md`、`references/source-notes.md`（该 skill 已随 2026-12-15 瘦身并入 `skill-governance-rules`）。
- 更新时间：2026-08-19。

## 低分 Skill 优化 SOP 规则

- 稳定决策（历史记录）：评分巡检中低分 skill 的优化统一按 `skill-absorption-rules/references/low-score-skill-optimization-sop.md` 八步闭环执行（基线核验→市场检索→同域对照→裁决确认→落盘→机器校验→独立复评→闭环修复+沉淀）；市场检索为低收益动作（八轮 28+ 组关键词 0 候选），重点放在同域对照与「让脚本兑现宣称」。该 SOP 文件已随 `skill-absorption-rules` 并入 `skill-governance-rules` 而不再存在，本节仅作历史口径保留。
- 稳定决策：优化闭环收口必须含独立子代理 7 维复评（固定输出格式 `skill|D1..D7|总分|短板`）+ 维度 8 本机实测；复评发现问题按「本侧修正」原则闭环修复，不跨 skill 修改成熟资产。
- 稳定决策：工具类 skill 的「隐性失实」短板（宣称"开箱即用"但框架依赖未装、宣称"免费无 key"但数据源不可达）→ 修复模式为「去框架依赖 + 数据源诚实声明 + `--check` 探测命令」，而非换源重写；DNS 解析到私有网段（172.x/10.x）+ TLS 握手失败 = 域名级不可达判据（free-api-50__skillhub 轮沉淀）。
- 来源：`skill-absorption-rules/references/low-score-skill-optimization-sop.md`（已随 2026-12-15 瘦身移除，`skill-absorption-rules` 并入 `skill-governance-rules`）。
- 更新时间：2026-08-26。

## 任务阻断收口与恢复规则

- 真实阻断唯一使用 `delivery-rules/references/task-blocker-closure-contract.md` 的 `BLK-*` 记录，至少包含任务状态、阻断阶段、依据与证据、已尝试动作与停止边界、影响、至多三步解决计划、恢复后重入点、去重键和必填字段“用户授权操作”。
- 稳定决策：真实阻断收口必须展示“用户授权操作”，用户只需回复“同意授权”即可授权执行最近一条、唯一有效、仍未解除的 `BLK-*` 记录列明的恢复动作，回复“暂不授权”保持阻断；授权后必须执行原恢复步骤并通过原验证入口，验证失败保持阻断；授权不构成跨任务、跨会话或未来任意写入的通用许可。
- 审查、验收、功能验证、Bug 验证、执行失败和运行时恢复只生产或校验阻断事实；面向用户的最终呈现由宿主对话直接给出（原 `reasoning-summary-structure-rules` 已随 2026-12-15 瘦身退役，无承接方）。
- 仅 `blocked` 与 `manual_handoff` 触发任务阻断收口。`limited`、`not_applicable`、P2/P3、用户取消和预期负向测试不得生成 `BLK-*` 或写成任务已阻断。
- 阻断计划最多三步；每步必须包含责任方、前置条件、动作、完成判据和验证入口。恢复后从原测试、复审、重验或健康检查的重入点继续。
- 文档校验的正文 `N/A` 规则忽略 fenced code、示例与 Mermaid 内容，避免图中“不适用”分支被误判；正文声明仍必须给出原因或证据。
- 来源：`delivery-rules/references/task-blocker-closure-contract.md`、`delivery-rules/scripts/validate_engineering_docs.py`、`doc/2-需求/2026-08-09_214745_REQ-BLK-AUTH-001_任务阻断授权操作提示.md`（历史记录，已随 `doc/` 删除而不可达）、`test/delivery-rules/blocker_authorization_contract_test.py`。
- 更新时间：2026-08-09。

## Windows PowerShell 环境可靠性规则

- PowerShell 专项环境的会话默认策略是 `RequiredOnly`（原 `windows-powershell-environment-rules` 已随 2026-12-15 瘦身并入 `ops-rules` 的「WSL 拓扑与 Windows 宿主执行」）：`ready` 和 `degraded` 可以继续，只有 `blocked`、`busy`、`failed`、`rollback_refused` 不能作为已准备好结论。
- 包恢复只接受 manifest 或调用方提供的精确 source/package ID；未知命令不搜索猜包。Git Bash 只能从 Git 安装根目录的 `bin\\bash.exe` 加 `MINGW|MSYS` 身份识别，WSL 原生命令不再由 `windows-wsl-execution-rules` 承接（该 skill 已删除，WSL 编译与起服务现按 `ops-rules` 的「WSL 拓扑与 Windows 宿主执行」执行；原 `wsl-windows-bridge` 已随 2026-12-15 瘦身归档移除）。
- profile 与 Terminal 的 Apply/Rollback 由事务、备份和 after hash 保护；WhatIf 不写用户状态，hash 漂移时必须拒绝覆盖。含中文的 PowerShell 5.1 脚本使用 UTF-8 BOM，避免被默认 ANSI 解码。
- 验证固定为临时目录 fixture：PowerShell 5.1 与 PowerShell 7 都要通过 TEST-PSENV-001 至 TEST-PSENV-009；不连接网络、不安装软件、不改真实用户配置。
- 稳定决策：任何一次调用 PowerShell 命令（不是进入交互式终端）都必须显式使用 `-NoProfile -ExecutionPolicy Bypass -Command`；5.1 回退路径还要先在命令体设置 `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8`，7 路径继续优先 `pwsh -NoLogo -NoProfile -ExecutionPolicy Bypass -Command`。标准调用前缀唯一真源随 `windows-wsl-execution-rules` 删除而撤销，现以 `windows-encoding-rules/SKILL.md` 内联前缀为唯一真源，`windows-encoding-rules` 与 `ops-rules` 只做交叉引用（原 `windows-powershell-environment-rules` 已并入 `ops-rules`）。
- 来源：`windows-powershell-environment-rules/SKILL.md`、`references/runtime-state-contract.md`、`windows-encoding-rules/SKILL.md`（`windows-powershell-environment-rules` 已随 2026-12-15 瘦身并入 `ops-rules`，脚本落点 `ops-rules/scripts/`）、`doc/2-需求/2026-08-14_223800_PowerShell控制继续优化.md`（历史记录，已随 `doc/` 删除而不可达）、`doc/3-实施/2026-08-14_223800_PowerShell控制继续优化_实施总览.md`（历史记录，已随 `doc/` 删除而不可达）、`doc/3-实施/2026-08-14_223800_PowerShell控制继续优化_实施周期01_标准调用前缀与三skill衔接.md`（历史记录，已随 `doc/` 删除而不可达）。
- 更新时间：2026-08-14。

## 统一智能体运行期自恢复规则

- 稳定决策：运行期恢复归 `ops-rules` 的「执行失败学习与运行期恢复」一节（原 `agent-runtime-recovery-rules` 已随 2026-12-15 瘦身并入该 skill），覆盖 MCP、插件、浏览器会话、工具 transport 和智能体宿主；安装/注册仍由安装类 skill 负责，失败分类与案例生命周期由 `knowledge-flow` 的执行失败案例笔记承接。
- 稳定决策：恢复动作必须通过真实 adapter capability 准入，能力等级为 L0 观测、L1 探针、L2 重连、L3 重载、L4 受控重启、L5 检查点恢复与任务续接；无 L5 lifecycle API 时不得宣称任务自动续接。
- 稳定决策：运行期恢复固定使用单飞锁、一次不变复验、每层最多一次动作、默认 600 秒冷却、幂等性分类和脱敏 checkpoint；非幂等或幂等性未知的写操作只允许查询状态并转人工交接。
- 稳定决策：当前仓库只提供标准库状态原语 `ops-rules/scripts/recovery_state.py`（与 `recovery_engine.py`）与 local 契约测试；真实平台插件重载、宿主重启和 L5 resume 由外部 adapter 提供，不能由规则猜测或伪造。
- 来源：`agent-runtime-recovery-rules/SKILL.md`、`references/adapter-contract.schema.json`（已随 2026-12-15 瘦身并入 `ops-rules`）、`doc/2-需求/2026-07-12_210000_统一智能体运行期自恢复规则.md`（历史记录，已随 `doc/` 删除而不可达）。
- 更新时间：2026-07-12。

## 通用上线测试（apifox 链路）

> 原 `project-interface-release-execution-rules`（含 `release_test_engine` 引擎）已于 2026-08-18 退役并并入 apifox 测试链路（`apifox-cli__skillhub/modules/`）。

- 稳定决策：上线接口测试统一走 apifox：范围选择 `test-selection-policy.md`（P0/P1/P2）、用例生成 `test-case-generation.md`、数据构造与响应判定 `test-data-and-judgement.md`、陷阱规避 `testing-pitfalls.md`；`apifox test-case run` / `test-suite run` 为执行入口。
- 稳定决策：所有运行连接只来自 `local` 配置；普通业务写接口允许执行，DROP/TRUNCATE/破坏性 ALTER、源码/基础设施删除等极端操作由安全 denylist 阻断。
- 稳定决策：接口级结果固定为 `PASS`、`EXPECTED_FAIL`、`UNEXPECTED_FAIL`、`PENDING`；P0 入口任意非 `PASS` 阻断项目放行，项目门禁输出 `PASS`/`FAIL`/`PARTIAL`。
- 稳定决策（2026-12-17 更新）：项目接口事实基线默认登记在项目根 `PROJECT_TEST.md` 或会话内；历史 `doc/5-tests/基线/` 只读保留，不再新建。apifox 执行前确认基线最新，执行后回写新发现接口与参数来源。
- 稳定决策：报告明细的 request/response 固定为脱敏 JSON 字符串，`responses.json` 保留脱敏对象；基线以 append-only 事件和 v2 原子投影为事实源。
- 稳定决策（2026-08-19 扩展）：接口级测试执行通道从「上线门禁专用」扩展到「所有接口级测试」——接口功能验证、回归、Bug 接口验证、上线门禁的接口部分统一走 apifox 真实测试并落地用例到 apifox「AI 团队」对应项目（`apifox test-case run` / `test-suite run`），环境只允许指向 local（localhost）；单元测试/代码级测试保留本地 go test/pytest。权威节为 `test-strategy-rules` 的《接口测试执行通道（强制）》；apifox skill 新增 `modules/ai-team-project.md`（AI 团队项目 projectId 解析与登记）与 `modules/api-sync-to-apifox.md`（接口新增/更新同步 apifox 强制流程，swag 生成归 `backend-rules`）。
- 稳定决策（2026-08-20）：测试域单一事实源为项目根 `PROJECT_TEST.md`（Apifox 项目绑定 + 覆盖度铁律，团队/projectId/默认分支只登记一次）；任何 apifox 操作前先读该文件，未登记则阻断并要求用户指明。`AGENTS.md` 仅保留指向 `PROJECT_TEST.md` 的一行指针，不重复写 projectId（避免多工具口径漂移）。
- 稳定决策（2026-08-20）：apifox 环境三约定——默认测试执行环境 = apifox「开发环境」（baseUrl `http://127.0.0.1:<项目端口>`，即 local）；测试环境/正式环境保留存在但 agent 禁止选用（不删除、不修改、不选用，仅由人/CI 使用）。项目无可用开发环境时按 `modules/environment.md` 默认创建，环境 ID 回填 `PROJECT_TEST.md` 的「本地测试环境」表。
- 稳定决策（2026-08-20）：开发环境必须**配置齐备环境变量**（鉴权签名 apiKey/apiSecret、默认测试登录账号密码、token 等），清单回填 `PROJECT_TEST.md`「环境变量登记」表（只登记名称/用途/来源，敏感值不落文档）；用例运行 401/403/签名错误先查环境变量缺失再查接口，不算接口失败。
- 稳定决策（2026-08-20）：鉴权自动化四方案（`apifox-cli__skillhub/modules/test-auth.md`）——A 登录用例+extractor 提取（默认）；B 前置脚本自动续期（token 过期快必用，preProcessor customScript 查 JWT exp 快过期重登）；C 本地脚本构造（JWT 自签/批量预取）；D 全局身份认证（优先启用，D+B 组合最稳）。测试默认用管理员账号；token 必须自动获取/续期，禁止手工复制粘贴。
- 稳定决策（2026-08-20）：**apifox CLI 是硬依赖（强制）**——任何 apifox 操作前先 `apifox --version`，未安装必须立即安装（`npm install -g apifox-cli`，慢则切 `--registry=https://registry.npmmirror.com/`），装完验证版本并登录；不得以"CLI 未安装"跳过任务。完整流程见 apifox skill SKILL.md「安装（强制，最高优先级）」节。
- 稳定决策（2026-08-20）：apifox 开发环境必须配置齐备环境变量（鉴权签名 apiKey/apiSecret、默认测试登录账号密码、登录后提取的 token 等），缺失即视为开发环境未就绪；用例运行失败（401/403/签名错误）先查环境变量。取值只从 local 配置或用户提供；敏感变量值不落文档（`PROJECT_TEST.md` 只登记名称/用途/来源）。清单见 `PROJECT_TEST.md`「环境变量登记」表。

## 核心记忆

### 仓库定位
- skill 仓库（团队研发协作规则仓库）：沉淀面向团队研发协作的 Skill、references、脚本与入口文档，让 AI 在需求、Bug、编码、实施计划、真实测试、风格回归、交付流程中按任务自动命中规则。权威见 `README.md`、`项目设计.md`；已同步平台记忆。

### 根目录主入口
- 根目录长期主入口文档：`README.md`、`项目设计.md`、`PROJECT_MEMORY.md`、`PROJECT_STYLE.md`（以根目录真实文件结构为准；已同步平台记忆）。

### 研发产物目录正式口径
- 根目录 `项目设计.md` 是唯一的项目级总架构与目录树组合文档；根 `test/` 是唯一活动单元测试代码根；过程记录（需求、实施、测试证据、风格回归结论）默认留在会话内，或由用户当轮指定落点。历史 `doc/` 只读保留，不再新建、不再强制校验、不批量迁移或删除。权威细则 `artifact-storage-rules/SKILL.md`、`references/path-map.yaml`；已同步平台记忆。

### 过程产物退场规则
- 别名: doc 文档生命周期, 长期文档清理, 过程产物退场, 半个月阈值
- 类型: 目录规则
- 定义: 历史 `doc/3-实施/`、`doc/4-bugs/`、`doc/5-tests/` 与风格回归阶段目录只读保留，2026-12-17 doc 流程减负后不再新建、不强制校验、不补建。历史文件确需清理时仍须同时满足四道前置守卫（沉淀守卫、引用守卫、闭环守卫、可恢复守卫）并经用户明确确认后以 `git rm` 删除，不保留并行归档副本、不新建归档目录，单批次不超过 10 个文件；根目录 `项目设计.md` 属长期资产。
- 来源: `artifact-storage-rules/SKILL.md`、`artifact-storage-rules/references/lifecycle-policy.md`、`artifact-storage-rules/references/path-map.yaml`
- 适用范围: doc 产物归档治理、长期过程文档清理与退场判定
- 更新时间: 2026-09-10
- 状态: 启用

### 活动文档命名前缀
- 历史 `doc/` 下的需求/实施/Bug/测试/风格回归产物沿用 `YYYY-MM-DD_HHmmss` 前缀并保留来源对象标识，只读保留。新文档默认不落盘；用户当轮明确要求落盘时按 `YYYY-MM-DD_HHmmss_<中文主题>.md` 命名并写入用户指定路径。权威 `artifact-storage-rules/references/naming-templates.md`；已同步平台记忆。

### Skill 体积治理统计基线
- 别名: Skill 体积预算, 规则文档体积基线, 默认文本包
- 类型: 统计口径
- 定义: 截至 2026-07-17，正式字典主规划包含 84 个 skill；仓库根目录实际存在 111 个带 `SKILL.md` 的目录，其中 27 个属于扩展种子，不纳入主规划拆分基线。默认文本包定义为单个 skill 的 `SKILL.md` 加 `references/` 下全部文本资源的原始字节数。预算等级固定为 `normal`、`review`、`split_candidate`、`hard_warning`：`normal` 不超过 `SKILL.md` 16,000 B、单 reference 最大 12,000 B、默认文本包 48,000 B；超过建议值进入 `review`，超过 SKILL.md 20,000 B、单 reference 16,000 B 或默认文本包 64,000 B 进入 `split_candidate`，SKILL.md 超过 24,000 B 进入 `hard_warning`。
- 来源: `doc/5-tests/2026-07-17_155229/skill-split-validation/skill-size-report.py`（历史记录，已随 `doc/` 删除而不可达）、`doc/5-tests/2026-07-17_155229/skill-split-validation/skill-size-report.json`（历史记录，已随 `doc/` 删除而不可达）、`doc/2-需求/2026-07-16_114619_Skill体积治理与拆分.md`（历史记录，已随 `doc/` 删除而不可达）
- 适用范围: Skill 体积盘点、候选冻结和后续职责拆分复评
- 变更记录（2026-12-17）：本条「正式字典主规划 84 个 skill」计数的来源字典规划表已随字典体系整体下线，本条计数保留为历史快照不再作为现行基线；默认文本包定义与四档预算等级不依赖字典，继续有效。
- 更新时间: 2026-07-17
- 状态: 启用

### Skill 体积候选冻结
- 别名: Skill 拆分候选矩阵, 候选顺序, 正式/扩展种子双层追踪
- 类型: 拆分决策
- 定义: `TASK-SPLIT-01-02` 将正式 84 个 skill 与扩展种子 27 个分层记录在 `candidate-matrix.yaml`；正式进入拆分的 4 项为 `project-agents-bootstrap`、`skill-compliance-gate-rules`、`project-release-test-rules`、`agent-browser`，每项均有两个独立职责组；`2d-asset-design` 作为 P1 扩展种子例外进入 CYCLE-SPLIT-06；MCP 进入 P2 候选设计，implementation-planning 进入条件复评，其余保持暂缓或不候选。
- 来源: `doc/5-tests/2026-07-17_155229/skill-split-validation/mapping/candidate-matrix.yaml`（历史记录，已随 `doc/` 删除而不可达）、`doc/3-实施/2026-07-16_114619_Skill体积治理与拆分_实施周期01_预算与候选冻结.md`（历史记录，已随 `doc/` 删除而不可达）、`doc/<序号>-<中文阶段名>/2026-07-16_114619_Skill体积治理与拆分_验收标准.md`
- 适用范围: 后续 CYCLE-SPLIT-02 至 CYCLE-SPLIT-08 的候选进入、职责映射和测试入口选择
- 更新时间: 2026-07-17
- 状态: 启用

### Skill 拆分通用测试入口
- 别名: `TEST-SPLIT-003`, 五类拆分验证, pre/post-delete fixture
- 类型: 测试契约
- 定义: `TASK-SPLIT-01-03` 固化 `validate_skill_split.py` 的 `size`、`mapping`、`trigger`、`pre-delete`、`post-delete` 五类模式，并由 `run_trigger_cases.ps1` 通过 `-CasesRoot` 转发。报告和矩阵路径必须位于仓库根目录内，fixture 根必须位于当前测试时间戳目录内；越界必须非零失败，不删除真实 skill。
- 来源: `doc/5-tests/2026-07-17_155229/技能拆分验证/README.md`（历史记录，已随 `doc/` 删除而不可达）、`doc/3-实施/2026-07-16_114619_Skill体积治理与拆分_实施周期01_预算与候选冻结.md`（历史记录，已随 `doc/` 删除而不可达）
- 适用范围: CYCLE-SPLIT-02 至 CYCLE-SPLIT-08 的静态覆盖、触发、删除前后和路径边界验证
- 更新时间: 2026-07-17
- 状态: 启用

### 架构专题文档规则
- 别名: 根 项目设计.md, 总架构与目录树组合文档
- 类型: 文档规则
- 定义: 根目录 `项目设计.md` 是唯一的项目级总架构与目录树组合文档：架构总览、模块职责、主要业务链路、目录树与目录职责都写在这一份里；不再拆 `doc/1-架构/` 多个主入口，历史 `doc/1-架构/` 只读保留。
- 来源: `delivery-rules/SKILL.md`、`delivery-rules/references/architecture-doc-template.md`、`artifact-storage-rules/references/path-map.yaml`
- 适用范围: 架构域、项目设计域
- 更新时间: 2026-12-17
- 状态: 启用

### 需求主动侦察链路
- 别名: 老板式 idea 转需求, idea 侦察, 需求 discovery
- 类型: 流程规则
- 定义: 当用户只提出一句话 idea、粗略想法或老板式方向时，优先由 `requirement-rules` 的主动侦察路由主动侦察当前项目代码、文档、数据库线索、上下游服务、第三方调用、关联项目、GitHub、相关网站、官方 API 文档和用户补充路径或 URL，形成有证据来源的需求设计；外部资料默认遵循“官方文档/官网/自有仓库与站点优先，公共 GitHub 与社区资料只作补充”的优先级。已验证可复用的资料位置、数据库、URL、项目路径和侦察经验必须继续通过 `memory-rules` 回写长期记忆。
- 来源: 对话确认、`requirement-rules/SKILL.md`
- 适用范围: 需求域
- 更新时间: 2026-06-28
- 状态: 启用

### 需求域第一入口
- 别名: 需求 skill 顺序, 需求前置入口
- 类型: 流程规则
- 定义: 当前对外统一流程为 `Idea/Discovery -> Intake -> 条件闸门 -> 实施计划（含 AC 完成条件） -> 实现 -> 真实测试 -> 风格回归 -> 交付总结`。其中需求域主流程收口到 `Idea/Discovery -> Intake`，条件步骤为 `Gap / Boundary / Splitting / Change`；`planning-rules` 负责把完成条件、异常边界、停止条件和测试映射冻结在实施计划中。内部统一由 `requirement-rules` 作为第一入口；粗略 idea 进入主动侦察路由，同一需求只维护一份主文档（默认会话内，用户指定时才落盘），缺口只处理主动侦察后仍无法补齐的关键项。需求阶段只允许读仓库、读资料、整理结论；不允许把 agent 猜测写成需求答案，也不允许“先做了再补需求”。边界稳定前不进入实施规划与正式编码；实施计划完成后仍不得自动开工，必须等用户明确“开始实施/开始执行”后才能进入正式编码。
- 来源: `requirement-rules/SKILL.md`
- 适用范围: 需求域
- 更新时间: 2026-07-22
- 状态: 启用

### 需求临时缺口文档规则
- 别名: gap 临时文档, 缺口阻断文档
- 类型: 流程规则
- 定义: `requirement-rules` 的缺口处理只针对主动侦察后仍无法补齐的关键缺口；缺口记录默认留在会话或同一份需求主文档内，不要求在 `doc/2-需求/` 新建临时文档（历史文档只读保留）。用户确认并补齐后，把稳定结论回写同一份需求主文档；未确认前不得进入实施计划。

### 实施计划完成条件规则
- 别名: AC 完成条件, 计划内验收口径, 真实测试映射
- 类型: 流程规则
- 定义: 完成标准不再单独生成验收 Skill 或验收文档；`AC-*` 继续写入实施总览、实施周期或任务卡，冻结成功条件、异常边界、范围外、停止条件、真实测试入口和证据映射。真实测试逐条引用 AC 并产生 `TEST` 证据，测试完成后由 `code-style-consistency-rules` 记录一次 `STYLE: PASS` 或 `STYLE: FIX_REQUIRED`。
- 来源: `planning-rules`、`delivery-rules`、`code-style-consistency-rules`
- 适用范围: 实施域、测试域、风格回归
- 更新时间: 2026-08-01
- 状态: 启用

### 根测试代码与测试证据双根规则
- 别名: 根 test 目录, 测试资产镜像
- 类型: 测试资产目录规则
- 定义: 根 `test/` 是唯一活动测试代码根，测试程序、mock、stub、fake、fixture、helper 与启动脚本按被测源码或 Skill 目录镜像存放；源码关联模拟程序必须与对应测试使用同一源码相对路径，只有跨源码复用的模拟能力才进入 `test/shared/`；Python 统一使用 `*_test.py`，模拟程序使用 `_mock`、`_stub` 或 `_fake` 后缀。上线接口测试机器产物落在 `test/release-artifacts/`。测试证据与结论默认留在会话回复，不再要求写入 `doc/5-tests/`；历史 `doc/5-tests/` 只读保留，其中可执行资产首次修改、改名或新增时才迁至根 `test/`。Go 测试仅在根 `test/` 的 ASCII 外部黑盒包中运行，源码目录禁止 `*_test.go`。
- 来源: `artifact-storage-rules/SKILL.md`、`artifact-storage-rules/references/path-map.yaml`、`test/shared/layout_policy.py`、`doc/3-实施/2026-08-01_191658_根test目录统一_实施总览.md`（历史记录，已随 `doc/` 删除而不可达）
- 适用范围: 新增测试、测试资产迁移、测试策略、测试程序与真实测试执行
- 更新时间: 2026-12-17
- 状态: 启用


## 术语表

### doc 历史只读目录口径
- 历史 `doc/` 保留 `1-架构`、`2-需求`、`3-实施`、`4-bugs`、`5-tests` 及风格回归、审查、验收等既有子目录只读兼容，不再新建；活动产物只有根 `项目设计.md`（总架构与目录树）、根 `test/`（单元测试）与用户当轮指定落点。权威 `artifact-storage-rules`；已同步平台记忆。

## 业务约束

### 旧目录处理规则
- 目录迁移完成且用户未要求保留兼容入口时，删除旧目录、旧占位文件与旧跳转文档，不保留并行旧包或兼容壳。权威 `artifact-storage-rules`；已同步平台记忆。

## 变更记录

- 规则变更的完整历史以 git 提交历史为准；当前生效口径以对应 skill 的 `SKILL.md` 与 `AGENTS.md` 为事实源。
- 本小节只保留最近 10 条尚未沉降到上述三处的过渡性记录，超出即删除，不做无限堆积。历史上本节曾堆积 75 条日期流水共 19KB，违反本文件「只保存稳定规则、关键决策和少量长期事实」的职责定义，且因缺少上限而持续增长；2026-08-12 已清空，逐条核对其当前口径均已被 skill 文件或 `AGENTS.md` 承接。
- 2026-08-12：变更记录清空并加保留上限；跨项目通用判据迁往知识库，本文件只留本仓库落地口径与指针。


## Skill 体积治理与职责拆分

- 稳定统计口径：磁盘有 111 个带 `SKILL.md` 的目录，其中 27 个属于扩展种子，不纳入正式预算基线；默认文本包按 `SKILL.md` 与直接 references 文本字节数统计。
- 稳定测试契约：通用入口覆盖 `size`、`mapping`、`trigger`、`pre-delete`、`post-delete` 五类模式；报告和矩阵路径不得越出仓库根目录，fixture 根不得越出当天测试时间戳目录；越界必须非零失败且不得删除真实 skill。
- 当前状态：2026-07-17 已完成周期 01 的三个最小任务；2026-08-01 起闭环口径统一为“实施计划完成条件 -> 实现 -> 真实测试 -> 风格回归”。周期 01 已收口，周期 02 尚未进入，真实 skill 与 Git 历史保持未修改。
- 变更记录（2026-12-17）：字典规划表随字典体系整体下线，本节统计口径不再引用该表。
- 证据来源：需求、验收、实施总览、实施周期 01、测试 README、当前改动审查报告和 `validate_skill_split.py` 的本地验证结果。
- 知识库沉淀：`20-Knowledge/codex-skills/skill-体积治理与职责拆分计划.md`，并已更新 `INDEX.md` 导航入口。
- 更新时间：2026-07-17。

## 需求与实施文档极致完备化规则（历史口径，2026-12-17 后过程文档默认留会话）

- 需求、验收、实施总览、实施周期和最小任务卡均采用 Markdown + YAML front matter；复杂度为 L2 及以上时，按语义提供 Mermaid 流程图和时序图，L3/L4 追加状态、数据、依赖或故障图。
- 高推理模型冻结业务、技术、测试、回滚、停止和异常决策；普通模型只能按 `REQ -> AC -> PLAN -> CYCLE -> TASK -> TEST -> EVIDENCE` 追踪链执行，不得补默认值或猜测未决决策。
- 每个最小任务必须唯一归属一个实施周期，并完成“实施计划完成条件 -> 实现/落盘 -> 真实测试或有证据的免测 -> 风格回归”闭环；缺少任一证据时不得把状态写为已完成。
- 文档质量机器校验已降为可选工具（`delivery-rules/scripts/validate_engineering_docs.py`）；2026-12-17 doc 流程减负后过程文档默认留会话，仅用户当轮明确要求落盘并按模板校验时运行。
- 实施规划使用单来源实施总览和项目级全量顺序实施方案两层入口；周期状态、任务状态、真实测试和风格回归状态必须同步，不能保留已被后续事实超越的旧入口状态。

## 日志使用链路规则

- 读日志侧唯一权威：`backend-rules` 的「日志与错误」节（原 `log-analysis-rules` 已随 2026-12-15 瘦身并入该 skill）统一承载日志文件定位、DEBUG 级别切换、request-id 反查、取证过滤、调试窗口纪律五项；其它 skill 查日志取证必须引用它，不重复发明读日志步骤。
- 写侧可反查字段：日志必须含 request-id / trace-id / 订单号等可反查稳定标识（纯本地任务用业务键），命名与 `backend-rules` 的「日志与错误」节 trace 透传约定一致（原 `logging-trace-rules` 已并入该 skill）。
- apifox 服务端取证：四层诊断无法从响应体定位时进入第 5 步服务端取证，按 request-id 反查服务日志，证据回贴测试主文档；服务日志不可达记 `ENV_LOG_BLOCKED`。
- 测试脚本过程日志：默认放行项（默认必须输出 7 项最小过程日志），实施计划冻结可升级硬判。
- 决策来源：`REQ-LOG-20260825-001`；更新时间 2026-08-25。

## Windows PowerShell 环境自动迭代规则

- PowerShell 环境的新会话入口是 `ops-rules/scripts/initialize_windows_powershell.ps1 -Mode SessionEnsure`（原 `windows-powershell-environment-rules` 已随 2026-12-15 瘦身并入 `ops-rules`）；通过用户级 TTL marker 和原子锁避免重复准备，Apply journal 不完整时写 `complete=false`，不得伪造健康状态。
- Windows PowerShell 命令缺失统一经 `recover_windows_command.ps1` / `RecoverCommand` 路由；canonical manifest 或显式精确 `PackageId` 才能安装，未知命令不执行 `winget search` 猜包。
- 安装并真实版本探针验证成功的非 canonical 工具写入用户级 `discovered-tools.json`，仅 `verified=true` 且通过 ID/命令/source 白名单的记录在后续会话合并读取；canonical `tool-manifest.yaml` 不运行时修改。
- 失败摘要写入用户级 `failure-cases.json`，必须 UTF-8、原子替换、去重、限长、脱敏；PowerShell Windows owner 与 WSL 原生 shell/`127` owner 分离。
- 当前 runtime 不提供任意 agent shell 调用的全局失败拦截；自动恢复范围仅限显式 wrapper 或未来接入 runtime hook 的路径。

- 2026-07-21：六域 Skill 精简采用“单主入口 + 条件路由”；需求 discovery 已迁移到 `requirement-rules` 的主动侦察路由，自动触发、local 安全、证据、记忆回写、输出和停止边界保持不变。

## 总控层单向路由与合并规则

- 稳定决策：命中结论声明由各 skill 自持，是每轮唯一首入口；它只确认联动，不复制 Git、失败恢复、并行或 Skill 资产 Owner 的执行细则。
- 稳定决策（历史记录，`parallel-task-dispatch-rules` 已随 2026-12-15 瘦身退役，无承接方）：并行分类与子代理生命周期由该 skill 的状态机完成串行/条件并行/可并行判定、上下文成本、互斥写集、系统能力与授权、真实启动、主路径继续、结果回收、关闭和回退；计划、启动、完成、关闭数量必须可核对。
- 稳定决策：`context-recovery-rules` 是项目自举唯一 Owner，内部保留 `rule-bootstrap` 与 `memory-bootstrap` 两个自举路由；规则文件非受管内容、UTF-8与长期记忆既有内容均为保护语义。
- 稳定决策：压缩恢复先执行共享 `context-recovery-contract`；只有 `recent_context_state=missing` 才条件进入 `warmup` 路由，新会话预热、压缩恢复和明确历史回忆三个入口保持独立。
- 稳定决策：注释细则由 `code-conventions-rules` 定义，上层审查和收口只消费 PASS/FAIL、缺口与证据；执行合规和代码收口只产生状态，不重复定义最终 Markdown（原 `reasoning-summary-structure-rules` 已随 2026-12-15 瘦身退役，最终结构由宿主对话直接呈现）。
- 稳定决策：退役总控 Skill 前必须有 protected semantic mapping、trigger fixtures、active consumer 清零、physical asset owner、baseline tree、rollback locator、生命周期证据和 post-delete PASS；失败候选保持 HOLD，不为目标数量强删。
- 来源：`doc/2-需求/2026-07-22_223221_总控层Skill精简合并与单向路由.md`（历史记录，已随 `doc/` 删除而不可达）、`doc/5-tests/2026-07-22_223221/control-plane-streamlining/`（历史记录，已随 `doc/` 删除而不可达）。
- 更新时间：2026-07-22。

## 代码位置目录规则 V2

- 稳定决策：`package-structure-rules` 是三类项目的代码位置、查找与引用唯一 Owner；人工目录树、JSON 兼容 YAML Catalog、CLI 和相邻 Skill 必须保持一致。
- 稳定决策：后端项目无关、可独立复制的技术工具、SDK 和服务注册发现统一位于项目根 `utils/<package>/`；`utils/` 仅允许工具包子目录且不得直接存放文件，服务发现只允许 `utils/discovery/polaris/`、`utils/discovery/nacos/`，不得使用 `infrastructure/`、根 `util/`、`utils/graphql/`、`utils/asyncapi/`、`utils/avro/` 或 `utils/api/http/`。需要引用项目其他包但不承载业务流程的高关联工具统一位于独立后端 `common/util/`，直接存放当前语言文件且禁止子目录；源码根 `util/` 为废弃位置。
- 稳定决策：前后端同仓、独立后端和独立前端项目根都直接保存 `AGENTS.md`、`PROJECT_MEMORY.md`；`PROJECT_STYLE.md` 是条件文件。仓库只维护 `AGENTS.md` 一份规则文件，所有 AI 工具统一读取它（2026-12-20 用户确认 AGENTS-only）。Catalog 将三项建模为 `.md` 文件节点，`init` 只创建两个必需文件位置，且仅在显式启用时创建 `PROJECT_STYLE.md`，不负责或覆盖各 Owner 的文件正文。
- 稳定决策：`database/connection/` 是关系型数据库、Redis、Mongo 等数据存储服务的连接、连接池与客户端初始化入口；`database/model/` 只允许 `db/`、`redis/`、`mongo/` 子目录。`database/migration/` 是自动迁移生产源码，字段和索引均按 CRUD 分类；手工执行脚本统一进入 `database/scripts/`，按执行文件类型分子目录（独立 SQL 仅在 `database/scripts/sql/ddl/` 与 `database/scripts/sql/init/`，Mongo shell 脚本在 `database/scripts/js/`，Redis 执行脚本在 `database/scripts/lua/`），每个脚本叶子目录只直接保存声明扩展名文件，且与迁移源码严格隔离；旧 `database/sql/` 已废弃，命中即禁止。
- 稳定决策：后端项目根不建立 `data/`、`data/business/`、`data/project/` 或 `data/seed/`；Catalog 将根 `data` 作为禁止路径，query、init 与 strict 必须失败关闭。该限制不影响前端 `src/data/`、业务域数据或历史 `doc/data/`。
- 稳定决策：旧项目不自动迁移。每个独立项目以项目根 `目录规则收敛清单.yaml`（历史项目兼容 `doc/1-架构/3-目录规则收敛清单.yaml`）人工登记 `adopted_paths` 与 `legacy_source_roots`；已采纳 V2 目录可按 Catalog 扩展，遗留快照只允许维护已登记的源码文件和目录。新业务、新模块与可独立演进逻辑必须使用 V2 唯一位置，`check --policy adoption` 全程只读且不得成为绕过禁止路径的通道。
- 稳定决策：独立后端的默认二进制入口固定为根 `main.<ext>`，仅当存在额外 binary 时使用 `cmd/<binary>/main.<ext>`；前后端同仓的后端对应固定为 `backend/main.<ext>` 与 `backend/cmd/<binary>/main.<ext>`。根 `cmd/main.<ext>`、同仓根 `main.<ext>`、同仓根 `cmd/` 和 `backend/cmd/main.<ext>` 都是非法入口；Catalog 以动态 pattern 建模，`init` 显式启用时必须失败关闭且不得创建占位路径。
- 稳定决策：独立后端配置唯一根为 `config/`，前后端同仓的后端配置唯一根为 `backend/config/`；`config/yaml/` 是唯一配置模式（`config/embedded/` 已废弃，strict 下存在即报错，adoption 下登记 `legacy_source_roots` 后才可继续维护）。常见多环境 YAML 使用点中缀命名 `yaml/config.local.yaml`、`yaml/config.test.yaml`、`yaml/config.prod.yaml`（Go 生态主流，兼容 `.yml`），保持外部配置文件形态、不加 `_yaml` 后缀；环境集合可扩展，不要求所有环境齐全。Go 项目由 `config/load.go` 通过 `//go:embed yaml/config.*.yaml` 编译期嵌入并按环境读取（无 build tag）；非 Go 语言（Java/Node/Python）的 `load.<ext>` 从文件系统读取 `yaml/config.<env>.yaml`。`check` 只读，`init` 不生成动态环境配置文件。YAML 允许有意持久化真实密钥、密码、token、私钥原值、默认不依赖环境变量，但 Agent 输出、日志、README、错误和测试报告不得泄露原值。config/ 根允许直接存放 `load.<ext>`（配置加载与解析入口）与 `model.<ext>`（配置结构定义）两个源码文件，条件提交且 `init` 不创建；`config/yaml/` 只存放配置数据。
- 稳定决策：fullstack、backend、frontend 三类项目统一使用项目根 `test/` 作为活动测试代码唯一入口；独立后端使用根 `test/`，不建立 `backend/test/`；前后端同仓也不建立 `backend/test/` 或 `frontend/test/`。Catalog 的测试目录 Owner 为 `test-strategy-rules`，测试结论默认留在会话，历史 `doc/5-tests/` 只读保留，不能替代根 `test/`。
- 稳定决策：前后端同仓、独立后端、独立前端三类项目根都必须直接保存并提交 `Dockerfile`。Catalog 以 `project-governance/dockerfile` 的必需文件条目建模，`init` 自动创建空文件位置；`strict` 只读拒绝缺失或被目录占用，`adoption` 保持旧项目渐进采纳，不强制补迁移文件。
- 稳定决策：业务域直连源码根 `<source-root>/<domain>/`，去掉 `business/` 中间层；业务相关逻辑完全通过版本目录 `<v?>`（`v1` 起，命名 `v[0-9]+`）隔离，`router/`、`controller/`、`entity/`、`service/` 下沉到版本目录内（`service/` 必建），`api/`、`base/`、`constant/`、`util/`、`crontask/` 为跨版本通用业务逻辑。域级初始化入口为单文件 `init.<ext>`（`<ext>` 为语言扩展名），全量注册本域所有版本路由并以 `/v1`、`/v2` 前缀区分、多版本并存对外，旧版本不因新版本诞生而下线、也不冻结。目录树用 `<source-root>` 占位符多语言统一（Go=`internal/`、Java=`src/main/java/<包>`、Node=`src/`、Python=`src/<包>`），不单为 Go 定 `internal/` 树。
- 稳定决策：完全移除 `rpc/` 跨业务公开入口；业务域之间禁止直接 import 对方任何目录（无 rpc 例外），跨域共享结构仅走根 `common/` 与 `global/` 非业务运行引用。机器事实源 `placement-catalog.yaml` 的 `router`/`controller` 已改版本级条目（含 `<source-root>`/`<domain>`/`<v?>` 占位符与 `requires_domain`）、`business-rpc` 条目已删除；`micro_business.py` 提供 `scaffold <域>`（建版本骨架 + 单文件 `init.go`）、`check`（校验域间禁止直连）、`check --detect-new`（候选新项目三态判定）。**2026-12-08 更新：`micro-business-architecture-rules` 已删除（仓库与用户级技能目录同步移除），上述 `micro_business.py` 的 scaffold / check / detect-new 能力随之移除；业务域版本化目录体系已废除，目录与依赖方向约束统一由 `package-structure-rules` 承担。**
- 稳定决策：后端根级任务入口有三类，按触发机制区分——`crontask/` 承载时间驱动（cron 表达式/固定间隔）的周期任务；`cachetask/` 承载缓存过期驱动的异步重建任务（Stale-While-Revalidate：缓存 TTL 到期后先返回旧数据、再异步重建新缓存，典型如 60s 级短 TTL 内存缓存）；`async/` 承载消息/队列驱动的 Worker 与消费者。缓存读写技术适配归 `utils/cache/`（Redis/Mongo 客户端封装），`cachetask/` 只承载过期后的业务重建逻辑入口，不重复实现缓存读写；三目录均为条件提交、`cachetask/<task>/` 单任务入口。
- 来源：`package-structure-rules/SKILL.md`、`package-structure-rules/references/project-layout-v2.md`、`package-structure-rules/references/placement-catalog.yaml`。
- 更新时间：2026-08-27。

## 非 Plan Mode 最小计划分级规则

- 稳定决策：计划任何时候都需要，只是确认方式不同——Plan Mode 下先出计划、等用户明确确认后再执行；非 Plan Mode 下先出最小计划、默认直接执行，不必逐条等待确认。
- 稳定决策：`planning-rules` 按改动量把非 Plan Mode 任务分三级：微小（预计 1 个文件、数行以内、无分支）沿用 Karpathy 硬闸门隐性收敛，不强制可见计划；中等（预计 2-5 个文件，或存在分支/方案选择、影响面不完全确定）编码前必须先输出一段对话内可见的最小计划（改动目标、方案、影响范围、验证方式），输出后默认直接执行；重量级（命中原有多文件/多模块/多接口触发条件，或 Plan Mode）沿用完整实施总览/实施周期/Plan Mode 流程。
- 稳定决策：Bug 域的同等分级义务固定交给 `bug-rules`，规划分级不重复接管，避免同一次修复被两套分级规则同时套用。
- 稳定决策：中等分级的最小计划默认留在会话，不写入 `doc/`；若执行中发现改动量超出预期（触达文件明显超过 5 个或触及公共模块），必须停下重新评估分级并按需升级为重量级。
- 来源：对话确认、`planning-rules/SKILL.md`、`bug-rules/SKILL.md`。
- 更新时间：2026-07-29。

## 三类项目 doc 目录历史口径（2026-12-17 减负后历史只读）

- 稳定决策：fullstack、backend、frontend 的历史 `doc/` 目录（`1-架构/`、`2-需求/`、`3-实施/`、`4-bugs/`、`5-tests/`、风格回归与审查、验收阶段目录、`data/images/`）只读保留，不再新建、不再强制校验、不批量迁移或删除。
- 稳定决策：独立前端不建立根 `data/business/<domain>/`、`data/project/` 原始静态数据树；源码域 `src/modules/<domain>/data/` 不受影响。
- 来源：`package-structure-rules/references/project-layout-v2.md`、`package-structure-rules/references/placement-catalog.yaml`、`artifact-storage-rules/SKILL.md`。
- 更新时间：2026-12-17。

## 总结知识引用清单规则

- 稳定决策：最终总结含条件小节 `## 📚 知识引用`，用「本轮引用」三列表与「本轮沉淀」四列表承载知识库事实（原 `reasoning-summary-structure-rules` 已随 2026-12-15 瘦身退役，引用台账口径仍见 `knowledge-flow/references/capture-retrieve-distill.md` 的「引用台账」）；原先分散在「方案与根因」和「结果与结论」的两处单行摘要口径已作废。
- 稳定决策：无真实阻断时末尾顺序按引用台账分流——台账非空由知识引用收尾、改动点紧邻其前；台账为空由改动点收尾；真实阻断时两者都在阻断收口之前。
- 稳定决策：`knowledge-flow` 每次读取、创建、追加笔记成功后必须立即登记引用台账（笔记名、所在目录、本轮用途、`status`、操作、回读结果六字段）；台账是会话内事实，不写入知识库、不落盘项目文件。
- 稳定决策：只有真实读取成功的笔记可进引用表，检索命中未读取的一律不得入表；引用小节每一行都必须能回指一次成功返回的文件读/写调用。
- 稳定决策：笔记名一律取自读写笔记时所用相对路径的文件名部分。（原附带的「禁止使用 CLI 回显文本，因官方 CLI 回显中文乱码」理由已于 2026-08-12 随 CLI 链路废除而失效）
- 事实更新：知识库根目录已迁至 `D:\谷歌云盘\知识库\`，读写均通过标准文件工具直接完成，不再依赖任何 CLI 前置注册。
- 来源：`reasoning-summary-structure-rules/SKILL.md`、`references/summary-structure-template.md`、`references/conditional-sections-rules.md`（已随 2026-12-15 瘦身退役）、`knowledge-flow/references/capture-retrieve-distill.md`、`doc/2-需求/2026-08-04_总结知识引用清单_Obsidian引用可视化.md`（历史记录，已随 `doc/` 删除而不可达）、`doc/3-实施/2026-08-04_总结知识引用清单_实施周期21_Obsidian引用可视化.md`（历史记录，已随 `doc/` 删除而不可达）。
- 更新时间：2026-08-04。

## 总结异步任务分流规则（2026-08-21）

- 稳定决策（历史记录，`reasoning-summary-structure-rules` 已随 2026-12-15 瘦身退役，无承接方）：最终总结含条件小节 `## 🔄 后台异步任务`——本轮启动了后台异步任务（`run_in_background` 轮询 / CI 等待 / 长任务后台执行）时必选，位于「结果与结论」之后、「后续内容」之前；逐项写明任务标识、任务类型、轮询节奏、预计完成信号、结果回流渠道（系统通知 / 下一会话 / 用户指令）与用户等待语义。
- 稳定决策（历史记录）：该小节是「同步已完成 + 异步在跑」的收口信号——不是"任务未完成"、不是 `blocked`/`manual_handoff`、不触发「后续内容」、不让用户误判会话被阻断；`Stop` hook 校验认该小节为异步收口信号，缺失视为未收口。
- 稳定决策（历史记录）：WorkBuddy hooks 可提高触发准确率——`UserPromptSubmit` 注入 `additionalContext` 软提醒 + `Stop` 事件 exit code 2 硬校验（stderr 注入下一条消息强制补总结）；hook 配置在 `~/.workbuddy/settings.json` 或项目 `.workbuddy/settings.json` 的 `hooks` 字段，配置与脚本原见 `reasoning-summary-structure-rules/references/hook-integration.md`（已随瘦身移除）；hook 支持需真实任务实测（文档列了不等于桌面版真的触发）。
- 稳定决策（历史记录，2026-08-21 追加）：异步任务（轮询 / CI 等待 / 异步下载 / 异步发布 / 异步构建 / 异步子会话）必须**执行期登记宿主任务列表**——启动时 `TaskCreate`（条目描述三段式：做什么 + 任务标识 + 何时查看），启动/等待/回收三阶段用 `TaskUpdate` 推进（pending → in_progress → completed），禁止裸 `run_in_background` 当唯一进度可见手段；执行期契约原在 `autonomous-execution-rules`，收口期渲染与登记校验原在 `reasoning-summary-structure-rules`（两者均已随 2026-12-15 瘦身退役，无承接方）。「任务列表 UI 常驻未完成会话底部」属宿主产品诉求，不在规则仓库范围。
- 来源：`reasoning-summary-structure-rules/SKILL.md`、`references/summary-structure-template.md`、`references/conditional-sections-rules.md`、`references/hook-integration.md`、`autonomous-execution-rules/SKILL.md`（均已随 2026-12-15 瘦身退役）、WorkBuddy 官方 hook 文档（`workbuddy.cn/docs/ide/Features/Hooks`）。
- 更新时间：2026-08-21。

## 知识库可迭代更新规则

- 稳定决策：知识库从只增量补充改为可迭代更新。写入前必须显式判定 `补充` / `矛盾未裁决` / `取代` 三态之一；判为取代必须在同一轮内处置旧笔记，只写新笔记不处置旧笔记是禁止行为。
- 稳定决策：取代按旧笔记剩余价值分三档——仍有历史参考价值改 `status: superseded` 并标 `superseded_by`；完全失效且反向链接为 0 改 `status: archived` 后移动到 `90-Archive/`；内容错误或有害 `delete` 进回收站并在新笔记记录旧错误说法。
- 稳定决策：三档处置前必须先用 Grep 扫 `[[笔记名]]` 统计反向链接，引用数不为 0 时不得移动或删除，只能降级为标记取代；接替关系必须双向写入 `supersedes` 与 `superseded_by`，只写一侧视为治理未闭环。
- 稳定决策：`superseded` 与 `archived` 状态的笔记不得作为当前事实，检索命中时顺着 `superseded_by` 跳到接替笔记；执行失败案例笔记不适用三档处置，仍只能追加状态事件，禁止对该目录做移动与删除。
- 稳定决策：三档处置由 agent 自动执行，但每次改属性、移动、删除都必须在最终总结的知识引用小节如实登记。
- 已取代（2026-08-12）：原 bridge 16 命令白名单（`property-read`/`properties`/`property-set`/`move`/`delete`/`backlinks`/`files`/`orphans` 等）随 CLI 链路整体废除，改由标准文件工具完成；frontmatter 属性用 YAML 解析读写，反向链接与孤儿笔记用 Grep 扫 `[[wikilink]]` 统计。
- 已取代（2026-08-12）：CLI stdout 编码归因与 bridge `reconfigure(encoding="utf-8")` 修复随 bridge 脚本删除而失效；当前所有笔记读写显式指定 UTF-8。
- 已取代（2026-08-12）：`properties` 严格模式探测口径随 CLI 废除失效；文件存在性直接由文件系统判断。
- 关键事实：读取笔记元信息直接解析文件头部的 YAML frontmatter；部分笔记没有 frontmatter，取不到状态字段时按无状态处理。
- 来源：`knowledge-flow/references/conflict-staleness.md`、`references/capture-retrieve-distill.md`、`references/note-schema.md`、`scripts/audit_vault_knowledge.py`、`doc/2-需求/2026-08-05_知识库可迭代更新_冲突取代与废弃治理.md`（历史记录，已随 `doc/` 删除而不可达）。
- 更新时间：2026-08-05。

## PROJECT_MEMORY / PROJECT_STYLE 到知识库的选择性沉淀规则

- 稳定决策：`PROJECT_MEMORY.md`/`PROJECT_STYLE.md` 与知识库的"本地上下文 vs 跨项目知识库"边界不变；新增的是一条"单条可复用事实"选择性通道，不是整份文件同步或镜像备份，核心标准定义在 `knowledge-flow/references/project-memory-sync.md`。
- 稳定决策：判断是否跨项目可复用采用两层分工——初判层由 `memory-rules` 在写入条目的同一步骤完成，标准是"通用性删除测试"（去掉项目名、具体表名/字段名、具体服务名等专属信息后条目是否仍然成立）叠加类型白名单、适用范围显式标注为通用、状态为启用四条，全部满足才追加可选字段 `bridge_candidate: true` / `跨项目候选: 是`；这一步不写入知识库，不产生知识库副作用。
- 稳定决策：复核与落地层由 `knowledge-flow` 在既有"总结阶段捕获流程"（会话总结、阶段收口或最终回复前）完成，把候选条目作为新增信息来源纳入既有扫描，套用既有排除规则二次核验后，选择性沉淀到 `20-Knowledge/project-rules/`（来自 PROJECT_MEMORY.md）或 `20-Knowledge/code-style/`（来自 PROJECT_STYLE.md）；不新增知识库四态之外的第五种状态，只是"沉淀"分支下的新增信息来源。
- 稳定决策：去重固定为"先检索、命中则追加、未命中才新建"，知识库侧笔记只保留脱敏后的通用表述与 `source_refs` 来源引用，不摘录项目原文；命中声明同步补充识别信号，避免候选标记被漏判为"不适用"。
- 来源：`knowledge-flow/references/project-memory-sync.md`、`knowledge-flow/SKILL.md`、`knowledge-flow/references/capture-retrieve-distill.md`、`knowledge-flow/references/knowledge-layout.md`、`memory-rules/SKILL.md`、用户在 Plan Mode 确认的方案（`C:\Users\luode\.claude\plans\project-memory-md-project-style-md-obsi-fancy-wand.md`）。
- 更新时间：2026-08-05。

## 知识库承载体迁移与路径前缀规则

- 稳定决策：知识库承载体从 Obsidian vault `D:\obsidian_data` 迁移到 Google Drive 同步目录 `D:\谷歌云盘\知识库\`，多端同步交给 Google Drive 客户端。选择这条路线的原因是 Obsidian 的同步不如谷歌云硬盘方便，且知识库退化成普通 Markdown 文件夹后不再依赖 Obsidian 应用运行。
- 稳定决策：CLI 桥接层整体废除。`obsidian_cli_bridge.py`、`obsidian_cli_windows.ps1`、`distill_vault.py` 已删除，所有笔记的检索、读取、创建、追加、移动、删除统一改用标准文件工具，写入后回读校验取代原 `verified=true` 判据。原「不得用 `rg`/`Get-Content`/`Set-Content` 冒充 vault 操作」这条禁令方向已完全反转——文件工具现在是唯一正确通道。
- 稳定决策：笔记路径基准是**相对知识库根的裸相对路径**（如 `20-Knowledge/topic/note.md`），**禁止再加 `知识库/` 前缀**。根目录本身已经是 `知识库`，前缀叠加会生成嵌套目录 `D:\谷歌云盘\知识库\知识库\`。这正是 2026-08-12 发现嵌套目录的根因，且该错误约定在 Obsidian 时代就已存在（原 `D:\obsidian_data\知识库\知识库\` 同样是它的产物）。知识库现有 `INDEX.md` 的 wikilink 一直用的就是裸相对路径，是正确写法的既有证据。
- 稳定决策：`obsidian-knowledge-flow` skill 更名 `knowledge-flow`；每轮首条中间进度的状态字段由 `Obsidian:<检索/沉淀/不适用/阻断>` 改为 `知识库:<检索/沉淀/不适用/阻断>`。四态语义保留，只有 `阻断` 判据改为「知识库目录不存在或不可读 / 路径不合法 / 写入后回读不一致」。
- 关键事实：知识库内容治理同步完成——嵌套层 1 篇实质笔记合并回 `20-Knowledge/研发流程/`，4 篇已作废 Obsidian CLI 笔记与 Obsidian 默认欢迎页删除，2 处散落文件归位到标准布局，`INDEX.md` 死链与过期措辞清理，笔记总数 65→59，全库 wikilink 无新增死链。blog-data 系列笔记里的 "Obsidian vault" 是源 vault 的真实来源事实，按历史事实保留不改。
- 来源：`knowledge-flow/SKILL.md`、`knowledge-flow/references/file-operations.md`、`knowledge-flow/references/knowledge-layout.md`、`AGENTS.md`、`context-recovery-rules/scripts/bootstrap_agents.sh`、用户在 Plan Mode 确认的方案（`C:\Users\luode\.claude\plans\d-mellow-hippo.md`）。
- 更新时间：2026-08-12。

## 知识库检索准召与主题收敛规则

- 跨项目判据见知识库笔记 `知识库检索失效的三种模式与修法`（手写导航覆盖率必然衰减、分类目录自由生长会散落同一主题、纯结构化索引会漏检正文、索引新鲜度要自动处理）。
- 本仓库落地：检索第一跳固定为 `python knowledge-flow/scripts/knowledge_index.py query --keyword "<词>"`，覆盖全库，按六类结构化字段加正文匹配并返回命中原因；索引 `_index.json` 是可再生成物，过期自动重建。
- 本仓库落地：`20-Knowledge` 固定 7 个中文主题（项目、代码规则、工程实践、研发流程、AI协作、数据清洗、开发环境）加 3 个契约固定落点（`execution-failure-cases`、`project-rules`、`code-style`，保留英文因被其它 skill 硬编码引用）；有常驻断言锁定「实际目录 ⊆ 声明清单」。
- 本仓库落地：笔记路径一律为相对知识库根的裸相对路径，禁止带 `知识库/` 前缀（会生成嵌套目录）。
- 更新时间：2026-08-12（判据已迁知识库，此处只留本仓库落地口径）。


## 知识库沉淀触发与契约强制规则

- 跨项目判据见知识库笔记 `知识库沉淀失效的三种模式与修法`（触发条件不能是主观描述、契约要有机器强制、下游机制零使用往往是上游输入不可信、BOM 会让头部判定静默失效等）。
- 本仓库落地：沉淀触发硬信号清单在 `knowledge-flow/references/capture-retrieve-distill.md` 的「沉淀触发硬信号」；判断依据写进状态字段（如 `知识库:沉淀（命中信号2 推翻旧归因）`），只要求写明依据、不要求每轮必须有沉淀。
- 本仓库落地：头部合规入口是 `python knowledge-flow/scripts/knowledge_index.py check`，校验活动区必填六字段与状态枚举，不合规返回非零退出码可当闸门；`90-Archive/` 按只读归档豁免。
- 本仓库落地：冲突候选归组条件为「(同主题 且 共享标签 ≥2) 或 标题相似度 ≥ 0.72」，下限常量 `MIN_SHARED_TAGS` 有断言锁定；标题相似度是跨主题例外通道。
- 更新时间：2026-08-12（判据已迁知识库，此处只留本仓库落地口径）。


## 代码风格规则生效层级规则

- 跨项目判据见知识库笔记 `规则与共用定义的落点决定其有效性`（规则要落在动作前会被读取的入口才生效，四层落点效力分层）。
- 本仓库落地：写码前强制加载入口是 `code-style-consistency-rules/references/user-style-feedback-library.md` 的 active 条目；Go 改动默认补读 `references/go-coding-rules.md`。只写 `SKILL.md` 正文或 `consistency-examples.md` 等于放在事后复盘层，拦不住生成。
- 本仓库分流：跨项目通用偏好走 `style-feedback-workflow.md` 的 candidate→用户确认→active 流程写入全局反例库；项目专属一次性约定才走 `PROJECT_STYLE.md`（边界依据 `memory-rules/SKILL.md` 的「项目风格记忆」节）。
- 更新时间：2026-08-12（判据已迁知识库，此处只留本仓库落地口径）。


## 代码质量九维治理规则（吸收优先）

- 稳定口径：AI 辅助开发的代码质量治理按九维落点分流（架构与模块划分 / 编写习惯与风格 / 注释与定义位置与命名 / 引用方式与包别名 / 静态风格命名与位置 / 函数签名 / 结构体按作用分层 / 纯转换工具函数落点 / 工具函数索引文档规范）；发现内容缺口时**吸收优先**——补 reference，不新建 skill（依 `skill-governance-rules` 的落点与裁决口径）；节奏为「先补规则内容，后处理风格回归编排时机」。
- 本仓库落地：函数签名与定义位置已随 2026-12-15 瘦身并入 `code-conventions-rules` 的「可读性与结构清晰度」（参数顺序 ctx → 必填 → 可选；数量语义优先，同源 ≥3 建议收、含可选/扩展字段必收；命名 `XxxParams` / `XxxOptions`；局部变量函数开头集中、包级变量/常量/专属私有类型集中在 import 后且所有函数之前、函数导出在前私有在后且新增追加到所属组末尾，与 `code-style-consistency-rules` 的 `go-coding-rules.md` 约定配套），行数与参数数量阈值唯一见 `package-structure-rules/references/structure-general.md`；结构体角色分层 `package-structure-rules/references/struct-role-layering.md`（角色谱系与落点表 + 引用面从小到大判定 + 按语言生态 Go/Java/TS/Python 差异）。
- 本仓库落地：**公共工具索引唯一合法落点 = 根 `项目设计.md` 的 `## 公共工具索引` 小节**（契约归 `code-conventions-rules` 的「复用与封装」条款）。`utils/<pkg>/README.md` 不可用（Catalog `allowed_extensions` 只含源码扩展名）；历史 `doc/1-架构/3-模块职责.md`（历史记录，已随 `doc/` 删除而不可达）。纯转换函数（确定性 / 无副作用 / 无 IO / 无项目依赖）必进根 `utils/<pkg>/`，一旦需项目依赖降级 `common/util/<函数>.<ext>`。
- 更新时间：2026-09-11（2026-12-25 同步文件内导出/私有分组布局口径）。
## 工作区全量提交与拆分口径规则（2026-12-13 固化）

- 提交拆分口径: 「所有文件提交 git」等于把所有合法、应纳入版本管理的现有改动全部提交，但必须按业务目标拆成可审查的提交。互不相关的业务目标拆多笔；同一业务目标的实现、测试与项目记忆/根 `项目设计.md`/`README.md` 同步文件合为一笔，不额外拆 `chore`。宿主演示备份、临时脚本、缓存与 `.tmp*` 不属于合法提交内容。
- 共享脚本按业务拆 hunk 的反例: 多个业务共用一个权威源文件时（如 `context-recovery-rules/scripts/bootstrap_agents.sh` 同时注入三个规则章节），按 hunk 拆成多笔会产生不自洽的中间态——注入章节必须与规则文件里的章节一一对应，中间态会丢失对应关系。此类共享文件必须与全部相关业务合并为一笔提交。
- 本仓库落地: 编译标记实际在 `frontend-design/component-library/package.json`（根 `package.json` 无 `build` 脚本），`pre_commit_gate.sh` 会在根目录报「N/A: 未检测到代码项目标记」，需另跑子目录 `npm run build` 补真实退出码证据，不能把 N/A 当作编译通过。
- 本仓库落地: 全仓扫描守卫（`test/shared/layout_policy.py` 的 `SCAN_IGNORED_DIRECTORIES`、`test/shared/asset_eol_health_test.py` 的 `EXCLUDED_DIRS`）必须排除项目根 `worktree/`；新建任何规定 worktree 落在项目根的 skill 时，同步在这两处补排除项，否则资产治理守卫会误报本地 worktree 实体目录。
- 记忆文件恢复口径: 对记忆文件执行 `git checkout --` 会连带覆盖其他会话遗留的未提交内容。恢复时优先用会话快照里的完整 diff（`git apply`）并用 `git hash-object` 与快照记录的 blob 哈希对账；diff 被截断时先核验其他可信来源，不凭记忆手写。
- 本仓库落地：归档触发条件是「与」关系，日期小节超过 3 个**且**字节超过 40,000 才强制归档，只满足其一时不强制。`AGENTS.md` 与 `bootstrap_agents.sh` 两处必须同步维护同一句口径，否则 bootstrap 重新注入会把规则文件覆盖回旧文案；改完跑一次 `bootstrap_agents.sh --repo <绝对路径> --target default` 验证幂等（重跑字节不变）。
- 通用口径: 根目录扫描类脚本一律要排除隐藏文件（`.` 前缀，含 `.tmp*` 临时产物），否则产物会收录未跟踪的临时文件链接，克隆后直接断链。
- 更新时间：2026-12-13。
## 删除即干净口径（2026-12-20 固化）

- 稳定决策：规则、模板、生成脚本、`项目设计.md` 活跃描述删掉某项内容后只写正向现状，不补写「不再维护 X」「已删除 Y」「已退役」等否定式墓碑说明；判据归 `code-conventions-rules` 的「删除即干净，不留历史说明」，收口闸门 7.1 联动核验。
- 本仓库落地：`context-recovery-rules/scripts/bootstrap_agents.sh` 的 `create_rule_file` 只生成 `> 所有 AI 工具统一读取本文件。`；守卫测试在 `test/context-recovery-rules/bootstrap_agents_test.py`（AGENTS 前言墓碑词）与 `test/shared/meta_rule_purge_test.py`（活跃规则墓碑残留）。
- 更新时间：2026-12-20。
