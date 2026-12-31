# code-style-consistency-rules 来源记录

> 历史记录：本文件登记当时的吸收裁决与来源，文中旧 skill 名称为当时事实。相关 skill 已随 2026-12-15 Skill 体系瘦身并入或退役，现役口径以对应 skill 的 SKILL.md 为准。

## 2026-12-17

- 内部调整：`code-style-consistency-rules`，新增 active 条目 STYLE-CASE-ALL-005（过度设计——重复计算、浅封装与过度命名常量）；来源为用户文字反馈，实例取自 EllipalFinance-go 预创建去重 CHG-004 至 CHG-006；同步在 `code-conventions-rules` 的极简解法阶梯补充 6 条实际简化示例。
- 内部调整：`code-style-consistency-rules`，新增 active 条目 STYLE-CASE-ALL-006（过度使用中间件——单进程短时限频上 Redis）；来源为用户文字反馈，实例取自 EllipalFinance-go 预创建去重 CHG-007；同步在 `code-conventions-rules` 的持续优化示例追加该案例。
- 内部调整：`code-style-consistency-rules`，调整诉求「空变更集不再假绿灯：无变更时也输出扫描计数行」。
- 触发来源：用户会话——SKILL-HOOK-AUDIT-003 判定表记录 `static_owner_router.py` 实测 0 字节输出、退出码 0，Hook 处理器无法据此判定风格是否通过，列为「改造后可加」的前置条件之一。
- 落点：`scripts/static_owner_router.py`（新增 `SCAN_COUNT_TEMPLATE`，空变更集也输出计数行，JSON 模式把计数行改写标准错误）、`references/static-owner-routing-contract.md`、`references/style-review-pipeline.md`、`test/code-style-consistency-rules/static_owner_router_test.py`（扩到 24 例）。
- 口径修正：本轮 Goal 原文登记「`static_owner_router.py` 是风格回归步骤路由器，不是违例判定器，退出码只取 0 与 2，不得新增『违例返回 1』语义」（原文使用旧阶段名，此处按现行阶段名转述，语义未变），据此放弃越界路径返回 1 的设计，只保留计数行。
- 验证：`python -B code-style-consistency-rules/scripts/static_owner_router.py --changed` 在空变更集下输出计数行且退出码 0；测试 24 条全通过。

## 2026-09-11

- 内部调整：`code-style-consistency-rules`，调整诉求「把来源映射（owners）的加载真正纳入风格回归流水线，并让规则文件的登记完整性在加载期自证」（原文使用旧阶段名，此处按现行阶段名转述，语义未变）。
- 触发来源：用户会话——AI 辅助开发瓶颈已从逻辑正确性转向代码质量；用户明确要求「把 owners 的加载也纳入流水线」，即不接受只做最小修补（数组化 + 断言），而要求检查步骤由**已加载的来源映射**派生，从编排层根治。
- 结构性缺陷一（静默覆盖）：来源映射原为 v1「对象 key = Owner 名」形态，28 个位点被 JSON 静默覆盖为 22 个，丢失 6 个（`api-contract-rules` ×3、`comment-rules` ×2、`code-quality-rules` ×1，三者均已随 2026-12-15 Skill 瘦身迁移）。迁移为 `version: 2` 的有序数组后，28 个位点全部保留；迁移脚本已删除，迁移前备份 `owner-map-v1.bak.json`。
- 结构性缺陷二（规则文件漏登记）：对账发现 35 个 Markdown 未登记，其中 18 个是承载判定口径的规则文件，会导致这些规则**存在却没有风格回归检查落点**。按语义分组补登记 18 条（`code-quality-rules` 按最小改动组 / 函数可读性组分别归位，其余进单一归集组；`code-quality-rules` 已随 2026-12-15 Skill 瘦身迁移，归位现由 `code-conventions-rules` 承接），登记来源由 217 条增至 235 条。
- 落点：`scripts/static_owner_router.py`（新增 `SOURCE_MAP_VERSION`、`OWNER_KEY_PATTERN`、`SITE_KEY_PATTERN`、`OwnerSourceMapError`、`_read_source_map_text()`、`_assert_text_matches_parsed()`、`_assert_site_paths()`、`load_owner_source_map()`、`owner_source_paths()`、`iter_rule_reference_files()`、`_assert_rule_file_coverage()`、`REVIEW_STEPS`、`route_review_pipeline()`、`render_review_pipeline()`、`_main()` 命令行）、`references/static-owner-source-map.json`（v1→v2 + 补登记）、`references/style-review-pipeline.md`（新建，九步流水线与判定口径）、`references/static-owner-routing-contract.md`、`references/style-regression-contract.md`、`SKILL.md`、`test/code-style-consistency-rules/static_owner_router_test.py`（7→20 例）。
- 覆盖率断言口径：`iter_rule_reference_files()` 是唯一枚举入口，只枚举 Markdown；豁免目录 `NON_RULE_DIR_NAMES`（`templates`/`data`/`assets`/`scripts`/`__pycache__`/`.workbuddy`）、豁免文件 `NON_RULE_FILE_NAMES`（`source-notes.md`、`workbuddy-absorption-map.md` 及仓库治理文件）、豁免模式 `NON_RULE_FILE_PATTERN`（`case-*-absorption.md`）。豁免名单与 v1 的实测损失明细已写入 `references/static-owner-routing-contract.md`。
- 关联修复（原 `test-program-rules`，（历史记录，已随 2026-12-15 Skill 瘦身删除而不可达）；测试程序/mock 落点现由 `testing-rules` 承接）：两个运行时 Mock 规则文档（8880B / 7332B）此前在 skill 内**零引用**，既不在正文引用区也不在读取规则中；已补 `references 读取规则` 条目恢复可达性；同时修掉 `description` 中重复出现的「运行时 Mock……」整句，以及「进入后先做什么」列表重复的编号 `7.`（顺延为 8、9）。
- 验证：`test/code-style-consistency-rules/static_owner_router_test.py` 20 例全通过；命令行 `--changed` / `--json` 端到端可用；覆盖率断言在补登记前精确拦下 18 条、补登记后通过。

## 2026-12-23

- 内部调整：`code-style-consistency-rules`，新增 active 条目 STYLE-CASE-ALL-007（方案过度设计，为完备引入代次/多版本缓存与并发机制；来源为用户文字反馈，实例来自 EllipalFinance-go `cachetask/networks` 简化，用户确认后写入）。
- 验证：`python test/shared/markdown_link_integrity_test.py` 4 例与 `python test/skill-body-slim/downstream_test.py` 7 例通过。

## 2026-12-31

- 内部调整：`STYLE-CASE-ALL-001` 新增立即执行匿名函数包裹同步临界区的禁止反例，保留锁范围和异常安全。
- 来源：用户明确要求将该写法加入用户级 skill 反例；沿用原条目已确认的具名函数替代方向。

## 2026-12-25

- 内部调整：`code-style-consistency-rules`，在 `references/go-coding-rules.md` 当前规则与 `references/style-review-pipeline.md` 的 STYLE-02 检查项中补充 Go 文件内布局口径（包级声明集中在 import 后、所有函数之前；函数导出在前、私有在后；同组新增追加到所属组末尾；纯布局调整不改函数体）。规则权威正文归 `code-conventions-rules`「可读性与结构清晰度」与 `package-structure-rules/references/structure-general.md`。
- 来源：用户指定分析会话 `mvs_ff798570cf4745089425f84a7ef38a34`（EllipalFinance-go worktree did-check 的 `changellyfixed` 代码整理）并明确要求把该代码布局习惯沉淀到 skill 规则中；同步替换原「新增函数一律追加到文件末尾」旧口径。
