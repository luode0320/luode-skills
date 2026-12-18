# Skill 集成方式

其他 skill 需要引用目录和命名规则时，优先引用本 skill，而不是重复写死模板。

## 推荐引用方式

- 需要知道根目录、入口文件或扫描范围时，优先读取 `../artifact-storage-rules/references/path-map.yaml`
- 需要知道各根目录职责时，读取 `../artifact-storage-rules/references/root-directories.md`
- 需要知道命名模板时，读取 `../artifact-storage-rules/references/naming-templates.md`
- 需要知道“更新原记录还是新建新记录”时，读取 `../artifact-storage-rules/references/update-policy.md`
- 需要判断历史文档是否可以删除时，读取 `../artifact-storage-rules/references/lifecycle-policy.md`
- 需要正文与附录分工、审查门禁与 Markdown 排版归属时，读取 `../artifact-storage-rules/references/lifecycle-doc-contract.md`

## 其他 skill 的写法建议

- 可以写“路径、命名和复用策略统一遵循 `artifact-storage-rules`”。
- 可以写“如需具体模板，读取 `../artifact-storage-rules/references/path-map.yaml`”。
- 可以写“根目录项目设计文档主入口统一遵循 `artifact-storage-rules` 中的 `项目设计.md` 规则”。
- 不再在各自 `SKILL.md` 中重复维护 `doc/1-架构/`、`doc/2-需求/`、`doc/3-实施/`、`doc/4-bugs/`、`doc/5-tests/` 等历史目录模板说明。
- 过程记录默认留在会话内，不要求写入 `doc/`；用户明确指定落点时按用户指定路径执行。
- 若本轮执行的是仓库内目录迁移，必须同步检查并更新仓库级 `AGENTS.md`、`README.md`、根目录 `项目设计.md`、`PROJECT_MEMORY.md`、`PROJECT_STYLE.md`；不要只移动文件。

## 变更优先级

如果全局目录或命名约定调整，默认顺序如下：

1. 先改 `artifact-storage-rules/references/path-map.yaml`
2. 再改 `artifact-storage-rules` 其他说明文件
3. 最后只同步修改其他 skill 中少量必要的引用描述

不要反过来先修改其他 skill，再回头补中央规则。
