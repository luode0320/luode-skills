# AGENTS.md / CLAUDE.md 受管章节索引

本文件只列出受管章节的标题与来源变量，不复制正文；正文的唯一权威来源是 `../../scripts/bootstrap_agents.sh` 内对应的 heredoc 变量（由 `sync_agents_file` 按下表顺序调用 `sync_section` 写入规则文件）。需要查看某一章节的确切文字时直接打开脚本对应变量，不在本仓库另存第二份正文。

| 序号 | 受管章节标题 | 脚本变量 |
|---:|---|---|
| 1 | 语言 | `BODY_LANGUAGE` |
| 2 | 用户托付与 PUA 施压规则（最高优先级） | `BODY_PREFACE` |
| 3 | 适用范围 | `BODY_SCOPE` |
| 4 | 需求与实施文档极致完整性 | `BODY_DOC_EXTREME_COMPLETENESS` |
| 5 | Skill 强制自动触发规则（最高优先级） | `BODY_SKILL_AUTO` |
| 6 | 严禁脑补工具调用与结果（最高优先级，强制） | `BODY_NO_HALLUCINATE` |
| 7 | 严禁自动提交 Git（最高优先级，强制） | `BODY_NO_AUTO_COMMIT` + `BODY_NO_AUTO_COMMIT_PROJECT_EXTRA`（仅归属仓库） |
| 8 | 代码项目提交前编译闸门（最高优先级，强制） | `BODY_COMPILE_GATE` |
| 9 | 跨项目写入红线（最高优先级，强制） | `BODY_NO_CROSS_PROJECT_WRITE` |
| 10 | Skill 命中强制规则 | `BODY_SKILL_HIT` |
| 11 | 注释任务强制流程 | `BODY_COMMENT_TASK` |
| 12 | 上下文压缩续做规则 | `BODY_CONTEXT_COMPRESS` |
| 13 | 文件编码与写入规则 | `BODY_CHINESE_ENC` |
| 14 | 变更最小化 | `BODY_MIN_CHANGE` |
| 15 | 本地连接调试测试红线（最高优先级，强制） | `BODY_LOCAL_ONLY_CONNECTION`（环境隔离仅针对 MySQL） |
| 16 | 测试不得污染生产代码红线（最高优先级，强制） | `BODY_TEST_POLLUTION` |
| 17 | 夹具与守卫参照物稳健性（强制） | `BODY_FIXTURE_ROBUSTNESS` |
| 18 | 最小实现优先级阶梯 | `BODY_MINIMAL_LADDER` |
| 19 | 输出格式规则 | `BODY_OUTPUT_FORMAT` |
| 20 | Windows / WSL 执行规则 | `BODY_WINDOWS_WSL` |
| 21 | CodeGraph 与代码检索 | `BODY_CODEGRAPH` |
| 22 | 插件检测安装规则 | `BODY_PLUGIN` |
| 23 | 图像生成强制规则 | `BODY_IMAGEGEN` |
| 24 | 代码生成风格入口规则 | `BODY_CODE_GENERATION_STYLE` |
| 25 | Karpathy 风格硬闸门 | `BODY_KARPATHY_HARD_GATES` |
| 26 | Goal 模式免确认推进与临时产物清理（最高优先级，强制） | `BODY_GOAL_LOOP_BOUNDARY` |
| 27 | 代码分解与目录内聚规则（强制） | `BODY_CODE_DECOMPOSITION` |
| 28 | 凭据与服务器信息默认存知识库（最高优先级，强制） | `BODY_SECRETS_VAULT` |
| 29 | 缺失 skill 从本仓库安装（强制） | `BODY_SKILL_INSTALL_FROM_REPO` |
| 30 | 注意 | `BODY_NOTICE` |
| 31 | 用户级 Skill 吸收同步到项目本地 skills/（强制） | `BODY_USER_SKILL_SYNC` |
| 32 | 用户级 skills 目录完全授权（强制） | `BODY_USER_SKILLS_FULL_AUTH` |
| 33 | 改bug/补逻辑禁止打补丁且需重构立即提示（强制） | `BODY_NO_PATCH_REFACTOR_PROMPT` |
| 34 | 计划完善度闸门（强制） | `BODY_PLAN_READINESS_GATE` |
| 35 | 微函数优先实现规则（强制） | `BODY_MICRO_FUNCTION` |
| 36 | 代码实现规则机器门禁（强制） | `BODY_CODE_RULES_GATE` |
| 37 | Godot 项目工具配置（仅 Godot 项目） | `GODOT_TOOLING_SECTION` |
| 38 | 图像生成配置（仅 Godot 项目） | `GODOT_IMAGEGEN_SECTION` |

## 首段受管小节：用户托付与 PUA 施压规则

| 位置 | 脚本变量 | 写入模式 | 落点 |
|---|---|---|---|
| 文件头之后、首个其它 `##` 章节之前 | `BODY_PREFACE` | `sync_section ... top` | 唯一一份，始终置顶 |

该小节承载两层内容：一是「用户托付信任、不得敷衍」的基调，二是按独立 skill `pua-rules` 执行施压的引用（含规则正文、方法论路由、风味与运行边界的位置）。

同步规则：

- 与其它章节一样走 `sync_section`，使用 `top` 模式：先移除同名章节，再插到首个 `##` 之前。
- 多个 `top` 章节的先后由调用顺序决定：越晚调用越靠前。当前调用顺序为 `语言` → `用户托付与 PUA 施压规则`，因此后者始终排在文件第一章节位。
- 各块之间恰留一个空行，重复运行字节不变，幂等。
- 修改内容只改脚本 `BODY_PREFACE`，不要在各仓库规则文件里手改。

非受管但同属规则文件组的静态内容：`GITATTRIBUTES_CONTENT`（两种换行符变体）、`EDITORCONFIG_CONTENT`（两种换行符变体），只在 `.gitattributes` / `.editorconfig` 缺失时首次写入，不走 `sync_section` 增量同步。

子目录规则文件可声明跳过受管章节同步：在文件中单独写一行 `<!-- bootstrap-agents:skip-managed-sections -->`（脚本变量 `SKIP_MANAGED_SECTIONS_MARKER`，由 `has_skip_marker` 判定，允许首尾空白与 CRLF 行尾）。含该标记的子目录 `AGENTS.md` / `CLAUDE.md` 不写入上表任何章节，脚本逐文件打印跳过原因；标记按文件生效，根目录规则文件忽略该标记，始终按上表同步。
