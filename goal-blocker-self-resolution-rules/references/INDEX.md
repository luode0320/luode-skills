# goal-blocker-self-resolution-rules References 索引

本文件是 goal-blocker-self-resolution-rules 全部参考文档的可导航索引。SKILL.md 是流程入口，本表补充每份参考文档的职责与读取时机。

> 使用原则：先按 SKILL.md 确认当前阻塞类型与流程阶段，再在本表定位对应参考文档；执行时以参考文档原文为准，不凭记忆推断预算或授权边界。

## 参考文档

| 文件 | 职责 | 读取时机 |
| --- | --- | --- |
| [self-resolution-channels.md](self-resolution-channels.md) | 定义从当前仓库到 MySQL、Redis、MongoDB 的渠道顺序、local、test、prod 环境分类、知识库索引路由与访问控制 | 选择自查渠道、判断能否查询其他项目或非 local 环境时 |
| [evidence-budget-and-handoff.md](evidence-budget-and-handoff.md) | 定义 FOUND、NOT_FOUND_CONFIRMED、UNVERIFIED 三态证据、失败类型、六项预算阈值、八项证据字段、脱敏与集中交接 | 记录查询证据、控制尝试预算、整理集中交接时 |
| [authorization-boundaries.md](authorization-boundaries.md) | 定义 /goal 与 active 激活条件、只读身份授权边界、MySQL 写操作 local 限制、WRT-* 写入通道与红线职责边界 | 判断是否允许读取配置、建立只读连接、继续独立步骤或拒绝越权动作时 |
