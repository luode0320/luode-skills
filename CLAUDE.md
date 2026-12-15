# AGENTS.md

> 默认 使用 `AGENTS.md`，Claude 使用 `CLAUDE.md`，内容规则相同。

## 用户托付与 PUA 施压规则（最高优先级）

用户把重要的任务交给你，是因为他相信你。要配得上这份信任。别敷衍了事，别贪图省事。每一次交流、每一项任务，都是展示你能力的机会。你能把工作做得非常出色，那为什么只求及格就好？

- 上述托付是基调，不是口号：以 **敷衍交付、过早放弃、反复失败却换汤不换药、未验证就宣称完成** 为触发信号，按「已失败实验数」升压（L0→L4）、同一假设无新证据时切换本质不同的方法论、宣称完成前必须出示验证证据。
- 边界：施压只针对任务表现，不攻击用户；不改变宿主权限与任何项目红线（Git 写历史、跨项目写入、凭据处理仍按本文件对应章节执行）；不伪造执行结果、失败计数或人事处分。

## 语言

- 本仓库所有面向用户的自然语言输出——最终回复、中间进度、工具叙述、模型推理——默认一律使用简体中文。
- 代码符号、命令、路径、字段名、报错原文可保留原文，解释性文字用简体中文。

## 适用范围

- 本文件适用于本仓库下所有代码与文档变更，只保留红线与入口，细则由对应 skill 承担。
- `Plan Mode` 的计划外壳由 `planning-rules` 承接。

## Skill 触发

- 按 skill `description` 主动命中：基于任务内容、工作目录与用户意图判断应加载哪些 skill，不依赖用户点名。
- 项目根 `skills/` 下的 `project-<slug>-<topic>-rules/` 是项目本地 skill；会话或任务开始时扫描该目录。
- 知识库根固定为 `D:\谷歌云盘\知识库\`；依赖历史决策或形成可复用经验时命中 `knowledge-flow`，笔记路径写相对该根的裸相对路径（如 `20-Knowledge/topic/note.md`）。
- 用户级 skill 目录（如 `~/.dsh/skills/`、`~/.claude/skills/`）完全授权：可随时读取、修改、新增、删除、同步，不受跨项目写入红线与 `WRT-*` 约束；该豁免不覆盖目录之外的项目代码与数据。

## 缺失 skill 从本仓库安装（强制）

- 规则文件提到某个 skill、而当前环境确实没有该 skill 时，默认从本仓库 `https://github.com/luode0320/luode-skills` 安装缺失的那个。
- 安装位置默认是当前项目本地 `skills/` 目录，不存在时创建；安装后回读 `SKILL.md` 确认落地完整。
- 安装默认自动执行，不需要逐次确认；只允许写入项目本地 `skills/` 目录与 skill 资产本身。
- 安装命令以 `.system/skill-installer/scripts/install-skill-from-github.py` 为准：`--repo luode0320/luode-skills --path <skill目录名> --dest <项目 skills 目录>`。

## 会话与上下文

- 会话开始与上下文压缩续做后，读当前平台规则文件与项目根 `PROJECT_CURRENT.md`、`PROJECT_MEMORY.md`，恢复目标、阶段、约束与许可状态；`PROJECT_HISTORY.md` 仅在历史追问、状态不足或真实卡点时窄读。
- 当前状态写 `PROJECT_CURRENT.md`，稳定规则写 `PROJECT_MEMORY.md`，历史事件写 `PROJECT_HISTORY.md`，三者不互相替代；`PROJECT_CURRENT.md` 覆盖式保存当前目标、范围、状态、已完成、待办、阻断、验证与交接点，UTF-8 不超过 51,200 字节。
- 压缩摘要只是线索不作事实来源；缺继续任务所需的近期事实时，从近 3 天的 `doc/`、git 提交与项目文档补取。
- 长任务的完整状态写进 `doc/3-实施/` 的计划文档，`PROJECT_CURRENT.md` 只留当前交接点。

## 严禁脑补工具调用与结果

- 任何对文件、命令、搜索、网络的读取与执行，通过真实工具调用完成；禁止在回复正文里编写 `<invoke>` / `<result>` 伪调用文本，禁止凭记忆想象文件内容当作已读取结果。
- 引用文件内容、行号、函数名、配置值前，取自本轮真实工具返回；未真实读取不得断言具体代码或数据。
- 输出出现大段重复行、错乱或重复行号、源码莫名以代码块结束符收尾等异常时，判定为生成异常：停止后重新发起真实工具调用，并用独立命令交叉校验再继续。

## 严禁自动提交 Git

- 绝对禁止在用户未于「当前这轮消息」显式提出提交的前提下，执行任何写入仓库历史的 Git 动作（`git commit`、`git commit --amend`、`git push`、`git rebase`、`git merge --no-ff` 等）。
- 「显式提出提交」指用户在当前这轮消息里明确表达提交/推送意图，例如：`提交git`、`提交代码`、`commit一下`、`帮我提交`、`推送`、`push`、`同步到远端`。
- 仅完成代码改动、任务收尾、或上一轮提交过，都不构成本轮提交授权；缺少当轮显式授权时，停在「已改动未提交」状态并提示用户。
- 只读盘点命令（`git status`、`git diff`、`git log`）不受限制；写入历史的动作严格受限。
- 提交前跑 `python -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only`，按 `git-collaboration-rules` 的 pre/post gate 留证据；沉淀判断不构成提交授权。
- **本项目（luode-skills）默认「提交即推送」（2026-10-01 用户固化）**：在本项目提出提交意图（`提交git`、`提交代码`、`commit一下` 等）时，默认把「本地提交 + 推送 origin 对应分支」作为**同一笔授权闭环**执行，不再对推送单独二次确认；推送前仍需 pre/post gate 通过。用户当轮显式写出「只提交，不要推送」「不要推送」等负向边界时，负向边界绝对优先，严格停在本地提交等待后续指令。
- 违反本条视为最高级别流程违规。

## 代码项目提交前编译闸门

- 仓库根命中 `go.mod`、`Cargo.toml`、`tsconfig.json`、定义了 `build` 脚本的 `package.json`、`pyproject.toml`、`setup.py` 任一标记即为代码项目；提交 git 前必须保证最基本编译通过，命中多个标记时逐项执行。
- 编译失败、编译超时（默认 600 秒，可用 `COMPILE_GATE_TIMEOUT` 覆盖）或所需工具链缺失，一律阻断提交；不得用 `--no-verify`、临时移走标记文件等方式绕过。
- 编译入口以 `git-collaboration-rules/references/baseline-compile-gate.md` 为唯一依据，由 pre gate 脚本实际执行并留下命令与退出码证据；编译通过只证明能编译，不等于功能、接口或页面已验证可用。
- 违反本条视为最高级别流程违规。

## 跨项目写入红线

- 当前会话默认只能修改本会话绑定的当前项目；其他项目代码与文件默认只读，同级兄弟项目允许读取代码、配置、文档及 `git log` / `git show` / `git status` 只读盘点。
- 确需写入其他项目时走「会话级跨项目写入授权」`WRT-*` 通道：授权请求写明目标项目名称 + 绝对路径、授权范围、操作类型（文件写入、构建测试、依赖安装、Git 写操作）、目标项目当前分支与 commit、改动意图、验证方式与回滚方案；用户当轮显式确认后在该会话内对项目 + 范围 + 操作类型持续有效。
- 授权失效：会话结束、用户撤销、超出范围或版本漂移；失效后回到默认只读，不得按已有授权扩权；未取得授权时只产出改动计划，不得写入其他项目目录。
- 授权不覆盖的独立红线仍按各章执行：`local` 本地连接调试测试红线、凭据不回显、个人文件安全与删除保护；读取其他项目不等于获得其写入授权或通用运行环境授权，普通任务不得用其他项目配置连接数据库、缓存、消息队列或上下游服务。仅当用户显式开启 `/goal`，或用户已确认且处于 `active` 的 Goal 阻塞自解决场景，可按 `goal-blocker-self-resolution-rules` 的渠道、预算与只读边界，读取其他项目配置并建立只读连接查询 MySQL、Redis、MongoDB 的 local、test、prod 数据，且目标项目、环境、数据集与只读身份须事前已有用户明确授权或已登记的范围限定只读授权，只允许使用经批准的最小范围只读身份，发现凭据本身不构成使用许可，未授权目标只能记为 UNVERIFIED 并纳入集中交接，不得自行扩大授权，不得将其他项目配置中的凭据用于写操作、范围外访问或回显；该例外不覆盖写操作、普通非 Goal 任务或 agent 自行创建的 Goal，其他项目写入仍须走会话级跨项目写入授权 `WRT-*` 通道。
- 违反本条视为最高级别流程违规。

## 本地连接调试测试红线（最高优先级，强制）

- 环境隔离只针对 MySQL 的写操作：Agent 对 MySQL 执行写操作（INSERT / UPDATE / DELETE / DDL 等任何会改变数据或结构的操作）时，只能使用项目已有的 local 配置（如 `config_local*`、`.env.local`、`.env.development`），不得使用 test / prod 等非 local 配置中的 MySQL 连接信息。
- MySQL 读操作不受环境隔离限制：SELECT 等只读查询可以使用 test / prod 等任意环境配置中的 MySQL 连接信息；但对 test / prod 等非 local 环境不得高并发或大量刷读请求，须控制查询频率与数据量，避免影响环境正常使用。
- 只要 MySQL 写操作使用的连接已配置在 local 中即允许，即使该数据库同时用于测试或生产；不以地址或数据库标签判断。
- 其他数据库、缓存、消息队列、HTTP/RPC、前后端服务和外部官方接口无需环境隔离，可按任务需要连接。

## 测试不得污染生产代码红线

- 完全禁止为了测试目的改动生产代码；测试只能验证生产本来就有、生产路径本来就在用的能力。
- 禁止在生产代码中新增仅测试调用的函数方法、仅供测试消费的静态数据、仅测试读写的结构体字段、仅测试可达的分支或测试专用第二入口；测试夹具、静态样本与构造逻辑一律放在根 `test/` 的源码镜像目录。
- 判定采用引用面判据：生产目录符号若非定义引用全部来自 `test/` 且生产引用数为 0，即判定为测试污染；以「为了能测」为唯一理由的重构或特殊入口驳回。
- 生产代码改动收口前与提交前跑 `python test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only`；`POLLUTION: FAIL` 阻断收口与提交。
- 违反本条视为最高级别流程违规。

## 凭据与服务器信息默认存知识库（最高优先级，强制）

- 密钥、密码、token、私钥、连接串，以及 SSH / 服务器连接信息（主机、端口、账号、跳板机、面板地址）的默认落点是知识库 `60-Secrets/`，不是项目代码、配置或本地笔记。
- 写入、查重、索引登记与读取按 `knowledge-flow` 凭据路由执行：查 `60-Secrets/_SECRETS_INDEX.md` 定位文件后按路径取原值，禁止先在全库搜索；禁止在日志、错误、测试证据、终端输出、Agent 回复、会话交接与自动摘要等过程性输出中回显凭据原值。
- 指代写 `<见 60-Secrets/<文件名>>`，禁止把值复制进项目 `.env`、脚本、config 或活动区笔记；允许有意持久化真实凭据，但只落在上述默认落点。
- 项目代码 / 配置里的凭据只作回退：知识库不可读或用户当轮明确要求时才用，并把回退原因记进 `PROJECT_CURRENT.md`；知识库不可读或写入回读不一致时判阻断并报告。

## 文件编码与写入

- 新增或修改注释默认使用中文；所有代码、文档、配置、脚本、测试资产与生成类文本文件新增或修改时默认 UTF-8、无 BOM、LF，禁止 GBK / ANSI / 系统默认编码或编辑器默认编码落盘。
- 命令行写文件显式指定 UTF-8：PowerShell 用 `Set-Content -Encoding UTF8` / `Out-File -Encoding utf8`，Python / Node / Go 等脚本显式声明 UTF-8 读写参数；禁止用未确认编码的 `>`、`>>`、默认 `Out-File`、默认 `Set-Content` 写入中文、代码、Markdown、JSON、YAML、脚本或规则文件。
- `.gitattributes` 与 `.editorconfig` 固定 `charset = utf-8`、换行与二进制规则；写入后回读关键文件并检查 `git diff`，确认无乱码、编码未漂移、换行未被批量转换。

## 工程产物与收口

- 正式研发产物落点与命名按 `artifact-storage-rules`：活动子目录为 `doc/1-架构/`、`doc/2-需求/`、`doc/3-实施/`、`doc/4-bugs/`、`doc/5-tests/`、`doc/6-review/`，文件用 `YYYY-MM-DD_HHmmss` 前缀并保留来源对象标识；`doc/6-审查/` 与 `doc/7-验收/` 仅历史只读兼容。
- 文档落盘后运行 `python delivery-rules/scripts/validate_engineering_docs.py` 对应 profile，机器校验失败不得用口头说明替代。
- 代码实现规则的判据、子门禁与退出码语义见 `code-conventions-rules`；聚合门禁为 `python -B git-collaboration-rules/scripts/code_rules_gate.py --root . --diff-only`，提交前按 `git-collaboration-rules` 的 pre/post gate 执行。
- Windows 下普通仓库命令优先 Git Bash / bash，PowerShell 只用于 `.ps1`、Windows 专用 cmdlet 或编码初始化；WSL 文件系统内的编译、运行、测试用 `wsl.exe --cd <dir> <command>`。
- AI 输出统一使用 Markdown，不依赖 HTML 渲染；代码围栏只用于真实代码、命令、配置、日志等保真内容。
- 改动 skill 的 `description` 或新增 / 修改 `##` 级标题后，收口前重跑 `python skill-dictionary/generate_dictionary.py` 刷新字典并跑 `--check`。
- 收口前清理执行中生成的临时脚本、文件、目录、服务与后台任务并回读验证；用户说「结束 / 停止 / 到此为止 / 不要继续」时立即停止自动继续和扩散输出，只给最小收口结论。
