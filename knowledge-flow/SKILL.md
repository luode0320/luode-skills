---
name: knowledge-flow
description: '把谷歌云盘同步的 Markdown 文件夹作为固定根目录的跨项目知识库，按 retrieve、capture、distill、iterate 循环检索与沉淀，并管好凭据读写路由与项目本地记忆边界。触发于回答依赖历史决策与长期偏好、本轮形成可复用事实决策流程或调试经验、需要取用 60-Secrets 凭据，或用户说「apikey: 值」「apikey 服务名 值」「存一下这个 key/token/密钥」「apikey 查 服务名」「服务名的 key 在哪」时。只负责知识库笔记与凭据存取，不负责项目本地记忆维护（memory-rules）、项目私有 skill 沉淀（skill-governance-rules）与非凭据类配置项管理。'
---

# 知识库知识流

## 目标

用本 skill 把一个 Google Drive 同步的普通 Markdown 文件夹变成固定根目录、文件系统驱动、本地优先、可自生长的跨项目知识库，同时明确项目本地记忆与知识库不混用。它围绕五条循环工作：

- retrieve: 在会话开始、上下文恢复或回答依赖历史知识的问题前，先从知识库检索相关笔记。
- capture: 在会话总结或阶段收口时，把有复用价值的会话信息保存为 Markdown 笔记。
- distill: 把会话中的稳定事实、决策、流程、定义和偏好沉淀为长期知识。
- iterate: 写入前先判定新信息是补充、矛盾未裁决还是取代旧结论；判为取代时按分级处置改状态、归档或删除旧笔记，并双向写入接替关系。知识库因此可迭代更新，而不是只增量堆积。
- learn: 把已确认的非预期执行失败转成一篇追加式、脱敏的执行案例笔记；笔记同时保存反例、正例、验证证据和状态事件，供后续精确检索。

所有笔记读写使用当前宿主的标准文件工具，不再依赖任何 CLI 桥接层：Windows 原生宿主用 Get-Content、Set-Content、Add-Content、Move-Item、Remove-Item、Select-String、rg；Linux 原生宿主用 cat、heredoc 重定向、mv、rm、find、rg。

## 项目本地记忆边界

项目启动上下文由项目目录父目录的当前平台规则文件，以及项目根目录下的三个文件组成：

项目本地长期事实与风格由 `memory-rules` 管理；需要初始化 `PROJECT_MEMORY.md` 时由 `context-recovery-rules` 自举。

## 选择性默认判定

仓库任务默认先做轻量判断。判断结果归入以下四类：

- 不适用：当前问题不依赖历史知识、知识库内容、长期用户偏好或重复实体，本轮也没有值得未来复用的事实；记录判断即可，不读写知识库。
- 检索：当前问题依赖历史决策、项目事实、用户偏好、重复实体、知识库内容，或出现"上次""之前""我们约定""当时怎么说"等信号；通过文件工具检索并读取匹配笔记后再引用。
- 沉淀：会话总结、阶段收口或最终回复前，按 [capture-retrieve-distill.md](references/capture-retrieve-distill.md) 的「沉淀触发硬信号」清单对照判断，命中任一即沉淀；判断依据要写进状态字段（如 `知识库:沉淀（命中信号2 推翻旧归因）`）。沉淀前先查同主题近似笔记，再决定创建、追加还是取代。不要求每轮都有沉淀，但要求写明依据。
- 阻断：本应检索或沉淀，但知识库目录不存在、不可读，或写入后回读失败；写明阻断原因。

## 固定根目录

本 skill 按运行环境使用一个固定的知识库根目录：

| 运行环境 | 知识库根目录 |
| --- | --- |
| Windows 原生 | `D:\谷歌云盘\知识库` |
| Linux 原生 | `/usr/local/src/谷歌云盘/知识库` |

不同宿主使用各自本地路径承载同步后的同一知识库；笔记路径参数不随宿主变化，始终使用相对当前宿主知识库根的裸相对路径。不要再通过配置文件或候选路径重新推导固定映射；固定映射一旦已知，后续所有检索、捕获和沉淀都直接以此目录为准。仅当知识库确实不在当前宿主默认位置时，才允许用环境变量 `KNOWLEDGE_VAULT_ROOT` 显式覆盖脚本根目录；这是例外通道，不是探测手段。

所有笔记读写限制在上述目录下。不得通过符号链接、相对路径 ..、盘符或 UNC 写出该范围。

## 工作流程

1. 需要项目背景时，按需读取项目本地记忆
2. 再判断当前阶段和知识库状态
3. 直接使用固定映射，并按场景读取参考文件：
   - 决定目录落点时读 [knowledge-layout.md](references/knowledge-layout.md)。
   - 读写笔记前读 [file-operations.md](references/file-operations.md)，确认路径安全规则与写后回读流程。
   - Linux 原生宿主时读 [linux-access.md](references/linux-access.md)，用 POSIX 工具口径替换 PowerShell 口径，并按回读校验流程执行。
   - 决定笔记字段、组件和双链规则时读 [note-schema.md](references/note-schema.md)。
   - 执行捕获、检索、沉淀流程时读 [capture-retrieve-distill.md](references/capture-retrieve-distill.md)。
   - 处理执行失败正反例、去重、状态事件和自动学习时读 [execution-case-notes.md](references/execution-case-notes.md)。
   - 处理冲突、过期笔记或敏感信息时读 [conflict-staleness.md](references/conflict-staleness.md)。
   - 需要连接数据库 / 中间件 / 服务器或调用带 token 的 API 时，按「凭据读取与写入路由」节处理：优先使用项目自身配置，需要知识库备份时先查 `60-Secrets/_SECRETS_INDEX.md`。
   - 需要把凭据备份到知识库或已登记备份需要更新时，按 [capture-retrieve-distill.md](references/capture-retrieve-distill.md) 的「凭据捕获路由」节判定是否可执行（没有就备份、有变化就更新）。
   - 做行为验证时读 [validation-checklist.md](references/validation-checklist.md)。
   - 处理跨项目候选沉淀时读 [project-memory-sync.md](references/project-memory-sync.md)。
   - 需要项目身份与跨宿主路径别名口径时读 [project-memory-layout.md](references/project-memory-layout.md)。
4. 写入前先通过文件工具检索，优先更新或链接现有笔记
5. 保护用户手写内容，只做窄范围编辑
6. 写入后补齐必要的 backlinks；索引由 query 自动重建，只有高价值笔记才补 INDEX.md 入口

知识库目录、路径或读写入口出现非预期失败时，先触发 `ops-rules` 的 `recover`；确认根因并在同输入下复验通过后，才把经验写入案例笔记的 `candidate`。

冲突候选用只读巡检入口 `python knowledge-flow/scripts/audit_vault_knowledge.py --json`；它默认覆盖全库，只输出候选、不做任何写入，处置仍走分级处置。归组要求同主题且共享标签达到下限，或标题相似度达阈值，并排除导航笔记（`type: moc`），避免候选清单被误报淹没。用 `--folder` 收窄范围时得到的是局部结论，不得当成全库结论引用。

巡检有强制触发时机，不是想起来才跑：知识库状态判为「沉淀」的轮次，写入并回读通过后跑一次；本轮新写或改写的笔记若出现在任一候选组，当轮完成三态判定并落状态。历史存量不要求当轮裁决。

笔记头部合规用 `python knowledge-flow/scripts/knowledge_index.py check`：校验活动区必填字段、状态枚举、接替关系双向性和双链有效性，退出码非零即不合规。`90-Archive/` 按只读归档豁免。

`check` 同样有强制触发时机，不是想起来才跑：任何笔记写入并回读通过后跑一次，退出码非零时当轮修到合规。不合规的写入不得登记引用台账的沉淀条目，也不得宣称沉淀成功。校验能报错但没绑到写入动作上，等于没人看。

## 谷歌云盘内容服务器同步（rclone bisync）

知识库所在 Google Drive 与 2.20 开发服务器 `192.168.2.20`（ssh `ellipal`，root）保持双向同步，服务器侧落点 `/usr/local/src/谷歌云盘`，内容与 `D:\\谷歌云盘` 对应（rclone 只保留每路径一份，Drive 同名重复项与本地快捷方式不参与）。

- 需要读取服务器上的知识库时直接读 `/usr/local/src/谷歌云盘/知识库/`；读取规则与本地知识库相同（60-Secrets 索引先行、禁止回显）。
- 同步由 `rclone-gdrive-bisync.service`（systemd，enabled，开机自启）常驻循环驱动：每轮结束后间隔 3600 秒再跑下一轮，每轮内调用 `/usr/bin/rclone bisync gdrive: "/usr/local/src/谷歌云盘" --fast-list --create-empty-src-dirs --exclude .tmp.drivedownload/** --exclude .tmp.driveupload/** --exclude desktop.ini --workdir /root/.cache/rclone/bisync`；失败自动 `--resync`。
- Google Drive 远程配置 `gdrive` 在 `/root/.config/rclone/rclone.conf`（自建 OAuth 桌面客户端，应用已发布为正式版）；OAuth 客户端 JSON 在本机 `C:\Users\luode\.config\gdrive-oauth-client.json`。
- 全流程细节、排障（`rate_limit_exceeded`、重复目录、systemd HOME 导致 workdir 漂移、同步中文件变更触发 critical error 等）与验证命令见 [gdrive-server-sync.md](references/gdrive-server-sync.md)。

## 凭据读取与写入路由

项目代码、配置或环境变量中的凭据由项目自行控制；知识库 `60-Secrets/` 只作集中备份，备份口径是「没有就备份、有变化就更新」（值没有变化时不重复写）。任务需要连接数据库、中间件、服务器，或调用带 token 的外部 API 时，按以下顺序取用凭据：

1. **优先项目自身配置**：优先使用项目代码、配置或环境变量中已有的凭据；项目需要的凭据由项目自行维护。
2. **知识库备份先查索引表**：需要从知识库取备份或核对备份时，读 `60-Secrets/_SECRETS_INDEX.md`，按「类型 / 服务 / 环境 / 使用项目」定位凭据文件名。不得先在全库 `rg` 搜密码。
3. **再读凭据文件**：按索引给出的文件名读取 `60-Secrets/<文件名>`（`.yaml` 或 `.env`）。
4. **禁止回显**：读取后，任何回复、笔记、日志、提交信息中都不得出现凭据值；需要指代时一律写 `<见 60-Secrets/<文件名>>`。
5. **备份不改变项目控制权**：项目 `.env`、脚本、config 与普通维护文档可以持有真实凭据并随项目 Git 提交；不要求删除或移走项目自身凭据，也不因项目已有配置而禁止同步备份。
6. **没有就备份**：密钥、密码、token、私钥、连接串与服务器连接信息（主机、端口、账号、跳板机、面板地址）在本轮出现且来源可靠（用户当轮给出，或从真源读到），而知识库 `60-Secrets/` 尚无该凭据备份时，默认备份一份，不需要用户逐次点名。新增走模板：复制 `_TEMPLATE.yaml` → 按命名规范改名 → 只留对应类型那段 → 填值 → 索引表登记 → 跑校验。只有服务名无法判定时才问一个问题；不得凭猜测填值，不得把模糊转述当凭据。
7. **有变化就更新**：已登记备份的值在本轮发生变化，且新值来源可靠（用户本轮明确给出或从真源读到）时，自动更新该备份，并同步 `updated` 字段、索引表「最近更新」列后跑校验至 PASS；值没有变化时不重复写。报告只写「已更新 `<文件名>` 的 `<字段名>`」，不回显值。不得凭猜测填值，不得在更新已有备份时顺便新建其他凭据文件。

凭据本体**永不进入**活动区沉淀通道：即使命中「必须沉淀」硬信号，凭据也只能备份到 `60-Secrets/`；经验本身若无凭据值且有复用价值，另写脱敏笔记并用 `<见 60-Secrets/<文件名>>` 指代。完整触发判定见 [capture-retrieve-distill.md](references/capture-retrieve-distill.md) 的「凭据捕获路由」节。

目录纪律、命名规范与禁令清单见知识库 `60-Secrets/_README.md`；索引表与模板在同目录。凭据写入的边界与活动区禁令见 [conflict-staleness.md](references/conflict-staleness.md) 的「敏感信息」节。

机器校验：`python knowledge-flow/scripts/check_secrets.py`，五项检查（文件名合规、索引双向对齐、id 与文件名一致、泄漏检测、git 忽略），退出码非零即不合规。回归夹具：`python knowledge-flow/tests/check_secrets_test.py`。

**独立触发短语**：用户说「apikey: <值>」「apikey <服务> <值>」「存一下这个 key/token/密钥」「这个密钥存知识库」「以后要用这个 key」「apikey 查 <服务>」「<服务> 的 key 在哪」「用一下 <服务> 的凭据」时，直接按本 skill 的凭据存取细则执行，不另起第二套存储。

**写入七步、读取四步、命名与类型表、五条禁令、失败处理表与 Windows 平台注意**见 [secrets-store-and-retrieve.md](references/secrets-store-and-retrieve.md)。

## 捕获规则

- 稳定事实、决策、流程、定义、偏好和可复用模式沉淀到 20-Knowledge/
- 严格遵循目录白名单：只能写入 7 个固定中文主题目录或 3 个契约目录，严禁新造目录，严禁在 20-Knowledge 根下产生散落笔记
- **入网挂载硬门禁（严禁新增孤岛）**：写入新笔记在同一轮将其挂载到对应 MOC（或至少建立 1 处双链入链）；`工程实践/` 新增笔记归入对应二级 MOC 之一并在 MOC 补齐一句话索引与检索词
- **版本接替与归档硬约束**：对同一方案或计划的多版本演进，沉淀新版本时标 `supersedes` 并反向修改旧版本为 `status: superseded` 与 `superseded_by`；历史退役版本移入 90-Archive/
- `memory-rules` 标记为跨项目候选的条目按规则选择性沉淀
- 只有多个相关笔记已经形成主题网络，或明显能提升检索效率时，才创建或更新 30-MOCs/；反复出现的项目、仓库、工具用项目地图承接，不单独建实体笔记
- 不确定材料标 `confidence: medium` 或 `low` 并留在所属主题，不要把未确认内容伪装成高置信长期知识
- 写入前按 [capture-retrieve-distill.md](references/capture-retrieve-distill.md) 的「三态判定硬信号」显式判定补充 / 矛盾未裁决 / 取代，并写出判定依据；查重命中同主题笔记时写明「为什么不是取代」
- 判为取代时在同一轮内按分级处置改旧笔记状态、归档或删除，并与新笔记双向写入接替关系；只写一侧会被 `knowledge_index.py check` 拦下
- 每次写入后立即登记引用台账的沉淀条目；没有 readback 证据的写入不登记
- 不捕获纯闲聊、临时过程话术、未确认猜测、一次性中间草稿或对未来没有检索价值的信息
- 非预期执行失败只有在根因已确认且同输入、同成功标准的 local 复验通过后才进入 learn

## 检索规则

- **L1 -> L2 -> L3 阶梯式召回**：
  - **L1 根导航**：宽泛或跨领域问题优先读 `INDEX.md` 或快速读取轻量 `_index_summary.json`（< 15KB）确定领域大类，大幅节约启动 Token；
  - **L2 领域 MOC**：进入 `30-MOCs/`（含 6 大工程实践二级 MOC、各项目地图）获取问题树与核心经验矩阵；
  - **L3 原子笔记**：按精准路径窄读 1~2 篇原子笔记获取深度方案。
- **精准直达检索**：针对已知明确错误码、精准技术名词或特定函数名，直接用 `python knowledge-flow/scripts/knowledge_index.py query --keyword "<词>"` 直达；query 会自动输出结构化命中与 `recommended_moc` 推荐，支持 `--theme` 与 `--tag` 过滤
- 用别名、标签、实体名、来源名，以及可能的中英文变体扩展检索词，多查几个同义词而不是只查一个
- 索引命中为空时才退到 `rg` 全文兜底；手写 INDEX.md 与 30-MOCs 只作辅助线索，不作为覆盖全库的依据
- 回答前通过文件工具读取最强匹配笔记；`query` 的命中只是候选，未读取不得引用
- 每次读取后立即登记引用台账条目；只有真实读取成功的笔记可入表，检索命中但未读取的笔记不得入表
- 笔记名一律取自读写笔记时所用的相对路径的文件名部分
- 回答依赖检索结果时，引用本地笔记路径作为证据
- 已取代与已归档状态的笔记不作为当前事实：顺着接替关系跳到接替笔记
- 台账字段、登记时机与入表门槛见 [capture-retrieve-distill.md](references/capture-retrieve-distill.md) 的「引用台账」

## 文件系统约定

- 按宿主选择读写工具：Windows 原生宿主用标准 Windows 文件工具（见 [file-operations.md](references/file-operations.md)）；Linux 原生宿主用 POSIX 工具直读本地知识库根目录（见 [linux-access.md](references/linux-access.md)），不需要 PowerShell 或任何 bridge 命令
- 无论哪个宿主，笔记路径参数都只用裸相对路径；`D:\...` 与 `/usr/local/src/...` 绝对路径只出现在 shell 命令里，不写入 frontmatter、wikilink 或引用台账
- 所有文件操作使用 UTF-8 编码，写入后回读验证一致性
- 路径安全规则：所有笔记路径为相对知识库根（Windows 原生默认 `D:\谷歌云盘\知识库`，Linux 原生默认 `/usr/local/src/谷歌云盘/知识库`，可用 `KNOWLEDGE_VAULT_ROOT` 显式覆盖）的裸相对路径（如 `20-Knowledge/topic/note.md`），不得含 ..、盘符、UNC 或 Windows 非法字符
- 不要在笔记路径上再加 `知识库/` 前缀：根目录本身已经是 `知识库`，前缀叠加会生成嵌套目录 `<知识库根>\知识库`
- 执行案例目录（20-Knowledge/execution-failure-cases/）不得移动和删除，仅允许追加
