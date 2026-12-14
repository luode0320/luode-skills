# 来源记录与落点台账

本文件记录 `manual-testcase-delivery-rules` 的外部吸收来源、本地落点、被拒绝项与环境依赖，供后续追溯与迁移使用。

## 1. 外部来源（EXT-001）

| 项目 | 内容 |
| --- | --- |
| 外部项目 | WalletFlutter（仅只读引用） |
| 本机绝对路径 | `G:\home\luode\WalletFlutter` |
| 引用文件 | `.claude/skills/code-to-excel-testcase/SKILL.md`（8,443 B / 127 行，CRLF） |
| 同正文副本 | `.agents/skills/code-to-excel-testcase/SOURCE.md`（121 行，无 frontmatter） |
| 只读基线提交 | `ebb5a9a40251e68145d2363c1de4ebe169b09e16` |
| 引用用途 | 吸收裁决来源原文（业务规则提取、翻译硬约束、6 列字段、覆盖度、输出格式、交付前自检） |
| 复制边界 | 内部团队项目，只读引用；未复制其目录结构、未写入、未删除源文件 |

源 skill 在本仓库不保留正文副本：本 skill 逐条裁决后的正文即唯一可编辑资产，源文件仅作追溯。

## 2. 本地落点

| 类型 | 路径 |
| --- | --- |
| 规则主体 | `manual-testcase-delivery-rules/SKILL.md` |
| 自检脚本（CLI 入口） | `manual-testcase-delivery-rules/scripts/check_testcase_echo.py` |
| 自检脚本（规则与扫描逻辑） | `manual-testcase-delivery-rules/scripts/echo_rules.py` |
| 来源记录 | `manual-testcase-delivery-rules/references/source-notes.md`（本文件） |
| 吸收裁决表 | `manual-testcase-delivery-rules/workbuddy-absorption-map.md` |
| 回归测试 | `test/manual-testcase-delivery-rules/check_testcase_echo_test.py` |
| 测试样本 | `test/manual-testcase-delivery-rules/samples/{clean,dirty,header_wrong,warn_only}.csv`；xlsx 通道不落样本文件，由用例内用 openpyxl 临时生成真实 `.xlsx` 后调用生产入口 |
| 主规划登记 | `编码skill.md`「十一、测试域」表 1 行 |
| 互引指针 | `test-strategy-rules/SKILL.md` references 读取规则 1 行 |
| 字典 | `skill-dictionary/data.js` + `字典.md`（脚本生成，不手工编辑） |

脚本按「同业务多阶段拆同级文件」拆为两个：`echo_rules.py` 承载正则、`CellRef` / `Finding` 模型、默认列契约常量与扫描逻辑，`check_testcase_echo.py` 承载 CLI、读取与报告。拆分原因是合并版 221 行超本仓 200 行硬阈值，属机械拆分，CLI 契约与判定结果不变。

## 3. 拒绝项与改写项

| 来源条目 | 处置 | 理由 |
| --- | --- | --- |
| 源整个目录结构与 `.claude/skills/` 落点形态 | 拒绝 | `.claude/skills/` 是 Claude 专属路径，违反 agent 通用性；本仓 skill 落仓库根同级目录 |
| 场景 A「Claude Code / 命令行」措辞 | 改写 | 改为「能跑 Python 的环境」，不绑定单一 agent |
| 「表头必须一字不差，平台按表头导入」的绝对承诺 | 改写 | 只有 WalletFlutter 一个平台证据，改为「默认 6 列 + 以目标平台导入模板为准」，平台兼容性标为未验证 |
| 源 §6 紧凑单行正则 | 改写 | 原正则无规则编号、无分级、命中不报行列；重写为 E-1~E-8 独立编号 + 行列定位 + ERROR / WARN 分级 |
| 源文件头部 `when_to_use` 字段 | 改写 | 并入 `description`，保持本仓 frontmatter 只含 `name` / `description` |
| 方法类内容（黑盒五法、覆盖维度裁剪、用例质量四性） | 零复制 | 引用 `test-strategy-rules/references/test-case-design-methods.md` 为唯一权威 |

## 4. 环境依赖

| 依赖 | 分级 | 影响通道 | 缺失时行为 |
| --- | --- | --- | --- |
| Python 3（标准库 `csv` / `json` / `re` / `argparse`） | 必需 | 自检脚本全部通道 | 无 Python 时退回 SKILL.md §6 表格肉眼逐条扫 |
| `openpyxl` | 可选 | 生成 `.xlsx`、自检 `.xlsx` | 生成降级为 UTF-8 CSV 并显式提示；自检 `.xlsx` 退出码 2 并提示改用 CSV 或安装 |

自检命令（SKILL.md §8 同步给出）：

```bash
python -c "import openpyxl"
pip install openpyxl
python -c "import openpyxl; print(openpyxl.__version__)"
```

## 5. 可达性与回退

- 源可达性结论：源文件存在且可读，内容与吸收计划对账一致；本轮对 WalletFlutter 零写入。
- 若需删除 WalletFlutter 侧源 skill：不在本 skill 职责内，须单独 `WRT-*` 跨项目写入授权并另立任务。
- 本 skill 回退：删除 `manual-testcase-delivery-rules/` 与 `test/manual-testcase-delivery-rules/`，撤销 `编码skill.md` 与 `test-strategy-rules/SKILL.md` 各 1 行，重跑 `skill-dictionary/generate_dictionary.py` 恢复字典。
