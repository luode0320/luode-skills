# 6-review：Windows 临时目录清理规则同步

STYLE: PASS

## 检查范围

- 测试证据：`TEST-WINDOWS-TEMP-CLEANUP-001`
- 改动文件：
  - `context-recovery-rules/SKILL.md`
  - `context-recovery-rules/references/规则文件模板/agents-md-sections-index.md`
  - `context-recovery-rules/scripts/bootstrap_agents.sh`
  - `test/context-recovery-rules/bootstrap_agents_windows_temp_test.py`
- 规则来源：`static_owner_router.py` 推导的 STYLE-01、STYLE-02、STYLE-03、STYLE-04、STYLE-09，以及对应 Owner 的 Skill references。

## 来源对象与跟随依据

- 脚本沿用现有 Bash 受管章节、函数头注释、`PYTHON_BIN` 与 `cygpath` 路径转换写法。
- 新章节紧跟 `BODY_LANGUAGE` 写入，索引沿用现有表格和连续序号。
- 新测试沿用同目录既有的临时目录、连续两次运行和 UTF-8 子进程断言模式。

## 风格证据

- `STYLE-01`：4 个文件均为 UTF-8 无 BOM、LF、无尾随空白；`git diff --check` 与 ShellCheck 通过。
- `STYLE-02`：`BODY_WINDOWS_TEMP_CLEANUP`、`to_bash_path`、`list_subdir_rule_files` 与既有 `BODY_*`、路径转换和枚举职责命名一致。
- `STYLE-03`：新增 Bash 函数均有中文函数头、`[参数]`、`[返回]` 和最近修改说明；测试方法有中文说明。
- `STYLE-04`：新增 Bash 函数无平铺可选参数；测试辅助沿用既有无参测试方法模式。
- `STYLE-09`：回归测试位于根 `test/context-recovery-rules/`，与被测 skill 目录镜像，测试说明归档在 `doc/5-tests/`。

## 边界声明

- 业务正确性：由 `TEST-WINDOWS-TEMP-CLEANUP-001` 的自动化回归负责；本次不扩大为全仓清理或生产环境验收。
- 需求覆盖与发布放行：不属于 6-review 职责；本轮只核对写法、位置、格式和既有习惯。