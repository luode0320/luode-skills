---
schema_version: 1
doc_id: REQ-FONT-SCALE-002
doc_type: requirement
template_version: 1
source_ids:
  - SRC-FONT-SCALE-002
version: 1
current_slice: 完整需求
updated_at: 2026-12-12
status: confirmed
unresolved_decisions: 0
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 需求：珍珠玻璃组件库全站字号整体上调 1px

结论：把五档字号令牌与控件档位字号整体加 1px，正文基准由 14px 提到 15px，最小字号由 12px 提到 13px；影响：全部后台页面与 154 个组件示例的文字可读性，以及外观设置里三档字号的显示数值；范围：字号生成脚本的三档取值、派生覆盖块、控件档位字号令牌、外观面板 px 常量与文档档位表；非范围：16px 以上的标题与读数字号、控件高度与表格行高、冻结样式文件与上游组件；变化：正文 14→15、次级 13→14、元信息 12→13、控件档位同步 +1；完成标准：`FONT_OVERRIDES`、`FIDELITY`、`STATE_WIRING`、`CONTRAST` 全 PASS，且浏览器实测三档令牌与代表页面计算字号符合新表；术语说明：字号标度指 caption / sm / body / lg / title 五档语义令牌；验证状态：已实施并在本地开发服务用 computed style 实测。

## 1. 文档信息

- 需求标识：`SRC-FONT-SCALE-002`
- 需求来源：用户原话「珍珠玻璃组件库的全局字体大小好像太小了，我们想增加 1 个 px。」（标点按中文规范改为全角，语义未改）
- 当前状态：已实施并通过静态守卫与浏览器实测
- 前置需求：`REQ-FONT-SCALE-001`（字号标度化与基准 13→14，本文档在其标度之上整体再 +1px）
- 关联实施总览：无独立周期拆分，单周期内完成，落点见第 11 节追踪矩阵
- 未决决策数：0（`unresolved_decisions: 0`）

## 2. 需求来源与证据台账

| 证据 ID | 来源类型 | 内容摘要 | 采集方式 | 可信度 |
| --- | --- | --- | --- | --- |
| `EVD-01` | 用户反馈 | 全局字体太小，希望增加 1px | 用户原话 | 高 |
| `EVD-02` | 代码普查 | 字号唯一真相源是 `overrides.css` 的 `BEGIN/END GENERATED: type scale overrides` 受管块，由 `build_font_overrides.py` 派生，块内注明禁止手改 | 源码阅读 | 高 |
| `EVD-03` | 代码普查 | 该块以 `var(--fs-*)` 形式覆盖 198 个选择器，正文 `body` 与 `.btn`、`.table` 均读令牌 | 源码阅读 | 高 |
| `EVD-04` | 代码普查 | 控件档位字号 `--fs-control-xs/sm/md/lg` 定义在 `overrides.css` 顶部，与文本角色令牌语义不同 | 源码阅读 | 高 |
| `EVD-05` | 代码普查 | 外观面板 `AppearanceSettings.vue` 的 `SCALE_PX` 常量向用户显示实时像素值，需与令牌同步 | 源码阅读 | 高 |
| `EVD-06` | 运行时探针 | 本地开发服务实测 `body` 14→15px，`.table` 与 `.table td` 15px、`.table th` 14px | Chrome computed style | 高 |
| `EVD-07` | 运行时探针 | 三档令牌实测：compact 13/13/14/15/16、regular 13/14/15/16/17、large 14/15/16/17/18 | Chrome computed style | 高 |
| `EVD-08` | 代码普查 | 冻结样式层 10–15px 区间散值合计 245 处，均由受管块统一接管，无需逐处修改 | 脚本统计 | 高 |

## 3. 目标与非目标

### 3.1 目标

- `REQ-01`：五档文本角色令牌在 regular 档整体 +1px（caption 13 / sm 14 / body 15 / lg 16 / title 17）。
- `REQ-02`：compact 与 large 两档同步 +1px，保持三档之间原有相对间距。
- `REQ-03`：控件档位字号 `--fs-control-*` 同步 +1px，避免控件内文字比按钮正文小一档。
- `REQ-04`：外观面板显示的实时像素值与文档档位表同步，界面标注与实际渲染一致。

### 3.2 非目标

- `BOUND-01`：不手改 `BEGIN/END GENERATED` 受管块，只改生成脚本后重新派生。
- `BOUND-02`：不改 `src/styles/` 下七个上游冻结样式文件一个字节。
- `BOUND-03`：不改上游冻结组件；`FIDELITY` 必须保持 PASS。
- `BOUND-04`：不动 16px 以上的标题与读数字号（页面标题 22px、读数 56/40/28px），它们不承担读不清的问题。
- `BOUND-05`：不同步调整控件高度、表格行高与内距；本轮只动字号。
- `BOUND-06`：不改示例页本地样式（`views/gallery/DemoCell.vue` 等）里属于展示层的裸字号，它们不在五档标度语义内。

## 4. 功能需求与规则要求

| 需求 ID | 功能描述 | 验收条件 | 优先级 |
| --- | --- | --- | --- |
| `REQ-01` | 文本角色令牌 +1 | `AC-01`：`build_font_overrides.py --check` 输出 `FONT_OVERRIDES: PASS`，regular 档令牌为 13/14/15/16/17 | P0 |
| `REQ-02` | 三档同步 | `AC-02`：浏览器实测 compact 13/13/14/15/16、large 14/15/16/17/18 | P0 |
| `REQ-03` | 控件档位 +1 | `AC-03`：`--fs-control-xs/sm/md/lg` 为 13/14/15/16，且 `STATE_WIRING: PASS` | P0 |
| `REQ-04` | 标注一致 | `AC-04`：外观面板显示值等于当前档位 `--fs-body` 与 `--fs-caption` 的实际计算值 | P1 |

## 5. 业务规则与优先级

- `RULE-01`：字号只有一个真相源——生成脚本的 `SCALE_SETS`；任何取值调整必须改脚本再重新派生，禁止直接编辑受管块。
- `RULE-02`：三档每档都显式给整数，不用 `calc` 缩放，避免出现 15.4px 这类半像素值。
- `RULE-03`：辅助字号下限随本轮上移到 13px，三档的 caption 均不低于 13px。
- `RULE-04`：优先级固定为 P0（令牌与控件档位）先于 P1（面板标注与文档同步）。

## 6. 数据与外部契约

N/A + 原因：本需求不涉及数据库、HTTP 接口或外部服务 + 证据：全部落点为 CSS 令牌、一个派生脚本与一个 Vue 面板常量。

## 7. 风险、假设、依赖与阻断

| 类型 | 内容 | 处置 |
| --- | --- | --- |
| 风险 | 字号增大可能造成文字在定高控件内被裁切 | 抽查 6 类代表页面，`overflow: hidden` 且 `scrollHeight > clientHeight` 命中 0 处（唯一命中为 `.sr-only` 无障碍隐藏元素） |
| 风险 | 正文变宽可能触发横向溢出 | 抽查页面 `scrollWidth - innerWidth` 均为 0 |
| 风险 | 面板显示值与真实渲染不一致 | `SCALE_PX` 与令牌同批修改，并用 computed style 对账 |
| 假设 | 受管块覆盖的 198 个选择器能代表全部文本字号 | 已由 `build_font_overrides.py` 的扫描口径与 `STATE_WIRING` 双守卫保证 |
| 依赖 | Python 3 与 Node 可用 | 已确认脚本退出码为 0，输出 `FONT_OVERRIDES: PASS` 与 `CATALOG: PASS` |
| 阻断 | `FIDELITY: FAIL` 或 `FONT_OVERRIDES: FAIL` | 立即停止并回写计划 |

## 8. 决策冻结

| 决策 ID | 决策内容 | 用户选择 | 冻结状态 |
| --- | --- | --- | --- |
| `DEC-01` | 调整幅度 | 全局 +1px | 已冻结 |
| `DEC-02` | 调整范围 | 五档文本令牌 + 控件档位令牌，16px 以上大字区不动 | 已冻结 |
| `DEC-03` | 落点方式 | 改生成脚本 `SCALE_SETS` 后重新派生，不手改受管块 | 已冻结 |

## 9. 流程图

图形目的：说明从用户反馈到令牌派生、再到守卫与实测的改动顺序；关联 ID：`SRC-FONT-SCALE-002`、`REQ-01` 至 `REQ-04`。

```mermaid
flowchart TD
    A["用户反馈字号偏小"] --> B["改 SCALE_SETS 三档取值 +1"]
    B --> C["重跑 build_font_overrides.py 派生受管块"]
    B --> D["控件档位令牌 --fs-control-* +1"]
    B --> E["外观面板 SCALE_PX 与文档档位表同步"]
    C --> F["FONT_OVERRIDES 校验"]
    D --> G["STATE_WIRING 与 FIDELITY 校验"]
    E --> H["浏览器实测计算字号"]
    F --> I["三档令牌实测符合新表"]
    G --> I
    H --> I
```

## 10. 时序图

图形目的：说明脚本派生、守卫校验与浏览器实测之间的交互时序；关联 ID：`SRC-FONT-SCALE-002`、`AC-01` 至 `AC-04`。

```mermaid
sequenceDiagram
    participant U as 用户
    participant S as 生成脚本
    participant O as overrides.css
    participant G as 守卫
    participant B as 浏览器
    U->>S: 要求全站 +1px
    S->>O: 重新派生五档令牌块
    O-->>G: FONT_OVERRIDES / FIDELITY 校验
    G-->>U: 双 PASS 证据
    U->>B: 打开组件库实测
    B-->>U: body 15px、三档令牌符合新表
```

## 11. 追踪矩阵

| 来源 | 需求 | 验收条件 | 决策 | 实施任务 |
| --- | --- | --- | --- | --- |
| `SRC-FONT-SCALE-002` | `REQ-01` | `AC-01` | `DEC-01`、`DEC-03` | `TASK-01` |
| `SRC-FONT-SCALE-002` | `REQ-02` | `AC-02` | `DEC-01` | `TASK-01` |
| `SRC-FONT-SCALE-002` | `REQ-03` | `AC-03` | `DEC-02` | `TASK-02` |
| `SRC-FONT-SCALE-002` | `REQ-04` | `AC-04` | `DEC-02` | `TASK-03` |

任务落点：

- `TASK-01`：`frontend-design/scripts/build_font_overrides.py` 的 `SCALE_SETS` 与相关注释；重新派生 `overrides.css` 受管块。
- `TASK-02`：`frontend-design/component-library/src/styles/overrides.css` 顶部 `--fs-control-*` 四档。
- `TASK-03`：`frontend-design/component-library/src/components/workspace/AppearanceSettings.vue` 的 `SCALE_PX`；`frontend-design/component-library/LOCAL-GUIDE.md` 字号标度节与守卫说明。

## 12. 追踪契约

| 稳定 ID | 上游来源 | 下游落点 | 证据回指 |
| --- | --- | --- | --- |
| `REQ-01` | `EVD-02`、`EVD-03` | `AC-01` | `EVD-08` |
| `REQ-02` | `EVD-07` | `AC-02` | `EVD-07` |
| `REQ-03` | `EVD-04` | `AC-03` | `EVD-06` |
| `REQ-04` | `EVD-05` | `AC-04` | `EVD-06` |

## 13. 普通模型零决策执行契约

- 执行模型不得自行决定加多少像素；必须按 `DEC-01` 整体 +1px。
- 执行模型不得扩大范围到 16px 以上大字区或控件几何尺寸；必须按 `DEC-02` 执行。
- 执行模型不得直接编辑 `BEGIN/END GENERATED` 受管块；必须按 `DEC-03` 改脚本后重新派生。
- 任一守卫失败时，执行模型必须停止并回写计划，不得自行降低校验口径。

## 14. 验收条件

- `AC-01`：`python frontend-design/scripts/build_font_overrides.py --check` 输出 `FONT_OVERRIDES: PASS`。
- `AC-02`：浏览器 computed style 实测三档令牌与 `AC-02` 数值表一致。
- `AC-03`：`check_state_wiring.py` 输出 `STATE_WIRING: PASS`，`verify_fidelity.py --offline` 输出 `FIDELITY: PASS`。
- `AC-04`：外观面板显示的 body / caption 数值等于当前档位令牌的计算值。

## 15. 图片资产决策

图片资产决策：N/A + 原因：本需求为字号令牌数值调整，验收证据为守卫退出码与浏览器计算样式文本，不需要视觉参考图或截图归档 + 证据：第 14 节全部验收条件均以脚本输出与 computed style 判定。
