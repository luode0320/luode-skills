---
name: package-structure-rules
description: 用于判断前后端同仓、独立后端、独立前端项目中新增或修改目录、包、模块、代码文件分解（拆分后的目录落点与同级目录内聚，行数阈值按 references/structure-general.md 的代码分解与目录内聚规则）、数据库资产、静态数据、配置、公共结构、工具包、第三方 SDK、中间件、定时任务、缓存任务、异步任务与源码层的唯一位置、职责和依赖方向；目录查询、渲染、初始化和检查统一由本 Skill 的 Catalog 负责。只负责代码位置、目录落点与依赖方向的判据，不代替代码风格、命名、注释、测试策略等相邻 skill 的专项规则。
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

> 触发条件：判断文件与目录该落到哪里、或确认某个目录是否合规时读这一节。
- 同仓根只放工作区资产、`integration/` 与根目录 `项目设计.md`；历史 `doc/` 只读保留，不再新建，前后端业务资产留在独立项目。
- 后端根级仅允许 `config/`、`database/`、`utils/`、`common/`、`global/` 等规范目录，不建根 `data/`。
- `config/yaml/` 是唯一配置模式且只存放配置数据，允许有意持久化凭据原值，默认不依赖环境变量。
- 版本化目录 `router/`、`controller/`、`entity/`、`service/` 隔离版本，导入别名须与版本目录名对齐。
- 仓库根 `test/` 是唯一活动测试代码根，不建根 `protocol/`、项目级 `schema/`、源码内独立 `tests/`。

本节细则见 references/core-boundaries.md，按需读取。

## 使用方式

先查询，再创建或引用：

```bash
python package-structure-rules/scripts/placement_catalog.py query --artifact utils --category discovery --technology polaris
python package-structure-rules/scripts/placement_catalog.py query --artifact utils --category ip
python package-structure-rules/scripts/placement_catalog.py query --artifact common-util
python package-structure-rules/scripts/placement_catalog.py query --artifact router
python package-structure-rules/scripts/placement_catalog.py query --artifact project-governance --category agents
python package-structure-rules/scripts/placement_catalog.py query --artifact database-migration --category field --operation create
python package-structure-rules/scripts/placement_catalog.py query --artifact binary-entrypoint --category primary
python package-structure-rules/scripts/placement_catalog.py query --project-kind fullstack --artifact binary-entrypoint --category additional
python package-structure-rules/scripts/placement_catalog.py render --all
python package-structure-rules/scripts/placement_catalog.py check --root <项目根目录> --project-kind backend --language go --policy strict
python package-structure-rules/scripts/placement_catalog.py check --root <项目根目录> --project-kind backend --language go --policy strict --diff-only
python package-structure-rules/scripts/placement_catalog.py check --root <旧项目根目录> --project-kind backend --language go --policy adoption --adoption-manifest 目录规则收敛清单.yaml
```

用法查询（guide 子命令）：

```bash
python package-structure-rules/scripts/placement_catalog.py guide --category time --language go
python package-structure-rules/scripts/placement_catalog.py guide --summary
python package-structure-rules/scripts/placement_catalog.py guide --category conversion --language go
python package-structure-rules/scripts/placement_catalog.py guide --category cache --technology redis --language go
python package-structure-rules/scripts/placement_catalog.py guide --category json --language go
python package-structure-rules/scripts/placement_catalog.py guide --category log --language go
python package-structure-rules/scripts/placement_catalog.py guide --category http --language go

python package-structure-rules/scripts/placement_catalog.py guide --category decimal --language go
python package-structure-rules/scripts/placement_catalog.py guide --category all --language go
```

guide 返回结构化 JSON，包含目录、用途、owner_skill、related_skills、usage_recipes、package_alias 和 example_scope。category 支持别名映射：json -> serialization、log -> logging、convert/conversion、message/mq、scheduler/cron。

`check` 始终只读；后端 `strict` 必须同时传入 `--project-kind backend` 与 `--language`，以校验 `common/util/` 的语言扩展名。strict 必须拒绝三类项目根缺失 `Dockerfile`；仓库只维护 `AGENTS.md` 一份规则文件，不再校验双规则文件正文一致性；旧项目的 `adoption` 不因缺失 Dockerfile 或治理文件而自动迁移。`--diff-only` 只检查当前 Git 工作区改动路径（覆盖已暂存、未暂存、未跟踪、重命名与删除路径的触发），根必需文件与 `config/embedded/` 废弃检查仅在改动触及对应路径时执行；改动路径自身违规仍会报告，历史未触及存量不阻断当前改动；不带该参数时保持全树审计，非 Git 仓库或非仓库根目录使用 `--diff-only` 时失败关闭。`init` 创建必需目录和必需根文件，并仅在 `--enable backend.root.project-style` 时创建条件 `PROJECT_STYLE.md`；它不移动、不删除、不重命名用户文件，也不代替对应 Owner 填充文件正文。

项目经用户明确确认的非标准目录可在项目根 `.placement-confirmed.json` 登记：顶层为 `{"version":1,"locations":[...]}`，每项包含项目相对目录 `path`、仅限直接文件的扩展名列表 `extensions` 和确认用途 `reason`。严格检查仅豁免匹配条目的目录边界，不豁免禁止路径、其他校验或子目录；清单格式错误阻断检查。仅据用户明确确认写入，不自动推断或扩大授权。

创建版本化目录内的 `router/<v?>/`、`controller/<v?>/` 时，`init` 必须显式传入 `--enable backend.router --domain <domain> --language <language>`（Java 另传 `--base-package <base-package>`）；版本占位符 `<v?>` 默认解析为 `v1`，新增版本由调用方显式传入 `<v?>` 决定。

二进制入口是人工实现的动态 pattern，不属于 `init` 可创建的静态骨架。查询只返回 pattern 事实；显式启用任一 `binary-entrypoint` 条目必须失败关闭，不得创建 `main.<ext>`、`<binary>` 或其它占位路径。

## 旧项目渐进采纳

旧项目不自动迁移目录。项目人工维护的收敛清单固定为项目根 `目录规则收敛清单.yaml`（历史项目兼容读取 `doc/1-架构/3-目录规则收敛清单.yaml`）：

- `adopted_paths` 仅登记可由 V2 Catalog 唯一匹配的规范路径；该路径后续扩展仍必须遵守匹配的 Catalog 目录、内容类型和子目录约束。
- `legacy_source_roots` 登记已冻结的遗留源码根及其当时已有目录和文件；其中内容只能维护，禁止新增源码文件或源码目录。
- 收敛清单使用 UTF-8 YAML；本机具备 PyYAML 时接受普通缩进 YAML，缺少该库时仅可使用 JSON 兼容 YAML。
- 名称或职责相似的遗留目录不得自动推断为可沿用；必须人工登记为 `legacy_source_roots` 后才可继续维护。
- 新业务、新模块和可独立演进的新逻辑必须进入 V2 Catalog 唯一位置，不得在 `legacy_source_roots` 内新增实现。
- `strict` 与 `legacy` 策略保持原有语义；`adoption` 策略依据收敛清单核验渐进采纳边界。`check`、`init`、`render` 均不得创建、修改或补全收敛清单。

## 相邻 Skill 边界

- `backend-rules`：拥有 Swag/OpenAPI 内部文件规则。
- 目录树文档：根目录 `项目设计.md` 是唯一项目级总架构与目录树组合文档（落点约定见 `artifact-storage-rules`）；目录新增、删除、迁移后更新该文档，不再保留 `doc/1-架构/2-目录树.md` 等历史兼容读取路径。
- `code-conventions-rules`：拥有用户仅提供代码片段时的真实文件定位流程。
- `code-conventions-rules`：拥有公共复用资格与复用检索判据；实际物理路径仍以本 Skill Catalog 为准。

## 通过标准

- 同一项目类型、代码类型、能力、技术与操作只返回一个规范位置。
- Catalog、目录树、CLI 和测试 fixture 对相同规则给出一致结论。
- 禁止路径、源码与 SQL 混放、非法子目录在 strict 策略下稳定失败；`scripts/` 的 `dev/`、`build/` 只是优先子目录，平铺文件或其它子目录不报错。
- 单文件、函数与目录内聚符合 `references/structure-general.md`「代码分解与目录内聚规则（强制）」的阈值，超标处已拆分或已按该节留痕例外。
- 目录规则变更后，更新真实项目目录树文档与相邻 Skill 引用，不复制竞争 Owner。
