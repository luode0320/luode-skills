---
name: tapd-rules
description: '【适用】TAPD 平台任务：链接解析、CLI 调用、环境变量与凭据、评论回写、任务推进与流转。边界：只负责 TAPD 平台操作与任务状态机。不负责代码实现与根因分析（归 bug-rules 与 coding 域）、MeterSphere 操作（归 backend-rules）。触发：出现 tapd.cn 链接、用户要求查或改 TAPD 单、补录或完善 TAPD 任务、批量扫描清任务、评论回写。'
---

# TAPD 规则

## 入口与硬边界

- 出现 `tapd.cn` 链接即进入本域：`{TAPD_SITE_URL}/tapd_fe/{workspace_id}/{module}/detail/{id}`，统一交 TAPD CLI 处理。
- 强制 CLI，绝对禁止用浏览器操作 TAPD：Chrome Plugin、CDP、Playwright、Browser Use Cloud 一律不行；CLI 报错、缺凭据、页面已登录、用户点名要打开页面，都不构成用浏览器的理由。
- 只处理当前会话项目范围内的任务；Token 绝不回显；`git push` 远端始终禁止，本地 commit 按实现域规则执行。

## CLI 与环境预检

- 语法：`tapd-cli <entity> <subcommand> [key=value]`；`-` 与 `_` 等价；`workspaceid` 可省略，取 `TAPD_WORKSPACE_IDS` 首个。实体覆盖 story、bug、task、tcase、testplan、comment、iteration、wiki、timesheet、attachment、document、user。
- 安装源为独立仓库 `https://cnb.cool/tapd.cn/skills/tapd-cli`（官方 `tapd-skills` 聚合包无脚本）：`npm run build:bundle` 产 `scripts/tapd-cli.cjs`，或取 release 二进制；本仓库路径 `tapd-rules/scripts/tapd-cli.cjs`，运行 `node tapd-rules/scripts/tapd-cli.cjs`（WSL 先 `wslpath -u`）。
- 环境变量：`TAPD_TOKEN`、`TAPD_API_ENDPOINT`、`TAPD_SITE_URL`、`TAPD_WORKSPACE_IDS`、`TAPD_NPC_ROLE`、`TAPD_CLI_LOG`（1 输出、text/json/silent 级别）。
- 凭据真源 `~/.tapd/env.sh`（Windows 为 `$env:USERPROFILE\.tapd\env.sh`，与 WSL 同内容）；API `https://api.tapd.cn`，站点 `https://www.tapd.cn`，项目 ID `62459836,30399328,36150079`。
- Windows 需写入用户级环境变量并重启应用后生效（隔离 shell 不读 `.bashrc`）；当前会话可临时 export。WSL 交互终端读 `~/.bashrc`，`wsl -e bash -lc` 非交互不自动加载，需手动 source。不再使用 `.codex/config.toml [shell_environment_policy.set]`。
- 预检只判断有无、不回显明文：`[ -n "$TAPD_TOKEN" ] && echo OK len=${#TAPD_TOKEN}`，再 `curl -s -m 15 -H "Authorization: Bearer $TAPD_TOKEN" "$TAPD_API_ENDPOINT/users/info"`；缺失即阻断 TAPD 任务。更新凭据走「编辑 env.sh → 同步 WSL 并 chmod 600 → 写入 Windows 用户级环境变量 → 重启应用」。
- 排障与字段：`workspace_list` 返回空数组属正常；ID 短转长；自定义字段先查 `custom_fields_settings`；状态值须为合法枚举；创建人只能是 Token 绑定的真实员工（服务端只读，误建只能作废）；Bug 版本每次实时查询。

## 实体子域路由

- 需求（Story）：`tapd-stories-rules`，覆盖查询、创建、更新、状态流转、字段候选值与关联关系。
- 缺陷（Bug）：`tapd-bugs-rules`，覆盖查询、创建、更新、批量处理、密级缺陷与 Bug 版本/当前迭代规则。
- 测试用例与测试计划：`tapd-testcases-rules`，覆盖用例、目录、测试计划与 XMind/Excel 批量导入。
- 任务、迭代、评论、Wiki、工时、附件、用户、工作流、发布计划、SCM 关键字与企业微信通知仍留在本 skill 的 `references/`。

## 评论与回读

- 评论走 `tapd-cli comment add|list|count`，或 `tapd-rules/scripts/add_comment.py`（Markdown→HTML、@ 提及、线程回复）。
- 评论 description 必须 HTML（`<p>` 包裹）；GET 与 POST 不混用；参数形状按接口契约传。
- 读接口最多 2 次（原始 + 1 次降级）；写超时按回读确认，不盲重发。
- 输出规范：一条一行不合并；标题即链接；19 位单号全量；分组小标题；多条时先给总数再列全量。

## 任务推进状态机

- 三类核心意图：单任务分析（只回写五要素分析评论，不直接改码）；任务描述完善（补 description 或评论 @ 创建人）；批量扫描清任务（串行推进、缺陷优先，闭环一个再下一个）。
- 每条任务固定四阶段评论：① 分析（结论、根因、修复方案、验证方式与结果表、验证边界、遗留风险，无则写「无」）→ ② 开始执行时追加「agent 开始代码实现」→ ③ 实现后分节总结 → ④ 收口流转。四阶段评论必须发全。
- 执行链：环境预检 → 实现 → 本地真实自测 → 本地 commit → 总结评论 → 流转「待版本验证」并变更处理人为测试人员（杨莹、李红、韩忠宝）→ 回读核对处理人后再登工时 → 交付可点链接。
- 数据边界：错负责人字段会静默返回全项目数据，需过滤；跨 workspace 先统一重排再归项目；Story 只处理叶子并拆子 Task；Bug 严禁改原始描述也不建任务；Task 直接承接。
- 默认已授权：只读侦察、既定流程内评论回写；@ 名单两档：正常只 @ 触发用户，材料不足可同时 @ 创建人（creator 常是显示名，查不到登录名则文字点名并说明未触发通知）。需暂停：疑似已完成的边界判定、顺带缺陷处理、跨项目写入与 push 远端。
- 不可做的条目记缺口，@ 用户与创建人说明。
