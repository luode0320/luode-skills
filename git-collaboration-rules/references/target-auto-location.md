# 自动定位目标契约（--latest / --staged）

本文件是 `git-collaboration-rules/scripts/target_locator.py` 的唯一契约来源。五个校验入口共用这一套语义，
实现细节不在各入口重复，调用方只按本文件的规则对接。

> 使用原则：本文件描述的是定位语义与失败语义，不描述各入口的业务判定规则；业务判定仍归各入口自己的 Skill。

## 1. 适用范围

| 入口 | 搜索目录 | 允许后缀 |
|---|---|---|
| `delivery-rules/scripts/validate_engineering_docs.py` | 按 `--profile` 决定，见第 4 节映射表 | `.md` |
| `planning-rules/scripts/check_plan_readiness.py` | `doc/3-实施` | `.md` |
| `memory-rules/scripts/validate_handoff_packet.py` | `doc/3-实施` | `.json` |
| `testing-rules/scripts/check_testcase_echo.py` | `doc/5-tests`（历史兼容目录；新用例表落点由用户指定，跨项目交付时用显式路径指定） | `.csv`、`.json`、`.xlsx` |
| `ops-rules/scripts/validate_workflow_secrets.py` | `.github/workflows` | `.yml`、`.yaml` |

## 2. 三种目标来源

每个入口的定位来源互斥，只能指定一种：

- 显式路径：位置参数或 `--doc <路径>`，语义与改造前一致。
- `--latest`：在搜索目录内按文件修改时间取最新的一个。
- `--staged`：在 Git 暂存区内取唯一的那个。

缺省仍要求显式来源，不做隐式推断：既不给显式路径、也不给 `--latest` / `--staged` 时按参数错误处理，退出码 2。

## 3. 失败语义

| 情形 | 判定 | 退出码 | 说明 |
|---|---|---|---|
| 未指定任何来源 | 参数错误 | 2 | 与缺参行为一致 |
| 同时指定多种来源 | 参数错误 | 2 | 不做优先级猜测 |
| `--latest` 无候选 | 零候选 | 0 | 输出 `SKIP` 并说明「未找到符合条件的目标」 |
| `--latest` 多候选且最新修改时间相同 | 歧义 | 2 | 不静默挑选 |
| `--staged` 暂存区无候选 | 零候选 | 0 | 输出 `SKIP` 并说明「未找到符合条件的目标」 |
| `--staged` 暂存区多份同类目标 | 歧义 | 2 | 不静默挑选 |
| Git 查询失败 | 环境错误 | 2 | 与「暂存区为空」区分，不混为一谈 |

零候选与失败的区分是本契约的关键：仓库里还没有这类文档属于正常状态，应显式跳过并以退出码 0 结束；
而来源非法、多候选、Git 查询失败都属于无法确定校验对象，必须失败关闭。

## 4. delivery profile 到文档域的映射

`validate_engineering_docs.py` 的 `--profile` 决定去哪一类文档里找目标，落点与
`artifact-storage-rules/references/path-map.yaml` 保持一致。`doc/` 下各子目录已改为历史只读，
本映射仅用于用户显式要求校验历史文档的兼容场景，不再作为默认产物落点。

| profile | 搜索目录 |
|---|---|
| `architecture` | `doc/1-架构` |
| `requirement`、`acceptance` | `doc/2-需求` |
| `implementation_overview`、`implementation_cycle`、`implementation_master`、`delivery`、`work_report` | `doc/3-实施` |
| `bug` | `doc/4-bugs` |
| `test` | `doc/5-tests` |
| `style_regression`、`review` | 历史风格回归阶段目录（按 `path-map.yaml` 的「序号-英文阶段名」命名约定拼装） |
| `project_design` | `doc`（仓库根下全部 Markdown，见第 6 节已知风险） |

未知 profile 直接按「profile 不支持自动定位」失败关闭，不猜目录。

## 5. 暂存区枚举口径

- 只取 Git 暂存区内的新增、复制、修改、重命名（`--diff-filter=ACMR`）；未暂存与未跟踪文件不是校验目标。
- 必须带 `core.quotepath=false`：默认 Git 把中文路径输出成八进制转义，转义后的路径无法命中真实文件。
- 目录过滤精确到目录边界，`doc/3-实施` 不会命中 `doc/3-实施` 之外的路径。

## 6. 已知边界

- `project_design` 映射到仓库根 `doc`，搜索面覆盖全部 Markdown，可能匹配到与项目设计无关的文档；
  该 profile 下建议仍用显式 `--doc` 指定路径。
- `final_acceptance` profile 的历史目标目录（doc/ 下第 7 号中文阶段目录）已不存在，该 profile 不参与自动定位，
  使用 `--latest` / `--staged` 会按「profile 不支持自动定位」失败关闭。
- 目录常量集中在 `target_locator.py` 内，各入口不运行时读取 `path-map.yaml`，避免跨 skill 的运行时依赖。

## 7. 验证方式

```bash
python -B -m unittest discover -s test/git-collaboration-rules -p 'target_locator_test.py'
python -B -m unittest discover -s test/shared -p 'target_argument_contract_test.py'
```

跨入口的共同契约由 `test/shared/target_argument_contract_test.py` 覆盖，
任何入口改动后必须复跑，避免语义漂移。
