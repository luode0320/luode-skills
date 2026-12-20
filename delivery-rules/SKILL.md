---
name: delivery-rules
description: '【适用】交付总结、周报月报年报、项目时间线与按需文档落盘的统一规则入口。【边界】只负责交付侧判据：根目录 `项目设计.md` 的总架构与目录树组织、交付总结与周报事实汇总口径、用户明确要求落盘时的文档质量校验工具；过程文档默认留在会话内，不再强制写入 doc/。路径真相源归 artifact-storage-rules。【不负责】不负责需求分析、Bug 根因、实施计划与真实测试执行，也不替代发布动作、代码评审或上线放行。【触发】需要更新项目设计总览、写交付说明、周报月报年报、项目时间线，或用户明确要求把文档落盘时使用。'
---

# 交付规则（项目设计 / 交付总结 / 周报 / 落盘校验）

交付域统一入口。路径与命名的最终真相源是 `artifact-storage-rules`，本 skill 只保留收口时会踩的判据。

## 落点与命名

- 根目录 `项目设计.md` 是唯一的项目级总架构与目录树组合文档：架构总览、模块职责、主要业务链路、目录树与目录职责都写在这一份里；不再拆 `doc/1-架构/` 多个主入口。
- 过程文档（需求、实施、测试、review 等）默认留在会话内或由用户指定落点，不再要求写入项目 `doc/`；历史 `doc/` 只读保留。
- 用户当轮明确要求落盘文档时，按 `YYYY-MM-DD_HHmmss_<中文主题>.md` 命名并写入用户指定路径；不默认写入 `doc/`。
- 本次未提交改动中因方案调整而废弃的活动文档删除或清理对应段落，并同步其索引与引用；判据归 `code-conventions-rules`。

## 先结论后细节

- 正文先讲白话结论、影响、范围与完成标准，能独立被没看过代码的业务读者读懂；技术细节、稳定 ID、追踪矩阵、命令与日志证据进附录。
- 同一专题优先更新原文档，不新建平行同义文档。
- 标点门禁：`python delivery-rules/scripts/check_punctuation.py --lang zh <文件>`。

## 文档质量校验（可选工具）

- 过程文档默认不要求落盘，也不要求跑文档校验。
- 仅当用户当轮明确要求把文档落盘并按模板校验时，才运行：`python delivery-rules/scripts/validate_engineering_docs.py --profile <requirement|implementation_overview|implementation_cycle|style_regression> --doc <路径> --root <仓库根>`。校验失败即驳回，不得口头声明已检查。
- 校验目标可自动定位：`--doc` 改为可选，改用 `--latest` 或 `--staged`，三者互斥且缺省仍要求显式指定；零候选输出 `SKIP` 且退出码 0，来源非法或多候选失败关闭（退出码 2）。映射见 `git-collaboration-rules/references/target-auto-location.md`。
- 校验项：UTF-8、YAML front matter、稳定 ID、必填章节、空章节、占位与模糊词、N/A 理由、内部链接、Mermaid 代码块、追踪矩阵入口。静态检查不能宣称 Mermaid 语法已解析。

## 交付总结

- 只在实现、测试与发布结论已基本收口、且用户明确确认开始后编写；Git 起始提交未给出时先问，不替用户猜范围。
- 至少包含：目标、Git 提交范围、变更摘要、验证结论（已验证 / 未验证）、风险与遗留事项、后续建议；已知风险与未覆盖项不得隐去。
- 交付总结默认写在会话回复中；用户明确要求落盘时才写入指定路径。

## 周报 / 月报 / 年报 / 日报

- 事实来自两处：Git 提交统计脚本（`delivery-rules/scripts/generate_git_report.py --period <daily|weekly|monthly|yearly> --date <日期>`，配置 `references/projects.json`）与工作区 `git status --short` / `git diff HEAD` 的代码变更。
- 未提交事项一律标 `进行中`，不得写成已完成；不用设计稿、需求或文档文件推断任务语义，只按代码 diff 与代码路径推断。
- 标题与时间范围带「日期 + 星期」；周报在标题后先写「当前开发迭代进度」（按代码项目给本人负责 TAPD 工作项的完成百分比与分子分母，不可核实则省略）；月报年报先写总体归纳统计；日报直接给项目明细。
- 每个项目固定两段：`项目名：` + `报告内容点：`，按项目分组；默认过滤重命名、回滚、构建、纯文档与纯测试提交。
- 合并双源周报（叙事版 + Git 事实版）以叙事主线为骨架、Git 事实为证据层，两套口径都保留；章节顺序固定：当前开发迭代进度 → 结论摘要 → 本周概览 → 本周工作展开 → 各项目明细 → 下一步计划 → 执行附录 → 追踪附录。用 `delivery-rules/scripts/build_report_docx.py report.json 输出.docx` 生成后回读校验表格与项目名。
- 本机无 LibreOffice 时不做页面渲染检查，须如实告知排版未经页面级校验。
- 周报定稿后默认归档到公司内网知识库，流程与端点契约见 `references/weekly-report-archive.md`，入口配置在 `references/projects.json` 的 `weekly_report_archive` 节。建目录打 `POST /api/v1/folders`（不是 `/documents` 带 `kind`），更新正文必须同时带 `If-Match` 与 `Idempotency-Key`，删除必须带 `If-Match`；回读正文与本地定稿一致才算归档完成，目录无法确认或回读不一致时保留本地稿并说明阻断，不谎报已归档。

## 项目时间线

- 只在用户要完整项目史、阶段演进或关键决策回顾时使用；只输出项目范围、时间范围、数据来源、关键阶段与缺失说明，材料不足时标明降级来源，不伪造完整历史，也不把它当成当前实现正确的证明。
