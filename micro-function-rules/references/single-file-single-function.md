# 单文件函数单元

本文件定义业务函数的单文件组织形态；目录物理位置与扩展名由 `package-structure-rules` 唯一决定，本文件只约束文件内部的函数组织。

## 一、函数单元结构

一个业务函数单元独占一个文件，文件内固定为「1 个入口函数 + N 个版本实现函数」：

```text
<source-root>/<domain>/service/<v?>/
├── order_lifecycle/create_order.go   # 微业务分组内的微函数单元
│   ├── CreateOrder        # 入口函数：无版本后缀，只做转发，是外部唯一可调用符号
│   ├── createOrder_v1     # 实现函数：首版即带 _v1；承载全部业务逻辑
│   └── createOrder_v2     # 迭代版本：新增不改旧，见 function-versioning.md
└── support_check.go                  # 无共同分组需求时允许平铺
```

- `order_lifecycle/` 只是微业务归组父目录，不是独立服务或版本目录；分组准入与边界见 `micro-business-groups.md`。

- **入口函数**：无后缀、导出（Go 首字母大写 / Python 无前导下划线），函数体只允许「调用当前活跃版本实现 + 返回」，禁止写业务逻辑、分支、循环。
- **实现函数**：命名恒为 `入口名_v[0-9]+`（首版 `_v1`），非导出优先；承载真实业务逻辑；只能被本文件入口函数调用。
- 同一单元的入口与全部版本实现共存一个文件，视为一个函数单元；多个独立单元共存仅按下表的 `single-file` 豁免处理。

## 二、判定规则

| 场景 | 结论 |
|---|---|
| 业务函数文件含 1 个入口 + 该单元任意个 `_vN` 实现 | 合法 |
| 业务函数文件含 ≥2 个不同单元的入口函数 | FAIL（拆分为两个文件），或 `// exemption: single-file <理由>` 留痕 |
| 文件只有入口没有 `_vN` 实现（入口直接写业务逻辑） | FAIL（必须建 `_v1` 实现并转发） |
| 实现函数被本文件之外的代码引用 | FAIL（外部只准调入口） |
| 工具函数、DTO/实体定义、常量/声明式数据表多个共存一文件 | 合法（避免碎片化，不适用本约束） |

## 三、命名与落点

- 文件名 = 入口函数名的蛇形形式（`CreateOrder` → `create_order.go`；Python 直接同名 `create_order.py`）。
- 文件落在 `package-structure-rules` 定义的业务目录（`service/`、`controller/` 等）内；项目允许的业务目录下可按 `micro-business-groups.md` 归组，也允许无分组时平铺；物理目录受项目规则和 `package-structure-rules` 约束。
- 入口函数命名遵循 `naming-rules`；版本后缀 `_vN` 是唯一允许的命名后缀，不得出现 `_v2_final`、`_new` 等变体。

## 四、与其他约束的关系

- 行数门禁：多版本文件按「总行数 − 已过期版本函数行数」参与 200 行判定（见 `function-versioning.md`）。
- 单测门禁：测试文件按 `test/` 镜像路径对应到函数单元文件，实现函数逐版本对应测试（见 `incremental-unit-test-gate.md`）。
- 前端组件、页面等非函数单元形态的代码不适用本文件，归 `frontend-component-rules` 等对应 Owner。
