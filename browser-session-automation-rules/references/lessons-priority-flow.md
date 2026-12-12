# 实战经验优先流程（新增）

> 本文件从 browser-session-automation-rules/SKILL.md 下沉；内部路径均相对本文件所在的 references/ 目录，按需读取。

以下规则来自真实浏览器自动化执行复盘，默认优先于“理想流程”：

执行前命中浏览器、session、snapshot 或 shell 高风险调用时，先触发 `execution-failure-learning-rules` 的 `prevent` 并查阅 [execution-failure-casebook.md](execution-failure-casebook.md)；执行失败后走 `recover`，修复并按同一成功标准复验后再写 candidate。

1. **先判定页面状态，再做交互**
   - `open` 后立刻执行：`get title` + `get text body`
   - 按状态分流：命中业务页继续自动化；命中登录页进入登录分支（优先复用已有 session/state）；命中 WAF/风控页进入风控兜底分支
2. **变更启动参数前必须清会话**
   - 需要切换 `--args` / `--user-agent` / profile 时，先执行 `close --all`，否则容易复用旧 daemon 参数
3. **页面跳转后必须重抓 ref**
   - click 提交、导航、弹层切换、异步刷新后，旧 `@eN` 视为失效；固定动作：`wait --load networkidle` -> `snapshot -i`
4. **高风险站点强制留证据**
   - 每个关键阶段至少保存：`url`、`title`、`snapshot`、`screenshot`；失败时必须带证据回传
5. **会话复用优先级**：`--session-name`（长期复用） > `--state`（文件恢复） > `--auto-connect`（临时兜底）
6. **重试必须有限次并可解释**：建议最多 2-3 次，每次说明触发原因、调整动作、结果
7. **测试截图只临时保留，收口前必须清理**：过程截图允许保留用于定位问题，测试完成后默认删除，只有用户明确要求保留时才集中归档

完整经验与命令模板见：
- [browser-operation-lessons.md](browser-operation-lessons.md)
