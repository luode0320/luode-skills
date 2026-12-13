# tapd-openapi Hook 资产状态

## 结论

`hooks/hooks.json` 在当前公共 Hook 机制下不会被任何宿主加载，它只作为历史上下文保留。

## 原因

| 项 | 说明 |
| --- | --- |
| 加载点 | 宿主加载的是用户级或项目级的 hooks 配置文件，skill 目录不是加载点 |
| 处理器类型 | 文件内使用的提示型处理器不在当前宿主的命令型处理器契约内 |
| 文件用途 | 它是宿主专属的 Plugin Hook 文档格式，与仓库公共机制的中立声明格式不同 |

## 正确替代路径

需要为 tapd 场景接入 Hook 时，按仓库公共机制走三步：

1. 在 `hook-framework-rules/references/hooks/` 下写中立声明，事件用中立别名。
2. 需要新环境时只新增或替换 `hook-framework-rules/environment-data/` 下的运行环境档案。
3. 运行自举装载器把声明同步到宿主配置：`python hook-framework-rules/scripts/hook_loader.py --spec <声明文件> --profile <档案文件> --scope user --apply`。

声明书写规范见 `hook-framework-rules/references/hook-spec.md`，装载行为见 `hook-framework-rules/references/loader_contract.md`。

## 处置口径

本文件与 `hooks/hooks.json` 都保留原文，不删除历史上下文。失效标注只阻断误用，不改变原有正文。
