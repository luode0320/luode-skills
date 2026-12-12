---
schema_version: 1
doc_id: "TEST-WORKREPORT-TZ-001"
doc_type: test
source_ids: ["TASK-WORKREPORT-TZ-001"]
status: draft
version: "v1.0"
current_slice: "TASK-WORKREPORT-TZ-001"
updated_at: "2026-12-12 16:15:00"
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 工作报告生成脚本时区惰性解析回归

结论：工作报告生成脚本的时区解析已从导入期移到调用期，本机缺少时区数据库时脚本可以成功导入，全量测试套件能跑完全部测试目录并输出汇总；影响：缺少时区数据库的机器不再因导入失败而阻断其它测试目录；范围：时区解析入口、参数默认日期、文件名时间戳与对应回归用例；非范围：报告统计口径、文件名规则、输出目录及其它技能的测试；变化：新增六条时区回归用例，并让周报回放用例与本机时区数据解耦；完成标准：六条时区用例与两条既有周报用例全部通过，全量套件不再出现时区查找失败异常；术语说明：时区数据库是提供时区规则的数据来源，缺失时按名称解析时区会失败；验证状态：缺时区数据与有时区数据两种环境分别执行并记录输出。

## 文档信息

| 字段 | 内容 |
| --- | --- |
| 关联任务 | TASK-WORKREPORT-TZ-001 |
| 来源对象 | BUG-WORKREPORT-TZ-001 |
| 被测脚本 | work-report-summary-rules/scripts/generate_git_report.py |
| 新增用例 | test/work-report-summary-rules/report_timezone_test.py |
| 调整用例 | test/work-report-summary-rules/weekly_tapd_progress_test.py |

## 验证结论

| 场景 | 结果 |
| --- | --- |
| 缺少时区数据库时导入脚本 | 通过，导入命令退出码为零，脚本不再在导入期解析时区 |
| 缺少时区数据库时解析时区 | 通过，抛出带时区名称与安装提示的可读异常，不再是裸异常栈 |
| 缺少时区数据库时未传日期运行 | 通过，输出解析报告日期失败的中文提示并返回失败码一 |
| 缺少时区数据库时保存报告 | 通过，输出保存报告失败的中文提示并返回失败码一 |
| 显式传入日期 | 通过，时区解析入口未被调用，参数解析结果等于传入日期 |
| 未传日期时的默认日期 | 通过，默认日期取自北京时间入口 |
| 文件名时间戳口径 | 通过，文件名仍为中文周期名加十四位时间戳 |
| 真实时区数据下的偏移口径 | 通过，隔离时区数据包环境中北京时间与固定东八区偏移一致，六条用例全部通过 |
| 既有周报回放 | 通过，两条既有用例在缺少时区数据库的环境下同样通过 |
| 全量测试套件 | 通过，跑完 491 条测试并输出汇总，不再出现时区查找失败异常 |

## 修复前后对比

| 检查点 | 修复前 | 修复后 |
| --- | --- | --- |
| 直接导入脚本 | 抛出时区查找失败异常 | 导入成功 |
| 全量测试套件 | 在收集阶段中断，后续测试目录未执行 | 跑完全部测试目录并输出汇总 |
| 缺少时区数据时保存报告 | 导入期崩溃，无可用提示 | 输出中文提示并返回失败码一 |
| 有时区数据时文件名时间戳 | 按北京时间计算 | 按北京时间计算，口径未变 |

图片资产决策：N/A + 原因：本轮交付物是脚本改动、回归用例与文字记录，验证链路用表格与命令输出即可说明；证据：本记录不含图片引用，附录中的命令输出为文本。

## 执行附录

- 新增用例目录：test/work-report-summary-rules/report_timezone_test.py，共六条用例，全部使用标准库 unittest。
- 命令：`python -m unittest discover -s test/work-report-summary-rules -p 'report_timezone_test.py' -v`，缺少时区数据时六条通过一条跳过，隔离时区数据包环境中六条全部通过。
- 命令：`python -m unittest discover -s test/work-report-summary-rules -p 'weekly_tapd_progress_test.py' -v`，两条既有用例通过。
- 命令：`python test/run_python_tests.py`，491 条测试执行完毕并输出汇总，不再出现时区查找失败异常。
- 隔离验证：时区数据包解压到临时目录后仅通过环境变量注入，未安装进本机 Python 环境，也未写入仓库。
- 门禁命令：`python test-strategy-rules/scripts/scan_test_pollution.py --root . --diff-only` 输出通过结论。
- 缺陷主文档：doc/4-bugs/2026-12-12_153500_generate_git_report模块级时区解析阻断全量测试.md。

## 追踪附录

- `TASK-WORKREPORT-TZ-001` → `TEST-WORKREPORT-TZ-001`。
- 关联风格证据：`EVIDENCE-WORKREPORT-TZ-STYLE-001`。
