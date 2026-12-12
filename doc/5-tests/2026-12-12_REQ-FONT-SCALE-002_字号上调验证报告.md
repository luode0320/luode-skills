---
schema_version: 1
doc_id: TEST-FONT-SCALE-002
doc_type: test_main
template_version: 1
source_ids:
  - SRC-FONT-SCALE-002
version: 1
current_slice: 完整验证
updated_at: 2026-12-12
status: accepted
unresolved_decisions: 0
reader_level: business_general
writing_style: plain_chinese
appendix_policy: preserve_existing_or_one_terminal_appendix
---

# 验证报告：珍珠玻璃组件库全站字号整体上调 1px

结论：五档文本角色令牌与控件档位字号已整体 +1px；影响：全部后台页面与 154 个组件示例的文字可读性，以及外观设置里三档字号的显示数值；范围：字号生成脚本的三档取值、派生覆盖块、控件档位字号令牌、外观面板 px 常量与文档档位表；非范围：16px 以上的标题与读数字号、控件高度与表格行高、冻结样式文件与上游组件、示例页展示层的裸字号；变化：正文 14→15、次级 13→14、元信息 12→13、控件档位同步 +1；完成标准：`FONT_OVERRIDES`、`FIDELITY`、`STATE_WIRING`、`CONTRAST` 全 PASS 且浏览器实测三档令牌与代表页面字号符合新表；术语说明：字号标度指 caption / sm / body / lg / title 五档语义令牌；验证状态：三项静态守卫与对比度守卫全部 PASS，浏览器 computed style 实测符合新表，抽查页面无文字裁切与横向溢出，未跑全量示例页健康扫描（本机缺 Playwright 浏览器），已用 6 类代表页面等价抽查替代。

## 1. 改动清单

| 文件 | 改动 | 说明 |
| --- | --- | --- |
| `frontend-design/scripts/build_font_overrides.py` | `SCALE_SETS` 三档取值整体 +1px；同步档位说明与下限注释 | 字号唯一真相源，改这里再派生 |
| `frontend-design/component-library/src/styles/overrides.css` | 重新派生 `BEGIN/END GENERATED: type scale overrides` 受管块；`--fs-control-xs/sm/md/lg` 12/13/14/15 → 13/14/15/16 | 受管块由脚本写入，未手改 |
| `frontend-design/component-library/src/components/workspace/AppearanceSettings.vue` | `SCALE_PX` 三档像素显示值同步 +1 | 面板标注与真实渲染对齐 |
| `frontend-design/component-library/LOCAL-GUIDE.md` | 字号标度节基准、三档表、下限说明、守卫说明同步 | 文档与代码一致 |

## 2. 字号对照表

| 档位 | caption | sm | body | lg | title |
| --- | --- | --- | --- | --- | --- |
| `compact` | 12→13 | 12→13 | 13→14 | 14→15 | 15→16 |
| `regular`（缺省） | 12→13 | 13→14 | **14→15** | 15→16 | 16→17 |
| `large` | 13→14 | 14→15 | 15→16 | 16→17 | 17→18 |

控件档位：`--fs-control-xs/sm/md/lg` 12/13/14/15 → 13/14/15/16。

## 3. 静态守卫结果

| 守卫 | 命令 | 结果 |
| --- | --- | --- |
| 字号标度同步 | `python frontend-design/scripts/build_font_overrides.py --check` | `FONT_OVERRIDES: PASS (198 selectors, 5 size groups)`，退出码 0 |
| 状态与字号接线 | `python frontend-design/scripts/check_state_wiring.py` | `STATE_WIRING: PASS（可写层 93 个组件；loading 均有自身加载态，字号全走五档令牌）`，退出码 0 |
| 接线守卫自证 | `python frontend-design/scripts/check_state_wiring.py --selftest` | `STATE_WIRING_SELFTEST: PASS`，退出码 0 |
| 还原度 | `python frontend-design/scripts/verify_fidelity.py --offline` | `FIDELITY: PASS (274 local / 139 upstream-tracked; upstream 577079e9a347)`，退出码 0 |
| 对比度 | `python frontend-design/scripts/check_contrast.py` | `CONTRAST: PASS (14 个字色组合 + 10 个色板块全部达标)`，退出码 0 |
| 组件契约 | `python frontend-design/scripts/check_component_contracts.py` | `CONTRACTS: PASS (154 个组件，无死契约)`，退出码 0 |
| 无障碍接线 | `python frontend-design/scripts/check_a11y_wiring.py` | `A11Y_WIRING: PASS (154 个组件)`，退出码 0 |
| 组件目录 | `node frontend-design/scripts/build_component_catalog.mjs --check` | `CATALOG: PASS (154 components)`，退出码 0 |

## 4. 浏览器实测（computed style）

启动方式：`npm run dev -- --port 5199 --strictPort`（本地 mock 后端，验证完成后已停止并清理进程）。

三档令牌实测：

- `regular`：caption=13px、sm=14px、body=15px、lg=16px、title=17px
- `compact`：caption=13px、sm=13px、body=14px、lg=15px、title=16px
- `large`：caption=14px、sm=15px、body=16px、lg=17px、title=18px

页面级实测：

| 页面 | `body` | `.btn` | `.table` / `td` | `.table th` |
| --- | --- | --- | --- | --- |
| `/gallery/general/button` | 15px | 15px | — | — |
| `/gallery/display/table` | 15px | — | 15px | 14px |
| `/login` | 15px | 15px | — | — |

## 5. 裁切与溢出抽查

抽查页面：`/gallery/inputs/text`、`/gallery/inputs/select`、`/gallery/feedback/modal`、`/gallery/display/table`、`/dashboard`、`/system/users`。

- 文字裁切判据（`overflow: hidden` 且无省略号且 `scrollHeight > clientHeight + 2`）：命中 0 处。`/dashboard` 唯一命中是 `.sr-only` 无障碍隐藏元素，属判据误报，非真实裁切。
- 横向溢出判据（`scrollWidth - innerWidth`）：全部页面为 0。

## 6. 未覆盖说明

| 项 | 原因 | 风险处置 |
| --- | --- | --- |
| 全量示例页健康扫描 | 本机 `ms-playwright` 缺 chromium headless shell，脚本启动浏览器直接报 `Executable doesn't exist`；按规则不擅自安装系统组件 | 风险低：已用同一类判据（文字裁切、横向溢出）在 6 类代表页面等价抽查，命中 0 处 |
| 154 个组件全部示例卡逐页核对 | 同上，依赖 Playwright 全量扫描 | 风险低：字号来源单一，受管块覆盖 198 个选择器，未覆盖面不随本轮取值变化 |
| 多分辨率换行复核 | 仅在 1920×919 视口验证 | 风险低：字号增幅 1px，未改动容器宽度与内距 |
| 接口与数据库测试 | 本轮不涉及 HTTP 接口与数据库 | 无需覆盖 |

## 7. 清理与回滚

- 本地开发服务以独立端口 5199 启动，验证完成后按端口查 PID 终止，确认 5199 仅剩 TIME_WAIT、无 LISTENING。
- 未生成临时脚本或截图目录。
- 代码回滚方式：把 `build_font_overrides.py` 的 `SCALE_SETS` 三行恢复原值后重跑派生，并还原 `--fs-control-*`、`SCALE_PX` 与文档档位表即可。

## 8. 验收结论

通过。字号整体 +1px 已生效且可单点回退：需要再调时只改 `build_font_overrides.py` 的 `SCALE_SETS` 三行并重跑派生，不必触碰任何冻结样式或组件。

图片资产决策：N/A + 原因：本测试以守卫退出码与浏览器计算样式文本为证据，无需视觉资产归档 + 证据：第 3、4、5 节全部结论均由脚本输出与 computed style 判定。
