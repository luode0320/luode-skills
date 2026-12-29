# 查找、引用与复用契约

## 查找顺序

1. 明确路径、文件名、符号或当前编辑文件优先。
2. 使用 `placement_catalog.py query` 取得唯一规范位置。
3. 在规范位置按名称、关键行为、输入和输出搜索同语义实现。
4. 需要调用链或影响面时使用 CodeGraph；索引不存在且处于只读规划时回退本地搜索。
5. 多候选无法依据当前文件、模块或语义裁决时再请求用户确认。

## 旧项目渐进采纳

先判断本次代码是维护已存在的遗留源码，还是新增业务、模块或独立逻辑：

1. 遗留代码仅在项目根 `目录规则收敛清单.yaml`（历史项目兼容 `doc/1-架构/3-目录规则收敛清单.yaml`）的 `legacy_source_roots` 已登记根内维护；不得新增源码文件、目录或独立逻辑。
2. `adopted_paths` 只接受能由 V2 Catalog 返回唯一位置的路径；该路径的后续新增必须按 Catalog 的允许子目录、内容类型和扩展名规则执行。
3. 目录名称或职责相似不构成沿用依据。无法唯一匹配的既有遗留目录必须先人工登记为 `legacy_source_roots`，再进行维护。
4. 新业务、新模块和可独立演进的新逻辑始终通过 Catalog 查询 V2 唯一位置；不得以维护遗留目录为由回退到 `legacy_source_roots`。
5. `strict` 与 `legacy` 保持既有含义；`adoption` 策略以收敛清单决定 V2 路径扩展与遗留维护边界。`check`、`init`、`render` 都不得写入、更新或自动生成该清单。

**检查范围**：`placement_catalog.py check` 默认执行全树审计；提交门禁使用 `--diff-only` 只检查当前 Git 工作区改动路径。未触及的历史存量违规不阻断当前改动，但改动路径自身位于非法目录时仍按 strict 规则报告；完整合规盘点仍运行不带 `--diff-only` 的全树模式。

## 引用方向

- 二进制启动装配只从对应入口文件开始：独立后端默认入口为根 `main.<ext>`，额外入口为 `cmd/<binary>/main.<ext>`；同仓后端入口为 `backend/main.<ext>` 或 `backend/cmd/<binary>/main.<ext>`。入口目录不承载可复用业务包，复用逻辑必须回到源码根、业务域或公共技术目录的规范位置。
- 路由与控制器可依赖业务层、根 `common/`、根 `middleware/`、根 `utils/` 与 `common/util/` 的公开入口。
- 业务服务可依赖 `database/`、根 `common/`、根 `utils/`、`common/util/` 与本业务域代码。
- 根 `utils/` 只依赖自身子包、语言标准库与第三方依赖；不得依赖源码根、业务域、`database/`、`common/`、`global/` 或 `middleware/`。
- `common/util/` 可依赖项目其他包，但不得承载业务流程；其实现文件必须直接放在该目录，禁止建立子目录。源码根 `util/` 是废弃位置，新代码不得进入。
- 业务域之间禁止直接导入对方任何目录（无 `rpc/` 例外）；跨域共享结构仅走根 `common/` 与 `global/` 非业务运行引用。
- 根 `common/request/`、`common/response/`、`common/constant/`、`common/error/`、`common/validation/`、`common/dto/`、`common/page/`、`common/msg/` 可作为稳定公共结构直接流通。`common/msg/` 只允许依赖 `common/constant/`、`common/error/` 等稳定结构与 `resources/i18n/` 资源加载，禁止反向依赖具体业务域，也不承载业务流程。根 `global/` 只能提供已装配的配置、日志、数据库连接和技术客户端等非业务运行引用，禁止保存、传递业务实体、业务列表、业务状态或可变业务缓存。
- `database/`、根 `utils/`、根 `common/`、根 `global/`、根 `middleware/` 禁止反向依赖具体业务域。
- `database/connection/` 只提供数据存储连接与客户端初始化，`database/model/{db,redis,mongo}/` 只承载相应存储模型；二者不得承载业务流程。独立 SQL 脚本只能使用 `database/scripts/sql/ddl/` 或 `database/scripts/sql/init/` 的直接 `.sql` 文件，Mongo shell 脚本进入 `database/scripts/js/`，Redis 执行脚本进入 `database/scripts/lua/`，自动迁移源码仍只在 `database/migration/`。
- `database/repository/` 不得调用迁移程序；自动迁移只允许启动装配、迁移命令和数据库初始化链路调用，且只执行表、字段、索引等结构 DDL，不自动执行初始化数据。
- 新增目录、删除目录或职责迁移后，更新根目录 `项目设计.md`，不再保留 `doc/1-架构/2-目录树.md` 等历史兼容读取路径。

## 版本化目录导入别名对齐（强制）

导入版本化目录（`router/<v?>/`、`controller/<v?>/`、`entity/<v?>/`、`service/<v?>/` 及其内嵌子包）时，导入别名必须与版本目录名对齐：`v1<后缀>`、`v2<后缀>`。

- 正例：`v1list "ellipal_finance/internal/service/v1/list"`、`v2list "ellipal_finance/internal/service/v2/list"`。
- 反例：`swapList "ellipal_finance/internal/service/v1/list"`——`swapList` 不携带版本信息，与 `v2list` 不对称，无法从调用处看出这是 v1 的包。
- 原因：同一业务多版本并存时，语义别名让版本从名字上消失；调用方只记得"调了 swapList 的缓存清理"，实际只清了 v1，v2 停留在旧过滤结果直到 600 秒 TTL 兜底，且无任何报错。
- 要求：同一业务域的 v1/v2 版本包必须成对以 `v1<后缀>` / `v2<后缀>` 别名引用，禁止语义别名与版本别名混用；清理类成对调用必须逐个版本显式执行。
