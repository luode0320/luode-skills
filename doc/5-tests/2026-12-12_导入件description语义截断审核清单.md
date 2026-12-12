# 导入件 description 语义截断审核清单

本轮按红线未修改任何导入件 description；以下是逐项审核建议清单，供后续由上游或用户裁决是否采纳。**本文件只出建议，不落地改导入件。**

## 一、结论与范围

- 遍历对象：仓库内全部 __skillhub 后缀与 skill_数字 导入件，共 62 个（60 个 __skillhub + 2 个数字导入件）。
- 提取口径：使用 description_audit_rules 的 split_front_matter 与 read_description 解析 front matter 的 description，与 git show HEAD 的原始 description 逐字段比对。
- 结果：62 个导入件中 19 个采用「当X任务触发：…。样例：…。边界：…」模板句式，其中 17 个存在字符级硬截断半句，2 个（sqlite__skillhub、vscode__skillhub）片段语义完整、不计截断。
- 典型特征：以 for。、Enhanced cryptocurre。、volumes,。 之类不完整片段结尾——片段是 HEAD 原文某处按字符数切断的前缀，后续仍有实义内容被丢弃。
- 合规依据：需求文档 DEC-02 明确外部同步件（__skillhub / 数字导入件）只出建议、不直接改写；本轮红线同样禁止改导入件正文。

## 二、判定口径

1. 用模板正则拆分当前 description 的触发片段与样例片段。
2. 将每个片段去空白后回查 HEAD 原文：若片段在原文中命中、但命中位置之后紧接实义字符（英文字母/汉字/数字，即半个单词或半句），判为硬截断；若后续是句号或冒号分节引导，则判为语义完整。
3. 对整串未命中的片段，取末尾 token 回查，避免连接词或引号差异造成漏判。
4. 建议补全文案沿用本轮 P0-B 手术式修补口径：保留模板句式，把被截断的触发/样例片段补成完整、可读、可判定的短语，并给出明确相邻职责边界。

## 三、逐项截断清单（17 项，只出建议）

「截断片段」列记录被切断的末尾片段及其在 HEAD 原文中紧接的后续内容；只有真实截断的字段会被列出，完整字段不列。

1. 2d-game-dev__skillhub

- 截断原文（当前 description）：当2d-game-dev任务触发：用 Godot 4 + GDScript 开发 2D 游戏的端到端工作流。样例：做一个 2D 游戏、写个平台跳跃/横版/俯视角/弹幕/rog。边界：不代替相邻规则。
- 截断片段：样例片段末尾 [rog] 原文后续 [uelike游戏"、"用Godot做游戏"、"加...]
- 建议补全文案：当2d-game-dev任务触发：用 Godot 4 + GDScript 开发 2D 游戏的端到端工作流。样例：做一个 2D 游戏、写个平台跳跃/横版/俯视角/弹幕/roguelike 游戏、导出到网页/桌面。边界：只做 2D，3D 游戏用 3d-game-dev。

2. 3d-game-dev__skillhub

- 截断原文（当前 description）：当3d-game-dev任务触发：用 Godot 4 + GDScript 开发 3D 游戏的端到端工作流。样例：做一个 3D 游戏、第一人称/第三人称/FPS/TPS/3D。边界：不代替相邻规则。
- 截断片段：样例片段末尾 [3D] 原文后续 [游戏的端到端工作流。触发场景："做一个3D游戏"...]
- 建议补全文案：当3d-game-dev任务触发：用 Godot 4 + GDScript 开发 3D 游戏的端到端工作流。样例：做一个 3D 游戏、第一人称/第三人称/FPS/TPS/3D 平台跳跃、导入 glb 模型。边界：只做 3D，2D 游戏用 2d-game-dev。

3. crypto-quant-analysis__skillhub

- 截断原文（当前 description）：当crypto-quant-analysis任务触发：Enhanced cryptocurrency-only quantitative analysis skill for。样例：Enhanced cryptocurre。边界：不代替相邻规则。
- 截断片段：触发片段末尾 [Enhanced cryptocurrency-only quantitative analysis skill for] 原文后续 [crypto/digitalassets.Tri...]；样例片段末尾 [Enhanced cryptocurre] 原文后续 [ncy-onlyquantitativeanal...]
- 建议补全文案：当crypto-quant-analysis任务触发：加密货币量化分析（技术指标/统计/回测/组合优化/链上数据）。样例：分析 BTC 技术指标、回测 RSI 策略、查 UNI 的 TVL。边界：只处理加密货币，不用于股票/外汇/大宗商品。

4. docker__skillhub

- 截断原文（当前 description）：当docker任务触发：Docker containers, images, Compose stacks, networking, volumes,。样例：Docker containers,。边界：不代替相邻规则。
- 截断片段：触发片段末尾 [Docker containers, images, Compose stacks, networking, volumes,] 原文后续 [debugging,productionhard...]；样例片段末尾 [Docker containers,] 原文后续 [images,Composestacks,net...]
- 建议补全文案：当docker任务触发：Docker 容器、镜像、Compose、网络、数据卷、调试与生产加固。样例：写 Dockerfile、排查容器启动失败/端口/卷挂载问题。边界：不代替 Kubernetes 编排与 CI/CD 平台规则。

5. git__skillhub

- 截断原文（当前 description）：当git任务触发：Git commits, branches, rebases, merges, conflict resolution, history。样例：Git commits,。边界：不代替相邻规则。
- 截断片段：触发片段末尾 [Git commits, branches, rebases, merges, conflict resolution, history] 原文后续 [recovery,teamworkflows,a...]；样例片段末尾 [Git commits,] 原文后续 [branches,rebases,merges,...]
- 建议补全文案：当git任务触发：Git 提交、分支、rebase、合并、冲突解决与历史恢复。样例：安全 rebase、找回误删提交、处理合并冲突。边界：不代替 git-collaboration-rules 的提交授权判定。

6. github__skillhub

- 截断原文（当前 description）：当github任务触发：通过 GitHub CLI（gh）完整操作 GitHub。样例：认证配置（gh auth）、PR 与 CI 排查。边界：不代替相邻规则。
- 截断片段：样例片段末尾 [认证配置（gh auth）、PR 与 CI 排查] 原文后续 [、发布Release、触发GitHubActio...]
- 建议补全文案：当github任务触发：通过 GitHub CLI（gh）完整操作 GitHub。样例：认证配置（gh auth）、PR 与 CI 排查、发布 Release、触发 Actions、gh api 查询。边界：不代替本地 Git 提交规则。

7. humanizer__skillhub

- 截断原文（当前 description）：当humanizer任务触发：Remove signs of AI-generated writing from text. Use when editing or。样例：Signs of AI writing。边界：不代替相邻规则。
- 截断片段：触发片段末尾 [Remove signs of AI-generated writing from text. Use when editing or] 原文后续 [reviewingtexttomakeitsou...]
- 建议补全文案：当humanizer任务触发：去除文本中的 AI 生成痕迹，使文字更自然。样例：审阅并改写夸张措辞、三段式、破折号滥用、AI 高频词。边界：不改变原意与技术事实，只调整表达。

8. hyperliquid__skillhub

- 截断原文（当前 description）：当hyperliquid任务触发：Read-only Hyperliquid market data assistant (perps + spot optional)。样例：Read-only Hyperliqui。边界：不代替相邻规则。
- 截断片段：触发片段末尾 [Read-only Hyperliquid market data assistant (perps + spot optional)] 原文后续 [withsupportfornatural-la...]；样例片段末尾 [Read-only Hyperliqui] 原文后续 [dmarketdataassistant(per...]
- 建议补全文案：当hyperliquid任务触发：只读 Hyperliquid 行情数据（永续 + 可选现货），支持自然语言与命令行解析。样例：查 BTC 标记价/资金费率、看涨跌幅榜、拉 K 线。边界：只读，不下单、不改账户状态。

9. linux__skillhub

- 截断原文（当前 description）：当linux任务触发：Linux 系统运维与排障。样例：适用于排查磁盘满、服务起不来、SSH 连不上、进。边界：不代替相邻规则。
- 截断片段：样例片段末尾 [适用于排查磁盘满、服务起不来、SSH 连不上、进] 原文后续 [程杀不掉、OOM问题场景。触发词：linux、l...]
- 建议补全文案：当linux任务触发：Linux 系统运维与排障（权限、进程、文件系统、磁盘、网络、SSH、systemd、cron、OOM）。样例：排查磁盘满、服务起不来、SSH 连不上、进程杀不掉。边界：不代替 WSL 桥接与 Windows 宿主规则。

10. nginx__skillhub

- 截断原文（当前 description）：当nginx任务触发：配置 Nginx 反向代理、负载均衡、SSL/TLS 终止、静态服务与性能调优。样例：适用于写/改 nginx.conf、排查 502。边界：不代替相邻规则。
- 截断片段：样例片段末尾 [适用于写/改 nginx.conf、排查 502] 原文后续 [/404/路径转发错误、配置HTTPS与反向代理...]
- 建议补全文案：当nginx任务触发：配置 Nginx 反向代理、负载均衡、SSL/TLS 终止、静态服务与调优。样例：写/改 nginx.conf、排查 502/404/路径转发错误、配置 HTTPS。边界：不代替应用层与防火墙规则。

11. powershell__skillhub

- 截断原文（当前 description）：当powershell任务触发：PowerShell 脚本编写与调试陷阱规避。样例：适用于编写或审查 PowerShell 脚本、排。边界：不代替相邻规则。
- 截断片段：样例片段末尾 [适用于编写或审查 PowerShell 脚本、排] 原文后续 [查脚本输出异常/数组处理错误/比较失效场景。触发...]
- 建议补全文案：当powershell任务触发：PowerShell 脚本编写与调试陷阱规避。样例：编写或审查脚本、排查输出异常/数组处理错误/比较失效。边界：只管 PowerShell，跨平台 shell 交给 bash 相邻规则。

12. self-improving-agent__skillhub

- 截断原文（当前 description）：当self-improvement任务触发：Captures learnings, errors, and corrections to enable continuous。样例：Captures learnings,。边界：不代替相邻规则。
- 截断片段：触发片段末尾 [Captures learnings, errors, and corrections to enable continuous] 原文后续 [improvement.Usewhen:(1)A...]；样例片段末尾 [Captures learnings,] 原文后续 [errors,andcorrectionstoe...]
- 建议补全文案：当self-improvement任务触发：捕获经验、错误与纠正以持续改进。样例：命令失败/用户纠正/发现更好做法时记录，重大任务前回看。边界：只沉淀可复用经验，不改业务逻辑。

13. swap-tokens__skillhub

- 截断原文（当前 description）：当swap-tokens任务触发：Swap or trade tokens via decentralized exchanges on any supported。样例：buy ETH with USDC、sell ETH for。边界：不代替相邻规则。
- 截断片段：触发片段末尾 [Swap or trade tokens via decentralized exchanges on any supported] 原文后续 [chain.Usewhenyouortheuse...]；样例片段末尾 [for] 原文后续 [USDC","convertUSDCtoETH"...]
- 建议补全文案：当swap-tokens任务触发：在支持的链上通过 DEX 兑换代币。样例：buy ETH with USDC、sell ETH for USDC、convert USDC to ETH。边界：真实交易须用户确认，不负责行情预测。

14. ubuntu-wsl-system-cleanup__skillhub

- 截断原文（当前 description）：当system-cleanup任务触发：Audit and safely clean Ubuntu 24.04 system junk, caches, logs, temp。样例：Audit and safely。边界：不代替相邻规则。
- 截断片段：触发片段末尾 [Audit and safely clean Ubuntu 24.04 system junk, caches, logs, temp] 原文后续 [files,andunusedlocaltool...]；样例片段末尾 [Audit and safely] 原文后续 [cleanUbuntu24.04systemju...]
- 建议补全文案：当system-cleanup任务触发：审计并安全清理 Ubuntu 24.04 系统垃圾、缓存、日志与临时文件。样例：释放磁盘空间、清理包缓存、回收本地存储。边界：默认安全清理，不动 /mnt 与 Docker 数据（除非明确要求）。

15. vue__skillhub

- 截断原文（当前 description）：当vue任务触发：构建 Vue 3 应用。样例：适用于开发/审查 Vue 3 组件、排查界面不更。边界：不代替相邻规则。
- 截断片段：样例片段末尾 [适用于开发/审查 Vue 3 组件、排查界面不更] 原文后续 [新/响应式丢失/watch不触发、性能问题场景。...]
- 建议补全文案：当vue任务触发：构建 Vue 3 应用（Composition API、响应式、生命周期、路由）。样例：开发/审查组件、排查界面不更新/响应式丢失/watch 不触发。边界：不代替后端 API 与构建部署规则。

16. web-animation-design__skillhub

- 截断原文（当前 description）：当web-animation-design任务触发：Design and implement web animations that feel natural and purposeful.。样例：Design and。边界：不代替相邻规则。
- 截断片段：触发片段末尾 [Design and implement web animations that feel natural and purposeful.] 原文后续 [Usethisskillproactivelyw...]；样例片段末尾 [Design and] 原文后续 [implementwebanimationsth...]
- 建议补全文案：当web-animation-design任务触发：设计并实现自然、有目的的 Web 动画。样例：缓动选择、过渡时长、spring 物理、微交互、GPU 加速、无障碍。边界：只管动效，不代替整体视觉设计。

17. wsl-windows-bridge__skillhub

- 截断原文（当前 description）：当wsl-windows-bridge任务触发：WSL ↔ Windows cross-system bridge for agents. Provides win-python /。样例：WSL ↔ Windows。边界：不代替相邻规则。
- 截断片段：触发片段末尾 [WSL ↔ Windows cross-system bridge for agents. Provides win-python /] 原文后续 [win-ps/win-cmd/win-copy/...]；样例片段末尾 [WSL ↔ Windows] 原文后续 [cross-systembridgeforage...]
- 建议补全文案：当wsl-windows-bridge任务触发：WSL 与 Windows 跨系统桥接（win-python/win-ps/win-cmd/win-copy/win-run-py/win-path）。样例：从 WSL 调 Windows Python/PowerShell、读写 Windows 文件。边界：只负责跨系统调用；仅读写 Windows 盘文件时走 drvfs 直读，不用桥。

## 四、语义完整、未列入截断的模板句式（2 项）

- sqlite__skillhub：当前触发与样例片段在 HEAD 原文后续均为冒号展开，片段本身完整，未截断。
- vscode__skillhub：当前触发与样例片段在 HEAD 原文后续为冒号展开与句号，均完整，未截断。

## 五、建议文案判据复核（自跑）

把 17 条建议文案逐条送入 description_audit_rules 的 match_hits，复用 TRIGGER_HINTS / BOUNDARY_PATTERNS / CONSTRAINT_HINTS 判据：

- 17/17 条 trigger=Y（命中触发线索）
- 17/17 条 boundary=strong（命中明确边界词，非 none/weak）
- ITEMS 17 FAILS 0

结论：建议文案若被采纳，仍满足 description 审计的触发/边界 0 缺失判据；长度均落在 87-194 字符区间。

## 六、改动与合规声明

- 本任务未修改任何导入件 SKILL.md，未修改审计脚本；仅新增本审核清单文件。
- 复核时工作区已有 19 个导入件 SKILL.md 的历史 diff（对 __skillhub 与 skill_数字 目录的 SKILL.md 执行 git diff --name-only 得到 19），属既有累积状态；本任务前后该数字保持 19，未新增。因此验收口径按「本任务零新增 diff」理解，而非「git diff 为空」（后者需回退他人改动，越红线）。
- HEAD 保持 b8f4bec2，本任务未提交、未推送。
- 检查均为自跑结果，不声称第三方验证通过；未读取或记录任何凭据。
