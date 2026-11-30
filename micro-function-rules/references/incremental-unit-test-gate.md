# 增量单测门禁

本文件拥有「新增/修改函数必须有单元测试」门禁的判据与三类用例要求；测试落点（根 `test/` 源码镜像）与资产治理归 `test-strategy-rules`，Go 测试编译路径归 `test-program-rules`，本文件不重复定义。

## 一、增量界定

- 增量 = 当前轮 `git diff`（工作区 + 暂存区，或 `--base <ref>` 指定基线）中新增或修改的函数。
- 存量函数不追溯：未被本轮改动触碰的函数不要求补测试。
- 过期版本函数（带过期标记）不要求新增测试，保留既有测试即可。

## 二、函数-测试对应规则

- 测试文件落在根 `test/` 源码镜像目录（`test-strategy-rules` 契约），按源码路径镜像 + 函数名匹配：`service/create_order.go` 的 `CreateOrder_v2` → `test/<镜像路径>/create_order_test.go` 内含 `CreateOrder_v2` 相关用例。
- 实现函数**逐版本**对应测试：`_v1` 与 `_v2` 各有自己的用例集，不得共用断言糊弄。
- 入口函数加一条转发断言：调用入口返回的结果与活跃版本实现一致。
- **Go 可达性约束**：非导出的 `_vN` 实现函数无法从 `test/` 的外部包直接引用（不同目录的同名 package 是另一个包）。因此逐版本用例集一律**经由入口函数**表达：活跃版本靠入口转发断言覆盖，历史版本靠 `contract-freeze.md` 的冻结基线覆盖；切换版本前先在旧入口下跑基线，切换后用同一批输入经新入口复跑对比，全程不需要直连非导出实现。

## 三、三类用例强制（缺一即 FAIL）

每个新增/修改的业务函数实现版本，测试必须覆盖三类用例，用分类标记声明：

| 分类 | 含义 | 标记约定 |
|---|---|---|
| 主路径 | 典型输入得到预期输出 | 测试函数注释或函数体注释含 `[主路径]` |
| 边界情况 | 空值、零值、上下限、临界长度、并发临界 | 测试函数注释或函数体注释含 `[边界]` |
| 异常路径 | 非法输入、依赖失败、超时、错误返回 | 测试函数注释或函数体注释含 `[异常]` |

- 每类由不同测试函数承载，并在对应函数的文档注释或函数体注释中声明该类标记；其他函数的标记、错误类别及多类混写均不能作为证据。缺一类 → check FAIL。
- 工具函数不强制三类门禁，按 `test-strategy-rules` 风险分级执行。

## 四、通过标准与联动

- 测试必须真实运行且通过（`go test` / `pytest` 等），只写不跑视为未通过。
- 门禁结论供 `code-change-finalization-gate-rules` 消费：适用时 `micro_function.py check` 未执行、或 FAIL 且未登记豁免 → 阻断收口。
- 豁免：确无法补测的场景（如纯配置改动）按 `test-strategy-rules` 的「待补测风险」流程登记，不静默跳过。

## 五、机器判定

`scripts/micro_function.py check` 根据 Git 基线和 Go 声明确定变更版本，逐项对账证据中的完整版本符号，再执行镜像目录的三类 Go 测试并核查实际运行事件。每份证据只承载一个函数单元，版本集合必须与本轮变更一致。缺证据、缺 local 确认、测试未执行或失败均阻断；审查者仍须确认断言实际覆盖目标入口及三类语义。

证据文件是 UTF-8 JSON，包含 `versions`、`old`、`new`，需求明确改变行为时可增加 `expect` 的 `old`、`new` 两个预期输出。`versions` 的键为完整版本符号，例如 `internal/service.read_v2`；每个版本包含 `主路径`、`边界`、`异常`，各值分别提供镜像测试包 `package` 和唯一 Go 测试名 `test`。涉及旧版本的变化必须提供根目录 `testdata/` 内旧、新 Go 样本文件；仅新增首版可将 `old` 和 `new` 均置为 `null`。当前自动证明只支持测试直接比较入口返回值并在失败分支调用 `t.Fatal` 等、样本 `main` 直接输出入口返回值、实参为字面量的受限形态；其他形态明确阻断，不得伪称通过。在核实测试和样本依赖均为 local 后，运行 `python micro-function-rules/scripts/micro_function.py check --root <项目> --base <基线> --local-verified --nonbusiness-path testdata --evidence <证据JSON>`；多个单元各提供一份并重复 `--evidence`。禁止仅凭标志或环境变量推断项目代码不会访问非 local 服务。

```json
{
  "versions": {
    "internal/service.read_v2": {
      "主路径": {"package": "./test/internal/service", "test": "TestRead_v2_Main"},
      "边界": {"package": "./test/internal/service", "test": "TestRead_v2_Boundary"},
      "异常": {"package": "./test/internal/service", "test": "TestRead_v2_Error"}
    }
  },
  "old": "testdata/old/main.go",
  "new": "testdata/new/main.go"
}
```

上面路径和名称仅是格式示例，必须以实际符号、测试与样本替换。旧样本在 Git 基线快照内调用原始旧入口，新样本调用当前入口；相同输入的代表性、断言语义、各构建标签和接口动态派发仍须在测试记录中留证。
