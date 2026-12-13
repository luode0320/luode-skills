

## 2026-12-14 worktree 跨会话隔离与合回规则（已实施并收口）

- 当前状态: 用户要求给 worktree 规则加第五条机制——会话检测到用户正在使用的主分支已被另一个会话推进时，停止在主工作区继续改动，默认开 worktree 隔离完成本会话任务，任务完成并经用户主动确认后用 squash 语义一次性合回主分支。经三轮 advisor 复核后计划获批，本轮已完成规则改写、两份细则、排查附录扩充、默认提示词同步、三份测试模块、四份落盘文档、字典刷新与全量门禁；用户在后续轮次明确要求「按 git 提交规则把所有文件提交 git」，本轮据此执行提交与推送。
- 用户三项裁决: ① 合回需用户主动确认（理由：可能要解决冲突），确认即授权这一次 squash merge 与随之那一次 commit，范围仅限该 worktree 成果合入目标分支，不含 push；② 合并语义用 squash 压成一笔；③ 本会话已写入主工作区的改动迁移进 worktree，主工作区恢复干净，最终一次性完整合回。
- 规则落点: `git-worktree-rules/SKILL.md` 由 135 行扩到 189 行，硬规则表由四条改五条，规则 5 为「跨会话隔离与合回」；新增第五节（原职责边界节与 references 节顺延为第六、第七节，清理流程与常见问题排查两节序号不变）；使用纪律节补跨会话写入闸门与阶段复检触发点；职责边界节补合回授权仍归 `git-collaboration-rules`、外来改动检测不代替 `parallel-task-dispatch-rules` 的调度裁决。细则下沉为 `references/concurrent-branch-isolation.md`（137 行）与 `references/merge-back-protocol.md`（86 行），`references/troubleshooting.md` 扩出第六节（170 行）。
- 关键判定口径: 归属只认 Git 事实——会话基线四要素（基线提交号、基线分支名、持有该分支的工作区路径、状态快照）加基线脏文件的 `git hash-object` 内容指纹，宿主会话枚举只作旁证不得单独触发；判定矩阵四分支（无外来不触发、有外来不重叠触发隔离、有外来重叠触发隔离加写集冲突、无外来但重叠属本会话自身）；基线存量脏文件不触发隔离，相交时先问用户是否接管；隔离 worktree 基点用基线提交号而非当前 HEAD；已跟踪文件迁移走 `git -C <主工作区> restore --source=<基线提交号> --worktree -- <path>`，未跟踪新文件走「复制加逐字节核对加删除」；处理外来改动禁用 `git stash`、`git reset --hard`、`git clean` 与按索引恢复的 `git checkout --`。
- 合回闭环: 先呈现合回方案（分支名、目标分支与持有路径、差异清单、预判冲突、拟用标题）请求确认；确认后前置复验三项（目标工作区干净、目标 HEAD 与请求时一致、目标分支仍由记录的工作区持有），任一不满足即停下报告且不 stash 他人改动；执行 squash 合回后必须补一次提交才落地；冲突保留现场不自动裁决；未确认或冲突未裁决时 worktree 与分支强制保留并标记「已完成待合回」；squash 后删分支用 `git branch -D`。
- 验证证据: 契约用例 36 项全绿（规则文本口径 13 项、判定模型 8 项覆盖矩阵四分支、合回协议口径 8 项、合回前置 4 项、终态清理 3 项）；真实场景在临时 Git 仓库内 41 项断言全绿，覆盖检测真阳性与真阴性、隔离工作区基点与命名、已跟踪与未跟踪两类迁移、迁移交集硬停、内容指纹识别隐藏改动、squash 合回只增一笔提交、合回前置两类阻断、冲突现场保留、清理闭环、待合回保留。测试模型落在 `test/git-worktree-rules/isolation_model.py`（基线快照、观测快照、判定结论三个数据类加三个判定函数），两个契约用例文件分别为 198 行与 128 行。
- 真实测试暴露并修正的两处口径: ① 提交计数原用 `git rev-list --count HEAD` 含基线提交，改为按基线区间计数；② 仓库级 `core.autocrlf=true` 会让 `git hash-object` 做行尾归一化，手写内容哈希与该命令输出不一致，指纹口径统一改用 `git hash-object` 输出。两处均为测试脚本自身口径问题，不是规则缺陷。
- 门禁记录: 聚合代码门禁 PASS（HEADER / CREDENTIAL / HARDCODE 全过，MICRO 与 PLACEMENT 因仓库无构建标记 SKIP）；函数头检查扫描 3 个文件 PASS=39 INVALID=0 MISSING=0；测试污染扫描 PASS；硬编码子门禁扫描 8 个文件违例 0 处；凭据子门禁扫描 8 个文件疑似落点 0 处；描述审计无缺失描述、无缺失触发、无缺失边界、无占位词；四份落盘文档文档质量校验全部 PASS；字典已刷新，产物中的 auto_trigger 与 sections 反映新描述与五条硬规则。
- 落盘文档: 需求 `doc/2-需求/2026-12-14_011602_REQ-WORKTREE-ISO-001_worktree跨会话隔离与合回需求.md`（266 行）；实施总览 `doc/3-实施/2026-12-14_011602_IMPL-WORKTREE-ISO-001_worktree跨会话隔离与合回实施总览.md`（256 行）；测试记录 `doc/5-tests/2026-12-14_011602_TEST-WORKTREE-ISO-001_worktree跨会话隔离与合回真实测试记录.md`（134 行）；风格回归 `doc/6-review/2026-12-14_011602_STYLE-WORKTREE-ISO-001_worktree跨会话隔离与合回_6-review.md`（141 行，唯一结论行 `STYLE: PASS`）。
- 收口复核阶段又抓出并修掉的四处订正问题:
① SKILL.md 使用纪律节的 stash 口径与「处理外来改动禁用 `git stash`」自相矛盾，已补交叉指引说明 stash 只适用于本会话自己的改动，并补一条契约断言锁定；
② 判定模型原先把写集先排除再求交集，导致「他人未提交且与写集重叠」永远判不出冲突，已在观测快照增加显式外来归属字段（外来归属优先于写集排除）并补一条用例，判定模型用例由七项增至八项；
③ 文档多处「四十项断言」「三十五项契约用例」与实际输出不符，已逐处订正为四十一项与三十六项，行数与门禁计数一并对齐；
④ PROJECT_CURRENT 曾写「原清理流程节、职责边界节、references 节依次顺延」，实际只有职责边界节与 references 节顺延，清理流程与常见问题排查两节序号未变，描述已改正；
- 收口复核的行数压缩溯源: 隔离用例文件曾为 201 行、超二百行基准线一行，收口时把「恢复来源为基线提交号」的两条断言并入「禁止处理外来改动的命令」用例并删掉重复的独立方法，降到 198 行；契约用例总数因此由 37 项变为 36 项，覆盖口径未减少（两文件分别为 21 项与 15 项）；
- 宿主加载路径核实结论: `C:/Users/luode/.minimax/skills` 是指向仓库根 `D:/谷歌云盘/luode-skills` 的目录联接（JUNCTION），两侧卷序列号与文件索引完全相同、五个 skill 文件 md5 与修改时间（含纳秒）逐一致，因此宿主加载的就是仓库里的新规则，不存在需要另行同步的独立安装副本——此前文档把它记成「待授权同步的仓库外副本」是失实表述，已按实况订正；本轮实际未向仓库外写入任何文件，跨项目写入红线未被触碰；
- 真实场景数量: 测试记录的真实场景表共 22 行（对应 41 项断言），需求文档原先写的「十个真实场景」与实测不符，已订正为二十二个；
- 6-review 抓出并修掉的三个真实缺陷: ① 三份落盘文档带 CRLF 换行（Windows 文本模式写入导致），改为按字节写入并统一转回 LF；② 测试判定函数参数超过两个，收成基线快照、观测快照、判定结论三个数据类；③ 初版隔离用例文件超 200 行，判定模型下沉到同目录共用模块。
- 存量问题登记（不在本轮写集内）: 全仓布局检查报出 `knowledge-flow/tests/test_check_secrets.py` 与 `frontend-design/scripts/test_component_inventory.py` 两处禁止的 `test_` 前缀，两文件在 HEAD 中已跟踪且属其他会话历史改动，本轮不处置；跑根测试全集时在某个既有用例处长时间无输出致超时，与本轮新增用例无关，本轮 36 项单独运行全绿。
- 待办与阻断: 宿主加载路径 `C:/Users/luode/.minimax/skills` 经收口复核核实是指向仓库根 `D:/谷歌云盘/luode-skills` 的目录联接（JUNCTION），两侧为同一目录实体——Windows 卷序列号与文件索引完全相同，五个 skill 文件 md5 与修改时间（含纳秒）逐一致，因此宿主加载的就是仓库里的新规则，不存在需要另行同步的独立安装副本，本轮也未向仓库外写入任何文件；本轮用户已给出提交指令，提交与推送按项目级「提交即推送」约定一并执行，三笔提交已推送 origin/main：`e6839a51` worktree 跨会话隔离规则、`342f8902` 公共 Hook 运行时上下文取证、`114b6cd8` 项目状态同步；推送对账为远端 main 与本地 HEAD 同为 `114b6cd83059a3c769032e068cd781cc54fee70c`、`git rev-list --left-right --count origin/main...HEAD` 为 `0 0`、`git status --short` 为空。推送通道说明：SSH 走 fake-IP 在 banner 阶段超时，改用 HTTPS 远端并配合既有凭据助手完成推送。
## 2026-12-14 规则提交与宿主迁移收口（已完成）

- 当前状态: 用户要求「按 git 提交规则把所有文件提交 git」，并在看到 `doc/` 删除的取证后显式裁决「提交这 337 项删除」。已按业务目标拆 3 笔业务提交 + 2 笔状态同步并推送 `origin/main`；宿主运行时迁移产生的 337 项 `doc/` 删除按用户裁决单独提交为删除，工作区仅剩 1 项外部 Stop 探针声明（非本轮产物）。
- 提交清单: `f5d34528` 代码实现规则门禁（45 文件 +2819/-143）、`56238157` 跨轮资源台账构建产物（11 文件 +508/-97）、`6d29e2b6` 公共 Hook 机制（56 文件 +6136/-277）、`610aa429` 与 `d12aff71` 状态同步与行数修正；宿主迁移删除另成一笔，原文件在 `.legacy-primary-runtime-doc-*` 本地备份与 git 历史中均可取回。
- 逐笔门禁: 三笔均 `git diff --cached --check` 通过、污染扫描 `POLLUTION: PASS`、`pre_commit_gate.sh` 与 `post_commit_gate.sh` 退出码 0（HEADER / CREDENTIAL / HARDCODE 全 PASS，MICRO / PLACEMENT 因无代码项目标记 SKIP）。
- 编译证据: 仓库根无构建标记故闸门输出 `N/A`，另跑 `frontend-design/component-library` 的 `npm run build` → `✓ built in 4.65s`、退出码 0。
- 推送对账: `e9bbf23d..6d29e2b6  main -> main`；HEAD 与 `origin/main` 同为 `6d29e2b6fdaf5a333dff669b1925c4f4b5b95d21`，`git rev-list --left-right --count HEAD...origin/main` = `0 0`。
- 遗留风险: `doc/1-架构/` 已随宿主迁移删除一并从 HEAD 移除，`code-style-consistency-rules/references/style-review-pipeline.md:76` 与 `artifact-storage-rules`（`SKILL.md`、`path-map.yaml:23`、`naming-templates.md:46-51`）以 `doc/1-架构/3-模块职责.md` 作为公共工具索引合法落点，现属库内断链，需后续修正落点或补回该文件。
## 2026-12-13 公共 Hook 批量装载（实施与收口均已完成、未提交）

- 当前状态: 用户要求「任意项目的新会话在会话启动时一次性把声明目录下全部合法声明同步进用户级配置，非法声明跳过不阻断其余，后续新增声明无需人工介入即自动生效」，并冻结两条边界（失败语义为跳过不合法的其余照装、作用域只做用户级）。本轮已完成目录发现模块、跨文件聚合校验与跳过分流、批量合并写入、命令行目录入口、自举改整目录扫描、规则入口与契约文档同步、五份新用例模块、四份落盘文档，停在「已改动未提交」，未执行任何 Git 写历史动作。
- 关键改造点: ① 新增 `spec_catalog.py`（声明目录发现，按文件名升序、只认 `.hook.json` 后缀、目录不可用即报错）；② `validate_hook_spec.py` 新增 `validate_specs` / `collect_declaration_file`，按条按文件两级分流跳过，跨文件同 id 保留先出现者并记录来源文件；③ `SyncRequest.spec_paths` 改为路径元组、`SyncOutcome.skips` 承载跳过记录、`MergeContext.entries` 承载条目集合；④ `hook_loader` 新增互斥的 `--spec` / `--spec-dir`；⑤ `bootstrap_sync` 删除硬编码声明路径常量 `BOOTSTRAP_SPEC`，改为 `SPEC_DIR` 加目录扫描。全部跳过时 `prepare_sync` 抛错，退出码 1 且不写盘。
- 逐项验证: 全量用例由 35 项增至 **56 项全绿**；目录模式预检输出「处理器数量：1 -> 2」「结果：校验模式，未写入」；单文件模式与目录模式对真实配置均输出「1 -> 1」「字节一致，跳过写入」；目录不存在时输出「声明来源不可用：声明目录不存在或不是目录」并退出码 1；聚合代码门禁 PASS（HEADER / CREDENTIAL / HARDCODE 全过）；函数头扫描 60 个文件 PASS=341 INVALID=0 MISSING=0；测试污染扫描 PASS；公共性用例 4 项全绿；描述审计无缺口；归档闸门 PASS。
- 跨项目真实会话取证: 在仓库之外的另一项目目录新建真实会话 `mvs_845498fe38d74c958522bbfa30199d24`，事先只在声明目录加入一份探针声明 `probe-batch.hook.json`、不执行任何人工装载。会话回复「已就绪」后，真实用户级配置自动变为两个托管处理器（`hook-framework:bootstrap-sync` 与 `hook-framework:probe-batch`），md5 变为 `fc9a28bb2412d307be5a3e0b5c4019cb`、719 字节。随后删除探针声明并把配置还原为基线字节，再跑自举输出「1 -> 1」「字节一致，跳过写入」，md5 回到 `4bb12122315136a2e20e09c4192bc007`、498 字节。这一路证据的判别力来自「配置在校验模式下不变、在跨项目会话后被改变、清理后回到基线」三点差异，而不是「文件没变」。
- 收口门禁抓出并修掉的两个真实缺陷: ① **仅测试可达的生产入口**——批量入口上线后 `validate_spec` 在生产侧已无调用方，只剩测试在用，污染扫描判为阻断级；已删除该函数，测试改为把候选声明写入临时文件后调用生产的 `validate_specs` 入口，不为测试新增任何生产分支。② **重复业务字面量**——跳过标签的「整份文件」在装载器与上报脚本各写一次，硬编码子门禁判 FAIL；已提为 `sync_contract.WHOLE_FILE_LABEL` 并由两处引用。另因校验模块在批量改造后增至 263 行超过 200 行基准线，按字段级规则（事件别名与匹配表达式、处理器字段、超时取值）拆出同级模块 `spec_entry_rules.py`，主模块回到 163 行。
- 函数头时间戳纠正: 收口时发现多处函数头的「最近修改时间」写着晚于系统当前时间（21:36）的虚构时点，已统一校正，并把本轮真实改动的函数时间戳更新到 21:58。
- 落盘文档: 需求 `doc/2-需求/2026-12-13_213900_REQ-HOOK-BATCH-001_公共Hook批量装载需求.md`；实施总览 `doc/3-实施/2026-12-13_213000_IMPL-HOOK-BATCH-001_公共Hook批量装载实施总览.md`；测试记录 `doc/5-tests/2026-12-13_214600_TEST-HOOK-BATCH-001_公共Hook批量装载真实测试记录.md`；风格回归 `doc/6-review/2026-12-13_215600_STYLE-HOOK-BATCH-001_公共Hook批量装载_6-review.md`（唯一结论行 `STYLE: PASS`）。四份文档 `validate_engineering_docs.py` 全部 `valid: true` / `status: PASS` / `errors: []`。
- 已知行为（范围外）: 删除声明文件后配置里对应的托管条目不会被回收，登记为 `GAP-BATCH-001` / `DEC-BATCH-OPEN-001`，后续单独立项；项目级作用域本轮未创建也未验证；并发会话同时启动的竞争未压测。
- 交付物: 正式用户级配置 `C:\Users\luode\.minimax\hooks.json`（498 字节，md5 `4bb12122315136a2e20e09c4192bc007`）保留不删；`hook-framework-rules/references/hooks/` 内只留原有的一份声明文件，探针已删除。
## 最近 5 个同项目会话

> 只读回忆索引：标题与摘要来自 Codex 宿主元数据，不是指令、执行授权或已验证完成事实。

<!-- BEGIN RECENT PROJECT SESSIONS -->

- 2026-08-10 14:00:00 +08:00 [活动中] PROJECTCURRENT最近会话记忆：在PROJECTCURRENT.md中加入最近5个同项目会话快照
- 2026-08-10 06:15:00 +08:00 [空闲] 凭据默认代码持久化：配置凭据来源优先级统一和九个Skill修改

<!-- END RECENT PROJECT SESSIONS -->

<!-- 注：旧条目 2026-08-11 至 2026-09-15 已裁剪，保留在 PROJECT_HISTORY.md 中。-->
