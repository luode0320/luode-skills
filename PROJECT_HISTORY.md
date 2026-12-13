# 项目历史事件

> 本文件追加关键历史事件并只保留最近 20 条（按日期倒序、新事件置顶、追加后自动裁剪）；普通启动默认不读取，只有历史追问、当前状态不足或真实卡点时才窄检索。

## 事件
- 2026-12-13：**公共 Hook 批量装载落地（目录扫描 + 跳过分流 + 跨项目真实会话取证，已实施并收口、未提交）**。- 当前状态: 用户要求「任意项目的新会话在会话启动时一次性把声明目录下全部合法声明同步进用户级配置，非法声明跳过不阻断其余，后续新增声明无需人工介入即自动生效」，并冻结两条边界（失败语义为跳过不合法的其余照装、作用域只做用户级）。本轮已完成目录发现模块、跨文件聚合校验与跳过分流、批量合并写入、命令行目录入口、自举改整目录扫描、规则入口与契约文档同步、五份新用例模块、四份落盘文档，停在「已改动未提交」，未执行任何 Git 写历史动作。
- 关键改造点: ① 新增 `spec_catalog.py`（声明目录发现，按文件名升序、只认 `.hook.json` 后缀、目录不可用即报错）；② `validate_hook_spec.py` 新增 `validate_specs` / `collect_declaration_file`，按条按文件两级分流跳过，跨文件同 id 保留先出现者并记录来源文件；③ `SyncRequest.spec_paths` 改为路径元组、`SyncOutcome.skips` 承载跳过记录、`MergeContext.entries` 承载条目集合；④ `hook_loader` 新增互斥的 `--spec` / `--spec-dir`；⑤ `bootstrap_sync` 删除硬编码声明路径常量 `BOOTSTRAP_SPEC`，改为 `SPEC_DIR` 加目录扫描。全部跳过时 `prepare_sync` 抛错，退出码 1 且不写盘。
- 逐项验证: 全量用例由 35 项增至 **56 项全绿**；目录模式预检输出「处理器数量：1 -> 2」「结果：校验模式，未写入」；单文件模式与目录模式对真实配置均输出「1 -> 1」「字节一致，跳过写入」；目录不存在时输出「声明来源不可用：声明目录不存在或不是目录」并退出码 1；聚合代码门禁 PASS（HEADER / CREDENTIAL / HARDCODE 全过）；函数头扫描 60 个文件 PASS=341 INVALID=0 MISSING=0；测试污染扫描 PASS；公共性用例 4 项全绿；描述审计无缺口；归档闸门 PASS。
- 跨项目真实会话取证: 在仓库之外的另一项目目录新建真实会话 `mvs_845498fe38d74c958522bbfa30199d24`，事先只在声明目录加入一份探针声明 `probe-batch.hook.json`、不执行任何人工装载。会话回复「已就绪」后，真实用户级配置自动变为两个托管处理器（`hook-framework:bootstrap-sync` 与 `hook-framework:probe-batch`），md5 变为 `fc9a28bb2412d307be5a3e0b5c4019cb`、719 字节。随后删除探针声明并把配置还原为基线字节，再跑自举输出「1 -> 1」「字节一致，跳过写入」，md5 回到 `4bb12122315136a2e20e09c4192bc007`、498 字节。这一路证据的判别力来自「配置在校验模式下不变、在跨项目会话后被改变、清理后回到基线」三点差异，而不是「文件没变」。
- 收口门禁抓出并修掉的两个真实缺陷: ① **仅测试可达的生产入口**——批量入口上线后 `validate_spec` 在生产侧已无调用方，只剩测试在用，污染扫描判为阻断级；已删除该函数，测试改为把候选声明写入临时文件后调用生产的 `validate_specs` 入口，不为测试新增任何生产分支。② **重复业务字面量**——跳过标签的「整份文件」在装载器与上报脚本各写一次，硬编码子门禁判 FAIL；已提为 `sync_contract.WHOLE_FILE_LABEL` 并由两处引用。另因校验模块在批量改造后增至 263 行超过 200 行基准线，按字段级规则（事件别名与匹配表达式、处理器字段、超时取值）拆出同级模块 `spec_entry_rules.py`，主模块回到 163 行。
- 函数头时间戳纠正: 收口时发现多处函数头的「最近修改时间」写着晚于系统当前时间（21:36）的虚构时点，已统一校正，并把本轮真实改动的函数时间戳更新到 21:58。
- 落盘文档: 需求 `doc/2-需求/2026-12-13_213900_REQ-HOOK-BATCH-001_公共Hook批量装载需求.md`；实施总览 `doc/3-实施/2026-12-13_213000_IMPL-HOOK-BATCH-001_公共Hook批量装载实施总览.md`；测试记录 `doc/5-tests/2026-12-13_214600_TEST-HOOK-BATCH-001_公共Hook批量装载真实测试记录.md`；风格回归 `doc/6-review/2026-12-13_215600_STYLE-HOOK-BATCH-001_公共Hook批量装载_6-review.md`（唯一结论行 `STYLE: PASS`）。四份文档 `validate_engineering_docs.py` 全部 `valid: true` / `status: PASS` / `errors: []`。
- 已知行为（范围外）: 删除声明文件后配置里对应的托管条目不会被回收，登记为 `GAP-BATCH-001` / `DEC-BATCH-OPEN-001`，后续单独立项；项目级作用域本轮未创建也未验证；并发会话同时启动的竞争未压测。
- 交付物: 正式用户级配置 `C:\Users\luode\.minimax\hooks.json`（498 字节，md5 `4bb12122315136a2e20e09c4192bc007`）保留不删；`hook-framework-rules/references/hooks/` 内只留原有的一份声明文件，探针已删除。
- 2026-12-09：**微函数 skill 十二项缺口收口 + AGENTS.md 受管章节接入 + 自举脚本三缺陷修复（Git 收口）**。用户要求「继续优化完善微函数skill」→「都改进了吗?」→「吸收经验并根据git提交skill的规则, 所有文件提交git」，方向已被前序「是完善, 不是优化」锁定为补齐缺口而非削减约束。审计出 12 项缺口按性质分三类：硬缺陷 5 项（A 私有辅助函数三重阻断、B 回滚路径三重 FAIL、F 改 helper 完整绕过证据门禁、K helper+utility 双声明静默放行）、设计缺陷 1 项（C 接口/反射作废整轮）、表述缺口 6 项（D/E/G/H/I/J）。核心修补：① 引入 `micro-function: helper` 第三类类别——`helper_declared()` 让带声明的私有函数不被当入口，外部引用报 `[H helper 边界]`、缺声明报 `[分类待核]`；② `unverifiable_symbols()` 把接口分派按符号、反射按文件窄化，只对受影响符号报 `[A 不可核验]`；③ `micro_evidence_scope.py` 把 helper 变更展开到调用它的活跃版本，堵掉「只改 helper 就免证据」的完整绕过通道；④ 回滚改为唯一合法形态「新增版本复制旧实现」。关键教训：① **helper 复制不得用 `_v2` 下划线后缀**——`_v[0-9]+$` 会把它认成版本实现函数并报「缺少同文件入口」，实测驼峰 `buildOrderItemsV2` PASS、`buildOrderItems_v1` FAIL；② 文档级缺口同样是硬缺陷：`function-versioning.md` 的「任何修改唯一合法形态」与 helper 允许原地改正相矛盾，`SKILL.md` 说 helper 不参与用例门禁却随 F 的修复连带要求证据，不改文档 agent 就会按错的那条执行；③ `find -mindepth` 会让深度不足的目录不应用任何测试，导致 `-prune` 完全失效——必须改 `-not -path`，本轮实证是 `node_modules/cytoscape/AGENTS.md` 被灌入 366 行；④ `Path.write_text()` 在 Windows 默认 `newline=None` 把 `\n` 转 `\r\n`，三处调用全中，这大概也是此前 121 文件需换行规范化的持续来源。AGENTS.md 侧新增 `BODY_MICRO_FUNCTION` 受管章节（形态/单元结构/只增不改/克隆模式/helper 声明/收口闸门/不适用面），阈值仍由代码分解节与 `code-quality-rules` 唯一拥有。验证：`test/micro-function-rules/` 12 文件 `overall fail=0`、`go_symbols_test.py` 8/8、`bootstrap_agents_test.py` 3/3、`bash -n` PASS、自举复跑幂等（AGENTS.md/CLAUDE.md md5 同为 `c36a9adf708b328214cb00e8d504908b`、各 297 行、`i/lf w/lf`）、每笔 pre/post gate PASS、编译闸门 N/A（根仅 `package.json` 无 `build`）。按业务拆 5 笔提交：`af727133` 解除失效 `__pycache__` 跟踪、`369dfff5` 删除失效微业务架构 skill、`939281e4` 微函数 12 项缺口、`3fc7adbf` AGENTS 受管章节 + 自举脚本三缺陷、`b8482912` 系统标记哈希同步，已推送 origin/main，工作树清空。
- 2026-10-31：**Skill 体系中等重构：流程链 16 环压到 5 环，元规则全部删除，六条安全红线保留并加守卫**。用户判断「skill 执行流程太长，很多 agent 本身已经支持了」，只读盘点证实：194 个 skill 的 description 常驻合计 62,318 字符、`AGENTS.md` 62,059 字节、普通「改一个 Go 函数」串行经 16 环强制 + 3 环条件、延迟 gate 登记 9 强制 + 8 条件，且历史线是累积型膨胀（4 月 67 个 SKILL.md → 10 月 197 个，8 月合并 17 个目录后顶层 `*-rules` 仅从 90 降到 89）。按用户四项决策执行中等重构：删除 10 个 skill 目录（含 `task-plan-rehydration-rules` 的 v5 投影 registry 与 `summary-check` Stop hook、`memory-usage-tracking-rules` 的 `usage_count`/`absorbed_to` 吸收机制），合并合规收口组与上下文组，`skill-hit-check-rules` 115 → 29 行且不再产出打卡字段，`test-strategy-rules` 385 → 83 行、`reasoning-summary-structure-rules` 382 → 104 行（细节移入 12 个新 reference）。关键决策：① 元规则全部删除而不降级——打卡字段存在一天，模型就会为它分配注意力，降级方案必然回流；② 六条安全红线的锚点原文逐字保留，删规则时把红线一起带走比流程链过长严重得多；③ 发现 RED-2 测试污染红线此前只存在于 `AGENTS.md` 手写章节、自举脚本无对应常量，重新自举会让整节被覆盖消失——与 2026-10-29「提交即推送」静默丢失同类，已补成 `BODY_TEST_POLLUTION` 受管章节；④ 新增守卫必须同时断言「`AGENTS.md` 里有」与「自举脚本里有」，只校验前者发现不了下次自举会冲掉红线。验证：`meta_rule_purge_test.py` 7/7 PASS；`bootstrap_agents_test.py` 3/3 PASS（54.806s）；`cmp AGENTS.md CLAUDE.md` rc=0（各 29,931 字节）；`scan_test_pollution.py --diff-only` 输出 `POLLUTION: PASS`；`generate_dictionary.py --check` rc=0；连续两次自举字节不变。规模：`AGENTS.md` 62,059 → 29,931 字节，活跃 description 62,318 → 35,425 字符，活跃 SKILL.md 28,329 → 15,518 行，强制串行 16 → 5 环。遗留：全库行数 26,357 超判据口径，差额全来自 60 个不改造的第三方种子。本轮改动未提交。
- 2026-10-29：**自举脚本恢复「提交即推送」按仓库归属注入，并同步四份规则文件的受管章节**。用户要求「吸收经验并根据 git 提交 skill 的规则，所有文件提交 git」。开工复核发现 `project-rule-file-bootstrap-rules/scripts/bootstrap_agents.sh` 当前版本的 `sync_agents_file()` 直接使用通用 `BODY_NO_AUTO_COMMIT`，而历史提交 `76975c58` 曾实现过「仅归属仓库注入项目级推送默认值」的条件注入——该能力在某次改写中丢失，导致本仓库重新自举时会丢失推送默认值。修复方式：新增 `BODY_NO_AUTO_COMMIT_PROJECT_EXTRA` 正文常量与 `resolve_no_auto_commit_body()` 解析函数，按 `basename "$REPO_DIR"` 判定归属仓库后再在收尾条款前插入项目专属授权；配套新增回归测试 `test_commit_implies_push_extra_is_scoped_to_owner_repo`，对 `luode-skills` 与 `some-other-project` 两个仓库名做双向断言。关键教训：① 受管章节的正文常量与注入逻辑必须同源同测，只改正文不补归属判定会让授权边界静默失效，而 `grep -c` 只能证明文本在、不能证明注入条件正确；② 判定必须用仓库 slug 而非路径前缀，`basename` 对临时目录与真实仓库给出一致结果；③ 子目录规则文件同样走同一解析函数，`proactive-agent__skillhub/assets/AGENTS.md` 与 `vercel-react-best-practices/AGENTS.md` 因此同步获得该条款，符合「同一规则全仓一份权威正文」的口径；④ 历史提交是这类「能力被回归掉」的唯一可靠线索，规则文件漂移排查应先 `git log -S` 定位实现是否曾经存在。验证：`bash -n` 语法检查 PASS；`python test/project-rule-file-bootstrap-rules/bootstrap_agents_test.py -v` 3 项全通过（含归属仓库双向断言与子目录跳过标记幂等用例），耗时 55.177s；`scan_test_pollution.py --diff-only` 输出 `POLLUTION: PASS`。
- 2026-10-27：**imagegen 模型清单收敛为唯一 gpt-image-2**。用户要求「生图的 skill，把模型限制在 gpt-image-2，删除 gpt-image-2.5-flare、gpt-image-2.5-sunburst」。本轮只改模型名与默认值，不动通道结构。落点：`SKILL.md` description / 模型章节 / CLI 描述 / 配置兜底 / 核心规则、`references/config.example.json` 三处模型字段、`scripts/image_gen.py` 的 `DEFAULT_MODEL`、`scripts/imagegen.py` 的解析兜底与 `SKILL_CONFIG`、`CHANGELOG.md` 2.5.0。关键教训：① 改 skill 默认值不等于改本机生效值——同名的 `IMAGEGEN_MODEL`、`PROJECT_IMAGE_MODEL` 用户级环境变量优先级高于脚本常量，`~/.imagegen/config.json` 又高于环境变量，验证时若不隔离这三层会误判「改动没生效」；② Windows 用户级环境变量只对新建进程生效，当前 shell 仍读旧值，必须用新进程复验；③ 旧模型名在 `.pyc` 缓存里仍有残留，但 `__pycache__` 未被 Git 跟踪，用 `git ls-files` 确认后不必处理；④ `--model` 参数层按用户明确选择保持宽松（只改默认值，不加白名单），此边界须在文档中写清以免误认为已锁死。验证：两个脚本 `py_compile` 通过；示例配置 JSON 解析正常；清除环境变量后在隔离 HOME 下 `_resolve_default_model()` 返回 `gpt-image-2`，再在新进程复验仍为 `gpt-image-2`；`quick_validate.py` 返回 `Skill is valid!`；`POLLUTION: PASS`；字典旧模型计数 0。仓外同步：`~/.imagegen/config.json` 与两个用户级环境变量已按用户确认改为 `gpt-image-2`，配置改前备份 `config.json.bak.20261027`。
- 2026-10-25：**前端视觉改动对比 Demo 规则吸收并全量提交收口（Git 收口）**。用户要求「吸收经验并根据 git 提交 skill 的规则，所有文件提交 git」。本轮业务目标单一：把「改样式/改组件/调 CSS 必须先给新旧对比 demo」沉淀为 skill 规则。落点裁决结论是补进既有 skill 而非新建独立目录——`frontend-design` 已是前端 UI/组件/样式改动的主路径，另两处只留单句引用，避免双权威日后各自漂移。新增 `frontend-design/references/visual-change-demo.md` 为唯一权威细则（触发面与四类免触发面、对比形态四级 `M1`-`M4`、可判定性硬约束、保真五档样式来源、闸门语义、产物纪律）；`frontend-design/SKILL.md` 第 2 步追加 1 行闸门条、`frontend-ui-visual-rules/SKILL.md` 暂停条件追加 1 行引用。关键教训：① demo 必须长在项目自己的样式上（`<link>` 真实构建产物 CSS → `@import` token → 挂项目跑真实组件 → `M3` 截图 → `getComputedStyle` 兜底），手搓近似样式会让「演示通过、落地不符」比不出 demo 更糟；② before 版是校准基准，before 偏了 after 的判断随之失效；③ `quick_validate.py` 在 Windows 默认 GBK 解码读 UTF-8 中文 SKILL.md 会假失败，须 `PYTHONUTF8=1` 重跑同一脚本而非改脚本；④ 字典生成器每次写入新时间戳，`data.js` 与 `字典.md` 的 `generated_at` 必然变化，核对计数应比对 `references_total` 等结构字段而非整文件哈希。验证：两个 skill `quick_validate.py` 均 `Skill is valid!` 退出码 0；三文件 UTF-8 且乱码替换符 0 命中；`references_total` 928→929 与实际新增 1 个 reference 一致；6-review 六维自查 PASS。本仓库根仅 `package.json` 且无 `build` 脚本，编译闸门按规则判 `N/A`。
- 2026-10-22：**索引漂移识别与全量提交收口（Git 收口）**。用户要求「吸收经验并根据 git 提交 skill 的规则，所有文件提交 git」。开工盘点发现索引树等于 2026-10-15 提交 `3a9aa97e`，392 条「已暂存删除」中 365 条与 HEAD 完全一致、其余仅差 CRLF/LF，证实索引被整体回退而非文件删除；用混合 `git reset` 恢复后真实变更从 576 项收敛为 106 项。按业务拆成 8 笔提交：提交索引漂移判据、Markdown 文档规则与 PPTX 种子、生图配置统一、TAPD 路由收敛、任务投影单会话唯一、design 组件库定位、系统 skill 同步、规则记忆与字典收口。关键教训：① 批量假删除必须先查「文件是否还在磁盘 + 内容是否等于 HEAD + write-tree 是否等于历史提交树」，直接提交会吞掉期间的提交；② 恢复只能用混合 reset，`checkout`/`restore`/`rm` 会真的删掉完好文件；③ 外部种子（pptx 的 W3C XSD 与上游脚本）用 `.gitattributes` 的 `-whitespace` 保留原始字节；④ 测试 runner 需把测试文件所在目录加入 `sys.path` 才能导入同目录 fixture；⑤ 文档宣称的组件数必须与守卫实测对齐（本轮 151→152）。验证：git 规则 12 项、任务投影 87 项测试全绿，`POLLUTION: PASS`，每笔提交 pre/post gate 均 PASS；全量 476 项中 6 错 2 失败的存量问题在 HEAD 基线同样存在，本轮新增 2 项失败已归因为既有测试路径缺陷。

- 2026-10-19：**规则吸收与全量提交收口（Git 收口）**。用户要求「吸收经验并根据 git 提交 skill 的规则，所有文件提交 git」。工作树 110 项、451 条文件级改动按业务目标拆成 9 笔提交：组件库与示例守卫体系（355 文件，含 152 组件、运行时守卫脚本、Arco 真相源、需求/Bug/测试/6-review 与截图证据）、生图并发与媒体内联展示、计划可行性探针 `FEAS-*`（L1 只读 / L2 隔离真实）、浏览器路由判据（登录需求不再回退 Chrome Plugin）、测试污染 P4 豁免通道、任务投影单条容错、C 盘清理实测坑、扩展种子（豆包视频创作 / rea）、规则入口与残留自查维度校验。关键教训：① `git diff --cached --check` 会把「行尾多余空格」与「EOF 多空行」当阻断，七处来自历史文档与新增脚本的空白问题需先修再提交；② 字典生成器每次写入 `generated_at` 时间戳，md5 必然变化，确定性校验必须先剥离时间戳；③ 根目录 `.npm-cache` 是 npm run dev 的日志残留，与历史处置一致直接删除而非提交；④ 组件库 `node_modules` / `dist` / `.npm-cache` 由子目录 `.gitignore` 自行排除，实际入库 264 文件、16.3MB，不需要在根 `.gitignore` 重复登记。验证：两套改动测试 87 项全绿（`task_plan_projection_test.py` 87 OK、`scan_test_pollution_test.py` 正负用例通过）、`POLLUTION: PASS`、Python 语法编译 0 错误、每笔提交 pre/post gate 均 PASS。
- 2026-10-18：**组件示例全量遍历排查与事件接线守卫（Goal 收口）**。用户 Goal「继续检查所有组件示例，遍历检查每一个组件和示例，修复 bug」。在既有守卫覆盖的可见性/逐格提示/留白/边角/投影之外，逐组件逐示例遍历 101 页 749 卡，查出 11 个真实缺陷 + 1 个上游冻结面缺陷。最重的是系统性缺陷：示例层 `use-live-props.ts` 只按样本已有键建 `update:<键>` 回写，从未消费组件其余声明事件，导致 341 条可点事件（Alert 关闭、Popconfirm 确认、Form 提交、Typography 复制、Tabs 关闭、Topbar 五入口等）发出后无人接收，按钮点了没反应。修复：新增 `build_demo_events.mjs` 从 `defineEmits` 派生事件表，`use-live-props.ts` 按表给全部声明事件接上节流提示（8 类非手势事件豁免）；变体生成器改深度感知枚举识别（修 `Array<联合>` 误当标量、嵌套联合误取），示例 752→749；修 `TreeSelect` 类型声明、`Comment` 头像裂图、`Image` 放大控件可访问名+空格、`Spin` 浅色遮罩对比度、`CollapseItem` 无父级本地开合、`Typography` 复用 `@/utils/clipboard` 并让复制失败可见；`check_help_tip_interaction.py` 作用域收窄到 `.g-cell-body`（旧版命中卡片头自带图标而常年报红）；删残留 `.npm-cache`。新增 2 条运行时守卫 `check_demo_health.py`（九判据双主题）与 `check_demo_event_wiring.py`（vnode 子树遍历对账），均按 diamond 拆同级模块并内置阳性对照。关键教训：① 弹层组件走 Teleport、收起时整棵子树不渲染，接线判定必须从 `body.__vueParentComponent.subTree` 遍历 vnode 而非扫 DOM，否则 8 个组件 48 处误报缺口；② `el._vei` 在本构建恒空不可用，改读 `el.__vnode.props` 的 `on*` 键；③ 对比度判据必须逐层 alpha 合成到不透明底，跳过半透明祖先会把 Spin 的 1.46 读成 1.07，遇渐变/图片背景要返回 `measurable=false` 跳过（RelationGraph 深盘浅字否则误报）；④ 事件名 `row-click` 对应 `onRowClick`，不归一会全量误报；⑤ GSAP 空目标告警属上游 `motion.ts` 冻结面缺陷，只登记 `KNOWN_CONSOLE_ALLOW` 写明上游修法与移除条件，不在本地打补丁。验证：双主题 `DEMO_HEALTH: PASS`（749 卡九判据零命中）、`EVENT_WIRING: PASS`（341 条全接豁免 43）、两守卫 `SELFTEST: PASS`（阳性对照+扫描根覆盖 20→21）、真实点击取证 7 类反馈文案、剪贴板授权/未授权双上下文对照；其余 15 条守卫全 PASS、`vue-tsc` 0、单测 21/21、`vite build` 6.10s、`POLLUTION: PASS`；Bug/测试/6-review 三份文档机器校验 PASS。6-review 阶段发现两条新守卫超 200 行基准（379/251），已按 diamond 拆分并用 `inspect.getsource` 证明判据字节未改写。改动停在已改动未提交状态。
- 2026-10-18：**组件库文字清晰度修复（需求收口）**。用户反馈「文字字体的像素很低，有些模糊」，并要求看修改前后对比再决定是否实施。诊断出三个根因：① 全屏噪点层以 `fixed + z-index 200` 压在正文之上，开/关噪点层正文区 100% 像素有差异、最大 8 灰阶；② 字体栈前 5 项为 macOS 专属，Windows 上全部空转，165 处字重声明中 96 处非标准档位被静默吸附（400/500/560/620/700 只渲染出 3 种字形）；③ 非整数字号与非整数行高落在半像素栅格。关键教训：只把噪点层 `z-index` 降到 0 无效——0 与 auto 同层，仍按 DOM 顺序画在内容之后，首轮「修改后」截图其实未生效，靠开/关像素对照仍为 100% 才发现；正确做法是给 `#app` 建层叠上下文、噪点层降到 -1、`.stage` 让开背景。交付：`overrides.css` 新增噪点层级、`@font-face` 用 `local()` 解锁 100-900 连续字重轴（不打包 17MB 系统字体）、平台字体栈、受管字号派生块；本地扩展层 17 个文件非整数字号清零；新增 `scripts/build_font_overrides.py`（从冻结源自动派生 82 个选择器的整数化覆盖块，含 `--check` 同步守卫）并登记进 SKILL.md 与 LOCAL-GUIDE.md。验证：噪点层开/关正文逐字节相同（自噪声对照 0%）；五档字重五种字形且宽度 300.45→305.66 单调递增；非整数字号 9.13%→0.46%；`FIDELITY`/`FONT_OVERRIDES`/`DEMO_VISIBILITY(752)`/`DEMO_GUIDES(752)`/`POLLUTION` 全 PASS；`vue-tsc` 0、单测 21/21、`vite build` 4.13s；四份文档机器校验 PASS；`FONT_OVERRIDES` 阳性对照篡改后退 1、还原后退 0。改动停在已改动未提交状态。
- 2026-10-18：**组件示例文字提示与逐格说明（需求收口）**。用户提出「文字提示 / 悬停文字说明与图标式帮助；我们希望所有组件都加一个文字提示的组件提示说明」，并补充「每一个组件示例的提示一个都是对应这次示例的说明」。侦察确认：`references/component-catalog.json` 已有 135/152 条说明，但 17 条为空且全部位于 139 个上游冻结文件（`ui/`、`layout/`、`Icon.vue`，源码无头部注释不可改），该索引又在 `src` 编译范围外不能直接 import。交付：新增 `src/data/component-guides.ts`（152 条中文说明，单一数据源）；新增 `views/gallery/demo-guides.ts` 按该格 props 覆盖项拼出「组件说明 + 本格示例」；`entries.ts` 新增 `diff` 字段透出本格覆盖项；`DemoCell.vue` 卡头挂既有 `HelpTip`；新增守卫 `check_demo_guides.py` 并登记进两份指南。关键决策：说明放 `src/data/` 而非跨目录读 `references/`；17 条冻结面说明写入数据源而不改源码；每格差异按覆盖项推导，不逐格手写 752 句；复用 `HelpTip` 不另造组件。验证：`DEMO_GUIDES: PASS`（101 页 752 卡，四类缺口均为 0）；两条阳性对照分别精确报出「非基础示例却写默认形态」与「缺少提示图标」；真实鼠标悬停三格文案各不相同；其余守卫全 PASS、`vue-tsc` 0、单测 21/21、`vite build` 4.50s；需求与 6-review 机器校验 PASS。改动停在已改动未提交状态。
- 2026-10-18：**组件示例卡不可见与出卡修复、示例可见性守卫（Goal 收口）**。用户截图圈出 `/gallery/navigation/locate` 的四个 `BackTop` 示例卡全部空白，要求检查所有组件并完善。全量体检 101 页 / 750 张示例卡后命中 6 处：4 处 `BackTop` 出卡（按钮按 `position: fixed` 参照视口，飘到浏览器右下角）、1 处 `TabPane` 空白（`active: false` 由 `v-show` 隐藏整块）、1 处纵向 `Divider` 塌缩（靠 `align-self: stretch` 撑高，单独挂载只剩 1em 的 13px 短线）。修复：`BackTop.vue` 新增 `container` 属性与根锚点 `div.x-backtop-anchor`（`absolute; inset: 0`），父元素自动补 `relative`，`hostReady` 驱动 `anchorStyle` 改为 computed；示例层新增 `DemoFrame` 并排外框（`entries.ts` 透传、`Gallery.vue` 渲染、指纹纳入 `frame`），纵向 `Divider` 由三组带外框的策展示例接管并剔除生成器派生项；`TabPane` 移除空白示例、补三组可见差异。新增长期守卫 `check_demo_visibility.py` 并登记进 `SKILL.md` 与 `LOCAL-GUIDE.md`。关键教训：出卡判据遍历内容区全部元素时，`inset: 0` 的定位包装层会盖住真正飘出去的浮层，首版阳性对照因此仍报 PASS；改为排除「恰好铺满内容区的定位包装层」后，阳性对照精确报出 4 处 `BackTop all-outside`。验证：`DEMO_VISIBILITY: PASS`（101 页 752 卡）、`CONTENT_PADDING`/`CORNER_OCCLUSION`/`FIDELITY`/`POLLUTION`/`CATEGORIES`/`DEMO_VARIANTS(752)`/`CATALOG(152)` 全 PASS、`vue-tsc` 0、单测 21/21；三视口竖线均 1×72、无溢出；Bug 与 6-review 机器校验 PASS。改动停在已改动未提交状态。
- 2026-10-18：**菜单选项文字贴边修复与内容留白守卫判据升级（Bug 收口）**。用户三张截图指出菜单选项「文字末尾和整个选项的边缘太靠近了，几乎一键贴边」，要求修复并检查全部组件。根因是 `MenuNode.vue` 的 `.x-menu-item` 左内边距由行内缩进按层级给出，样式块从未声明 `padding-right`：纵向模式按钮撑满容器掩盖了遗漏，横向模式按钮收窄到内容宽度后文字末尾直接落到选中底色块右边缘（实测 `padding: 10px / 0px`、`padR=0`）。修复为补 `padding-right: 10px`，与 `TreeNode.vue`、`TreeSelect.vue` 既有写法同值。守卫 `check_content_padding.py` 判据升级：旧版整体豁免交互控件导致该类缺陷完全扫不到，改为纳入 `button` / `menuitem` / `option` / `tab`；判据只取左右两向、阈值 4px，并新增三类语义豁免（无可见边界的纯文字按钮与布局 div、圆形容器、自身可滚动容器）。验证：`CONTENT_PADDING: PASS`（750 张卡）；阳性对照移除 `padding-right` 后精确报出 1 处 `x-menu-item.is-active > SPAN.x-menu-label`（`r:0`），恢复后 PASS；`FIDELITY`、`POLLUTION`、`CATEGORIES`、`DEMO_VARIANTS`、`CATALOG` 全 PASS，`vue-tsc` 0、单测 21/21；横向选项 `padR` 由 0 变为 10，浮层子项 49/53。判据校准过程：纳入控件后底部方向误报小控件、纯文字按钮假阳性 60 余处、圆形头像误报，逐项收敛后为 0。改动停在已改动未提交状态。
- 2026-10-17：**Panel 内容贴边修复与内容留白守卫（Bug 收口）**。用户截图指出 `/gallery/layout/container` 的面板正文文字贴到边框外沿，要求修复并检查全部组件。根因是上游 `Panel.vue` 把 `<slot />` 直接挂在根 `<section>` 下，从未使用 `components.css` 已定义的 `.panel-body` 包裹层，`.panel-body { padding: 0 20px 20px }` 成了死样式，正文左右与底部实测留白均为 0。因 `Panel.vue` 在 139 文件冻结面内，修复落在本地覆盖层 `src/styles/overrides.css`：对 `.panel > :not(.panel-head)` 补左右 20px、首末子元素补上下 20px。新增守卫 `frontend-design/scripts/check_content_padding.py`，路由从分类真相源派生 101 个示例页，用 Range 取文本字形矩形与容器边框内沿比对，左右或底部贴边即 FAIL。验证：`CONTENT_PADDING: PASS`（750 张卡）；阳性对照移除覆盖层规则后精确报出 4 处 `panel > P` 贴边，恢复后 PASS；`FIDELITY`、`POLLUTION`、`SHADOW_CLIP`、`CORNER_OCCLUSION`、`CATEGORIES`、`DEMO_VARIANTS`、`CATALOG` 全 PASS，`vue-tsc` 0、单测 21/21。判据踩坑：首版路由写死二级路径扫到 0 张卡仍报 PASS；把 `.workspace` 写进排除面使阳性对照整页失效；取四边最小值会让顶部对齐掩盖左右贴边。改动停在已改动未提交状态。
- 2026-10-17：**组件库双击启动脚本（收口）**。用户要求「组件库写一个 bat 的启动脚本，我们可以点击启动」。新增 `frontend-design/component-library/启动组件库.bat`：切到自身目录、检查 Node（缺失时打印安装地址并 `pause`）、依赖缺失才 `npm install`、随后 `npm run dev`，异常退出保留窗口。关键坑一：cmd.exe 按字节偏移逐行读批处理，在文件内 `chcp 65001` 切代码页后，含中文的行会被从中间截断并当作命令执行，实测报 `'口，端口随进程退出释放。' is not recognized`——解法是 bat 保持纯 ASCII，中文提示移入 `scripts/launch-message.mjs` 由 Node 输出（六种提示：welcome/prepare/start/exit/no-node/install-failed）。关键坑二：给 `README.md` 加说明后 `FIDELITY: FAIL (drifted=1)`，因它属 139 个上游冻结文件，改动只能写进 `LOCAL-GUIDE.md`。关键坑三：根目录 `.gitattributes` 的 `*.bat eol=crlf` 不生效，组件库自带 `* text=auto eol=lf` 会覆盖子目录属性，CRLF 例外必须写进组件库那一份。验证：真实运行 `HTTP=200`、Playwright 打开 `/login` 标题「登录 · 通用后台管理系统」、结束进程后 `HTTP=000` 且 5173 无监听、最小 PATH 模拟无 Node 退出码 1、`FIDELITY: PASS`（261 本地 / 139 上游）+2 SEAM、`POLLUTION: PASS`、`INVENTORY: PASS`、`CATALOG: PASS(152)`、`vue-tsc` 0、6-review 文档机器校验 PASS。改动停在未提交状态。
- 2026-10-17：**图标式气泡帮助组件 HelpTip（需求收口）**。用户指出组件库缺少「有一个图标，鼠标移上去就弹出悬浮说明功能/字段/业务」的形态并附问号与信息圆环截图。侦察确认：`extend/Tooltip.vue` 只有纯文字气泡、触发区由调用方提供；`ui/HoverCard.vue` 是富内容名片；`ui/IconButton.vue` 只有浏览器原生 `title`；图标表只有 `info` 没有问号。故在本地扩展层新增 `extend/HelpTip.vue`：图标按钮 + 悬停/聚焦浮层，`Teleport` 到 `body` 并 `position: fixed` 以避开示例卡滚动容器裁切，定位按触发区与浮层实测尺寸计算、超出视口自动翻面并夹边 8px，动效复用 `overlayEnter/overlayLeave`、材质复用 `.m-float`、层级复用 `floatingLayerFor`。关键取舍：`src/data/icons.ts` 与七层样式都在 139 文件冻结面内，问号图标只能内联进组件、橙色令牌不得新增，故 help 态用 `--ink-muted`、info 态用 `--blue`；落 `extend/` 而非全冻结的 `ui/`；归入既有 `display/tooltip` 而非新开子分组。过程中修掉三处自身问题：首版 213 行超 200 行基线（按同目录单行函数注释收敛到 193 行）、点击区固定 24px 会让 `size=44` 图标溢出（改为 `max(24, size + 9)`）、指针移出后仍聚焦按钮上的说明被错误收起（本地标记与 DOM 真实焦点长期不一致，改为直接比对 `document.activeElement`，`dismiss()` 先 `blur()`）。验证：新增交互守卫 `scripts/check_help_tip_interaction.py`（161 行）沿 `offsetParent` 祖先链检查裁剪容器，输出 `HELP_TIP: PASS`（悬停/聚焦/Esc/焦点保持/指针穿透/视口夹取/ARIA 关联/长文 260px 上限）；`CATEGORIES(152)`、`DEMO_VARIANTS(750 组, 4.93)`、`ADMIN_COVERAGE(152/152)`、`CATALOG(152)`、`INVENTORY/PARITY/COMPONENT_PARITY/SHADOW_CLIP/CORNER_OCCLUSION/FIDELITY/POLLUTION` 全 PASS；`vue-tsc` 退出码 0、单测 21/21、`vite build` 4.18s；需求、测试、6-review 三份文档机器校验均 PASS。改动停在未提交状态。
- 2026-10-17：**组件边角方角缺口修复与边角一致性守卫（Goal 收口）**。用户截图指出「组件的边角会多出来一点和组件风格不一致的透明边角」，要求修复并全量排查。根因不是透明度：应用外壳有 10px 深色描边与 38px 圆角，导航轨 `.rail` 作为直角子元素带半透明玻璃底、从内边距左上角铺满，把圆角内侧的描边盖掉，角部露出浅色方角；`overflow: clip` 只裁外接矩形不裁圆角弧，对子元素无效。逐行取色证实 y=304–307 四行完全无深色描边，两次截图一致。修复写在本地覆盖层 `overrides.css`：≥821px 时给 `.app-frame > .rail` 补 28px 左上/左下内弧圆角（28 = 外弧 38 − 描边 10），修复后同四行恢复为 397/396/395/395，2 倍密度 45 度剖面连续。新增运行时守卫 `scripts/check_corner_occlusion.py`，两条判据（粗描边内弧被直角子元素盖住 / 有背景圆角父级下方角子元素外露，父级 `overflow: hidden/clip` 时跳过），全量 112 个菜单页 PASS；两条阳性对照均真实转 FAIL。过程中废弃了两版静态源码守卫（解析不到 `.m-rail` 组合类），并修正 `overflow` 裁剪与 1px 顶线两处误报。验证：`CORNER_OCCLUSION`/`CATEGORIES`/`DEMO_VARIANTS`/`ADMIN_COVERAGE`/`SHADOW_CLIP`/`FIDELITY`/`POLLUTION` 全 PASS、`vue-tsc` 零报错、单测 21/21、`vite build` 4.14s；Bug 主文档与 6-review 机器校验均 `valid: true / PASS`。改动停在未提交状态。
- 2026-10-17：**组件菜单单一概念拆分、示例页三列大卡与示例扩容（Goal 收口）**。用户要求菜单不要「xx与xx」并列（点名「标识与头像」拆成两个菜单）、组件像素更高、示例更多、卡片更大、一行 3 格。重写 `component-categories.{basic,data,extended}.ts` 为 10 父分类 / 101 单一概念子分组；`Gallery.vue` 栅格改固定 3 列（断点 1360/820，按「三列每卡不低于 300px」反推，实测 1320px 三列仅 297px 比两列更小）、画布最小高 200；`DemoCell.vue` 字号与内容区上限上调；`entries.ts` 画布默认 160→240；派生器补反向布尔与三档数值、弹层专属宽度档；策展补真实差异并修复 `curated-inputs.ts` 重复对象键（后段静默覆盖前段）与 `SpecPlate`/`MenuStarMap` 同值变体。示例 579→738 组、平均 3.83→4.89。曾试在冻结的 `src/router/index.ts` 加旧地址重定向，`FIDELITY` 立刻报 `DRIFTED`，已完整撤回（缝隙只允许新增声明行后逐字节相等）。验证：`CATEGORIES/DEMO_VARIANTS/ADMIN_COVERAGE/CATALOG/SHADOW_CLIP/FIDELITY/POLLUTION` 全 PASS、`vue-tsc` 零报错、单测 21/21、`vite build` 成功；浏览器实测 1920/1440/1360 三列 497/337/310px，1359/1180 两列 474/397px，8 页抽样渲染异常 0、空页 0。改动停在未提交状态。
- 2026-10-17：**组件示例边角阴影块修复与投影留白守卫（用户 Goal 收口）**。用户报「为什么有一些边角阴影块，组件细节没做好」并附截图。根因是柔影延展量超过容器留白后被 `overflow: clip` 的裁切边（落在 padding 外沿）硬切成方形暗块，共三个落点：外壳 `.app-frame` 带 `0 24px 70px` 大外阴影（四向需 11/35/59/35）而上游 `.stage` 只留 8px；示例卡内容区 `.g-cell-body` 无留白承接卡内组件柔影（需 5/25/47/25）；登录页 `.login-canvas` 同量级外阴影而上游 `.login` 只留 14px。上游七层样式与 `main.ts` 属 139 文件逐字节冻结面，修复只能走受控通道：新增本地覆盖层 `src/styles/overrides.css`（留白 14/36/62/36 与登录同值，只在 `min-width: 821px / 961px` 生效以保持窄屏上游贴边形态）+ `main.ts` 追加一行引入并登记进 `fidelity_upstream.py` 的 `SANCTIONED_SEAMS`（剥离声明行后仍须逐字节等于上游）；`.g-cell-body` 取 `26/26/48/26` 并把 `max-height` 由 420 抬到 494 以保持内容可视高度不变；留白变化必须同步修正由旧值写死的 `.app-frame` 高度与 `.login-canvas` 最小高度公式。新增静态守卫 `scripts/check_shadow_clipping.mjs` + `scripts/shadow_clip_measure.mjs`（裁决入口 102 行 / 测量模块 170 行），判据当场从源码解析全部非内阴影层四向延展并与三落点留白逐维比较，阳性对照要求留白清零后 3 落点 × 4 方向共 12 条全部报缺。取证教训三条：① 首版判据取「每层四向最小值」，20px 留白对着 47px 投影照样 PASS，属空判定；② 亮度聚类像素判据把中文字形与主色按钮误读成暗块，像素统计不能当缺陷判据；③ iframe 扫描漏注入登录态会把 `cells: 0` 误读成通过，跨 realm 不能直接调父窗口函数。磁盘级变异自证：下方留白改 10px 立即 `FAIL` 点名 `.stage.bottom 需 59px 只有 10px`，按字节还原后校验和一致、复跑 `PASS`。真实浏览器 39 页 579 格全量复核（空页 0）：卡片/外壳/登录三级容器裁切 0、页面无横向溢出；探针早期报的 `shell/frame` 与 Segmented 滑块 6 处经「最近裁切祖先」定位证实为口径错误（AppShell 示例自带内层 `.stage` 已覆盖、Segmented 滑块包含块不裁切）。滚动条 A/B 单变量对照显示净增 3 横 1 竖，换来卡内柔影零裁切。组件自有圆角/滚动容器（`x-card` 圆角 `--r-lg`、`x-image` 圆角 `--r-sm`、`x-tabs` 横向滚动、热力格、关系图画布）裁切内部 0.04–0.05 极淡投影属既定造型，与被报的深色方块不同类，逐条登记为未覆盖说明。验证：`SHADOW_CLIP/FIDELITY(+SEAM)/GUARD_SELFTEST/INVENTORY/PARITY/CATALOG/CATEGORIES/DEMO_VARIANTS/ADMIN_COVERAGE/POLLUTION: PASS`、`vue-tsc` 退出码 0、单测 21/21、`vite build` 成功；Bug 主文档 `doc/4-bugs/2026-10-17_084300_组件示例边角阴影块.md` 与 `doc/6-review/2026-10-17_093600_组件示例边角阴影块修复_6-review.md` 均机器校验 PASS。工作树未提交（无当轮 Git 授权）。
- 2026-10-17：**组件库菜单二级化 + 一组件多示例可用性收口（用户 Goal 收口）**。把组件库导航从 10 个一级分类细化为「父分类 → 子组件分类」两级共 39 个可点示例页；151 个组件补齐到 579 组示例（平均 3.83 组），并用浏览器逐格渲染签名加输入值扫描清除「属性写了不同值但渲染完全一样」的伪变体（Form 插槽硬编码空值、Countdown 停表未给剩余量、Swimlane 样本不足两条泳道、DataTable 无选中项时改 rowKey、StyledScrollbar 双轴受溢出门控、Rate allowClear 属行为差异）。示例卡片由裁切改为限高滚动，39 页在五档宽度 195 组测量的裁切与横向溢出全为 0。修复 `extend/TreeSelect.vue` 的真实缺陷：收起态下选中二级节点时触发区退化为占位符，原因是按可见行列表查节点而该列表剔除折叠子行，改为在完整数据树递归查找。后台根地址默认落到组件库第一个示例页。详见 `doc/5-tests/2026-10-17_044000_REQ-PEARL-ADMIN-GALLERY-001_组件菜单二级化与示例可用性_测试主文档.md`。

## 交接档案（自 PROJECT_CURRENT 迁入）

> 由 `context-recovery-rules/scripts/archive_project_current.py` 自动迁入，新条目置顶、只保留最近 20 条。当前交接点仍以 `PROJECT_CURRENT.md` 为准。

### 2026-12-12 Skill 治理总任务：描述质量 + 四组合并 + 四件拆分 + 五组裁决（已落盘、未提交）

- 当前状态: 执行 SKILL-GOV-001，分六批推进（P0 基线、P1 占位说明、P2 四组合并、P3 四件拆分、P3.5 前缀清理、P4 五组裁决）。P1 重写 40 个占位式 description；P2 合并四组真重复（docx (1)/tapd-addcomment/apikey/agent-sprite-forge-design），删除 4 个目录并迁移其实质资产（425 行 add_comment.py 脚本、凭据流程、sprite-forge 七节工作流）；P3 拆分四个过载件（3 件下沉 references、goal-loop-rules 补第一节正文）；P3.5 清理 39 个残余机械前缀 description；P4 裁决五组疑似重复。工作区保持已改动未提交，未执行任何 Git 写历史动作。
- 实测结果: description 审计 no-description 0 / no-trigger 0 / no-boundary 0 / placeholder 0，边界 strong 123 / weak 3，均分 94；`--selftest` parse 5 + placeholder 4 + prefix 3 全绿；B 组五组逐句重叠率实测 0%~2%，判为统一写作骨架模板而非内容重复，其中仅 B5 存在一处真实语义重复已统一权威。字典 implemented 58 / planned 7 / seed 115，已删目录条目清零。
- 落点: 实施总览 `doc/3-实施/2026-12-12_213000_SKILL-GOV-001_描述质量与合并拆分治理_实施总览.md`；验证报告 `doc/5-tests/2026-12-12_214500_SKILL-GOV-001_验证报告.md`；审计脚本 `code-change-finalization-gate-rules/scripts/description_audit.py` 与 `description_audit_rules.py`（新增占位判据与机械前缀剥离）。
- 关键决策: 占位判据必须双特征同时命中才判定，避免把真实边界句误判为空话；机械前缀「当<名字>任务触发：」本身不承载触发信息，判触发前先剥离；删除 skill 目录前必须出覆盖映射表并逐句校验「必须/默认/先做/阻断/不得」语句均有落点；`goal-loop-rules` 的《Goal 模式免确认推进》一节位置与层级未动（AGENTS.md 第 249 行指针钉住）。
- 验证状态: 全量 Python 测试在清理临时产物后复跑 `Ran 504 tests in 287.013s`，`FAILED (failures=31, errors=19, skipped=4)`；与清理前那次 `Ran 514 tests / failures=31, errors=19, skipped=4` 的失败标题清单对照后逐项相同（新增失败 0 项）；与 P0 基线 `Ran 497 tests / failures=38, errors=66, skipped=4` 逐项差集比对：新增失败 0 项、修复既有失败 25 项；剩余 37 项唯一失败标题全部属既有基线（code-review / git-review / 文档契约 / 测试镜像缺失），本轮治理相关测试名均不在其中。`scan_test_pollution.py --diff-only` 末行 POLLUTION: PASS；行尾与编码全量复核 357 个实际存在文件，CRLF-only 26 / LF-only 331 / 混用 0 / 非 UTF-8 0；字典 implemented 58 / planned 7 / seed 115，退出码 0。
- 收口状态: 实施总览已按 `implementation_overview` 档校验 PASS（39 个稳定 ID、3 张 Mermaid 图、0 错误，仅 warning 为新文档未入 HEAD 的标题基线跳过）；验证报告已按 `test` 档校验 PASS；本轮临时日志与临时清单已逐个删除并回读确认，`.tmp_arco_gaps.json`、`.tmp_cap_matrix.json`、`.tmp_props_matrix.json` 属 12-10 既有产物予以保留。
- 交接点: 工作区另有前序会话遗留的既有未提交改动（含 `.system/`、`__skillhub` 同步件、其他 skill 的 references），本轮未清理也未回滚；192 与 177 的差额已逐项核清为 HEAD 有而 P0 工作区已无的 17 个目录（其中 15 个是 `__skillhub` 同步件、2 个是本地件 `cli-anything` 与 `find-skills`）减去 P0 工作区有而 HEAD 无的 2 个目录（`pua-rules` 与空目录副本 `docx (1)`），净差 15，与实测吻合，属工作区既有状态而非本轮改动。本轮全部改动停在工作区未提交状态，提交与推送需用户当轮明确授权后执行。

### 2026-12-12 goal 执行提示词：skill 全量优化第三轮（七条建议逐条裁决版）

- 当前状态: 只产出 goal 模式执行提示词，不改写任何 skill 正文与资产，不执行任何版本控制写操作。把全量扫描得出的七条建议逐条重新裁决后固化成可执行动作：建议一、建议二、建议四实测已完成并标注免做，建议三、建议五、建议六、建议七保留为待做。
- 实测结果: 建议一本地件仅剩 1 章超 4000 B（`goal-loop-rules` 的「第二节：工程循环控制」，5754 B，承载被 AGENTS.md 第 249 行钉住的《Goal 模式免确认推进》），同步件仍有 12 章共 87,429 B 与原报告一致，证明同步件未被改动；建议二 6 个目录的 INDEX.md 全部已存在且非空；建议四 29 张图片全部被 Markdown 引用，孤儿数 0，图片检查块输出 `orphans: []`、`misplaced: []`、`valid: true`；建议七本地件 name 与目录名不一致数为 0，45 个 `__skillhub` 同步件与 2 个 `skill_<数字>` 导入件的对应关系由上游决定；建议三 10 个大体量文件全部仍在原位，路径已修正为 `tapd-cli/scripts/tapd-cli.cjs` 与 `doubao-creative-video/`；进一步核实发现 `frontend-ui-visual-rules` 早已具备按需查询机制（`scripts/search.py` 加 `scripts/core.py` 的 `CSV_CONFIG` BM25 检索，11 个 CSV 已接入），`google-fonts.csv` 与 `styles.csv` 早已按需加载，真正的缺口只有未接入 `CSV_CONFIG` 的 `draft.csv` 与 `design.csv` 两个孤儿数据文件。
- 落点: 提示词 `doc/5-tests/2026-12-12_211000_goal执行提示词_skill全量优化第三轮.md`（22618 字节，test 档契约 PASS、标点 punctuation: ok）；上一轮提示词 `doc/5-tests/2026-12-12_142000_goal执行提示词_skill正文与资产瘦身第二轮.md` 保留对照（只覆盖建议一与建议二，其建议二已过期）。
- 关键决策: 建议五保留为用户二选一（`--skip-worktree` 标记方案或提交流程隔离方案），提示词不替用户默认选定；建议七的前置问题是宿主以 frontmatter `name` 还是目录名发现技能，须先查宿主实现再决定是否改名；建议三对四个无 skill 正文引用的低风险 CSV 优先改造，五个被正文直接引用的中高风险文件要求先确认整读路径依赖，CLI 实现脚本改不动则写入未执行项。
- 验证状态: 文档契约校验 valid=true / status=PASS / error_codes 为空；标点检查 punctuation: ok；提示词引用的 16 条命令与必读文件路径逐条核对全部存在；裁决表涉及的 10 个大体量文件、6 个 INDEX.md、3 个待清临时文件逐条核对与实测一致；归档闸门 ARCHIVE: PASS（33088 字节 / 11 个日期小节）。
- 交接点: 提示词正文本身未执行，建议三到七中标注免做的三条维持现状；仓库根目录的 `.tmp_wrt_backup.py`、`.tmp_wrt_headings.py`、`.tmp_wrt_scan.py` 与 `.tmp_wrt_backup/` 属另一条跨项目任务的产物，与本轮零关联，未删除未修改；本轮全部改动停在工作区未提交状态，提交与推送需用户当轮明确授权后执行。


### 2026-12-12 skill 正文大章下沉与 references 索引补齐（已落盘、未提交）

- 当前状态: 执行 SKILL-BODY-SLIM-002，只做建议一与建议二；二十七个本地件共三十五个超过四千字节的二级章节下沉到各自 references，正文保留触发条件、三到五条要点与按需读取路由；六个缺索引目录及所有受影响 skill 的 references/INDEX.md 已补齐并按问题组织。工作区保持已改动未提交，未执行任何 Git 写历史动作。
- 实测结果: 正文总量从 1,684,660 降到 1,483,985 字节，净减 200,675 字节（百分之十一点九一），高于 8% 门槛；description 扫描 `SCAN OK skills=192 total_desc_chars=28875` 与基线一致；description 审计 no-description 0、no-trigger 0、no-boundary 0。
- 落点: 实施计划 `doc/3-实施/2026-12-12_150500_SKILL-BODY-SLIM-002_实施总览.md`（契约 PASS、计划闸门 READY）；验证报告 `doc/5-tests/2026-12-12_160500_SKILL-BODY-SLIM-002_验证报告.md`（契约 PASS、标点通过）；机器扫描清单 `doc/5-tests/2026-12-12_160100_全量skill扫描清单.md`；断言测试 `test/skill-body-slim/downstream_test.py` + `cases.json`（七项测试、三十五条用例全过）。
- 关键决策: goal-loop-rules 的《Goal 模式免确认推进》小节保留在正文不下沉，保住 RED-6 原文和 AGENTS.md 第 165 行指针；外部同步件只补索引不改写正文与前置元数据；来源映射登记进 `code-style-consistency-rules/references/static-owner-source-map.json`（references 内、非 scripts/）以通过 owner 覆盖断言；新建 references 不加 YAML 头、保留 LF 无 BOM、原文标点不改写。
- 验证状态: 计划闸门 READY、实施与验证报告契约均 PASS、元规则测试七项通过、污染扫描 PASS、归档闸门 PASS、字典 implemented 58 / planned 7 / seed 134；review.sh 按每批五个拆六批全部退出码 0（单次因 Windows 命令行长度限制报 WinError 206）；全量测试九项失败已逐项对照 HEAD 干净工作树定性为既有基线（图片门禁 profile 改动、bootstrap 规则替换、上一轮章节改名与 description 瘦身、缺 Go 工具链、宿主 CRLF、既有 scripts 缺陷），与本轮下沉无关。
- 交接点: 建议三到七仍未执行（超 100 KB 单文件按需查询、孤儿截图、系统目录跟踪约定、临时文件清理、目录名与注册名统一），原因与边界见验证报告剩余建议清单；图片类问题属独立修复卡，未带入本轮；工作区原有 254 项未提交改动未被清理或回滚。

### 2026-12-10 description 审计脚本：口径固化 + 全库边界补齐（已提交并推送）
- 当前状态: 把多轮临时正则的 description 审计判据固化为仓库脚本，并据此逐个核验、补齐本地 skill 的 description 边界。脚本只读扫描 SKILL.md，输出长度 / 触发 / 边界三维得分与待人工核验候选，不自动修改任何文件。
- 落点: `code-change-finalization-gate-rules/scripts/description_audit.py`（173 行，采集与报告）+ `description_audit_rules.py`（140 行，判据词表、front matter 解析与自检）；AGENTS.md 与 CLAUDE.md 各登记一行巡检入口。
- 排除口径: 192 个 SKILL.md 中排除 60 个 `__skillhub` 同步件与 2 个 `skill_<数字>` 导入件，本地口径 130 个；`_skillhub_meta.json` 存在性不能当排除判据（大量原创 skill 也带该文件，用它会把口径从 130 塌到 29）。
- 判据: 触发用「触发 / 当 / 用于 / 使用 / 启用 / 必须命中 / Use when」等线索；边界分强（不代替 / 不负责 / 转交 / 归 / 改用 / 只负责 / 本 skill 负责 / Not for 等）、弱（严禁 / 禁止 / 不得 / 阻断 / 为准）、无三级，弱边界也算已写；职责否定句式（不改 / 不动 / 不破坏等）按职责边界计，不按通用禁令计。
- 口径漂移修复: 「不要用它代替」「改用 X」「继续负责」「Cloud 不作后备」「硬排除 / 独占」「不拥有 / 转 X」「不改 slug / 不动 SKILL.md」「绝对禁止」「Not for」「不使用本 skill」「才应调用 X」「交给 X 能力 / 规则」等句式首版均被漏判，逐条读正文后并入词表；「交给」按语义收窄，避免命中「把任务交给新会话」这类触发描述。
- 补齐结果: 强边界 129 / 弱 0 / 无 1（`codex-custom-models`，域窄且仓库内无相邻 skill）；缺触发 0、缺描述 0；均分 98，长度 terse 17 / ok 113。
- 补齐范围: 17 个 skill 的 description 补了边界句（本轮写入 8 个，并行会话写入 4 个未覆盖，随 `5f8bdc58` 3 个、随 `14fd0465` 2 个）；另 9 个经核验判定域窄、无相邻接壤，补了不减少误加载，不动。
- 验证: 两文件 `py_compile` 通过、UTF-8 无 BOM、0 CRLF；`--selftest` 覆盖块标量 / 单引号 / 双引号 / 近似键干扰四种解析写法，`cases=4 failures=0`；`scan_test_pollution.py --diff-only` → `POLLUTION: PASS`；`check_function_header.py --diff-only` 对审计脚本 0 缺失（整体 `HEADER: FAIL` 来自 metersphere 历史未提交脚本，非本轮改动）；字典 `generate_dictionary.py` 已刷新（implemented 58 / seed 134）。
- 交接点: 脚本、边界补齐与字典刷新均已提交并推送 origin/main（`41b829b7`、`d42a2c55`、`5f8bdc58`、`14fd0465`）。后续巡检统一跑 `python code-change-finalization-gate-rules/scripts/description_audit.py`，是否修改仍逐个读正文确认。

### 2026-12-10 珍珠玻璃组件库：边界能力矩阵审计 + 四批补齐（已提交并推送）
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

### 2026-12-10 metersphere-api-import skill：内网测试平台接口导入 + 签名客户端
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

### 2026-12-10 apikey 用户级 skill：凭据读写双路由 + MeterSphere 密钥落库

- 当前状态: 用户要求「新增一个用户级 skill: apikey，值写入知识库的用户密钥中，先设计怎么新增」。已按批准计划落地：新建 `apikey` skill、落库 MeterSphere 签名密钥、登记索引表，三项机器校验全绿。
- 设计决策（用户拍板）: ① 职责 = 读写双路由（写：落库 + 登记；读：按服务名查索引取用）；② 落库形态 = `.env` 扁平变量，文件 `apitoken--metersphere--main.env`；③ 明文值不进计划文档、笔记、索引、日志。
- 落点: `skills/apikey/SKILL.md`（单文件 71 行，无 scripts/references）；`60-Secrets/apitoken--metersphere--main.env`（两行纪律注释 + `METERSPHERE_API_KEY`，另留 `METERSPHERE_BASE_URL` 注释口）；`60-Secrets/_SECRETS_INDEX.md` 第 9 行登记 `active`。
- 边界: 不建第二套存储，复用 `60-Secrets` + 索引表 + `check_secrets.py`；不改 `knowledge-flow` 读取路由条款；不建 `metersphere-api-import` skill；未提交 git。
- 验证: `check_secrets.py` → `SECRETS: PASS`（9 份凭据、5 项 OK、exit 0）；`lint-skill.js` → 7 项 OK、body 71 行、exit 0；`generate_dictionary.py` → implemented 58 / seed 133，`字典.md` 与 `data.js` 已刷新；泄漏自检全库仅 `.env` 命中 `msai_v1`。
- 交接点: 无阻断。待用户补 `METERSPHERE_BASE_URL`；密钥已在对话中出现，建议轮换；提交推送需用户另行授权。

### 2026-12-10 珍珠玻璃组件库：AppShell 插槽契约 + merged 声明守卫 + 空态示例补齐（已提交并推送）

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

### 2026-12-09 微函数 skill 十二项缺口收口 + AGENTS.md 受管章节接入（已提交并推送）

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

### 2026-12-01 公司代码审核脚本吸收（已提交并推送）

- 四项审核问题已修复并随 `a7fa9a1d` 推送；30 项回归中 28 项通过、2 项因 Windows 能力限制跳过，详见测试记录。

- 在现有 `code-change-finalization-gate-rules` 接入显式审核。单提交、连续范围、工作树、路径和代码片段通过 `scripts/review.sh` 确定范围，由当前助手应用 OCR 与项目规则。
- 复用分级、跨文件与跨提交归因及双 diff 说明。去掉企业微信上报、远端抓取、固定部署目录、运行状态及外部模型 CLI。来源与裁决已登记。
- 显式审核脚本逐文件匹配并加载 OCR 规则正文，改动收口复用同一加载器。4 项隔离回归覆盖分层差异、子目录、专用映射和规则缺失，范围探针覆盖空范围、重命名和连续提交。
- 新会话只发「审核当前改动的代码」，执行记录显示 `review.sh worktree` 成功，`[ocr-ready] files=16 rules=4`。全文记录包含 `default.md`、`python.md`、`yaml.md` 和 `ts_js_tsx_jsx.md`。复测发现的 MyBatis 命名匹配缺口已补入映射和回归。
- 逐文件 OCR 应用证据通过 `review.sh verify` 校验，必填所用规则、核对条款、事实和结论。仅以「审核当前改动的代码」开启的复测会话 `01a23131-651e-7062-bd0d-876686690d31` 回显 `[ocr-evidence-ok] files=19`。工具输出的 19 条记录与取范围清单逐项一致，8 项本地回归通过。当时校验仅覆盖路径和规则条款，尚未绑定文件内容版本；本轮已按审核发现补充版本快照、语言规则和范围回归。

### 2026-12-01 知识库凭据目录 60-Secrets：全平铺设计 + 五项机器校验 + 捕获路由（已提交并推送）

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

### 2026-11-26 计划完善度闸门：md 受管章节 + skill 强化 + 机器校验脚本（已提交并推送）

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

### 2026-11-26 context-recovery-rules 规则升级：新增「用户级 skills 完全授权」与「反打补丁/重构立即提示」（已提交并推送）

- 当前状态: 两条规则已写入脚本与索引，并同步到根 AGENTS.md / CLAUDE.md；bug 域三个 skill 已补「重构立即提示」规则。本轮用户「吸收经验并根据git提交skill的规则, 所有文件提交git。」显式授权全部文件，已随业务目标一并提交并推送 origin/main（commit `0cce17c0`），工作树干净、本地与远端 0/0 同步。
- 用户指令: 「context-recovery-rules: 在给md加规则: 1. 用户级skills的目是完全授权的, 不会被跨项目红线给拦截, 因为skills是需要及时更新的, 不需要控制权限 2. 改bug、修复问题、补充一些逻辑, 不能以打补丁修复为主要流程, 如果需要重构, 重新设计就要立刻提示用户需要重构了 -> 这个规则还要更新到bug相关的skii规则中。」（提交轮 m00465：「吸收经验并根据git提交skill的规则, 所有文件提交git。」）
- 目标 skill 裁决: `context-recovery-rules`（唯一负责生成/同步 AGENTS.md / CLAUDE.md 受管章节）；规则 2 同步落点 `bug-fix-proposal-rules` / `bug-intake-rules` / `bug-root-cause-rules`。
- 物理实体验证: 仓库 skill 与用户级 `C:\Users\luode\.dsh\skills\` 对应目录 fsutil FileId 完全相同（junction/同址），改仓库 skill 即改用户级 skill，无需 WRT 跨项目授权。
- 本轮已改文件（7 个，均 UTF-8）:
  - `context-recovery-rules/scripts/bootstrap_agents.sh`: 新增 `BODY_USER_SKILLS_FULL_AUTH`（3 条：用户级 skill 目录完全授权、不受跨项目红线与 WRT-* 约束、豁免仅限 skill 目录本身）与 `BODY_NO_PATCH_REFACTOR_PROMPT`（3 条：禁止打补丁为主流程、需重构/重新设计立即主动提示用户并给方案等确认、提示是即时动作不省略）；`sync_agents_file` 各插入一次 `sync_section`。
  - `context-recovery-rules/references/规则文件模板/agents-md-sections-index.md`: 索引新增第 9 行与第 17 行，共 27 条受管章节。
  - `AGENTS.md`、`CLAUDE.md`: 由脚本同步写入两个新章节「用户级 skills 目录完全授权（强制）」「改bug/补逻辑禁止打补丁且需重构立即提示（强制）」。
  - `bug-fix-proposal-rules/SKILL.md`: 第 85 行强化为「必须立即、主动提示用户需要重构/重新设计，说明原因与影响范围，给方案等确认后再实施，不得等定稿才被动提出，不得因改动小/用户没问省略」。
  - `bug-intake-rules/SKILL.md`: 「进入后先做什么」新增第 7 条，侦察阶段预判需重构即主动提示并写入 Bug 主文档。
  - `bug-root-cause-rules/SKILL.md`: 步骤新增第 8 条，根因指向架构缺陷需重构即主动提示，禁止转打补丁/双轨兼容。
- 验证: 7 文件 UTF-8 严格解码全 OK；AGENTS.md 与 CLAUDE.md MD5 相等（AB7D91FF4B7F464867392B6A5E5A2CB1）；两新章节在两规则文件各出现 1 次；`bash -n` exit=0；`archive_project_current.py --check` PASS（13003 字节 / 5 日期小节）。
- 已回退: 脚本既有遍历设计误注入两个第三方 vendored 资产 `proactive-agent__skillhub/assets/AGENTS.md`、`vercel-react-best-practices/AGENTS.md`，已 `git checkout --` 回退；`node_modules/cytoscape/AGENTS.md` 被注入但不被 git 跟踪，不进 status。
- 非本轮改动（甄别后保留原样）: `code-change-finalization-gate-rules/SKILL.md`、`functional-validation-rules/SKILL.md` 被 M（「移动 App 模拟器验收」主题），属用户级 skill 独立更新，与本轮两条规则无关；按新规则 1 属完全授权，本轮不纳入、不回退。收口期间曾出现 `code-generation-style-rules/SKILL (1).md`、`user-style-feedback-library (1).md` 副本漂移及 `user-style-feedback-library.md` 被 D，已被外部同步进程修复（原文件恢复、副本清除），当前 status 不再体现。
- skill 字典: 本轮未改任何 skill 的 description，未新增/修改 `##` 级标题，按 AGENTS.md 规则无需重跑 `generate_dictionary.py`。
- 交接点: 无阻断，已提交并推送完成（commit `0cce17c0`，pre/post gate 均 PASS，push `308d2e1d..0cce17c0 main -> main`，ahead/behind 0/0，工作树清空）。用户放行文件：本轮 7 个规则/文档文件 + 非本轮 2 个用户级 skill 更新（`code-change-finalization-gate-rules/SKILL.md`、`functional-validation-rules/SKILL.md`，按用户「所有文件」显式放行一并提交）。本轮经验已沉淀到知识库 `20-Knowledge/开发环境/用fsutil FileId判断目录同址与跨项目授权边界.md` 并挂载到 `30-MOCs/开发环境与跨宿主工程-MOC.md`（fsutil FileId 比同址 → junction 同物理实体 → 无需 WRT 跨项目授权）；knowledge_index.py check exit=0（checked_notes=558、dead_link=0、unmounted=0）。

### 2026-11-26 AGENTS.md 生成 skill 升级：新增「用户级 skill 吸收同步到本地 skills/」规则（已提交并推送）

- 当前状态: 已随业务目标一并提交并推送 origin/main（commit `4e08a135`），工作树干净、本地与远端 0/0 同步；新章节已通过 context-recovery-rules 唯一入口脚本写入根 AGENTS.md / CLAUDE.md，索引与脚本正文同步更新。
- 用户指令: 「在设定 AGENTS.md 规则的 skill 升级，加新规则到 md 和对应脚本，后续其他项目更新 md 也能新增规则」→「按这个方案执行, 但是要注意强调, 是同步加吸收不是完全拷贝, 吸收完成要确保本地项目可使用这个skill。」
- 目标 skill 裁决: `context-recovery-rules`（本仓库唯一负责生成/同步 AGENTS.md / CLAUDE.md 受管章节的 skill；受管正文集中在 `context-recovery-rules/scripts/bootstrap_agents.sh` 的 BODY_* heredoc，由 `sync_agents_file` 逐个 `sync_section` 写入；索引 `context-recovery-rules/references/规则文件模板/agents-md-sections-index.md`）。
- 已改文件（4 个，均 UTF-8）:
  - `context-recovery-rules/scripts/bootstrap_agents.sh`: 新增 `BODY_USER_SKILL_SYNC`（4 条正文），并在 `sync_agents_file` 的「Skill 强制自动触发规则」之后插入一次 `sync_section`。
  - `context-recovery-rules/references/规则文件模板/agents-md-sections-index.md`: 索引表新增第 5 行（标题→`BODY_USER_SKILL_SYNC`），原 5–24 行顺延为 6–25。
  - `AGENTS.md`、`CLAUDE.md`: 由脚本同步写入新章节「用户级 Skill 吸收同步到项目本地 skills/（强制）」。
- 新规则要点（落实用户「同步+吸收非完全拷贝、必须本地可用」）: 筛选高频确实命中的用户级 skill，取触发条件与核心规则结合本项目约定改写；禁止整目录复制/全量搬运；本地副本必须有可自动触发 description + 完整 SKILL.md + 项目规则文件声明扫描 skills/ 使其可命中；查重分层生命周期归 `project-local-skills-rules`，用户级为权威源、更新时回同步。
- 验证: `bash -n` exit=0；AGENTS.md 与 CLAUDE.md MD5 相等（70D00A5E18D4E3680DDB8179BEE13DF1）；4 文件 UTF-8 严格解码通过；两规则文件新章节各出现 1 次；git diff 仅新增行、无全文件换行污染（均 CRLF，符合仓库 text=auto）。
- 已回退的无相关改动: 脚本既有设计会遍历所有子目录 AGENTS.md，误注入两个第三方 vendored 资产 `proactive-agent__skillhub/assets/AGENTS.md`、`vercel-react-best-practices/AGENTS.md`，已 `git checkout --` 回退。该遍历行为是脚本既有设计（非本轮引入），豁免方式是文件内放 `<!-- bootstrap-agents:skip-managed-sections -->` 标记；未改第三方资产以控制 diff。
- 前轮遗留（非本轮产物，已随本轮收口）: `.system/.codex-system-skills.marker`（43386fb7→97863b75）在用户「所有文件提交」显式放行下已一并提交；本地领先 1 笔 c2fcfb1a 也已随本轮 push 一并同步远端。
- 交接点: 无阻断，已提交并推送完成。本轮经验已沉淀到知识库 `20-Knowledge/开发环境/Windows下git与PowerShell命令输出解析陷阱.md` 并挂载到 `30-MOCs/开发环境与跨宿主工程-MOC.md`（pwsh 解析 git -z 输出 char[] 假阴性、系统 bash.exe 是 WSL stub 致中文乱码）。

### 2026-11-23 TAPD skill 强制 CLI、绝对禁止浏览器（待提交）

- 当前状态: 五个 TAPD skill 与 URL 路由例外已统一为命令行为唯一入口；浏览器 skill 中的 TAPD 周报脚本与自动化参考已删除；改动已通过提交前校验，按用户本轮授权进入提交与推送。
- 用户指令: 「再次优化tapd的skill规则, 绝对不要使用浏览器, 必须强制使用cli。」
- 已改文件: `tapd-openapi/SKILL.md`、`tapd-cli/SKILL.md`、`tapd-addcomment/SKILL.md`、`tapd-task-executor/SKILL.md` 及其 references、`authenticated-url-routing-rules/SKILL.md`、`browser-session-automation-rules/SKILL.md`、`PROJECT_MEMORY.md`、skill 字典。
- 已删除文件: `browser-session-automation-rules/references/tapd-workflow-automation.md`、`browser-session-automation-rules/templates/tapd-weekly-report.sh`（均可从 Git 历史恢复）。
- 关键裁决: TAPD 全流程只走 `tapd-cli`；直接 API 脚本只是 CLI 实现依赖，不作为用户侧第二通道；CLI 能力缺口或凭据失败如实阻断，不转浏览器。
- 实测验证: 7 个受影响 skill `quick_validate` 全通过；`git diff --check` 退出码 0；字典已刷新；CLI `user info` 与 `iteration list` 只读调用通过。
- 已知缺口: `tapd-cli` 没有工作流转换规则查询子命令，`bug update` 也未列出 `de` / `effort` 参数；工作流必填字段无法由 CLI 补齐时报告缺口并停止。状态推进改为读当前状态与字段候选、逐跳更新、每跳回读；未在 WSL 复验 CLI。
- 交接点: 无业务写操作；提交完成后在最终证据报告 commit hash 与推送结果。

### 2026-11-14 两套外部 skill 吸收落盘 + 全仓 Git 收口（已提交并推送）

- 当前状态: 两套外部来源完成吸收，四个 skill 资产入仓，5 笔提交全部 pre/post gate PASS，已推 origin/main（本地 0 领先）。
- 用户指令: 「我们有2套skill需要收集吸收到我们的skill中, 先看看。」→「2件事都做, 吸收到 xiaoshuo、落成 doubao-creative-drama」→「吸收经验并根据git提交skill的规则, 所有文件提交git。」
- 交付物:
  - `xiaoshuo`：吸收 novel-writing-ai-skill-pack-20 的 6 条真增量（三层记忆 / 错误信念与工具人判据 / 伏笔误导点 / 声线三压力场景 / 互动叙事 / 成稿转档）。新增 `references/11-互动叙事.md`、`references/12-成稿转档与交付.md`；补丁 `templates/character-card.md`、`templates/plot-board.md`、`references/02a-bible-guide.md`、`references/04-正文技法.md`。
  - `doubao-creative-drama`：吸收 script-writing-studio 全量落成新 skill（35 份 references + 00-usage-guide + agents/openai.yaml + _skillhub_meta.json），并自建两个可执行自检脚本 `scripts/check_seedance_output.py`、`scripts/check_storyboard_output.py`。修复 `doubao-creative-video` 对其的两处断链引用。
  - `github-repo-env-config`、`pojia` 两个既有未入库 skill 一并入仓。
- 关键决策:
  - novel pack 20 张卡只吸收 6 条（8 张卡合并 → 6 条增量，12 张本地已有更强版本保留现状，3 类模板填充明确拒绝），零新增 skill 目录。裁决表见 `xiaoshuo/workbuddy-absorption-map.md` 与 `references/SOURCES.md` 第七节。
  - 互动叙事三张卡（Ink / twine / KoboldAI）合并为同一份 reference，因为拆三份会立刻产生重复段落，违反「一个 reference 一种业务」。
  - 品牌污染必须实体剥离而非仅在文档里登记：14 份 references 的「输出完整性复核」段共 145 行删除，`01-script-creation.md` 三处核心原则速记收敛为一处。
  - 脚本判据必须与文档示例对齐：修 E6 假阴性（必需段落只认代码框内）、E3 假阳性（框内素材锚定也算已定义），否则「照抄文档必被自判失败」。
- 实测验证: 两 skill 全部脚本 `py_compile` 通过；BOM 全 0；`tomato_audit.py` 破折号三重计数修复后 examples 综合分 86.8 → 87.8；`check_prose.py` 对 examples 四份清稿 EXIT=0、故意失败稿 EXIT=1；drama 两脚本正例 exit 0 / 反例 exit 1；`consistency_audit.py` 对 examples 复现文档声称的 ERROR 0 / WARN 3；`build_index.py` 两次构建 MD5 一致（修换行后不再产生无意义 diff）。
- Git 收口: 5 笔提交按业务目标拆分 —— `4202d8de` 仓库环境配置 / `105d0b7f` 小说技能第二轮吸收（含 112 条源目录删除）/ `f744862e` 剧情影视创作工作室 / `fb321285` 破甲提示词语料库 / `5befbf05` 技能字典刷新。每笔 pre gate + post gate 均 PASS，编译闸门 `N/A`（根无代码项目标记，`package.json` 无 `build`）。
- 归档动作: `archive_project_current.py --apply` 把 11 个 2026-10-31 日期小节逐字迁入 `PROJECT_HISTORY.md` 交接档案区（26872 → 6371 字节），`--check` 复验 PASS（3 个日期小节）。
- 遗留风险（用户未裁决，未改）: 小说→短剧的链路没写进任何 description。用户说「把这部小说改成竖屏短剧」时 `xiaoshuo`（有短剧改编评估）与 `doubao-creative-drama`（有竖屏短剧）都会命中，模型可能只加载 xiaoshuo 就不接 drama。补法是在 xiaoshuo description 加一句「用户要把小说改成短剧/视频时，改用 `doubao-creative-drama`」，改后需重跑 `generate_dictionary.py`。
- 交接点: 无阻断。

### 2026-10-31 弹窗/遮罩也接入 A+ 参数（同日第二十九笔，未提交）

- 当前状态: 新增 `overlayDialogEnter` / `overlayDialogLeave`，与菜单**同一套参数规格、只换轴心**；`Modal` / `CommandPalette` / `Image` / `ImagePreview` / `ImagePreviewGroup` 五个组件接入。全守卫 PASS。
- 用户指令: 「把其他的组件也按照这个调整一下」。
- 关键设计（不是照搬菜单那套）:
  - 菜单从**触发器那一侧**生长（顶边轴心），弹窗从**自身中心**升起（中心轴心）。轴心不同，参数规格相同（280ms / `power4.out` / 入场期 `will-change`）。
  - **图片预览只淡入、不缩放**：图片的 `zoom` / `pan` 是用户交互状态，写在自己的 inline `transform` 上，GSAP 直接动 `transform` 会把它覆盖掉。这是读代码时发现的，不是猜的。
  - `Drawer` 保持上游 `'drawer'` 分支的共享元素 ghost——那是它专属形变，不能被通用弹窗形态替代。
- 实测: `Modal` 面板起始 `0.943` → 到位 `212ms`，遮罩 `opacity 1`。
- 守卫收敛: `OVERLAY_MOTION` 的豁免清单从 6 条收到 **2 条**（`morph.ts` 分派实现 + `Drawer.vue`），因为弹窗与图片预览现在各有专用入口，不再直写形态。
- 冻结面新增两处破例: `ui/Modal.vue`、`layout/CommandPalette.vue` 登记进 `LOCAL_MANAGED`。**现有 5 个 `src` 例外**（Select / HoverCard / Modal / Topbar / CommandPalette），代价在累积，已在 LOCAL-GUIDE 与代码注释里写明。
- 验证: `vue-tsc rc=0`；`OVERLAY_MOTION: PASS`；`FIDELITY: PASS`（7 条 OVERRIDE 显式打印）；`DEMO_HEALTH` 双主题 101 页 763 卡零命中；`KEYBOARD_VERIFY: PASS`。
- 交接点: 无阻断。`Image` 族的预览需要 demo 侧开启属性才触发，本轮只做了静态检查与逻辑复核，**未做运行时逐帧实测**——下次动它时要补。

### 2026-10-31 A+ 全量生效：修掉一处漏改并收紧守卫（同日第二十八笔，未提交）

- 当前状态: `Dropdown` 补接统一入口，A+ 现在全库一致（`Select` / `Dropdown` / `Cascader` 实测 198–202ms 到位）。守卫升级为拦所有直写 kind。全守卫 PASS。
- 用户指令: 「先用 A+ 改一版我们看看效果」——A+ 在上一笔已落地，本笔是**复核时发现漏改**。
- 发现的漏改: `Dropdown` 起始仍是 `0.86`、到位 `327ms`，走的是旧 `modal` 分支。
  - 原因：第 23 笔我直接把 Dropdown 改成了 `'modal'`，而第 25 笔批量替换的锚点是 `'pop'` 版本，**正好跳过它**。
  - 教训：**批量替换必须按「直写任意 kind」匹配，不能只匹配一种**；改完要用运行时数据验收，不能只看"替换成功 N 个"。
- 守卫升级（`check_overlay_motion.py`）:
  - 判据从「只拦 `'pop'`」扩到「拦 `'pop'` / `'modal'` / `'drawer'` 任意直写」。
  - 豁免清单写明确理由：`Modal` / `CommandPalette`（居中弹窗）、`Image` / `ImagePreview` / `ImagePreviewGroup`（全屏遮罩）、`Drawer`（用 `'drawer'` 分支的共享元素 ghost，是它专属形变）。
  - 双向验证：当前 PASS；把 Modal 移出豁免后能精确报出 2 处。
- 实测一致性: Select `0.914 → 200ms`、Dropdown `0.914 → 202ms`、Cascader `0.912 → 198ms`。
- 验证: `vue-tsc rc=0`；`OVERLAY_MOTION: PASS`；`FIDELITY: PASS`；`DEMO_HEALTH` 双主题 101 页 763 卡零命中。
- 交接点: 无阻断。A+ 参数：`scale 0.88` / `280ms` / `power4.out` / 顶边轴心 / 入场期 `will-change`。

### 2026-10-31 浮层入场改为「优化版缩放」：用户实测推翻规范推断（同日第二十七笔，未提交）

- 当前状态: 内容面板入场回到**从锚点缩放**，并修掉上游 `modal` 分支的三个缺陷。全守卫 PASS。
- 用户反馈: 「A 缩放是最好的，丝滑，还可以更好吗？」——**推翻了上一笔的判断**。
- 判断反转（必须记住的教训）:
  - 上一笔我按 Material 规范（对话框 `scale 0.86` / 菜单 fade + slide）把下拉改成位移，理由是缩放会让文字重栅格化、背景模糊跟着缩放。
  - 但实测观感相反：**缩放有「从触发器长出来」的来源感，位移只是「滑进来」，缺来源**。
  - 结论：规范是通用参考，**实际观感优先**。技术缺陷应该被修掉，而不是用换语法来回避。
- 三项修复（`morph.ts` 自己实现，参数可控）:
  1. **长尾**：`expo.out` 46ms 就到 0.944、之后 150ms 只再走 0.05。换 `glide`（`power4.out`），时长 380 → **280ms**。
  2. **文字重栅格化**：入场挂 `will-change: transform, opacity` 提升合成层，`onComplete` 立即 `clearProps` 清理（实测 310ms 后回到 `auto`）。
  3. **原点不准**：上游按面板几何算 `transformOrigin`，轴心可能落在中部像「从肚子鼓起来」。固定为**顶边中心**（面板在视口上半则底边）。
- 实测: scale `0.914 → 0.955 → 0.98 → 0.992 → 1`，**209ms 到位**（原版 262ms 才到 0.995）。
- 对比工具: `frontend-design/references/overlay-motion-compare.html` 已改为三栏——A 原版缩放 / **A+ 优化缩放（现在）** / B 位移对照，带真实 `backdrop-filter` 材质。
- 顺带记录一个被证伪的假设: 之前怀疑「掉帧 / 背景模糊重算」导致卡顿，实测 rAF 稳定 16.7ms、零超 20ms 帧，**主线程没压力**；首帧宽度也单调递增无跳变。观感问题来自曲线与栅格化。
- 验证: `vue-tsc rc=0`；`OVERLAY_MOTION: PASS`；`FIDELITY: PASS`；`DEMO_HEALTH` 双主题 101 页 763 卡零命中。
- 交接点: 无阻断。若还需更「贴手」，可试 A+ 的时长再压到 0.24s，或 scale 收到 0.9。

### 2026-10-31 浮层入场改位移：定位「不丝滑」的真因（同日第二十六笔，未提交）

- 当前状态: 内容面板入场从「锚点缩放」改为「位移 12px + 淡入」；小气泡仍走 `pop`。全守卫 PASS。
- 用户反馈: 「弹出窗口还是不够丝滑，有一叠卡顿感，为什么？」
- 排查（三个假设逐个证伪/证实）:
  1. **掉帧？否**。实测 rAF 平均 16.7ms、最大 16.8ms、超 20ms 帧 **0**；关掉 `backdrop-filter` 后数据相同。
  2. **首帧跳变？否**。逐帧记录面板宽度单调递增 `221.9 → 256.6`，无「先大后小」。
  3. **真因：语法用错 + 材质冲突**。`.m-float` 带 `backdrop-filter: blur(28px)`，对它做 `scale` 会让浏览器每帧按新尺寸重采样背景并重算高斯模糊——**透过面板看到的卡片也在缩放**；同时面板内文字被重新栅格化，动画中发虚。叠加 `expo` 曲线长尾（262ms 时 scale 仍停在 0.995），观感就是「一叠卡顿」。
- 规范依据: Material 把对话框（从中心升起）用 `scale 0.86`，**菜单用 fade + slide**。下拉紧贴触发器，属于后者。上一笔把 dialog 的语法套到了 menu 上。
- 修复: `overlayMenuEnter` 自己实现位移入场（`y 12 → 0` + 淡入，0.26s `--ease-reveal`），**完全不缩放**；方向按面板落在视口上半/下半决定；退场只淡出 0.14s。小气泡仍调上游 `pop`。
- 实测新入场: scale **恒为 1**；`y 7.9 → 3.3 → 1.3 → 0.4 → 0.1 → 0`；opacity `0.35 → 0.73 → 0.89 → 0.96 → 1`；**216ms 完全落定**（此前 262ms 还停在 0.995）。
- 对比 demo: `frontend-design/references/overlay-motion-compare.html` —— 三栏并排（A 缩放 / B 位移 12px / C 位移 8px 更快），**带真实 `backdrop-filter` 材质**，否则看不出差别。已实测可运行、零报错。
- 验证: `vue-tsc rc=0`；`OVERLAY_MOTION: PASS`；`FIDELITY: PASS`；`DEMO_HEALTH` 双主题 101 页 763 卡零命中；`A11Y_WIRING` / `KEYBOARD_VERIFY` PASS。
- 交接点: 无阻断。若用户觉得 12px 仍偏弱，C 方案（8px + 0.20s）已在 demo 里备好。
