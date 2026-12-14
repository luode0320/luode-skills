# 案例：worktree 由独立会话承载（2026-12-14）

> 归属 owner：`skill-absorption-rules`。记录本 skill 的一次实战吸收，供下次吸收对照。

## 1. 触发与来源

用户指定两个实战会话作为来源，要求把它们的 worktree 配合做法吸收进本 skill，并定为**强制规则**：

- `mvs_9bd60842929b4c59bee834ceb0075746`（标题：切换至 stocks-gold-silver-bsc 并复验预缓存撤回）——工作目录为项目根 `G:/home/luode/EllipalFinance-go`，分支 `dev`。
- `mvs_a220509c3f5246b18a661cb8774690a7`（标题：Stocks 工作树独立会话）——工作目录为 `G:/home/luode/EllipalFinance-go/worktree/stocks-gold-silver-bsc`，分支 `worktree/stocks-gold-silver-bsc`。

## 2. 来源会话暴露的真实问题

来源会话走过的路径，正是本轮要修的缺陷：

1. 首个会话被要求「切换到 worktree/stocks-gold-silver-bsc 继续任务」，实际做法是**在命令里显式指定路径**读取该 worktree 的文件，宿主默认工作目录始终是主工作区。
2. 该会话自己核实后明确回答：「**没有完全隔离**……本会话实际绑定的默认工作目录仍是主工作区……此前说的『切换』指的是后续操作显式指定该路径，不是宿主层面的隔离。」
3. 后续又核实：「即使没有并发任务，在当前项目中新建会话也不会因为会话是新的，就自动切到 `worktree/stocks-gold-silver-bsc` 分支。」
4. 最终的正解是新建会话并**显式绑定工作目录**到该 worktree，再由该新会话只读核对自己的工作目录、Git 根目录与分支。

结论：路径参数不等于工作目录切换，独立会话才同时实现会话层与检出层的隔离。

## 3. 吸收的规则

新增第 7 条硬规则「独立会话承载」：新增 worktree 必须由**独立新会话**承载，该会话的工作目录与 Git 根目录均为这个 worktree；禁止在原会话里继续操作新 worktree。

宿主实测的派发参数形态（`session_create` 真实入参）：

```json
{
  "title": "Stocks 工作树独立会话",
  "workspace_dir": "G:/home/luode/EllipalFinance-go",
  "location": {
    "mode": "existing_worktree",
    "worktree_dir": "G:/home/luode/EllipalFinance-go/worktree/stocks-gold-silver-bsc"
  },
  "content": "<任务首条消息>"
}
```

`location.mode` 用「复用已有 worktree」而非「新建」，因为 worktree 已由 `git worktree add` 创建，交给宿主再建会重复。

## 4. 裁决要点

- **合并**：独立会话承载流程、绑定核对命令、宿主能力缺失时停下报告、隔离范围不等于权限沙箱。
- **保留本地**：落点、分支前缀、忽略规则、生命周期、合回协议不动。
- **边界**：规则只管**新增 worktree 的承载方式**。已存在且已有专属会话在操作的 worktree，确认归属后复用，不重复建会话——否则会把「已有专属会话」误判为违规。
- **修正**：来源会话中「用 `git -C` 显式指定路径就算切换」的做法被明确判为**不是隔离**，写入 SKILL.md §1.6 与排查条目 6.7。

## 5. 可复用结论

1. 「切换到某个目录」在 agent 语境下有三种含义：命令路径参数、宿主工作目录、Git 检出目录。三者不等价，规则必须点名哪一层。
2. 判定隔离不能只看文件读写路径，要看会话的 Git 根目录：路径参数访问时 Git 根目录仍是主仓库。
3. 实战会话自证「没有完全隔离」这类回答，是规则缺口的直接证据，优先级高于文档推断。
4. 强制规则要留反例护栏：明确写出「已存在专属会话时不得重复建会话」，否则会被机械执行。
