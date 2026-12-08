# 微函数规则与相邻 Skill 边界

本 Skill 只拥有函数级控制：业务/工具函数判据、单一调用方约束、单文件函数单元、函数版本化（入口 + `_vN` 实现、只增不改）、增量单测门禁、契约冻结编排和确定性校验脚本；它不拥有目录位置、行数数值基准、测试落点或工具函数复用策略。

| Skill | 关系 | 边界 |
|---|---|---|
| `code-quality-rules` | 数值判据 Owner | 拥有 200 行/80 行/参数 ≤2 基准与 `// exemption:` 格式；本 Skill 只做可执行校验与调用方维度，不另设数值。 |
| `package-structure-rules` | 唯一目录 Owner | 决定源码根与业务域目录位置；本 Skill 只引用目录做业务函数初判，不复制目录树。 |
| `test-strategy-rules` | 测试落点 Owner | 拥有根 `test/` 源码镜像与 `doc/5-tests/` 主文档契约；单测门禁消费其落点，不另立。 |
| `test-program-rules` | 测试程序规范 Owner | 拥有 Go 测试 ASCII 路径、源码目录禁 `*_test.go` 等约束。 |
| `reference-parity-golden-test-rules` | 冻结语义来源 | 仅借用「冻结输入输出基线 + 反向验证」语义；移植一致性本体仍归该 Skill。 |
| `common-util-rules` | 工具函数 Owner | 管工具函数复用资格、7 天冻结与公共工具索引；业务函数不适用复用优先，边界互指。 |
| `code-change-finalization-gate-rules` | 收口闸门消费方 | 消费本 Skill 的 `micro_function.py check` PASS/FAIL，判据不在闸门复制。 |
| `codegraph-analysis-rules` | 调用方证据 Owner | `codegraph callers` 结果作调用方计数证据；本 Skill 不拥有图查询实现。 |
| `code-style-consistency-rules` | 静态路由登记方 | 本 Skill 登记进其 static owner 路由，`6-review` 消费路由结论。 |
| `continuous-code-quality-supervisor-rules` | 监控消费方 | owner-routing-matrix 把本 Skill 列为受控质量 Owner。 |

## 明确不再拥有与明确保留

明确不再拥有：

- 不拥有业务域隔离、跨业务域 import 门禁或版本化目录体系；现行目录及依赖边界遵循 `package-structure-rules` 和项目规则。函数级 `_vN` 版本与目录版本分别管理。
- 不提供业务域 scaffold；目录初始化归 `package-structure-rules` 的 Catalog。
- 不把函数隔离扩展为 HTTP、gRPC、消息队列或真实微服务部署。

明确保留：

- 保留项目允许的业务目录下微函数单元的目录归组能力；它只表达若干函数共享同一业务能力、变更原因、生命周期或数据闭环，不是业务域隔离、独立服务或 import 边界。
- 微业务分组的准入、命名、拆分和平铺例外由 `micro-business-groups.md` 定义；物理目录由 `package-structure-rules` 定义。

## 零丢失承接映射（已替换并删除 micro-business-architecture-rules）

| 旧能力 | 承接去向 | 依据 |
|---|---|---|
| 跨业务域 import 门禁（`micro_business.py check`） | 能力已取消：业务域版本化目录体系已废除，检查对象不再存在；现行目录与依赖方向约束由 `package-structure-rules` 承担 | 2026-12-08 删除旧 skill 裁决 |
| 版本化目录体系（`router/v?/` 等四类） | 由 `package-structure-rules` 和项目规则管理；函数版本仍由 `_vN` 后缀管理 | 现行目录规则 |
| 业务域 scaffold | 用户裁决废除；目录初始化归 `package-structure-rules` | 本轮裁决① |
| `init` 幂等标记写入（upsert_section） | 承接为 `micro_function.py init`（`## 微函数架构约束` 标记） | 骨架复用 |
| `check --detect-new` 三态判定 | 承接为 `micro_function.py check --detect-new` | 骨架复用 |
| 确定性门禁 + 退出码 | 承接为 `micro_function.py check` 八子检查 | 骨架复用 |
| 业务域 README / 全局索引 md 规范 | 用户裁决废除（随业务域体系一并废除） | 本轮裁决① |
| CodeGraph 导入审查 | 承接为 `codegraph callers` 调用方计数证据 | 裁决②⑥ |
| 先建议→用户确认→再写标记流程 | 承接为 `trigger-and-marker.md` | 骨架复用 |
