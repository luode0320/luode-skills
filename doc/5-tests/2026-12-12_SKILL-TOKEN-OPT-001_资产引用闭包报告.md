# Skill 资产引用闭包报告

生成方式：遍历 130 个本地 skill，构建 SKILL.md 到 references/scripts 的传递闭包（识别带前缀路径、裸 md 文件名与 markdown 链接），逐层追踪 md 出边；跨 skill 唯一同名算已覆盖。

- 本地 skill 数：130
- 闭包后孤儿资产数：153
- 有孤儿的 skill 数：25
- 处置原则：只识别与报告，不删除；下列均为真孤儿候选，删除动作留待用户逐项裁决。

## agent-runtime-recovery-rules（2 项孤儿 / 共 6 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| agent-runtime-recovery-rules/scripts/recovery_engine.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| agent-runtime-recovery-rules/scripts/recovery_state.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md |

## api-contract-rules（1 项孤儿 / 共 13 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| api-contract-rules/references/source-notes.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./.workbuddy/memory/2026-08-18.md |

## artifact-delivery-gate-rules（3 项孤儿 / 共 11 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| artifact-delivery-gate-rules/references/plain-language-template-registry.yaml | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./artifact-delivery-gate-rules/references/document-handoff-contract.md |
| artifact-delivery-gate-rules/references/style-regression-template.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| artifact-delivery-gate-rules/scripts/check-punctuation.sh | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./implementation-planning-rules/references/workbuddy-absorption-map.md, ./write/SKILL.md |

## backtest-tv-dashboard（1 项孤儿 / 共 2 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| backtest-tv-dashboard/references/source-notes.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./.workbuddy/memory/2026-08-18.md |

## cli-anything（1 项孤儿 / 共 2 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| cli-anything/scripts/cli_anything_test.txt | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |

## code-change-finalization-gate-rules（9 项孤儿 / 共 14 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| code-change-finalization-gate-rules/scripts/check_review_evidence.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-12-10.md |
| code-change-finalization-gate-rules/scripts/description_audit_collect.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| code-change-finalization-gate-rules/scripts/description_audit_rules.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_CURRENT.md, ./doc/4-bugs/2026-12-12_011600_description解析单引号转义丢失.md |
| code-change-finalization-gate-rules/scripts/load_review_rules.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-12-10.md, ./code-change-finalization-gate-rules/references/requested-review.md |
| code-change-finalization-gate-rules/scripts/review_scope_input.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| code-change-finalization-gate-rules/scripts/review_snapshot.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| code-change-finalization-gate-rules/scripts/review_snapshot_content.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| code-change-finalization-gate-rules/scripts/review_snapshot_git.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| code-change-finalization-gate-rules/scripts/review_snapshot_worktree.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |

## comment-rules（3 项孤儿 / 共 12 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| comment-rules/references/workbuddy-absorption-map.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./PROJECT_MEMORY.md |
| comment-rules/scripts/header_metadata_judge.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| comment-rules/scripts/header_metadata_parser.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |

## database-schema-rules（2 项孤儿 / 共 7 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| database-schema-rules/references/source-notes.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./.workbuddy/memory/2026-08-18.md |
| database-schema-rules/references/workbuddy-absorption-map.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./PROJECT_MEMORY.md |

## frontend-design（50 项孤儿 / 共 69 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| frontend-design/references/accent-palettes.json | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-10-31.md, ./frontend-design/component-library/LOCAL-GUIDE.md |
| frontend-design/references/component-checklist.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-10-31.md, ./doc/6-review/2026-12-09_014545_skill全量审查_6-review.md |
| frontend-design/references/morph-demo-radio.html | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| frontend-design/references/morph-upgrade-plan.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./doc/6-review/2026-12-09_014545_skill全量审查_6-review.md |
| frontend-design/references/motion-compare.html | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./frontend-design/component-library/LOCAL-GUIDE.md |
| frontend-design/references/motion-upgrade-plan.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/6-review/2026-12-09_014545_skill全量审查_6-review.md, ./frontend-design/component-library/LOCAL-GUIDE.md |
| frontend-design/references/overlay-motion-compare.html | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./frontend-design/component-library/LOCAL-GUIDE.md |
| frontend-design/references/redrop-report.json | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| frontend-design/references/source-notes.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./.workbuddy/memory/2026-08-18.md |
| frontend-design/scripts/admin_coverage_graph.mjs | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/3-实施/2026-10-16_174600_REQ-PEARL-ADMIN-GALLERY-001_实施周期01_组件库后台化.md, ./doc/5-tests/2026-10-16_193800_REQ-PEARL-ADMIN-GALLERY-001_组件库后台化_测试主文档.md |
| frontend-design/scripts/admin_coverage_parse.mjs | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/3-实施/2026-10-16_174600_REQ-PEARL-ADMIN-GALLERY-001_实施周期01_组件库后台化.md, ./doc/5-tests/2026-10-16_193800_REQ-PEARL-ADMIN-GALLERY-001_组件库后台化_测试主文档.md |
| frontend-design/scripts/admin_coverage_reach.mjs | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/3-实施/2026-10-16_174600_REQ-PEARL-ADMIN-GALLERY-001_实施周期01_组件库后台化.md, ./doc/5-tests/2026-10-16_193800_REQ-PEARL-ADMIN-GALLERY-001_组件库后台化_测试主文档.md |
| frontend-design/scripts/build_accent_palette.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-10-31.md, ./frontend-design/component-library/LOCAL-GUIDE.md |
| frontend-design/scripts/build_demo_events.mjs | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./.workbuddy/memory/2026-10-31.md |
| frontend-design/scripts/build_demo_variants.mjs | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-10-31.md, ./.workbuddy-ai/memory/2026-10-31.md |
| frontend-design/scripts/build_font_overrides.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./.workbuddy/memory/2026-10-31.md |
| frontend-design/scripts/build_motion_overrides.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./frontend-design/component-library/LOCAL-GUIDE.md, ./frontend-design/references/component-checklist.md |
| frontend-design/scripts/check_a11y_wiring.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./frontend-design/component-library/LOCAL-GUIDE.md, ./frontend-design/references/component-checklist.md |
| frontend-design/scripts/check_component_contracts.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/6-review/2026-12-10_珍珠玻璃Arco能力深度对齐与档位补齐_6-review.md, ./frontend-design/component-library/LOCAL-GUIDE.md |
| frontend-design/scripts/check_content_padding.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./doc/4-bugs/2026-10-17_235500_Panel内容贴边.md |
| frontend-design/scripts/check_contrast.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-10-31.md, ./frontend-design/component-library/LOCAL-GUIDE.md |
| frontend-design/scripts/check_corner_occlusion.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./doc/4-bugs/2026-10-17_122500_组件边角方角缺口.md |
| frontend-design/scripts/check_demo_event_wiring.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./doc/4-bugs/2026-10-18_190500_组件示例全量遍历排查.md |
| frontend-design/scripts/check_demo_guides.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./doc/2-需求/2026-10-18_044500_组件示例文字提示.md |
| frontend-design/scripts/check_demo_health.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./.workbuddy/memory/2026-10-31.md |
| frontend-design/scripts/check_demo_style.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./frontend-design/component-library/LOCAL-GUIDE.md |
| frontend-design/scripts/check_demo_variants.mjs | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/2-需求/2026-10-17_133000_图标式气泡帮助组件.md, ./doc/3-实施/2026-10-17_043500_REQ-PEARL-ADMIN-GALLERY-001_实施周期02_组件菜单二级化与示例可用性.md |
| frontend-design/scripts/check_demo_visibility.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./browser-session-automation-rules/references/authentication.md |
| frontend-design/scripts/check_help_tip_interaction.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./doc/4-bugs/2026-10-18_190500_组件示例全量遍历排查.md |
| frontend-design/scripts/check_merged_claims.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./doc/6-review/2026-12-10_珍珠玻璃AppShell插槽与merged声明守卫_6-review.md |
| frontend-design/scripts/check_motion_language.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./frontend-design/component-library/LOCAL-GUIDE.md, ./frontend-design/references/component-checklist.md |
| frontend-design/scripts/check_overlay_motion.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md |
| frontend-design/scripts/check_shadow_clipping.mjs | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./doc/4-bugs/2026-10-17_084300_组件示例边角阴影块.md |
| frontend-design/scripts/component_api_ast.mjs | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| frontend-design/scripts/component_lookup.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./doc/6-review/2026-12-10_珍珠玻璃AppShell插槽与merged声明守卫_6-review.md |
| frontend-design/scripts/corner_occlusion_probe.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/6-review/2026-10-17_122700_组件边角方角缺口修复_6-review.md |
| frontend-design/scripts/demo_event_wiring_probe.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/4-bugs/2026-10-18_190500_组件示例全量遍历排查.md, ./doc/6-review/2026-10-18_194000_组件示例全量遍历排查_6-review.md |
| frontend-design/scripts/demo_health_env.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/4-bugs/2026-10-18_190500_组件示例全量遍历排查.md, ./doc/6-review/2026-10-18_194000_组件示例全量遍历排查_6-review.md |
| frontend-design/scripts/demo_health_judges.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/4-bugs/2026-10-18_190500_组件示例全量遍历排查.md, ./doc/6-review/2026-10-18_194000_组件示例全量遍历排查_6-review.md |
| frontend-design/scripts/demo_health_selftest.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/4-bugs/2026-10-18_190500_组件示例全量遍历排查.md, ./doc/6-review/2026-10-18_194000_组件示例全量遍历排查_6-review.md |
| frontend-design/scripts/extract_component_api.mjs | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./frontend-design/references/source-notes.md |
| frontend-design/scripts/fidelity_upstream.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_CURRENT.md, ./PROJECT_HISTORY.md |
| frontend-design/scripts/motion_language.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-10-31.md, ./frontend-design/component-library/LOCAL-GUIDE.md |
| frontend-design/scripts/redrop_to_upstream.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./frontend-design/references/source-notes.md |
| frontend-design/scripts/shadow_clip_measure.mjs | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./doc/4-bugs/2026-10-17_084300_组件示例边角阴影块.md |
| frontend-design/scripts/_apply_motion_language.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| frontend-design/scripts/_compare_motion.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./frontend-design/references/motion-upgrade-plan.md |
| frontend-design/scripts/_sweep.sh | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_CURRENT.md, ./PROJECT_HISTORY.md |
| frontend-design/scripts/_verify_crystallize.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./frontend-design/component-library/LOCAL-GUIDE.md, ./frontend-design/references/component-checklist.md |
| frontend-design/scripts/_verify_keyboard.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-10-31.md, ./frontend-design/component-library/LOCAL-GUIDE.md |

## frontend-ui-visual-rules（4 项孤儿 / 共 16 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| frontend-ui-visual-rules/references/case-design-absorption.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-08-22.md, ./skill-absorption-rules/references/workbuddy-absorption-map.md |
| frontend-ui-visual-rules/references/source-notes.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./.workbuddy/memory/2026-08-18.md |
| frontend-ui-visual-rules/scripts/core.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| frontend-ui-visual-rules/scripts/design_system.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |

## gdrive-junction-mount（1 项孤儿 / 共 1 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| gdrive-junction-mount/scripts/mount_verify.ps1 | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |

## goal-loop-rules（1 项孤儿 / 共 10 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| goal-loop-rules/references/source-notes.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./.workbuddy/memory/2026-08-18.md |

## golang-patterns（2 项孤儿 / 共 3 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| golang-patterns/references/case-go-absorption.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-08-22.md, ./golang-patterns/references/source-notes.md |
| golang-patterns/references/source-notes.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./.workbuddy/memory/2026-08-18.md |

## knowledge-flow（1 项孤儿 / 共 17 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| knowledge-flow/scripts/render_execution_case.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/3-实施/2026-08-12_102514_知识库迁移_实施总览.md, ./doc/6-review/2026-08-12_知识库嵌套目录合并与路径前缀根因修复_6-review.md |

## metersphere-api-import（20 项孤儿 / 共 23 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| metersphere-api-import/references/create-definition-module.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/create-scenario.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/create-test-case-module.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/create-test-case.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/delete-scenario.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/delete-test-case.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/get-scenario.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/get-test-case.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/import-definitions.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/list-definition-modules.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/list-definitions.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/list-projects.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/list-scenario-modules.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/list-scenarios.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/list-test-case-modules.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/list-test-cases.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/update-scenario.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/references/update-test-case.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| metersphere-api-import/scripts/metersphere_http.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_CURRENT.md |
| metersphere-api-import/scripts/metersphere_sign.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_CURRENT.md |

## micro-function-rules（15 项孤儿 / 共 25 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| micro-function-rules/scripts/micro_base.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/5-tests/2026-11-30_174306_微函数技能全面复查.md |
| micro-function-rules/scripts/micro_cli.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| micro-function-rules/scripts/micro_common.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| micro-function-rules/scripts/micro_contract_identity.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/5-tests/2026-11-30_174306_微函数技能全面复查.md |
| micro-function-rules/scripts/micro_evidence_ast.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| micro-function-rules/scripts/micro_evidence_cli.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/5-tests/2026-11-30_174306_微函数技能全面复查.md, ./doc/5-tests/2026-12-01_183853_微函数技能审查.md |
| micro-function-rules/scripts/micro_evidence_scope.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./.workbuddy/memory/2026-12-09.md |
| micro-function-rules/scripts/micro_gate.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| micro-function-rules/scripts/micro_git_snapshot.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| micro-function-rules/scripts/micro_init.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./.workbuddy/memory/2026-12-09.md |
| micro-function-rules/scripts/micro_sample_scope.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| micro-function-rules/scripts/micro_scope.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| micro-function-rules/scripts/micro_symbols.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./.workbuddy/memory/2026-12-09.md |
| micro-function-rules/scripts/micro_symbol_structure.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./.workbuddy/memory/2026-12-09.md |
| micro-function-rules/scripts/version_evidence.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./doc/5-tests/2026-11-30_174306_微函数技能全面复查.md |

## pptx（10 项孤儿 / 共 16 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| pptx/scripts/helpers.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| pptx/scripts/pptx_chart.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| pptx/scripts/pptx_slide.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| pptx/scripts/pptx_theme.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| pptx/scripts/validators.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| pptx/scripts/validators_base.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| pptx/scripts/validators_docx.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| pptx/scripts/validators_pptx.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| pptx/scripts/validators_redlining.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| pptx/scripts/__init__.py | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./cryptocurrency-data-api__skillhub/SKILL.md, ./py__skillhub/imports.md |

## redis-usage-rules（3 项孤儿 / 共 5 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| redis-usage-rules/references/absorption-score-record.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-08-19.md |
| redis-usage-rules/references/source-notes.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./.workbuddy/memory/2026-08-18.md |
| redis-usage-rules/references/workbuddy-absorption-map.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./PROJECT_MEMORY.md |

## skill-absorption-rules（9 项孤儿 / 共 27 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| skill-absorption-rules/references/case-comprehensive-test-case-writer-absorption.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-08-30.md |
| skill-absorption-rules/references/case-debugging-absorption.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-08-22.md |
| skill-absorption-rules/references/case-diagnose-absorption.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-08-22.md |
| skill-absorption-rules/references/case-qa-bug-root-cause-analysis-absorption.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-08-23.md |
| skill-absorption-rules/references/case-skill-merger-absorption.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./.workbuddy/memory/2026-08-23.md |
| skill-absorption-rules/scripts/apply_skill_descriptions.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| skill-absorption-rules/scripts/propose_skill_descriptions.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| skill-absorption-rules/scripts/skill_corpus_scope.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| skill-absorption-rules/scripts/skill_frontmatter.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |

## ssh-server-ops-rules（3 项孤儿 / 共 7 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| ssh-server-ops-rules/references/case-ssh-server-ops-absorption.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./ssh-server-ops-rules/references/source-notes.md, ./ssh-server-ops-rules/references/workbuddy-absorption-map.md |
| ssh-server-ops-rules/references/source-notes.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./.workbuddy/memory/2026-08-18.md |
| ssh-server-ops-rules/references/workbuddy-absorption-map.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_HISTORY.md, ./PROJECT_MEMORY.md |

## tapd-openapi（3 项孤儿 / 共 13 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| tapd-openapi/references/case-current-bug-version.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./tapd-openapi/references/source-notes.md |
| tapd-openapi/references/case-tapd-openapi-absorption.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./tapd-openapi/references/source-notes.md |
| tapd-openapi/references/source-notes.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./PROJECT_MEMORY.md, ./.workbuddy/memory/2026-08-18.md |

## test-strategy-rules（1 项孤儿 / 共 22 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| test-strategy-rules/scripts/generate_cleanup_report.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |

## windows-powershell-environment-rules（1 项孤儿 / 共 9 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| windows-powershell-environment-rules/scripts/PowerShellEnvironment.Core.psm1 | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |

## work-report-summary-rules（2 项孤儿 / 共 7 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| work-report-summary-rules/scripts/weekly_tapd_progress.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |
| work-report-summary-rules/scripts/weekly_tapd_source.py | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为scripts 资产真孤儿候选；删除留待用户逐项裁决 |

## xiaoshuo（5 项孤儿 / 共 36 项资产）

| 孤儿资产 | 判定依据 |
|---|---|
| xiaoshuo/references/02-设定与一致性.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./xiaoshuo/references/SOURCES.md |
| xiaoshuo/references/05b-续写与同人-三种模式与交付.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./xiaoshuo/SKILL.md, ./xiaoshuo/references/05a-续写与同人-识别与锚定.md |
| xiaoshuo/references/09a-非虚构长帖-位置与推进.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
| xiaoshuo/references/09b-非虚构长帖-句子与细节.md | 本 skill 闭包未达，但被外部文件点名（疑似跨 skill 说明性引用）：./xiaoshuo/references/09c-非虚构长帖-原创示范.md |
| xiaoshuo/references/09c-非虚构长帖-原创示范.md | 传递闭包检查：未被本 skill 的 SKILL.md 及可达 md 以路径或裸文件名引用，判定为references 资产真孤儿候选；删除留待用户逐项裁决 |
