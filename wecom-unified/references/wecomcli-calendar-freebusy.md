# calendar schedules free list — 查询参与人共同空闲

> 字段索引：保留命令、参数与返回字段名；调用前以 `wecom-cli --help` 与实测返回为准。

- 命令：`wecom-cli calendar schedules free list`
- 参数：`userids`*、`begin_time`*、`end_time`*、`min_duration_minutes`、`strategy`、`limit`、`total_count`、`extra_info`、`slots[]`、`slots[].begin_time`、`slots[].end_time`、`slots[].available_users`、`slots[].available_count`、`slots[].busy_users`（* 为必填）
- 主题：输出前必检（CRITICAL） / 命令示例 / 参数 / 返回结构 / 典型场景 / 查询范围约束 / 异常处理 / 参考
