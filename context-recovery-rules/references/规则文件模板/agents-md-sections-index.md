# AGENTS.md 受管章节索引

本文件只列出受管章节的标题与来源变量，不复制正文；正文的唯一权威来源是 `../../scripts/bootstrap_agents.sh` 内对应的 heredoc 变量（由 `sync_agents_file` 按 `MANAGED_SECTION_TITLES` 整章移除后，按下表顺序调用 `sync_section` 重建）。需要查看某一章节的确切文字时直接打开脚本对应变量，不在本仓库另存第二份正文。

| 序号 | 受管章节标题 | 脚本变量 |
|---:|---|---|
| 1 | 用户托付与 PUA 施压规则（最高优先级） | `BODY_USER_ENTRUSTMENT_PUA` |
| 2 | 语言 | `BODY_LANGUAGE` |
| 3 | 适用范围 | `BODY_SCOPE` |
| 4 | Skill 触发 | `BODY_SKILL_TRIGGER` |
| 5 | 缺失 skill 从本仓库安装（强制） | `BODY_SKILL_INSTALL_FROM_REPO` |
| 6 | 会话与上下文 | `BODY_SESSION_CONTEXT` |
| 7 | 严禁脑补工具调用与结果 | `BODY_NO_HALLUCINATE` |
| 8 | 严禁自动提交 Git | `BODY_NO_AUTO_COMMIT` + `BODY_NO_AUTO_COMMIT_PROJECT_EXTRA`（仅归属仓库） |
| 9 | 代码项目提交前编译闸门 | `BODY_COMPILE_GATE` |
| 10 | 跨项目写入红线 | `BODY_NO_CROSS_PROJECT_WRITE` |
| 11 | 本地连接调试测试红线（最高优先级，强制） | `BODY_LOCAL_ONLY_CONNECTION`（环境隔离仅针对 MySQL 写操作，默认允许 local、apifox、tmp 以及由用户授权提供的数据库环境，按 local→apifox→tmp→用户授权环境 顺序选择、用户指定优先，非 local 只读须控频） |
| 12 | 测试不得污染生产代码红线 | `BODY_TEST_POLLUTION` |
| 13 | 禁止重复造轮子与 demo 充数（最高优先级，强制） | `BODY_NO_REINVENT` |
| 14 | 解耦与独立变化轴（强制） | `BODY_DECOUPLING` |
| 15 | 凭据与服务器信息由项目自行控制并备份知识库（最高优先级，强制） | `BODY_SECRETS_VAULT` |
| 16 | 文件编码与写入 | `BODY_CHINESE_ENC` |
| 17 | 工程产物与收口 | `BODY_DELIVERY_OUTPUT` |
| 18 | Godot 项目工具配置（仅 Godot 项目） | `GODOT_TOOLING_SECTION` |
| 19 | 图像生成配置（仅 Godot 项目） | `GODOT_IMAGEGEN_SECTION` |

## 整章移除与重建规则

- `MANAGED_SECTION_TITLES` 是旧版已退役标题与当前受管标题的并集；`remove_managed_sections` 按该表整章移除匹配标题，再按固定顺序重建，因此旧章节不会在既有规则文件中驻留，手写章节原样保留。
- 各章节之间恰留一个空行，重复运行字节不变，幂等。
- 修改内容只改脚本对应变量，不要在各仓库规则文件里手改。

非受管但同属规则文件组的静态内容：`GITATTRIBUTES_CONTENT`（两种换行符变体）、`EDITORCONFIG_CONTENT`（两种换行符变体），只在 `.gitattributes` / `.editorconfig` 缺失时首次写入，不走 `sync_section` 增量同步。

子目录规则文件可声明跳过受管章节同步：在文件中单独写一行 `<!-- bootstrap-agents:skip-managed-sections -->`（脚本变量 `SKIP_MANAGED_SECTIONS_MARKER`，由 `has_skip_marker` 判定，允许首尾空白与 CRLF 行尾）。含该标记的子目录 `AGENTS.md` 不写入上表任何章节，脚本逐文件打印跳过原因；标记按文件生效，根目录规则文件忽略该标记，始终按上表同步。
