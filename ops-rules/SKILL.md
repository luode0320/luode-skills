---
name: ops-rules
description: '【适用】WSL 项目在 Windows 宿主的编译启动调试、PowerShell 专项环境、执行失败学习、运行期恢复、收口清理与回读、Git 行尾符治理、出网 DNS 排查、GitHub Actions Secret 四要素、Codex 模型目录、C 盘清理、Go HTTP 超时加固。边界：只负责运行环境与运维动作。不负责业务代码、接口契约（归 backend-rules）、TAPD 与 MeterSphere 平台操作。触发：WSL 编译或起服务失败、PowerShell 版本或工具缺失、CLI/工具非预期失败、后台任务或端口要清理、git status 大量无意义变更、服务器不能出网、配 GitHub Actions 部署凭据、Codex 模型列表缺失、清理 C 盘、请求挂死十几分钟。'
---

# 运维规则

## WSL 拓扑与 Windows 宿主执行

- Windows 宿主操作 WSL 项目：编辑、搜索、git 盘点走 Windows 符号链接路径；编译、起服务、探活必须回 WSL 工具链（Windows 版 go 对 \\wsl.localhost 做 RLock 失败，报 Incorrect function）。
- 从符号链接 cwd 调 wsl.exe 会 chdir 失败，先 `cd /c/`；Git Bash 加 `MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*'` 防路径转换，输出尾加 `| tr -d '\0'` 滤 NUL。模板：`cd /c/ && MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*' wsl.exe -d "$WSL_DISTRO" --cd "$WSL_PROJECT" -- bash -lc 'cd "$WSL_PROJECT" && go build ./...'`。
- 起服务：后台任务前台持有 wsl.exe，不要 nohup（WSL 继承符号链接 cwd 失败，后台进程起不来）；探活用 POST（version 接口 GET 会 404 误判）；无签名请求返回 200 + missing api key 属鉴权拦截正常，不是路由问题。
- 停服按端口定位 pid：`ss -ltnp | grep :<port>`，kill 后回读 `PORT_FREE`；grep 匹配串不带引号空格（MSYS 会转义弄坏引号）。
- PowerShell 专项默认 pwsh 7，5.1 仅在 pwsh7 缺失且升级被阻断时回退；能用 bash/WSL 完成的命令不走 PowerShell；永不覆盖系统 powershell.exe；inline 调用统一 `-NoProfile -ExecutionPolicy Bypass -Command`。
- PowerShell 环境入口：`ops-rules/scripts/initialize_windows_powershell.ps1 -Mode SessionEnsure|Audit|Doctor|Apply|Rollback`（默认输出 JSON，需读 status/canContinue/requiredReady 而非只看返回文本，退出码 0=ready/degraded/rolled_back，10=blocked，11=busy，12=failed，13=rollback_refused）；命令恢复用 `recover_windows_command.ps1`，未知命令必须同时给精确 `-Source` 与 `-PackageId`，缺一不安装；包源顺序 winget → 已存在 Scoop → 已存在 Chocolatey，只用 manifest 精确包 ID，不 search 猜包；失败走执行失败分类，不无变化重复安装。

## 执行失败学习与运行期恢复

- 三模式：`prevent`（调用高风险工具前匹配 active 案例）、`recover`（先分类再恢复，同输入至多一次无变化复验，之后必须换假设或停止）、`learn`（根因确认 + 同输入复验通过后，脱敏去重写 candidate）。
- 案例唯一持久化为知识库 `20-Knowledge/execution-failure-cases/<owner>/<case-id>.md`（相对知识库根的裸路径），MOC 为 `30-MOCs/执行失败案例.md`；状态只追加事件（candidate/active/conflicted/stale/superseded/rejected），candidate 无授权不得晋级 active；写入后必须回读一致才算持久化，不可达或回读不一致就停写并报 `candidate persistence: blocked`。凭据、私有输入、原始图片、未脱敏本机路径不进案例；静态 casebook 只读。
- 运行期恢复等级 L0 只报告 → L1 探针 → L2 reconnect → L3 reload → L4 restart → L5 checkpoint/resume；未声明能力默认 L0，restart 无 resume 只能停 restarted 后 manual_handoff。
- 恢复流程：存最小脱敏证据 → 一次健康探针 + 一次不变复验 → 按能力由低到高每层至多一次动作、动作间重新探针 → wait_ready 与协议探测 → 只有 L5 可用原成功标准验证后才 resumed。
- 禁止：猜进程名或 CLI 参数；无 capability 声明就重载/重启；用 UI 点击、强杀同名进程、删配置冒充恢复；重放未知幂等性写操作（non_idempotent 只查状态转 manual_handoff）；跨 local 配置连其他环境。
- 单飞锁 `platform/component/scope`，同组件冷却 10 分钟；预算只可缩小不可扩大；终态 blocked/manual_handoff 必须生成唯一 `BLK-*` 事实，不得描述为成功恢复。脚本：`ops-rules/scripts/recovery_engine.py`（编排与能力校验）、`ops-rules/scripts/recovery_state.py`（检查点与锁持久化，子命令 create/transition/claim/release）。

## 收口清理与回读

- 零豁免：本轮启动的一切进程、服务、后台任务、临时文件与目录收口时必须清理；唯一豁免是用户在当轮消息显式点名保留某对象；只看来源不看用途；未清理 = 未完成，不得宣称交付或通过。
- 四层清理：后台任务先 TaskStop（taskkill 不会关闭后台任务 shell）；服务进程按端口 `netstat -ano | grep LISTENING` 后 `taskkill -f -pid`；WSL 内 `wsl.exe -d <发行版> -e kill -9 <pid>`，死锁时 `wsl.exe --shutdown`；浏览器 `playwright-cli kill-all` 并清临时文件。执行期间严禁在 WSL 内对 /mnt/c 大范围递归扫描（9P 队列死锁风暴）。
- 收口四项回读（以真实工具输出为准）：端口无 LISTENING、进程无残留、宿主任务列表无运行中任务、磁盘 I/O 回落（% Disk Time < 10%，读取 < 5MB/s）。
- 跨轮台账落系统临时目录 `mcode-cleanup-ledger/`（不写项目仓库）；五条安全边界：只清台账内对象、禁按进程名杀（PID + 创建时间双因子）、宿主数据与进程只读、禁按目录名或后缀批量删、构建产物按登记根目录整体删且须通过四项判定。收口话术须逐层列出清理证据与保留项。

## Git 行尾符与出网 DNS

- 行尾符：`git diff --ignore-all-space --shortstat` 归零即纯行尾差异，此时精确暂存、禁 `git add -A`；根治写 `* text=auto eol=lf`（二进制自动跳过，实测不被覆盖），`.gitattributes` 自身必须 LF；加完先看 `git status` 数量——索引为 LF 则假 diff 自动消失无需 renormalize，索引为 CRLF 则 `git add --renormalize .` 单独一笔提交；白名单迁全覆盖前先 `git ls-files --eol` 查 i/crlf，保留 linguist 与 binary 配置。
- DNS 分层顺序：接口 → 网关 → 公网 IP → TCP 端口 → DNS，用 IP 不用域名；控制组 `ping 1.2.3.4` 必须全丢包，否则 ping 结果不可信、以 TCP 建连为准。
- 判读与修复：公网 IP 与 TCP 通而 DNS 失败即 DNS 故障；境外服务器误配 `223.5.5.5`/`114.114.114.114` 表现为完全不能出网（境外用 1.1.1.1 + 8.8.8.8，境内用 223.5.5.5 + 119.29.29.29，不留不可达 DNS）；systemd-resolved inactive 时 netplan apply 不写 /etc/resolv.conf，必须 netplan 与 resolv.conf 双写；容器 nameserver 为 127.0.0.53 死桩时 `docker restart` 无效，须 `--force-recreate` 重建。改 DNS 前备份、后台带自动回滚执行、先声明目标并取得确认。

## GitHub Secret、Codex 目录、C 盘与 HTTP 超时

- Actions Secret 四要素固定：`REMOTE_HOST`、`REMOTE_PORT`、`REMOTE_USER`、`REMOTE_PASSWORD`，必须仓库级（Repository）而非环境级；四个都配，workflow 直连 `secrets.*` 不经 env，不留明文默认值（`REMOTE_PORT` 为空会静默回落 22）。取值优先项目自身配置，备份见 `60-Secrets/server--ssh--cpa-server.yaml`，不回显；优先 `gh secret set`，否则 `ops-rules/scripts/set_repo_secret.py`（批量写后删中间文件）；用 `validate_workflow_secrets.py` 校验漏改点并实测连通性；`REGISTRY_*` 不属本契约。
- 工作流目标可自动定位：`validate_workflow_secrets.py --latest` 取 `.github/workflows` 内最新一份工作流，`--staged` 取暂存区内唯一一份，与位置参数互斥、缺省仍要求显式指定；无 `.github/workflows` 目录时输出 `SKIP` 且退出码 0，来源非法或多候选失败关闭（退出码 2）。详见 `git-collaboration-rules/references/target-auto-location.md`。
- Codex 模型目录：config 顶层 `model_catalog_json` 注入 catalog（schema 为 `{"models":[...]}`）；`wire_api` 只支持 `"responses"`；条目须含 `base_instructions` 或 `model_messages.instructions_template`；第三方模型设 `tool_mode = null`，禁 `code_mode_only`；路径视角须匹配引擎模式（WSL 用 `/mnt/c/...`，Windows 原生用 `C:\...`，写错报 `os error 2`）。流程：`/v1/models` 比对真实 slug → `python ops-rules/scripts/generate_catalog.py` → 校验 → 提醒完全退出重启 Codex Desktop。本机事实：中转 `https://api.luode.vip/v1`，catalog `~/.codex/model-catalog.json`，当前引擎 `runCodexInWindowsSubsystemForLinux=false`。
- C 盘清理两阶段：先只读扫描出报告（禁删禁移）→ 用户确认范围后才删除；缓存类永久删除不走回收站；禁动项 ext4.vhdx 本体（只可压缩）、/home 项目数据、container/docker 数据、Windows 系统目录、回收站需先问。目录统计用 `robocopy <目标> <占位> /L /S /NJH /NFL /NDL /NP /BYTES /XJ /R:0 /W:0` 并按行序号取第 3 行字节数，不匹配 `Bytes`/`字节:` 文本；官方清理命令优先；辅助 .ps1 纯 ASCII。vhdx 压缩：WSL 内清理 → `fstrim -v /` → `wsl --shutdown` → 重启电脑（立刻查不变小属正常，空洞在下次挂载周期回收）；无效路径 diskpart、Optimize-VHD、`--set-sparse`；兜底 export→unregister→import，tar 验证通过前禁止 unregister。
- Go HTTP 超时：`http.Transport.ResponseHeaderTimeout` 与 `http.Client.Timeout` 默认 0（只有 dial 默认 30s）；首字延迟无、耗时 15/30 分钟量级即响应头等待无上限。客户端 → 网关/聚合 → 代理 → 上游每层独立设防、从最内层往外查；注入点定在统一构建入口，nil transport 必须 Clone（不改 http.DefaultTransport），配置用 `*int` 区分未配置与显式禁用并给代码级默认值，自定义 RoundTripper 设不了该字段时记日志保持原行为；守护测试含全局未被污染一项。
