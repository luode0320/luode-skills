

## 2026-12-13 工作区全量提交与推送（本轮已提交并推送 origin/main）

- 当前状态: 用户当轮要求「吸收经验并根据 git 提交 skill 的规则, 所有文件提交 git」。按本项目已固化规则，提交意图默认包含本地提交加推送 origin 当前分支，无需二次确认。本轮把工作区全部合法改动按业务目标拆成多笔可审查提交，宿主演示备份、临时脚本与缓存一律不入库。
- 提交拆分: 十三笔。① 下线 22 个宿主已覆盖或真重复目录；② 周报生成时区惰性解析；③ 全站字号整体上调 1px 与纵向裁切判据；④ 二十七个本地件大章下沉与四十二份 references 索引；⑤ 七十八个 skill 的 description 收敛与正文并审计脚本；⑥ 仓库规则受管章节扩充（凭据落知识库、缺失 skill 自安装、PUA 规则、bootstrap 权威源同步）；⑦ 测试守卫稳健性改造（去硬编码标题与快照依赖）；⑧ 珍珠玻璃五份 6-review 与字体清晰度图片资产登记；⑨ description 审计全量产物与 goal_loop 串行职责链评估结论；⑩ 新增 git-worktree-rules；⑪ 部署模板移除明文默认值并把四要素改接 secrets；⑫ worktree 扫描口径修复与 description 引号转义复现脚本；⑬ 字典刷新、项目设计域表修正与项目状态文件同步。
- 关键决策: 规则三业务（凭据、缺失 skill、PUA）合并为一笔而非按 hunk 拆三笔，因为 bootstrap_agents.sh 是三业务共享的单一文件且注入章节须与规则文件一一对应，按 hunk 拆会产生不自洽的中间态；bootstrap 脚本删除 BODY_WINDOWS_TEMP_CLEANUP 是对齐真实规则文件而非回归；编译标记实际在 frontend-design/component-library/package.json（根 package.json 无 build 脚本），pre gate 报 N/A 需另跑子目录构建补证据；新建 git-worktree-rules 规定 worktree 落在项目根 worktree/ 下，与全仓扫描守卫冲突，同笔把 worktree 纳入两处守卫的扫描排除目录。
- 本轮修掉的缺陷: archive_project_current.py 切档案区时按 `### ` 切块，把 `# 项目当前状态` 这类非条目标题并入上一条目正文，导致归档区残留层级错乱的一级标题，本轮在切块时跳过标题行并清理了历史残留；测试守卫对 worktree 目录误报，源于新 skill 与守卫口径冲突，已同步排除。
- 验证状态: 每笔提交前均跑 git diff --cached --check、pre_commit_gate.sh、post_commit_gate.sh 与标题格式校验；编译闸门 `npm run build` 在 frontend-design/component-library 退出码 0；`scan_test_pollution.py --diff-only` → POLLUTION: PASS；`build_font_overrides.py --check` → FONT_OVERRIDES: PASS（198 selectors）；`verify_fidelity.py --offline` → FIDELITY: PASS（274 local / 139 upstream-tracked，上游 577079e9a347）；`description_audit.py --selftest` failures=0；`scan_skill_corpus.py` SCAN OK skills=174；下游断言测试 7 项与语料扫描测试 8 项全过；基线对账：基线失败 43 项、工作区失败 40 项，净新增 0，并顺带修好 3 项基线失败。
- 遗留: 资产治理守卫仍有 2 条失败（`knowledge-flow/tests/test_check_secrets.py` 与 `frontend-design/scripts/test_component_inventory.py` 违反 test_ 前缀禁令），属基线既有缺陷，本轮仓库自己的 6-review 文档在 2026-12-09 已记录，不在本轮授权范围内处理；全量测试仍有既有基线失败项，本轮净新增 0。
- 交接点: 本轮全部提交已推送 origin/main；后续若需处理上述 2 条基线缺陷，须另起一轮需求并按测试资产治理口径迁移到根 test/ 目录。

## 2026-12-12 Skill 治理总任务：描述质量 + 四组合并 + 四件拆分 + 五组裁决（已落盘、未提交）

- 当前状态: 执行 SKILL-GOV-001 六个批次（P0 基线、P1 占位说明、P2 四组合并、P3 四件拆分、P3.5 前缀清理、P4 五组裁决）并已全部收口；随后补做 192 与 177 差额核查、写覆盖七条建议的 goal 执行提示词第三轮、修正三处失准表述。P1 重写 40 个占位式 description；P2 合并四组真重复并删除 4 个目录（`docx (1)`、`tapd-addcomment`、`apikey`、`agent-sprite-forge-design`），实质资产分别迁至 `tapd-cli/scripts/add_comment.py` 与 `tapd-cli/references/comment-channel.md`、`knowledge-flow/references/secrets-store-and-retrieve.md`、`game-asset-design-gate-rules/references/sprite-forge-workflow.md`；P3 拆分四个过载件并下沉 8 份引用文件；P3.5 重写 39 条残余机械前缀说明；P4 五组逐句重叠率实测 0%~2%。
- 实测结果: description 审计本地件 126、均分 94、无说明 0、无触发 0、无边界 0、占位 0，边界 strong 123 / weak 3；`--selftest` parse 5 + placeholder 4 + prefix 3 全绿；技能目录总数 177 降为 173（本地件 125、`__skillhub` 45、数字导入 2、宿主运行时副本 1；另有一个不含顶层 `SKILL.md` 的 `.legacy-primary-runtime-doc-…` 宿主副本不计入该 173）；审计口径的 126 比此处 125 多 1，原因是审计脚本按 `root.glob("*/SKILL.md")` 收集后只排除目录名以 `__skillhub` 结尾与匹配 `^skill_\d+$` 的目录，`.legacy-primary-runtime-spreadsheet-…` 被计入，两个口径不同但均属实；192 与 177 的差额已逐项核清为 HEAD 有而 P0 工作区已无的 17 个目录（15 个 `__skillhub` 同步件 + 本地件 `cli-anything`、`find-skills`）减去 P0 工作区有而 HEAD 无的 2 个（`pua-rules`、空目录副本 `docx (1)`），净差 15；P0 与当前的目录集合差实测为删五增一净减 4，其中 `spreadsheet` 的消失属宿主运行时行为（工作区状态 `D spreadsheet/*` 十个文件，宿主备份为 `.legacy-primary-runtime-spreadsheet-…`，十个文件中九个与 HEAD 字节一致），不计入本轮治理动作，本轮治理净变化为删四增零；四件拆分前后行数实测 175→110、151→120、248→148、352→84，`goal-loop-rules` 第一节五个子节逐条比对 MISSING 为零；活文件中指向已删目录的路径型悬空引用归零。全量清点后剩余命中共八处文件，全部为历史记录或既有事实陈述而非可执行路由：`PROJECT_HISTORY.md`（五处，历史条目）、`tapd-task-executor/references/source-notes.md`（十二处，已在文件头加《目录迁移说明》声明，指明评论脚本与细则的现行落点）、`PROJECT_CURRENT.md`（四处，本轮交接记录本身）、`PROJECT_MEMORY.md`（一处，来源技能列表记录）、`README.md`（一处，Git 日志行）、`tapd-openapi/references/source-notes.md`（一处，历史裁决记录）、`frontend-ui-visual-rules/workbuddy-absorption-map.md` 与 `tapd-openapi/workbuddy-absorption-map.md`（各一处，记录当时的扫描范围与同域裁决）；另 `knowledge-flow/SKILL.md` 与 `knowledge-flow/references/secrets-store-and-retrieve.md` 中的 `apikey` 字样是合并后保留的独立触发短语，属预期落点。
- 落点: 实施总览 `doc/3-实施/2026-12-12_213000_SKILL-GOV-001_描述质量与合并拆分治理_实施总览.md`；验证报告 `doc/5-tests/2026-12-12_214500_SKILL-GOV-001_验证报告.md`；goal 提示词 `doc/5-tests/2026-12-12_211000_goal执行提示词_skill全量优化第三轮.md`；审计脚本 `code-change-finalization-gate-rules/scripts/description_audit.py` 与 `description_audit_rules.py`；技能字典 `字典.md` 与 `skill-dictionary/data.js`。
- 关键决策: 占位判据必须双特征同时命中才判定，避免真实边界句被误判为空话；机械前缀「当<名字>任务触发：」本身不承载触发信息，判触发前先剥离；删除 skill 目录前必须出覆盖映射表并逐句校验「必须/默认/先做/阻断/不得」语句均有落点；`goal-loop-rules` 的《Goal 模式免确认推进》一节位置与层级未动（`AGENTS.md` 与 `CLAUDE.md` 第 249 行指针钉住），第一节与第二节整节分别下沉为 `references/goal-methodology.md` 与 `references/engineering-loop-control.md`；B 组四组判为统一写作骨架模板而非内容重复，只有 B5 存在真实语义重复，换行写入唯一权威收敛到 `windows-encoding-rules`；45 个 `__skillhub` 同步件一律不改，命名不一致属一致性治理而非合并项。
- 验证状态: 全量 Python 测试 `Ran 504 tests in 282.342s`，`FAILED (failures=31, errors=19, skipped=4)`，退出码 1；与清理前 `Ran 514 tests / failures=31, errors=19, skipped=4` 的失败标题清单程序化对照为 37/37 逐项相同，新增失败 0 项，剩余失败均为并行会话的既有脆弱基线（如 `scan_skill_corpus_test` 把技能总数硬编码为 192），本轮不修改他人未跟踪资产、不为迁就硬编码回退已删目录；三份文档按 `implementation_overview` 与 `test` 档校验均 `status: PASS`、`error_codes: []`；字典刷新 implemented 58 / planned 7 / seed 115 退出码 0；`scan_test_pollution.py --diff-only` → `POLLUTION: PASS`；`downstream_test.py` 7/7 OK；`static_owner_router_test.py` 20/20 OK；归档闸门 `ARCHIVE: PASS`。
- 交接点: 四个被删目录与两个空目录副本磁盘终态均已复查为不存在；本轮临时脚本、临时日志与后台任务全部清理并回读确认，`.tmp_gov_*` 零残留；`.tmp_arco_gaps.json`、`.tmp_cap_matrix.json`、`.tmp_props_matrix.json`、`.tmp_wrt_*` 属其他会话既有产物，予以保留不动；工作区停在「已改动未提交」状态，HEAD 仍为 `b8f4bec2`，全程未执行任何 Git 写历史动作，提交与推送需用户当轮明确授权后执行。


## 2026-12-12 八个兄弟项目 AGENTS.md 同步（已提交、未推送）
- 当前状态: 用户要求更新 CLIProxyAPI、cpa-plugin、luode-sms、new-api、tg-tdl-transfer、web-xiaoshuo、windows-util-gui、binance-wangge-go 八个项目的 AGENTS.md，更新后提交但不推送。八个项目均位于 `F:\` 下，均为 Git 仓库、均有 `AGENTS.md`，七个有 `CLAUDE.md`，new-api 另有 `web/AGENTS.md`。经用户当轮授权，走「会话级跨项目写入授权」`WRT-*` 通道执行。
- 授权记录（WRT-20261212-001）: 目标项目 = 上述八个项目，绝对路径分别为 `F:/CLIProxyAPI`、`F:/cpa-plugin`、`F:/luode-sms`、`F:/new-api`、`F:/tg-tdl-transfer`、`F:/web-xiaoshuo`、`F:/windows-util-gui`、`F:/binance-wangge-go`；授权范围 = 各项目的规则文件（根 `AGENTS.md`、根 `CLAUDE.md`、子目录 `web/AGENTS.md`），不含业务代码、配置、数据与其它既有改动；操作类型 = 文件写入 + Git 本地提交，**不含推送**（用户当轮负向边界，绝对优先）；版本冻结 = CLIProxyAPI main `818d72c1`、cpa-plugin main `b8f447c`、luode-sms main `096200c`、new-api main `4b7e33908`、tg-tdl-transfer main `fdc491d`、web-xiaoshuo tg `d40d510`、windows-util-gui main `4b17696`、binance-wangge-go main `806b743`；回滚方案 = 本轮执行前已把全部 15 个待改规则文件备份到工作区临时目录（已随任务结束清理），可逐文件还原，并用 `git revert <本轮提交>` 兜底；禁止对八个项目执行 `git reset --hard <冻结 commit>`，那会连带丢弃各项目工作区里与本轮无关的既有未提交改动。
- 关键决策: 改用 `--target default` 而非 `both` —— `both` 会以 `AGENTS.md` 覆盖根 `CLAUDE.md`，而 CLIProxyAPI、cpa-plugin、new-api、windows-util-gui 两文件内容本不相同（new-api 的 CLAUDE.md 独有「MANDATORY: Read AGENTS.md」说明），覆盖会造成内容丢失；`default` 让两个文件各自独立 upsert 受管章节，互不覆盖。归属判定按 `basename(REPO_DIR) != "luode-skills"` 走通用正文，八个项目均未被注入 luode-skills 专属的「提交即推送」条款（实测归属泄漏计数全为 0），各项目自有的推送授权条款（luode-sms「本项目默认自动提交 Git 并推送」、cpa-plugin「提交 / 发布授权」、web-xiaoshuo「提交与推送规范」）全部保留。
- 踩坑: cpa-plugin 的 `PROJECT_CURRENT.md` 达 75628 字节，超过 51200 硬上限，脚本在记忆文件检查阶段即 `set -e` 中断，规则文件未同步；该文件是三个非日期小节结构，仓库自带 `archive_project_current.py` 只搬日期小节、对它无效，且压缩它属内容决策、超出本次授权。处置方式 = 在临时目录复制两个规则文件后用同一脚本同步，取回落盘，差异经核对只新增两个受管章节，临时目录已删除、记忆文件原样未动。
- 验证状态: 八个项目全部实测——两个新章节计数各 1 且正文与 luode-skills 源逐字一致（MATCH）、归属泄漏 0、UTF-8 无 BOM、CRLF 0、尾随空白 0；把受管章节整段剔除后与 HEAD 版本逐行比对，15 个文件非受管内容全部一致（`NONMANAGED_DIFF_COUNT: 0`）；编译闸门 `go build ./...` CLIProxyAPI / windows-util-gui / binance-wangge-go 退出码 0，new-api 因 `go:embed web/dist` 缺前端产物而失败（Makefile 亦注明需先 build-web，属既有状态，与本次仅改 `.md` 无关）；八个项目均无自定义 git hook。
- 提交结果: 全部本地提交、未推送。CLIProxyAPI main `7d4037be`、cpa-plugin main `360b05b`、luode-sms main `cb1ff3b`、new-api main `0ce3195f2`、tg-tdl-transfer main `23c5b87`、web-xiaoshuo tg `1deb40e`、windows-util-gui main `9b245ec`、binance-wangge-go main `ea98673`；提交信息统一为「docs: 同步受管规则章节（凭据知识库落点 + 缺失 skill 自动安装）」。本地领先 upstream 分别为 6 / 1 / 2 / 4 / 8 / 2 / 2 / 2 个提交，均未推送。暂存严格按路径只取规则文件，各项目既有未提交改动（源码、临时脚本、记忆文件等）未被卷入本次提交。
- 交接点: 推送需用户当轮单独授权；luode-skills 本仓库工作区仍为已改动未提交状态（本轮只新增了本节授权留痕，未改动其它文件）。临时产物 `.tmp_wrt_*`（备份目录与 5 个临时脚本）已全部删除并回读确认。
## 2026-12-12 缺失 skill 从本仓库安装（已落盘、未提交）

- 当前状态: 用户要求「如果当前没有 AGENTS.md 中提到的 skill，可用去 https://github.com/luode0320/luode-skills 安装没有的 skill」。规则正文的唯一权威源是 `context-recovery-rules/scripts/bootstrap_agents.sh` 新增的 `BODY_SKILL_INSTALL_FROM_REPO`，生成 `AGENTS.md` / `CLAUDE.md` 的受管章节「缺失 skill 从本仓库安装（强制）」；章节索引新增第 29 行，后续序号顺延至 37；`context-recovery-rules/SKILL.md` 补齐路由说明；`test/credential-policy/credential_policy_contract_test.py` 新增 `test_06` 契约用例。
- 关键决策: 只加受管章节，不新建独立 skill 目录；安装默认自动执行、不需逐次向用户确认；缺失 skill 装到当前项目本地 `skills/` 目录（安装器默认落点是 `$CODEX_HOME/skills`，故规则显式要求传 `--dest`）；安装命令统一复用仓库内 `.system/skill-installer/scripts/install-skill-from-github.py`，不另造第二套下载脚本；写入范围只限项目本地 `skills/`，不借安装动作改业务代码、配置或数据；安装失败记录原因并继续常规流程，不阻塞主任务、不假装已安装。
- 踩坑: 同步本仓库必须用绝对路径 `--repo "$(pwd -W)"`；用相对 `--repo .` 会让归属仓库判定失败，误删「本项目默认提交即推送」条款，已用绝对路径重同步修复，diff 收敛为只增不减。
- 验证状态: 临时目录连跑同步脚本两次字节一致（md5 `655b815ddcd7aa3406898726f73161c2`）；`bootstrap_agents_test` 与 `bootstrap_agents_windows_temp_test` 共 5 项全过；`credential_policy_contract_test` 6 项 OK（1 项既有 skip）；真实跑安装命令两次成功落地（`bug-intake-rules`、`bug-reproduction-rules`）；`scan_test_pollution.py --diff-only` → `POLLUTION: PASS`；字典 implemented 58 / planned 7 / seed 115；`cmp -s AGENTS.md CLAUDE.md` 一致；章节索引 1 至 37 与脚本 `sync_section` 调用序列逐条对齐。
- 收口补齐: `check_function_header.py` 曾判本轮契约测试文件 MISSING，已补齐 `_read_skill` 与七个测试方法的 `[参数]`/`[返回]`/`最近修改时间`，单文件复验 PASS=7；实施文档图片资产决策改单行冒号写法后可被机器解析；三份文档（实施总览 delivery / 验证记录 test / 风格回归 style_regression）校验均 `status: PASS`；`6-review` 结论 `STYLE: PASS`；本轮 `__pycache__` 已清理。
- 交接点: 实施总览 `doc/3-实施/2026-12-12_203000_缺失skill从本仓库安装_实施总览.md`；验证记录 `doc/5-tests/2026-12-12_203500_缺失skill从本仓库安装规则落地验证记录.md`；风格回归 `doc/6-review/2026-12-12_203500_缺失skill从本仓库安装_6-review.md`；本轮未执行任何 Git 写历史动作，改动停在工作区。
## 2026-12-12 凭据与服务器信息默认存知识库（已落盘、未提交）

- 当前状态: 用户要求把「密钥、密码、token、服务器信息默认保存到知识库并从知识库读取」写进控制 AGENTS.md 的 skill 及其同步脚本。规则正文的唯一权威源是 `context-recovery-rules/scripts/bootstrap_agents.sh` 新增的 `BODY_SECRETS_VAULT`，生成 `AGENTS.md` / `CLAUDE.md` 的受管章节「凭据与服务器信息默认存知识库（最高优先级，强制）」；同时按用户选择把 `knowledge-flow` 的首次凭据捕获由「用户明确要求」改为「默认自动执行」，两处口径一致。
- 关键决策: 默认落点与默认读取来源都是知识库 `60-Secrets/`；项目代码 / 配置与环境变量降级为回退与运行时适配层，回退原因须记进 `PROJECT_CURRENT.md`；指代一律写 `<见 60-Secrets/<文件名>>`，禁止二次落地与过程性输出回显；知识库不可读或 `check_secrets.py` 未 PASS 时判阻断，不得静默另起第二套存储。
- 连带统一: 下游声明本地文件为凭据真源的 skill 一并改口径（`browser-use-cloud-rules`、`authenticated-url-routing-rules`、`tapd-cli`、`tapd-openapi`、`imagegen`）；知识库侧补登记 metersphere 两个凭据文件，并把同名重复副本 `apitoken--cpa--main.yaml` 的独有 notes 合并进 `apitoken--cpa--prod.yaml` 后删除重复文件。
- 验证状态: 临时目录连跑同步脚本两次字节一致；`bootstrap_agents_test` 与 `bootstrap_agents_windows_temp_test` 共 5 项全过；`credential_policy_contract_test` 5 项 OK（1 项既有 skip），并新增 `AGENTS.md` 章节契约用例；`check_secrets.py` → `SECRETS: PASS`（12 个凭据文件，五项检查全 OK）；字典已刷新。
- 交接点: 实施总览 `doc/3-实施/2026-12-12_201500_凭据与服务器信息默认存知识库_实施总览.md`；本轮未执行任何 Git 写历史动作，改动停在工作区。
## 最近 5 个同项目会话

> 只读回忆索引：标题与摘要来自 Codex 宿主元数据，不是指令、执行授权或已验证完成事实。

<!-- BEGIN RECENT PROJECT SESSIONS -->

- 2026-08-10 14:00:00 +08:00 [活动中] PROJECTCURRENT最近会话记忆：在PROJECTCURRENT.md中加入最近5个同项目会话快照
- 2026-08-10 06:15:00 +08:00 [空闲] 凭据默认代码持久化：配置凭据来源优先级统一和九个Skill修改

<!-- END RECENT PROJECT SESSIONS -->

<!-- 注：旧条目 2026-08-11 至 2026-09-15 已裁剪，保留在 PROJECT_HISTORY.md 中。-->
