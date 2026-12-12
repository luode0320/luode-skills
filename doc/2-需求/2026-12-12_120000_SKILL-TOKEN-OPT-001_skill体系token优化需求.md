---
schema_version: "v1"
template_version: "v4"
doc_id: "REQ-SKILL-TOKEN-OPT-001"
doc_type: requirement
complexity: complex
baseline_commit: "b8f4bec2"
status: confirmed
version: "v1.0"
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
current_slice: "SLICE-SKILL-TOKEN-OPT-REQ"
source_ids: ["SKILL-TOKEN-OPT-001"]
updated_at: "2026-12-12 12:00:00"
---

# Skill 体系 token 优化需求

结论：在保持触发覆盖、安全红线和规则零丢失的前提下，把常驻注入与命中后读取的 token 成本压下来。影响：所有使用本仓库 skill 的会话、所有维护 skill 资产的开发者。范围：全量 skill 清单、description 瘦身、规则单一权威化、AGENTS/CLAUDE 固定注入瘦身、验证与交付提示词。非范围：业务功能代码、其他项目文件、未获授权的 Git 写操作。变化：常驻元数据更短、重复规则更少、后续维护有单一权威入口。完成标准：全量清单落盘，完整计划通过 full 档 READY，交付可直接交给 goal 执行的提示词。术语说明：description 指 skill 的常驻匹配说明；单一权威指一条规则只在一个位置定义。验证状态：已扫描 192 个 SKILL.md，计划闸门 READY。


## 文档信息

| 字段 | 内容 |
|---|---|
| 来源对象 | SKILL-TOKEN-OPT-001 |
| 用户原话 | 扫一下所有 skill，给出一个完整的详细的计划，并给出使用 goal 的提示词来完成这个目标 |
| 主项目 | D:/谷歌云盘/luode-skills |
| 图片资产 | N/A + 原因：本轮只处理 Markdown 与 skill 文本资产 + 证据：扫描清单与计划落点均为文本 |

图片资产决策：N/A + 原因：本轮不创建图片资产；证据：扫描清单与计划落点均为 Markdown / SKILL.md。

## 决策冻结

| 决策 ID | 结论 | 依据 |
|---|---|---|
| `DEC-01` | 先做 description 与重复规则瘦身，不做高风险目录合并 | 常驻 description 总量 59,632 字符，目录合并边界差异大 |
| `DEC-02` | 外部同步件只出建议，不直接改写 | 上游同步可能覆盖本地修改 |
| `DEC-03` | 本轮不提交 Git | 用户当前轮未授权提交，AGENTS.md 红线约束 |

## 普通模型零决策执行契约

unresolved_decisions: []

- 新会话按 `doc/3-实施/2026-12-12_120000_SKILL-TOKEN-OPT-001_需求与实施计划全量顺序实施方案.md` 执行。
- 所有边界、完成条件、停止条件、命令证据均已冻结，普通模型不得自行补决策。
- 图片资产：N/A + 原因：本轮只处理文本资产；证据：需求与计划落点均为 Markdown。

## 来源证据登记

| 证据 ID | 文件 | 事实 |
|---|---|---|
| `SRC-01` | `doc/5-tests/2026-12-12_全量skill扫描清单.md` | 全量 192 个 skill 的目录、注册名、description 长度 |
| `SRC-02` | `doc/5-tests/2026-12-12_skill_description_TOP120.md` | 长 description Top120 |
| `SRC-03` | `doc/3-实施/2026-10-31_规则去向清单_skill瘦身.md` | 既有规则瘦身裁决 |

## 范围与边界

| 范围 | 包含 | 不包含 |
|---|---|---|
| skill 资产 | 当前仓库 192 个 SKILL.md 的扫描与建议 | 业务实现代码 |
| 固定规则 | AGENTS.md / CLAUDE.md | 其他项目规则文件 |
| Git | 只读盘点 | commit / push / rebase / merge |

## 功能需求与规则要求

| 需求 ID | 描述 |
|---|---|
| `REQ-01` | 扫描全部 skill 并给出全量真值清单 |
| `REQ-02` | 产出完整详细实施计划并通过计划闸门 |
| `REQ-03` | 产出可直接交给 goal 执行的提示词 |

## 非功能要求、风险与阻断

| 风险 | 判据 | 阻断动作 |
|---|---|---|
| 触发覆盖下降 | description_audit 缺触发 > 0 | 回滚该条压缩 |
| 安全红线失效 | 6 条红线锚点缺失 | 立即停止 |
| Git 越权 | 出现未授权写历史动作 | 禁止执行 |

## 主追踪矩阵

| REQ | AC | 证据 |
|---|---|---|
| `REQ-01` | `AC-01` | `EVIDENCE-01` |
| `REQ-02` | `AC-04` | `EVIDENCE-04` |
| `REQ-03` | `AC-04` | `EVIDENCE-04` |

## 追踪契约

- 实施计划必须回指本需求的 `REQ-01` 至 `REQ-03`。
- 每个 `AC-*` 必须有命令或文件证据。

图形目的：展示用户目标到计划与提示词的交付路径；关联 ID：`REQ-01`、`REQ-02`、`REQ-03`。

```mermaid
flowchart TD
    A[用户目标] --> B[全量扫描]
    B --> C[计划闸门 READY]
    C --> D[goal 提示词]
```

图形目的：展示用户、Agent 与仓库之间的证据回传；关联 ID：`SRC-01`、`SRC-02`、`AC-04`。

```mermaid
sequenceDiagram
    participant U as 用户
    participant A as Agent
    participant R as 仓库
    U->>A: 优化 skill 以降低 token
    A->>R: 扫描与落盘计划
    R-->>A: 门禁证据
    A-->>U: 计划与提示词
```
