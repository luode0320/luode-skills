---
name: package-structure-rules
description: 用于判断前后端同仓、独立后端、独立前端项目中新增或修改目录、包、模块、代码文件分解（拆分后的目录落点与同级目录内聚，行数阈值按 AGENTS.md 的代码分解与目录内聚规则）、数据库资产、静态数据、配置、公共结构、工具包、第三方 SDK、中间件、定时任务、缓存任务、异步任务与源码层的唯一位置、职责和依赖方向；目录查询、渲染、初始化和检查统一由本 Skill 的 Catalog 负责。只负责代码位置、目录落点与依赖方向的判据，不代替代码风格、命名、注释、测试策略等相邻 skill 的专项规则。
---

# 代码位置目录规则 V2

本 Skill 是代码位置、查找和引用的唯一 Owner。它只保留三类项目：前后端同仓、独立后端、独立前端。

## 唯一事实源

- 人工可读目录树：`references/project-layout-v2.md`。
- 机器可读目录事实：`references/placement-catalog.yaml`（结构定义见 `references/placement-catalog.schema.json`）。
- 目录查询与检查入口：`scripts/placement_catalog.py`。
- 查找、复用、引用与依赖方向：`references/lookup-and-reference-contract.md`。
- 配置、数据库、后端工具包、前端目录分别由对应 reference 细化：数据库与执行脚本见 `references/database-layout.md`，独立前端项目见 `references/frontend-project-layout.md`。
- 领域实体目录内的文件粒度与 `req`/`resp` 命名：`references/entity-file-naming.md`。
- 结构体按类型与作用划分的角色谱系、落点与注释口径：`references/struct-role-layering.md`。
- `.vscode/launch.json` 与 `.vscode/tasks.json` 的分环境启动与编译任务规则：`references/vscode-launch-tasks.md`。

当人工文档与 Catalog 不一致时，停止新增目录；先修复两者一致性，再继续生成或引用代码。

## 核心边界

1. 同仓根仅保存工作区资产、`integration/` 和 `doc/`；后端、前端业务资产分别留在其独立项目中。
2. 后端根级唯一位置：`config/`、`database/`、`utils/`、`common/`、`global/`、`crontask/`、`cachetask/`、`async/`、`middleware/`；不建立根 `data/`。后端 `config/` 根直接存放 `load.<ext>`（配置加载与解析）与 `model.<ext>`（配置结构定义），`config/yaml/` 是唯一配置模式、只存放配置数据，允许有意持久化凭据原值、默认不依赖环境变量；`config/embedded/` 已废弃，strict 下存在即报错；Go 由 `config/load.go` 通过 `//go:embed yaml/config.*.yaml` 编译期加载。`test/` 与 `mock/` 目录不承载配置数据源，测试和 Mock 所需的运行时配置数据统一使用 `config/` 下的 `test` 环境。`test/config/` 和 `mock/config/` 允许作为测试配置加载/解析逻辑的目录，这不属于配置数据源，而是测试代码的一部分。`load.<ext>` 环境识别支持 `-env`、`APP_ENV`、`ENV`，优先级 `-env > APP_ENV > ENV > local`。`.vscode/launch.json` 只强制至少保留一条 `local开发环境启动`（`args ["-env=local"]`、无 `preLaunchTask`），其余启动配置数量与命名由项目自定，不要求为 `config.test.yaml`、`config.prod.yaml` 铺满启动配置；已存在的启动配置环境只走 `-env=<env>`、禁止用 `env.APP_ENV` 注入，且必须能找到对应环境文件，需要先编译的配置挂 `tasks.json` 的统一 `build` label（细则见 `references/vscode-launch-tasks.md`）。接口测试涉及 MySQL 时使用 local 配置，不要求独立 apifox 库；细则见 `references/configuration-layout.md`。
后端项目根未列举且不在禁止清单的中性目录允许存在，新增需用户确认。
3. 前后端同仓、独立后端、独立前端的项目根均固定提交 `Dockerfile`、`AGENTS.md`、`CLAUDE.md`、`PROJECT_CURRENT.md`、`PROJECT_MEMORY.md`、`PROJECT_HISTORY.md`；`PROJECT_STYLE.md` 仅在确有长期风格时创建并提交。`AGENTS.md` 与 `CLAUDE.md` 正文必须一致，分别供 Codex 与 Claude Code 读取；目录规则只负责其位置、初始化、查询和只读一致性检查，具体正文结构由项目规则、项目记忆与项目风格 Owner 管理。
4. 后端根 `utils/` 承载可独立复制的技术工具包与 SDK；根目录只允许工具包子目录，不得直接存放文件，也不得依赖项目其他包。IP 地址提取、标准化与归属查询只进入 `utils/ip/`；服务注册发现只允许 `utils/discovery/polaris/`、`utils/discovery/nacos/`。
5. 后端 `common/` 只允许 `request/`、`response/`、`constant/`、`error/`、`validation/`、`util/`、`entity/`、`dto/`、`page/`、`msg/`；`common/entity/` 存放跨业务域共享的公共实体（如 Currency 及报价/下单结果等被 100+ 处引用的领域模型），与 `common/dto/` 的接口出参 DTO 划清边界，不承载具体接口的请求/响应（那归 `entity/<v?>/`）；`common/util/` 直接存放可依赖项目其他包的高关联工具函数，禁止建立子目录，不承载业务流程。`common/msg/` 只存放国际化消息码定义、语言解析与消息渲染源码，多语言文案数据文件仍唯一落在 `resources/i18n/`。
6. 后端语言源码根直连业务域 `<domain>/`，业务相关逻辑通过 `router/<v?>/`、`controller/<v?>/`、`entity/<v?>/`、`service/<v?>/` 四类版本化目录完全隔离，其余为跨版本通用业务逻辑；未列出且不在禁止清单的其他目录允许存在，新增须用户确认，且不得作为规范目录的别名。项目关联工具统一进入 `common/util/`，源码根 `util/` 不再建立。业务域级通用目录为 `api/`、`base/`、`constant/`、`util/` 与单文件 `init.<ext>`（域初始化入口，全量注册本域所有版本路由）；版本化目录各自内嵌 `<v?>/`（版本从 `v1` 递增），包名用 `v?router`、`v?controller`、`v?entity`、`v?service` 别名引用；**版本化目录内任意包的导入别名必须与版本目录名对齐（`v1<后缀>` / `v2<后缀>`，如 `v1list` / `v2list`），禁止用业务语义别名导入版本化包（如 `swapList` 导入 v1 的 list 包）**——语义别名会让 v1/v2 从名字上无法区分，多版本并存时极易漏调某一版本（实测：v1/v2 各持一份缓存时只清了 v1，v2 直到 600 秒 TTL 才兜底且不报错）。`entity/<v?>/` 内一个接口一个文件、请求与响应各自独立成文件，文件名用 `req<Interface>` / `resp<Interface>`（Go 与 TS 小驼峰、Java PascalCase、Python snake_case），禁止聚合成 `request.<ext>` / `response.<ext>` 或按类型聚合成 `dto`/`types`/`models`；同一接口的响应树（只被它内嵌引用的子结构）留在该接口的响应文件内不拆散；被跨版本包引用的结构不进 `entity/<v?>/`，改放根 `common/`，细则见 `references/entity-file-naming.md`。业务域之间禁止直接导入对方任何目录（无 `rpc/` 例外），跨域共享结构仅走根 `common/` 与 `global/` 非业务运行引用。业务域内未列出的其他目录允许存在，新增须用户确认。
7. `database/connection/` 是关系型数据库、Redis、Mongo 等数据存储服务的连接、连接池与客户端初始化源码入口；`database/model/` 只允许 `db/`、`redis/`、`mongo/` 子目录。`database/migration/` 是自动迁移生产源码；手工执行脚本统一进入 `database/scripts/`，按执行文件类型分子目录：独立 SQL 只进入 `database/scripts/sql/ddl/`、`database/scripts/sql/index/` 或 `database/scripts/sql/field/{create,update,delete}/`，Mongo shell 脚本进入 `database/scripts/js/`，Redis 执行脚本进入 `database/scripts/lua/`，每个脚本叶子目录只直接存放声明扩展名文件，禁止生产源码与子目录。旧 `database/sql/` 已废弃，命中即禁止。
8. 不建立根 `protocol/`、项目级 `schema/`、业务源码内独立 `tests/`、`infrastructure/`、`third_party/`、`supply-chain/`、`coverage/`；仓库根 `test/` 是唯一活动测试代码根，不属于生产包结构。
9. Swag 内部目录与 YAML 规则只引用 `swag-openapi-maintainer-rules`。
10. 二进制入口按项目类型固定：独立后端默认使用根 `main.<ext>`，额外二进制使用 `cmd/<binary>/main.<ext>`；前后端同仓的后端默认使用 `backend/main.<ext>`，额外二进制使用 `backend/cmd/<binary>/main.<ext>`。`cmd/main.<ext>`、同仓根 `main.<ext>`、同仓根 `cmd/` 和 `backend/cmd/main.<ext>` 均不是合法入口；`init` 不创建动态入口 pattern。
11. 目录树是规范集合，不是白名单穷举：`<source-root>/`、`<domain>/`、后端项目根、前端 `src/`、`src/modules/<domain>/` 允许存在规范外目录，新增须用户明确确认，并满足扩展目录准入四条（见 `project-layout-v2.md` 统一规范目录与扩展目录节）。`forbidden_paths`、`allowed_children` 已声明父目录和跨域导入边界继续硬性禁止。
12. **代码分解与目录内聚**：阈值与合法例外唯一见 `AGENTS.md` 的「代码分解与目录内聚规则（强制）」，本节不重复数字；本 skill 只负责目录侧的落点判据（何时该拆到不同目录、拆完落哪个规范目录）。

## 使用方式

先查询，再创建或引用：

```bash
python package-structure-rules/scripts/placement_catalog.py query --artifact utils --category discovery --technology polaris
python package-structure-rules/scripts/placement_catalog.py query --artifact utils --category ip
python package-structure-rules/scripts/placement_catalog.py query --artifact common-util
python package-structure-rules/scripts/placement_catalog.py query --artifact router
python package-structure-rules/scripts/placement_catalog.py query --artifact project-governance --category agents
python package-structure-rules/scripts/placement_catalog.py query --project-kind frontend --artifact project-governance --category claude
python package-structure-rules/scripts/placement_catalog.py query --artifact database-migration --category field --operation create
python package-structure-rules/scripts/placement_catalog.py query --artifact binary-entrypoint --category primary
python package-structure-rules/scripts/placement_catalog.py query --project-kind fullstack --artifact binary-entrypoint --category additional
python package-structure-rules/scripts/placement_catalog.py render --all
python package-structure-rules/scripts/placement_catalog.py check --root <项目根目录> --project-kind backend --language go --policy strict
python package-structure-rules/scripts/placement_catalog.py check --root <旧项目根目录> --project-kind backend --language go --policy adoption --adoption-manifest doc/1-架构/3-目录规则收敛清单.yaml
```

用法查询（guide 子命令）：

```bash
python package-structure-rules/scripts/placement_catalog.py guide --category time --language go
python package-structure-rules/scripts/placement_catalog.py guide --category conversion --language go
python package-structure-rules/scripts/placement_catalog.py guide --category cache --technology redis --language go
python package-structure-rules/scripts/placement_catalog.py guide --category json --language go
python package-structure-rules/scripts/placement_catalog.py guide --category log --language go
python package-structure-rules/scripts/placement_catalog.py guide --category http --language go

python package-structure-rules/scripts/placement_catalog.py guide --category decimal --language go
python package-structure-rules/scripts/placement_catalog.py guide --category all --language go
```

guide 返回结构化 JSON，包含目录、用途、owner_skill、related_skills、usage_recipes、package_alias 和 example_scope。category 支持别名映射：json -> serialization、log -> logging、convert/conversion、message/mq、scheduler/cron。

`check` 始终只读；后端 `strict` 必须同时传入 `--project-kind backend` 与 `--language`，以校验 `common/util/` 的语言扩展名。strict 必须拒绝三类项目根缺失 `Dockerfile`，当 `AGENTS.md` 与 `CLAUDE.md` 同时存在时还必须拒绝正文不一致；旧项目的 `adoption` 不因缺失 Dockerfile 或治理文件而自动迁移。`init` 创建必需目录和必需根文件，并仅在 `--enable backend.root.project-style` 时创建条件 `PROJECT_STYLE.md`；它不移动、不删除、不重命名用户文件，也不代替对应 Owner 填充文件正文。

创建版本化目录内的 `router/<v?>/`、`controller/<v?>/` 时，`init` 必须显式传入 `--enable backend.router --domain <domain> --language <language>`（Java 另传 `--base-package <base-package>`）；版本占位符 `<v?>` 默认解析为 `v1`，新增版本由调用方显式传入 `<v?>` 决定。

二进制入口是人工实现的动态 pattern，不属于 `init` 可创建的静态骨架。查询只返回 pattern 事实；显式启用任一 `binary-entrypoint` 条目必须失败关闭，不得创建 `main.<ext>`、`<binary>` 或其它占位路径。

## 旧项目渐进采纳

旧项目不自动迁移目录。项目人工维护的收敛清单固定为 `doc/1-架构/3-目录规则收敛清单.yaml`：

- `adopted_paths` 仅登记可由 V2 Catalog 唯一匹配的规范路径；该路径后续扩展仍必须遵守匹配的 Catalog 目录、内容类型和子目录约束。
- `legacy_source_roots` 登记已冻结的遗留源码根及其当时已有目录和文件；其中内容只能维护，禁止新增源码文件或源码目录。
- 收敛清单使用 UTF-8 YAML；本机具备 PyYAML 时接受普通缩进 YAML，缺少该库时仅可使用 JSON 兼容 YAML。
- 名称或职责相似的遗留目录不得自动推断为可沿用；必须人工登记为 `legacy_source_roots` 后才可继续维护。
- 新业务、新模块和可独立演进的新逻辑必须进入 V2 Catalog 唯一位置，不得在 `legacy_source_roots` 内新增实现。
- `strict` 与 `legacy` 策略保持原有语义；`adoption` 策略依据收敛清单核验渐进采纳边界。`check`、`init`、`render` 均不得创建、修改或补全收敛清单。

## 相邻 Skill 边界

- `swag-openapi-maintainer-rules`：拥有 Swag/OpenAPI 内部文件规则。
- `architecture-doc-rules`：拥有项目真实目录树文档；目录新增、删除、迁移后必须更新 `doc/1-架构/2-目录树.md`。
- `code-snippet-location-rules`：拥有用户仅提供代码片段时的真实文件定位流程。
- `codegraph-analysis-rules`：拥有符号、调用链与影响面分析。
- `common-util-rules`：拥有公共复用资格；实际物理路径仍以本 Skill Catalog 为准。

## 通过标准

- 同一项目类型、代码类型、能力、技术与操作只返回一个规范位置。
- Catalog、目录树、CLI 和测试 fixture 对相同规则给出一致结论。
- 禁止路径、源码与 SQL 混放、非法子目录在 strict 策略下稳定失败。
- 单文件、函数与目录内聚符合 `AGENTS.md`「代码分解与目录内聚规则（强制）」的阈值，超标处已拆分或已按该节留痕例外。
- 目录规则变更后，更新真实项目目录树文档与相邻 Skill 引用，不复制竞争 Owner。
