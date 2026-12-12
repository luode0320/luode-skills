# 第二节：工程循环控制

> 归属 owner：`goal-loop-rules`。
> 本文件从 `goal-loop-rules/SKILL.md` 的《第二节：工程循环控制》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

> 吸收自 `long-run-loop-rules`。本节负责平台 Goal 生命周期与长任务循环执行机制，不依赖 CLI wrapper，纯 Desktop 环境可用。

#### 范式定位

AI 编程范式三阶段演进：**Prompt Engineering**（人工逐条提示、模型单次执行、人判结果）→ **Harness Engineering**（为单 Agent 搭受限环境，带预检/修复/hook，仍靠人触发）→ **Loop Engineering**（多 Agent 编排 + 决策 + 自主循环，长期自驱动）。本 skill 是 Loop Engineering 阶段在桌面平台的落地实现。

#### 为什么需要长任务循环

LLM 无法准确判断自己的工作是否真正完成。长任务循环的核心思想：让 AI 在一个循环中工作，每次它想退出时，外部系统检查三个问题——真的完成了吗？符合客观标准了吗？还有没有遗漏？如果没有，就重新注入任务，继续下一轮。

#### 控制器模式

本 skill 采用"主 agent 为控制器、子 agent 为工人"的架构：

| 角色 | 职责 | 不负责 |
|---|---|---|
| **主 agent（控制器）** | 解析任务、创建 worker、汇总结果、跟踪进度、决定循环 | 写业务代码、改文件、跑测试 |
| **worker（子 agent）** | 实际执行任务、输出完成标记 | 做循环决策、管理状态 |

#### 触发条件

**路径 A：Goal 模式触发**

1. `create_goal` 已成功执行，Goal 当前为 `active`
2. Goal objective 中包含完成标记（如 `<promise>DONE</promise>`、`COMPLETE`、`##LOOP_DONE##`）

**路径 B：显式 Goal 意图触发**

用户显式提出 goal 或使用 `/goal` 命令。即使平台不提供 `create_goal`，只要用户表达了 goal 意图，也必须触发本节，并按 `references/safety-mechanisms.md` 的降级表退到可用的循环机制。

两条路径都缺时不触发，也不自动进入循环模式。

#### 触发后行为

- 若目标仍为模糊大目标，先按 `references/goal-breakdown-before-loop.md` 倒推法拆解（澄清目标与 deadline → 拆 3 层动作 → 标出首个最小可行步），拆解产物作为 goal objective 输入后再继续。
- 解析任务目标中的完成标记；若未写完成标记，采用默认标记 `<promise>DONE</promise>` 并明确告知用户。
- 进入控制器模式，主 agent 转为循环控制器。
- 创建工作线程执行实际任务（无线程工具时降级为 L1 内部续跑）。
- 每次 worker 结束，检测完成标记。
- 含标记 → 标记 Goal complete（无 Goal 模式时以状态文件 `done` 收口）。
- 不含标记 → 继续下一轮。

#### Goal 模式免确认推进（分歧按推荐方案执行）

Goal 模式一旦激活（用户当前轮显式用 `/goal` 开启，或用户已显式确认的 Goal 处于 `active`），即视为**计划阶段已经完成、用户只要结果**，循环执行不再为方案分歧暂停等待用户确认。

- **计划视为已完成**：不重复征求计划确认，不回到需求澄清或方案确认。
- **分歧自行裁决**：agent 自行完成对比分析，给出最推荐方向并**直接按推荐方向执行**，不抛选择题、不暂停。
- **推荐方向判定顺序**：① 是否满足 goal objective 与验收条件；② 是否最小可逆、改动最小；③ 是否有代码、文档、真实运行结果等证据支撑；④ 是否守住安全与合规红线。
- **证据不足走最安全兜底**：无法判定时选最小可逆、最保守、可回滚的路径继续推进，并把分歧、依据与选择写入状态文件 `worker_summaries`，不停下来问用户。
- **计划文档缺项自动修复并继续 Goal**：用户显式开启或确认的 Goal 正在执行时，发现实施总览、周期计划或当前任务计划缺字段、过期、相互不一致或尚未落盘，不得仅因文档问题暂停、阻断或结束 Goal。agent 应在下一检查点依据 Goal 目标与验收、现有计划、项目规则和当前仓库证据，补齐或修正同一计划文档，写明执行范围、步骤、完成与验证条件、停止边界、依赖及当前状态；记录采用的依据和假设，先落盘再执行相关步骤，并继续 Goal 内尚未完成的必需任务。能在 Goal 范围内自行裁决的执行细节采用最小可逆方案；仍需用户意图裁决或触及强制审批、高风险、不可逆、越界等红线时，只暂停受影响动作，其他安全且独立的 Goal 步骤继续。计划文档不完整本身不构成 `BLK-*`。
- **低风险授权默认通过**：仅对用户显式开启或确认的 Goal 生效。某项授权只有同时满足以下条件时，agent 才可在任务层默认放行，不再为该项单独询问用户：属于已确认目标和计划范围内的必需动作；影响范围狭窄且限于当前项目工作区（不含兄弟项目与个人文件）；动作可逆、易于恢复；不产生实质外部副作用、额外费用、数据破坏、敏感信息暴露或安全边界变化；系统、平台、工具元数据及更高优先级规则没有要求人工审批。典型例子是读取或修改当前项目范围内的普通文件、生成可删除的本地临时产物。默认放行只覆盖判定的这一项最小动作，不扩大目标、路径或未来授权。不能确认全部条件时，不按低风险处理。
- **仍不得突破的红线**（不因免确认放开）：系统、平台或工具明确要求的权限审批、高风险或不可逆操作、超出已确认范围且需要扩权的动作、`local` 连接调试红线、凭据不回显、Git 写历史红线（提交/推送仍需当轮显式授权）、跨项目写入红线与 `WRT-*` 授权边界、个人文件安全与删除保护、发送消息/公开发布/部署/购买等实质外部副作用。agent 不得替用户点击或伪造通过强制审批。人工检查点与成本预警继续保留——它们是安全熔断，不是方案确认。低风险动作按本条默认放行，不创建等待用户授权的 `BLK-*`；强制审批仍未获准且是目标必需前置时，暂停该动作并按阻断契约交接。
- **临时产物清理**：循环执行中产生的临时脚本、临时文件、临时目录与后台任务，在收口时必须按 `runtime-process-cleanup-rules` 的三层清理对象清理干净，禁止遗留；未清理视为任务未完成。
- **不适用对象（防自我授权）**：agent 为补建任务投影、异常修复或超时探测而自动 `create_goal` 产生的 Goal，不构成用户开启的 Goal 模式；免确认推进必须建立在用户显式开启或确认的 Goal 之上。
- **边界与退出**：用户显式改变、缩小或撤销目标时回到正常确认流程；Goal 未激活或处于 Plan Mode 时本条不适用。

> 【语义触发示例】详见 [references/semantic-trigger-examples.md](references/semantic-trigger-examples.md)，按需读取。
#### /loop 定时循环映射（平台无原生 /loop 时的等价）

本平台的 `/goal` 语义对应本节的目标驱动路径。`/loop`（定时重复执行）语义在本平台等价映射为：

- **定时触发**：`automation_update`（rrule 定时），对应模式库「巡逻循环」。
- **两者共用约束**：完成条件必须客观可验证（文件存在、测试通过、指标达标）；无终止条件 = 无限循环，属反模式。

#### 循环模式选择

> 8 种模式库见 `references/loop-patterns-library.md`。

- 本节主路径 = 模式 5「目标驱动探索」（Goal 触发 + 完成标记 + 线程接力）。
- 定时巡检类 = 模式 1「巡逻循环」（配合 automation 定时触发）。
- 其余模式按模式库选择指南调整循环设计。

#### 三层递进架构

##### L1：内部续跑

**机制：** 复用现有 `create_goal` + `autonomous-execution-rules`，在一轮会话内持续推进。

**适用场景：** 单次超长任务，session 不超时，能在同一轮内完成多个子步骤。

**限制：** 一旦 agent 认为"完成了"或预算耗尽，循环就终止了，没有外部重启机制。

##### L2：线程接力跑（核心）

**机制：** 主 agent 作为控制器，创建工作线程执行实际任务，每次 worker 结束后检测完成标记，未完成则创建新 worker 继续。

```
主 agent（控制器）
  ├── 解析任务，提取完成标记
  ├── 创建 worker 线程（create_thread），喂入任务+标记
  ├── wait_threads 等待 worker 结束
  ├── 跑脚本检测输出中是否含完成标记
  ├── 含标记 → 标记 Goal complete，结束
  ├── 不含标记 → 迭代+1，检查上限
  │     ├── 未达上限 → 创建新 worker 线程，继续
  │     └── 达上限 → 标记 Goal blocked，汇总报告
  ├── 每轮汇总 worker 结果，写入状态文件
  └── 每 N 轮（可配置）暂停，等待人工确认是否继续
```

**适用场景：** 需要过夜跑、跨 session 的长时间任务；大规模重构、测试迁移、批量添加类型。

**安全机制：** max_iterations 上限、死循环检测、成本预算告警、人工检查点。

##### L3：自动化监控

**机制：** 集成到 `continuous-code-quality-supervisor-rules` 的监控模式，通过自动化定期唤醒检查。

**适用场景：** 持续代码质量监控、定期重构、批量更新。

#### 完成标记规范

推荐格式：

- **`<promise>DONE</promise>`** —— 推荐，XML 包裹式，误匹配概率低
- **`##LOOP_DONE##`** —— 简洁，适合简短任务
- **`COMPLETE`** —— 兼容 Ralph Wiggum 生态

在 Goal objective 中使用：

```
<objective>
# 任务：重构用户认证模块

1. 将身份验证逻辑从 monolith 中提取到独立服务
2. 所有测试通过
3. 文档更新完成

当所有工作完成且测试通过后，输出：<promise>DONE</promise>
</objective>
```

详细规范见 `references/completion-marker-pattern.md`。

#### 执行流程

##### 首次命中

1. 读取 Goal objective，提取完成标记
2. 读取 `references/loop-config-schema.md` 获取默认配置
3. 调用 `scripts/loop_controller.py start` 创建状态文件
4. 创建工作线程（`create_thread`），喂入任务 + 完成标记
5. `wait_threads` 等待 worker 完成
6. 调用 `scripts/check_completion_marker.py` 检测输出
7. 根据检测结果决定继续或停止
8. 调用 `scripts/loop_controller.py record-iteration` 记录状态
9. 每 N 轮调用 `scripts/detect_dead_loop.py` 检查死循环

##### 后续轮次

1. 读取当前状态文件
2. 检查迭代次数上限
3. 检查死循环检测结果
4. 创建新 worker 线程，继续
5. 重复检测流程

##### 收口

- 完成标记存在 → `update_goal(complete)`，汇总所有轮次成果
- 达到迭代上限 → `update_goal(blocked)`，报告进度和剩余工作
- 死循环检测触发 → `update_goal(blocked)`，报告死循环原因
- 用户中断 → 记录当前状态，保持在 active 状态
- 人工检查点暂停 → 报告当前进度，等待用户确认

#### 与其他 Skill 的协作

| Skill | 协作方式 |
|---|---|
| `autonomous-execution-rules` | L1 内部续跑的承载者；本节的 L2 是独立路径，不冲突 |
| `parallel-task-dispatch-rules` | 负责 worker 线程的创建、生命周期管理和回收 |
| `continuous-code-quality-supervisor-rules` | L3 监控模式的可选上游 |
| `skill-hit-check-rules` | 每轮命中的唯一轻量入口 |
| `reasoning-summary-structure-rules` | 负责最终收口时的总结渲染 |
| `execution-failure-learning-rules` | worker 线程失败时联动恢复 |

#### 配置参数

##### 默认配置

| 参数 | 默认值 | 说明 |
|---|---|---|
| `max_iterations` | 50 | 最大迭代次数，防止无限循环 |
| `checkpoint_interval` | 10 | 每 N 轮暂停一次人工检查点 |
| `dead_loop_window` | 5 | 检测死循环的窗口大小（最近 N 轮） |
| `dead_loop_similarity_threshold` | 0.95 | 死循环判定阈值 |
| `cost_alert_thresholds` | [10, 50, 100] | 成本预警阈值（美元） |
| `rate_limit_per_hour` | 100 | 每小时速率限制 |
| `max_runtime_minutes` | 480 | 最大运行时间（分钟，默认 8 小时） |
| `worker_timeout_minutes` | 30 | 单个 worker 线程超时时间 |

##### 在 Goal objective 中覆盖

```
<objective --max-iterations 100 --checkpoint-interval 20>
...
</objective>
```

#### 状态文件

状态文件固定为 `$CODEX_HOME/state/goal-loop/<task-sha256>.json`。

字段：
- `goal_objective`：Goal 原始目标文本
- `completion_marker`：完成标记文本
- `max_iterations`：最大迭代次数
- `checkpoint_interval`：人工检查点间隔
- `current_iteration`：当前迭代次数
- `worker_thread_ids`：所有 worker 线程 ID 列表
- `worker_summaries`：每轮 worker 结果摘要
- `total_cost_estimate`：预估总成本
- `dead_loop_count`：连续死循环检测次数
- `status`：状态（active / done / blocked）

#### 安全机制

##### 硬性限制

1. **max_iterations**：必须设置，默认 50，防止无限循环
2. **人工检查点**：每 N 轮暂停，等待用户确认
3. **成本预警**：达到阈值时暂停并通知

##### 智能检测

1. **死循环检测**：对比最近 N 轮产出变化，无变化则熔断
2. **速率限制**：每小时最大迭代次数，防止 API 账单爆炸
3. **智能熔断**：连续多次检测到完成标记但未正常退出时强制退出

##### 异常处理

- worker 线程创建失败 → 记录失败，尝试重试，3 次失败后标记 blocked
- wait_threads 超时 → 记录超时，重新创建 worker
- 状态文件损坏 → 重建状态文件，标记当前迭代为 limited
- 死循环检测连续触发 → 强制熔断，标记 blocked

详细规范见 `references/safety-mechanisms.md`。

#### 通过标准

- 已正确解析任务目标中的完成标记
- 已进入控制器模式，主 agent 不直接写业务代码
- 已创建初始状态文件
- 已至少启动一轮 worker 线程（无线程工具时已降级为 L1 内部续跑）
- 安全机制已正确配置（max_iterations 必须设置）
- 每轮结束已检测完成标记
- 完成标记存在时已正确标记 Goal complete
- 达到上限时已正确标记 Goal blocked

#### 不适用场景

- 既无 Goal 模式、用户也未显式提出 goal 意图的普通会话（不触发）
- Goal active 但 objective 中没有完成标记，且用户无显式 goal 意图（不自动循环）
- Plan Mode 下（不触发）
- 简单一次性任务（不需要循环）
- 需要人类实时判断的探索性任务
