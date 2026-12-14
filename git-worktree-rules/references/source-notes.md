# 来源记录（git-worktree-rules）

> 归属 owner：`skill-absorption-rules`。记录本 skill 的调整来源与落点，外部源必须可回指。

## 2026-12-14：实战吸收 — 两个会话的 worktree 配合做法

- **来源**：本机两个实战会话（用户指定）——`mvs_9bd60842929b4c59bee834ceb0075746`（主工作区会话）与 `mvs_a220509c3f5246b18a661cb8774690a7`（绑定 worktree 的独立会话）。
- **主题**：新增 worktree 必须由独立新会话承载；绑定核对；宿主能力缺失时的处置。
- **落点**：
  - `references/independent-session-binding.md` — 新增：独立会话承载流程、派发参数形态、绑定核对命令、能力边界（新增约 81 行）。
  - `references/case-independent-session-worktree.md` — 新增：实战吸收案例与可复用结论。
  - `SKILL.md` — 硬规则表由六条改七条（新增「独立会话承载」）；新增 §1.6「独立会话承载」；description 同步。
  - `agents/openai.yaml` — 默认提示词同步独立会话承载要求。
  - `references/isolation-and-merge-back-workflow.md` — 第 2 节新增第 7、8 步：迁移后派发独立会话、原会话不再修改该 worktree。
  - `references/isolation-precheck-and-baseline.md`、`references/concurrent-branch-isolation.md` — 补规则 7 指针。
  - `references/troubleshooting.md` — 新增 6.7「以为已经切换工作目录」与 6.8「新建会话后仍落在主工作区」。
- **整理去重**：派发参数形态只在 `independent-session-binding.md` 维护，下游文件只留指针；SKILL.md §1.5、§2.1、§2.3 三处压缩冗余表述以守住 200 行上限。
- **环境依赖**：N/A（判据为会话绑定观测与 Git 事实，无宿主专属配置或固定路径引用）。
- **agent 通用性**：通用（派发参数形态写成通用能力描述，不绑定单一宿主命令名）。
- **裁决明细**：见 `../workbuddy-absorption-map.md`；案例与可复用结论见 `case-independent-session-worktree.md`。
- **删除状态**：N/A（本轮无被吸收的源目录）。

## 2026-12-14：外部吸收 — using-git-worktrees / using-git-worktrees-from-superpowers

- **来源**：
  - `using-git-worktrees/`（本地安装源，platform: minimax，version 1.0.0，`_meta.json` 可回指），SKILL.md 约 250 行。
  - `using-git-worktrees-from-superpowers/`（本地安装源，source: obra/superpowers，version 1.0.0，`_meta.json` 可回指），SKILL.md 约 150 行。
- **主题**：创建 worktree 前的隔离自检、宿主原生能力优先、依赖准备与基线验证。
- **落点**：
  - `references/isolation-precheck-and-baseline.md` — 新增：隔离自检与子模块守卫、宿主原生能力优先、权限失败处置、依赖准备表、基线验证（新增约 100 行）。
  - `references/isolation-and-merge-back-workflow.md` — 新增：从 SKILL.md 拆出的第 5 节三步主流程。
  - `references/isolation-troubleshooting.md` — 新增：隔离判定误判、落点不对、基线失败归属的专项排查。
  - `SKILL.md` — 硬规则表由五条改六条（新增「隔离自检与失败处置」）；新增 §1.2「隔离自检」与 §1.5「依赖准备与基线验证」；归属判定矩阵收敛为指针。
  - `agents/openai.yaml` — 默认提示词同步隔离自检与基线验证要求。
- **整理去重**：归属判定矩阵删除表格改为指向 `references/concurrent-branch-isolation.md` 第 4 节的指针，消除双份事实源；`references/merge-back-protocol.md` §2「以下五项」与表内六项不符改为「以下六项」；`references/troubleshooting.md` 第 7 节速查表重复注释修正。完整整理清单见 `../workbuddy-absorption-map.md` 的「吸收伴随的存量整理」。
- **环境依赖**：N/A（纯 Git 命令与项目自有工具链，无环境变量、宿主配置、hook、依赖安装或固定路径引用）。
- **agent 通用性**：通用（判据为 Git 事实与项目锁文件，不绑定任何宿主专属路径、配置或声明）。
- **裁决明细**：见 `../workbuddy-absorption-map.md`；案例与可复用结论见 `case-worktree-absorption.md`。
- **删除状态**：两个源目录按 `skill-absorption-rules` 第 0 步应在吸收确认后删除，删除与否由用户裁决，本轮未删除。