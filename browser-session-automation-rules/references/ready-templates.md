# 可直接使用的模板

> 本文件从 browser-session-automation-rules/SKILL.md 下沉；内部路径均相对本文件所在的 references/ 目录，按需读取。

| Template | 说明 |
| --- | --- |
| [templates/form-automation.sh](templates/form-automation.sh) | 带校验的表单填写流程 |
| [templates/authenticated-session.sh](templates/authenticated-session.sh) | 登录一次，后续复用状态 |
| [templates/capture-workflow.sh](templates/capture-workflow.sh) | 带截图的内容抓取流程 |

```bash
./templates/form-automation.sh https://example.com/form
./templates/authenticated-session.sh https://app.example.com/login
./templates/capture-workflow.sh https://example.com ./output
```

TAPD 任务不属于本 skill：TAPD 全流程强制使用 `tapd-cli`，绝对禁止用浏览器或本 skill 的 template 访问 TAPD 页面。
