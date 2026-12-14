# 吸收裁决表（git-worktree-rules）

> 归属 owner：`skill-absorption-rules`。记录本 skill 历次外部吸收 / 内部调整的裁决与整理去重，保证可追溯。追加行时保持「整理去重」列必填（无整理写 `N/A + 理由`）。

## 2026-12-14：实战吸收 — 两个会话的 worktree 配合做法

- **来源**：本机两个实战会话 `mvs_9bd60842929b4c59bee834ceb0075746` 与 `mvs_a220509c3f5246b18a661cb8774690a7`，消息历史与元数据均已完整读取。
- **来源通道**：实战吸收（内部调整，用户指定来源并定为强制规则）。
- **环境依赖**：`N/A`（无环境变量 / 宿主配置 / hook / 依赖安装 / 路径引用）。
- **agent 通用性**：通用（判据为会话绑定观测与 Git 事实，宿主派发参数写成通用能力描述）。
- **净增体积**：SKILL.md 由 13248 增至约 14.4 KB（仍 199 行）；新增 2 个 reference（`independent-session-binding.md` 约 4.3 KB / 81 行、`case-independent-session-worktree.md` 约 3.7 KB / 54 行）；其余 reference 增量集中在第 7 条指针与 2 条排查条目。

### 裁决明细

| 来源条目 | 本地现状 | 裁决 | 落点 | 整理去重 | 环境依赖 | agent 通用性 |
|---|---|---|---|---|---|---|
| 新增 worktree 由独立新会话承载（工作目录与 Git 根目录均为该 worktree） | 本地无此要求，原文允许在主工作区用 `git -C` 操作新 worktree | 合并 | 新增 `references/independent-session-binding.md`；SKILL.md 硬规则第 7 条与 §1.6 | 与既有第 6 条「不在隔离中不重复创建」区分：本条管承载会话，第 6 条管是否再建 | N/A | 通用 |
| 禁止在原会话里继续操作新 worktree | 本地无此禁止 | 合并 | 同上；`isolation-and-merge-back-workflow.md` 第 2 节第 7、8 步 | 流程文件只写步骤，执行细则留绑定文件 | N/A | 通用 |
| 派发参数形态（`existing_worktree` + `worktree_dir`） | 本地无 | 合并 | `independent-session-binding.md` 第 2.2 节 | 只在绑定文件维护，契约测试锁定其余文件不得出现该参数名 | N/A（写成通用能力描述） | 通用 |
| 绑定核对命令（工作目录、Git 根目录、分支） | 本地只有隔离自检的 git 目录比对 | 合并 | `independent-session-binding.md` 第 2.3 节 | 与 §1.2 隔离自检区分：本条查会话绑定，自检查查仓库位置 | N/A | 通用 |
| 宿主缺少会话派发能力时停下报告 | 本地无 | 合并 | `independent-session-binding.md` 第 2.2 节；提示词同步 | 与第 6 条「权限失败停下报告」同构，不重复展开 | N/A | 通用 |
| 隔离不等于权限沙箱（Git 资源仍共享） | 本地 §2.1 已述共享仓库，本条未点明会话层隔离 | 合并 | `independent-session-binding.md` 第 1、3 节 | 本地 §2.1 保留为 Git 资源口径，绑定文件保留会话层口径 | N/A | 通用 |
| 已存在专属会话的 worktree 不重复建会话 | 本地无此边界 | 合并 | `independent-session-binding.md` 第 3 节 | 写成强制规则的反例护栏，防止机械执行 | N/A | 通用 |
| 来源会话中「用 `git -C` 指定路径即算切换」 | 本地 §2.1 隐含允许 | 拒绝（判定为反例） | `SKILL.md` §1.6；`troubleshooting.md` 6.7 | 明确路径参数不等于工作目录切换 | N/A | 通用 |
| 来源会话在主工作区的一次代码合并 | 与 worktree 承载无关 | 拒绝 | — | — | N/A | 通用 |

### 吸收伴随的存量整理

1. SKILL.md §1.5 依赖准备与基线验证正文由 5 段压缩为 2 段，判据表下沉 reference 不动。
2. SKILL.md §2.1 隔离边界两条合并为一条，保留「本会话自己的改动」与「别人改动」的分流口径。
3. SKILL.md §2.3 目录结构关系两条列表合并为一段，结论不变。
4. 派发参数形态只在 `independent-session-binding.md` 维护，下游文件一律只留指针。
5. `references/troubleshooting.md` 新增两条排查条目时未删改既有条目，主文件仍在 200 行内（193 行）。

### 同域冗余扫描结论

- **扫描范围**：`git-worktree-rules`、`parallel-task-dispatch-rules`、`git-collaboration-rules`、本轮两个来源会话的完整消息历史。
- **重复段落**：`parallel-task-dispatch-rules` 与 `git-collaboration-rules` 均无 worktree 正文段落，无跨 skill 重复规则。
- **门控层叠**：新增的独立会话承载并入 `git-worktree-rules` 现有硬规则表，未新增平行门控清单。
- **散落产物**：新增 2 个 reference 与 2 个测试文件，无空模板、无未引用占位文件。
- **引用链**：`independent-session-binding.md` 与 `case-independent-session-worktree.md` 的四处引用可达；契约测试反向锁定「派发参数只在单一 owner 出现」。
- **结论**：PASS。

## 2026-12-14：外部吸收 — using-git-worktrees / using-git-worktrees-from-superpowers

- **来源**：`using-git-worktrees/`（本地安装源，platform: minimax）与 `using-git-worktrees-from-superpowers/`（本地安装源，source: obra/superpowers），SKILL.md 原文均已读取。
- **来源通道**：外部吸收。
- **环境依赖**：`N/A`（纯规则与 Git 命令，无环境变量 / 宿主配置 / hook / 依赖安装 / 路径引用）。
- **agent 通用性**：通用（判据为 Git 事实与项目自有锁文件，不绑定单一 agent 的专属路径、配置或声明）。
- **净增体积**（同一文件集合 `SKILL.md + agents/openai.yaml + 5 个核心 reference`，换行口径统一为 LF 归一后比较）：吸收前 30503 字节 → 吸收后 44184 字节，净增约 13681 字节（+44.8%）。增量主体在 3 个新增 reference，SKILL.md 正文由 11753 增至 13248 字节（+12.7%），仍在 200 行基准内。

### 裁决明细

| 来源条目 | 本地现状 | 裁决 | 落点 | 整理去重 | 环境依赖 | agent 通用性 |
|---|---|---|---|---|---|---|
| 创建前检测当前是否已在隔离工作区（git 目录 ≠ 共享目录） | 本地无此检查，创建流程直接进入前置检查 | 合并 | 新增 `references/isolation-precheck-and-baseline.md` 第 1 节；SKILL.md §1.2 | SKILL.md 只留三条自检命令加指针，判定口径与版本兼容说明下沉 reference | N/A | 通用 |
| 子模块守卫（子模块内不算隔离区） | 本地无 | 合并 | 同上第 1 节判定表 | 与上一条合并为同一张判定表，不分两处 | N/A | 通用 |
| 已在隔离中不再重复创建（防嵌套 worktree） | 本地无 | 合并 | 同上第 1.1 节；SKILL.md 硬规则第 6 条 | 硬规则表由五条改六条；复用前须确认隔离区归属 | N/A | 通用 |
| 优先使用宿主原生 worktree 能力 | 本地无 | 合并 | 同上第 2 节 | 明确原生能力不豁免落点与分支前缀两条硬约束，避免原生工具把落点带到全局路径 | N/A（判据写成通用能力描述，不指定宿主命令） | 通用 |
| 创建因权限失败时的回退处置 | 本地无 | 合并（改写） | 同上第 3 节 | 源为「回退到当前目录就地工作」，与本地隔离目标相反，改写为「停下并报告」 | N/A | 通用 |
| worktree 就绪后按项目类型准备依赖 | 本地无 | 合并 | 同上第 4 节；SKILL.md §1.5 | 用「按锁文件选包管理器」表格替代固定命令清单 | N/A（按项目实际工具链，不强制安装） | 通用 |
| worktree 就绪后跑基线验证，确认起点干净 | 本地无 | 合并 | 同上第 5 节；SKILL.md §1.5 | 补「编译通过不等于基线可用」与基线失败归因顺序；基线验证前置到迁移本会话改动之前 | N/A | 通用 |
| 目录选择优先级（.worktrees > worktrees > 全局目录 > 默认） | 本地硬规则 1 已固定落点为项目根 `worktree/` | 拒绝 | — | — | N/A | 通用 |
| 目录缺失时询问用户选择落点 | 本地硬规则 1 已定落点，无需询问 | 拒绝 | — | — | N/A | 通用 |
| 读取 CLAUDE.md 的 worktree 目录偏好 | 本地项目规则已有明确落点约定 | 拒绝 | — | — | N/A | 通用 |
| check-ignore 校验忽略规则，不忽略则补 .gitignore 并提交 | 本地 §1.2 已有且更强（落地在被开 worktree 的那个项目） | 保留本地 | — | — | N/A | 通用 |
| 外部工作流集成（brainstorming / subagent-driven-development / executing-plans / finishing-a-development-branch） | 外部专属工作流形态 | 拒绝 | — | — | N/A | 通用 |
| 开工前声明正在使用本 skill | 本地已有默认提示词承担 | 拒绝 | — | — | N/A | 通用 |
| 报告模板 `Worktree ready at <path>` | 低价值形式，无规则增量 | 拒绝 | — | — | N/A | 通用 |

### 吸收伴随的存量整理

1. `SKILL.md` 的归属判定矩阵表格删除，改为结论句加指向 `references/concurrent-branch-isolation.md` 第 4 节的指针（双份事实源收敛为单一权威）。
2. 迁移协议的两分支拆为 `references/isolation-and-merge-back-workflow.md` 的 5.1 / 5.2 两个带命令的子步骤，并补迁移后双侧校验。
3. `references/merge-back-protocol.md` §2「以下五项」与表内实列六项不符，改为「以下六项」。
4. `references/troubleshooting.md` 第 7 节速查表重复注释修正。
5. `references/isolation-and-merge-back-workflow.md` 原 §3 的合回细则改为指向 `references/merge-back-protocol.md` 各节，不重复维护。
6. 隔离自检与基线验证的专项排查条目拆到 `references/isolation-troubleshooting.md`，主排查文件保持 200 行内。
7. `references/isolation-precheck-and-baseline.md` 第 2 节对「第 1.3 节」的失效引用改为 `SKILL.md` 第 1.4 节。
8. 独立评审后的修复：`references/independent-session-binding.md` §2.3 绑定核对由单层改为两层（Git 层用两边都由 Git 输出的同名结果比较，会话工作目录层先统一形态再比较），登记三种同址不同串的路径形态；`references/isolation-and-merge-back-workflow.md` 第 5 步补「迁移是搬运已发生的改动，不是继续开发」，消解与规则 7 的口径张力；`references/troubleshooting.md` 6.8 补 `pwd` 形态提示；`references/case-independent-session-worktree.md` 的 JSON 示例补回缺失的逗号。

### 同域冗余扫描结论

- **扫描范围**：`git-worktree-rules`、`git-collaboration-rules`、`parallel-task-dispatch-rules`、`work-report-summary-rules`、`git__skillhub`、本轮两个源目录。
- **重复段落**：`parallel-task-dispatch-rules` 与 `git-collaboration-rules` 均无 worktree 正文段落，无跨 skill 重复规则；`git__skillhub/advanced.md` 只有四条 git 命令示例，非规则，不构成交叉冗余。
- **门控层叠**：本轮新增的自检与基线验证并入 `git-worktree-rules` 现有章节，未新增平行门控清单。
- **散落产物**：无新增空模板或未引用占位文件；两个源目录在收口时按 `skill-absorption-rules` 第 0 步处理，删除与否由用户裁决。
- **引用链**：新增 reference 与四处引用可达，UTF-8 与换行口径与目录内既有文件一致。
- **结论**：PASS。