# 珍珠玻璃组件库：AppShell 插槽契约补齐与 merged 声明守卫（2026-12-10）

## 结论

**STYLE: PASS**

本轮在真实测试（37 项跑批全绿 + 构建 + 浏览器实测截图）之后执行一次性风格回归，未发现需要修复的写法、位置或格式问题；过程中查出的两处风格问题（三参数签名、跨层定位重复封装）已在同轮修完并复跑验证。

## 检查范围

| 文件 | 变更性质 |
| --- | --- |
| `frontend-design/component-library/src/components/layout/AppShell.vue` | 补默认插槽与 footer 插槽，加 scoped 页脚样式 |
| `frontend-design/component-library/src/views/gallery/demo-variants.curated-shell.ts` | 新增「内容与页脚插槽」示例变体 |
| `frontend-design/scripts/_sweep.sh` | 解释器与项目根改为自动解析，失败项非零退出 |
| `frontend-design/scripts/check_merged_claims.py` | 新增 merged 声明守卫（含 --selftest） |
| `frontend-design/scripts/component_lookup.py` | 新增共享组件定位模块 |
| `frontend-design/scripts/check_arco_component_parity.py` | 定位口径改为复用共享模块，补函数头元信息 |
| `frontend-design/scripts/check_content_padding.py` | 新增画布容器豁免，补 main 函数头 |
| `frontend-design/scripts/fidelity_upstream.py` | AppShell 登记受管例外 |
| `frontend-design/references/arco-component-parity.json` | 改写两条 Layout 注记 |
| `frontend-design/references/component-checklist.md` | 接入新守卫命令与判据 |
| `frontend-design/references/component-catalog.json/.md` | 脚本重新生成 |

## 来源对象与跟随依据

- 步骤由 `code-style-consistency-rules/scripts/static_owner_router.py` 按上表 10 个变更路径推导，命中 STYLE-01~09。
- 跟随依据：同目录既有守卫（`check_state_wiring.py` / `check_arco_component_parity.py`）的脚本组织、中文函数头四要素、`--selftest` 自证模式、与 `fidelity_upstream.py` 同目录共享模块的先例。
- Vue 侧跟随 `AppShell` 既有写法：`<script setup>` + 模板内 `$slots` 判断 + scoped 样式 + 五档字号令牌。

## 逐步证据

| 步骤 | 结论 | 证据 |
| --- | --- | --- |
| STYLE-01 静态格式与编码 | PASS | 8 个手改文件全部 UTF-8 无 BOM、CRLF=0；`git diff --check` rc=0；`git ls-files --eol` 为 `i/lf w/lf` |
| STYLE-02 命名与符号引用 | PASS | 新增符号 `locate` / `CLAIMS` / `verify` / `selftest` 与同目录既有命名同风格；导入使用同目录模块名，无别名 |
| STYLE-03 注释分层与定义位置 | PASS | `check_function_header.py --root . --diff-only` → `HEADER: PASS`（PASS=18 / INVALID=0 / MISSING=0）；补了 `load_json` / `main` 两处历史缺口 |
| STYLE-04 函数签名与参数结构 | PASS（本轮修复） | `verify(target, rules, lib)` 三参数收敛为 `verify(claim, lib)`，断言与组件合并为 `claim` 元组 |
| STYLE-05 结构与落点 | PASS | 新脚本落在 `frontend-design/scripts/`，与既有 22 个守卫同层；未新增目录 |
| STYLE-06 公共复用与工具落点 | PASS（本轮修复） | 跨层组件定位原与 `check_arco_component_parity.find_component` 重复，抽出 `component_lookup.locate` 供两处复用，层集合口径唯一 |
| STYLE-07 接口契约与数据访问 | 不适用 | 本轮无 HTTP / DB / 缓存改动 |
| STYLE-08 语言与框架特异写法 | PASS | AppShell 用模板 `$slots` 判插槽、`has-footer` 类驱动网格，未引入内联样式；页脚字号走 `--fs-caption` |
| STYLE-09 测试资产与编码前契约 | PASS | `--selftest` 内置自证与既有守卫模式一致，未新增游离测试文件；临时资产为零 |

## 发现与处理

| 位置 | 问题 | 处理 |
| --- | --- | --- |
| `check_merged_claims.verify` | 三参数，违反参数收敛 | 改为 `(claim, lib)` 两参数 |
| `check_merged_claims.locate` | 与 parity 守卫同语义重复封装 | 抽出 `component_lookup.locate`，两处共用 |
| `check_arco_component_parity` `load_json` / `main` | 缺「最近修改时间」 | 补齐，判据未改 |
| `check_content_padding.main` | 缺完整函数头 | 补 `[参数]/[返回]/最近修改时间` |

## 未纳入本轮的观察

- `.system/` 下 3 个文件的改动不是本轮产生，未纳入本次提交。

## 负向边界

本记录只判定写法、位置与格式，不判断业务正确性、需求覆盖或发布放行；功能结论由跑批与浏览器实测证据承担。
