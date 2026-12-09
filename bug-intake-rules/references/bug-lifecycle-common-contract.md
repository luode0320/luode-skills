# Bug 生命周期公共契约

本契约承接 Bug 阶段共同保护语义：MySQL 使用 local 配置、侦察优先只读、临时诊断可清理、结论回写同一主文档、修复针对根因。

- 一句话 Bug、截图与信息缺口进入 `discovery-and-gap`；静态证据不足且需要观察状态时进入 `runtime-diagnostics`。
- MySQL 缺少可用 local 配置、侦察写数据、无目标调试、将临时诊断保留为业务逻辑均为停止条件。
- Bug 是否关闭由 `bug-validation-rules` 判断；旧能力回归由 `test-regression-rules` 判断。
