# Bug 生命周期公共契约

本契约承接 Bug 阶段共同保护语义：MySQL 使用 local 配置、侦察优先只读、临时诊断可清理、结论回写同一主文档、修复针对根因。

- 一句话 Bug、截图与信息缺口进入 `discovery-and-gap`；静态证据不足且需要观察状态时进入 `runtime-diagnostics`。
- MySQL 缺少可用 local 配置、侦察写数据、无目标调试、将临时诊断保留为业务逻辑均为停止条件。
- Bug 是否关闭由 `bug-validation-rules` 判断；旧能力回归由 `test-regression-rules` 判断。

## 公共前置与归档动作（Bug 各阶段共用）

以下动作由本契约统一定义，Bug 家族各阶段 skill 只引用、不重复抄写细则：

- **主文档落点**：进入任一阶段前先确认或创建当前 Bug 的统一主文档；路径、目录名、入口文件与同 Bug 复用策略统一由 `../artifact-storage-rules/references/path-map.yaml` 与 `../artifact-storage-rules/references/update-policy.md` 定义。
- **归档形状**：各阶段结论一律回写同一份主文档，采用追加而非重写、落盘才算完成；正文与附录分工、审查与验收门禁接入统一由 `../artifact-storage-rules/references/lifecycle-doc-contract.md` 第四节定义。
- **阶段指针**：录入归 `bug-intake-rules`、复现归 `bug-reproduction-rules`、静态定位归 `bug-root-cause-rules`、修复建议归 `bug-fix-proposal-rules`、关闭验证归 `bug-validation-rules`；每个阶段只写本阶段新增语义。
