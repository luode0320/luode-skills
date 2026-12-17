---
name: github-release-rules
description: '【适用】GitHub Release 技术发布全流程：发布路径判定（tag 触发工作流还是 gh 手工发布）、版本推进与发布提交、打 tag 与重打 tag、Release 创建与多余 draft 清理、CI 运行与 job 失败定位、更新器签名密钥（minisign）配置与签名校验、发布产物一致性与 SHA-256 回下载核对。【边界】只负责技术发布动作与证据留痕，只覆盖 GitHub 仓库的 Release 发布链路本身。【不负责】不负责团队上线、灰度与回滚决策（归团队发布流程与 delivery-summary-rules），不负责提交与推送授权（归 git-collaboration-rules），不负责 GitHub Actions Secret 四要素配置（归 ops-rules），不负责业务代码正确性与功能测试（归测试域）。【触发】用户说发布第一版、发版、打 tag、发 GitHub Release，Release 工作流失败或产物没生成，CI 跑红需要定位原因，自动更新装不上或 latest.json 缺失，产物哈希对不上、出现 0 资产 draft 或同 tag 多条 release 时使用。'
---

# GitHub Release 发布规则

## 1. 适用场景

- 把一个已通过测试与评审的仓库版本发布成 GitHub Release，含版本推进、打 tag、产物上传、发布说明与发布后校验。
- 排查已发布版本链路故障：工作流没触发、job 失败、产物缺失、自动更新装不上、产物哈希对不上、同一 tag 出现多条 release 记录。
- fork 仓库首次发版：上游有工作流而 fork 没有，或 fork 缺少 updater 签名私钥导致发布流水线必然失败。

## 2. 自动触发信号

- 用户说「发布第一版」「发版」「打 tag」「发 GitHub Release」「推一个 release」「把版本发出去」。
- 用户说「release 挂了」「CI 红了」「产物没生成」「工作流失败了」并指向某个 run 或 tag。
- 用户说「自动更新装不上」「检查更新没反应」「latest.json 没有」「签名报错」。
- 用户说「产物不对」「哈希一样」「多了一条 draft」「release 重复了」。

## 3. 进入后必须先做什么

按顺序执行，任一步结论未拿到不得跳到下一步：

1. **确认身份与目标仓库**：`gh auth status` 看是否已登录、缺哪些 scope；`gh repo view --json nameWithOwner` 确认操作对象是 fork 还是上游，fork 与上游的密钥、工作流、产物互不通用。
2. **判定发布路径**：跑 `gh workflow list --repo <owner>/<repo>`。返回 0 个工作流说明该仓库没有注册任何 Actions 工作流，tag 触发流水线路径不可用，只能走 `gh` 手工发布；上游工作流数量不能代表 fork。
3. **盘点工作树**：`git status --short` 看清脏文件，发布提交只纳入本次发布相关文件，既有脏文件保持未暂存、未提交。
4. **查重 release 与 tag**：`gh release list`、`git ls-remote --tags origin` 确认目标 tag 是否已存在、是否已有 release 记录，避免重复创建或推错 tag。
5. **跑只读前置检查**：`python github-release-rules/scripts/release_preflight.py --repo <owner>/<repo> --tag <tag>`，把阻断项先清掉再动写操作。

可用的只读盘点命令与判读口径见 `references/preflight-and-version.md`。

## 4. 什么时候暂停并向用户确认

- 需要 `git commit`、`git push`（含推 tag、推分支）时：提交与推送授权归 `git-collaboration-rules`，缺当轮显式授权就停在「已改动未提交」，不得以「发布流程需要」为由自行写历史。
- 需要删除远端 tag、删除 release、取消正在跑的 run 时：这会破坏已存在的发布记录，先向用户说明影响并取得确认。
- 需要配置或更换签名私钥、把仓库指向新发布源时：这会改变产品的自动更新行为，属于产品级决策，必须先确认。
- 判定「CI 失败是代码缺陷还是凭据缺失」时：结论会改变后续动作范围，必须先定位清楚再决定改代码还是改配置。
- 发布说明里的运行态验证表述：本 skill 只承认自己实测过的行为，debug 构建的证据不能算到发布产物头上，超出实测范围的表述先确认再写。

## 5. 本 skill 产出什么结果

- 一条可追溯的发布链路结论：走手工发布还是工作流发布、每个阶段的真实命令与退出码、失败点的根因归类（代码缺陷 / 凭据缺失 / 配置漂移 / 流程误操作）。
- 一个干净的发布态：目标 tag 指向预期提交、该 tag 下只有一条 release 记录、资产齐全、校验和可复算、发布说明与实测范围一致。
- 产物与链路的验证证据：SHA-256 对账结果、updater 清单与签名校验结果、必要的反向对照结论。

## 6. 下一步应交给哪个 skill

- 提交与推送本身：`git-collaboration-rules`。
- Actions Secret 与工作流凭据配置：`ops-rules`。
- 业务功能正确性与回归：`testing-rules` 及其子 skill。
- 上线说明、灰度与回滚安排：`delivery-summary-rules` 与团队发布流程。

## 7. 应读取哪些 references

| reference | 何时读 |
| --- | --- |
| `references/preflight-and-version.md` | 阶段判定、版本推进、发布提交与打 tag 前置 |
| `references/release-lifecycle.md` | Release 创建、多余 draft 清理、重打 tag |
| `references/ci-failure-triage.md` | 工作流或 CI 跑红需要定位根因 |
| `references/updater-signing.md` | 配置 minisign 密钥、生成并校验 `latest.json`、排查自动更新 |
| `references/artifact-verification.md` | 核对产物语义、算 SHA-256、从远端回下载复算 |

## 8. 执行通过 / 驳回的判定标准

通过须同时满足：

- 发布路径判定有据：`gh workflow list` 的真实返回被记录，手工发布降级有明确依据。
- 目标 tag 指向的预期提交包含本次全部修复，且 `git ls-remote --tags` 与本地一致。
- 该 tag 下 `gh release list` 只剩一条记录，无 0 资产残留 draft。
- 每个产物的 SHA-256 与 `SHA256SUMS.txt` 一致；安装包与便携版哈希不同。
- 发布说明里的验证表述不超过实测范围。
- 若本次涉及 updater：清单含安装版与便携版两个平台键，签名用自有公钥验证通过，且做过反向对照。

驳回（出现任一即不得宣称发布成功）：

- 发布链路任一阶段没有真实命令输出与退出码作证。
- 工作流失败但未定位到根因，或把「编译打包成功、仅签名步失败」写成代码缺陷。
- 存在 0 资产 draft、重复 release 记录、tag 指向错误提交仍继续发布。
- 产物哈希对不上、哈希与文件名语义矛盾（安装包与便携版哈希相同）。
- updater 清单缺平台键，或只验证了正向而没做反向对照。
- 把 debug 构建或本地环境的结论当作发布产物上的实测结论。

## 9. 执行结果归档要求

- 发布结论按 `artifact-storage-rules` 的落点约定写入研发文档；本 skill 不自建目录体系。
- 凭据、私钥内容、token 一律不进归档正文，只写「见对应 secret 名称」与配置位置。
- 收口前清理本次产生的临时文件、临时检出副本与一次性验证程序，并回读确认；工作流与后台任务不得遗留。
