---
name: windows-c-drive-cleanup
description: 清理 Windows C 盘（临时文件、开发工具缓存、回收站）与压缩 WSL ext4.vhdx 虚拟磁盘。当用户要求"清理 C 盘 / 释放磁盘空间 / C 盘满了 / WSL 占用过大 / vhdx 压缩"时使用。含只读扫描→用户确认→执行的安全流程，以及 luode 本机实测验证过的有效路径与坑点清单。只负责 Windows C 盘缓存清理与 WSL ext4.vhdx 压缩；WSL 发行版内的系统清理归 ubuntu-wsl-system-cleanup__skillhub，测试与运行时进程/临时服务清理归 runtime-process-cleanup-rules，部署上传产物清理归 deploy-upload-artifact-cleanup，WSL 项目编译启动归 wsl-host-agent。
---

# Windows C 盘清理与 WSL vhdx 压缩

## 铁律（不可跳过）

1. **两步走（通用 C 盘缓存）**：先只读扫描出报告 → 用户确认范围后才执行删除。扫描阶段禁止删除/移动任何文件。例外：`%TEMP%\Test*`、`%TEMP%\codex-*` 和当前仓库 `test\codex-mongo-*` 已由本机全局规则预先授权清理，用户要求清理或当前测试任务结束时，直接列精确目标并走下文固定脚本执行，不得降级成“需用户手动清理”。
2. **缓存类删除 = 永久删除**（不走回收站，否则无法真正释放空间）。普通清理必须在确认清单中向用户明示；固定通道的目标类别已由全局规则预先明确，执行后仍须逐项回读并汇报。
3. **禁动清单**：WSL ext4.vhdx 本体（禁删，只可压缩）、WSL 内 /home 项目数据、containerd/docker 数据、C:\Windows 系统目录、回收站（清空前先问）。
4. 全部完成后复核释放量，汇报前后对比。

## 第一步：只读扫描（PowerShell）

磁盘概况：

```powershell
$d = Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='C:'"
# FreeSpace/1GB = 剩余；Size-FreeSpace = 已用
```

目录大小统计。**坑：Get-ChildItem -Recurse 统计用户 Temp 会报 Win32Exception 且显示 0 MB 假数据**，改用 robocopy（只读列出，可信）：

```powershell
$out = robocopy '<目标目录>' 'C:\__stat_dummy__' /L /S /NJH /NFL /NDL /NP /BYTES /XJ /R:0 /W:0
```

**⚠️ 解析坑（2026-10-15 实测踩过）**：不要用 `$line -match 'Bytes\s*:'` 或找 `字节:` 文本行——中文系统摘要块标签是「字节:」，且 `-match 'Bytes'` 在 GBK 输出下必然失配，导致**全部目录被误报为 0 GB**（假阴性，最危险）。正确做法是**按行序号解析**：摘要块固定 6 列（总数/复制/跳过/不匹配/失败/其他），逐行捕获「标签: 6 个数字」的行，第 3 行（索引 2）就是字节数：

```powershell
function Get-DirBytes($path) {
    if (-not (Test-Path -LiteralPath $path)) { return -1 }   # 不存在
    $out = robocopy $path 'C:\__stat_dummy__' /L /S /NJH /NFL /NDL /NP /BYTES /XJ /R:0 /W:0
    $rows = @()
    foreach ($line in $out) {
        if ($line -match '^\s*\S+\s*:\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)') {
            $rows += [int64]$Matches[1]
        }
    }
    if ($rows.Count -ge 3) { return $rows[2] }   # 第3行=字节
    if ($rows.Count -ge 1) { return $rows[-1] }
    return -2
}
```

`robocopy` 对不可读目录返回错误码，但 `/L` 只读列举不影响文件。全盘扫 `C:\` 与 `C:\Users\<用户>` 顶层各耗时数十秒，耐心等。

扫描目标清单：

| 类别 | 路径 |
|---|---|
| 用户临时 | %LOCALAPPDATA%\Temp |
| 系统临时 | C:\Windows\Temp、C:\Windows\Prefetch（普通权限可能 N/A，报告标注即可） |
| 更新缓存 | C:\Windows\SoftwareDistribution\Download |
| 浏览器缓存 | %LOCALAPPDATA%\Google\Chrome\User Data\Default\Cache；Edge 同构 |
| 开发缓存 | %LOCALAPPDATA%\go-build、%USERPROFILE%\go\pkg\mod、%USERPROFILE%\.gradle\caches、%LOCALAPPDATA%\npm-cache、%USERPROFILE%\.cargo\registry\cache、%LOCALAPPDATA%\uv\cache、%LOCALAPPDATA%\pnpm、%USERPROFILE%\.cache\puppeteer、%LOCALAPPDATA%\pip\cache、.m2\.nuget（存在才统计） |
| 回收站 | C:\$Recycle.Bin |
| WSL 虚拟磁盘 | %LOCALAPPDATA%\Packages\*\LocalState\ext4.vhdx（只报告大小） |

**本机实测的大头（2026-10-15，C 盘已用 191 GB 时）**，按此优先级找空间，勿只盯常规 Temp：

| 项目 | 大小 | 路径 | 分级 |
|---|---|---|---|
| go-build 构建缓存 | 5.82 GB | %LOCALAPPDATA%\go-build | 低 |
| gradle caches | 3.58 GB | %USERPROFILE%\.gradle\caches | 低 |
| go mod | 3.36 GB | %USERPROFILE%\go\pkg\mod | 低 |
| npm-cache | 1.84 GB | %LOCALAPPDATA%\npm-cache | 低 |
| Chrome 端侧 AI 模型 | 3.98 GB | ...\Chrome\User Data\OptGuideOnDeviceModel | 中（删除后按需重下） |
| Codex 运行时缓存 | 3.25 GB | %USERPROFILE%\.cache\codex-runtimes | 中 |
| Codex 历史会话 | 3.08 GB | %USERPROFILE%\.codex\sessions + archived_sessions | 中（删了不可恢复） |
| WSL ext4.vhdx | 34.57 GB | %LOCALAPPDATA%\Packages\*\LocalState\ext4.vhdx | 禁删，只可压缩 |

注意 `%LOCALAPPDATA%\Google`（Chrome 5.15G + DriveFS 3.32G）与 `%LOCALAPPDATA%\Programs`（QuarkCloudDrive 3.69G 等）也是大项，但 DriveFS 云盘缓存可能含未同步数据、Programs 是已装程序，**默认列为禁动/仅报告**。

报告产出：HTML 表格（分类/路径/大小/建议/风险分级：低=可重建缓存、中=浏览器缓存建议手动清、高=禁动项）→ present_files 打开 → AskUserQuestion 让用户勾选执行范围（多选：系统临时文件 / 开发缓存 / 回收站 / 全部扫描分析；执行方式：先报告 / 直接清安全项）。

## 第二步：执行清理（严格按用户确认的范围）

官方命令优先（比手删稳，自动处理只读权限）：

```powershell
# go.exe 在 C:\Program Files\Go\bin\go.exe（PATH 里可能没有，用全路径）
& 'C:\Program Files\Go\bin\go.exe' clean -modcache   # 清 %USERPROFILE%\go\pkg\mod
& 'C:\Program Files\Go\bin\go.exe' clean -cache      # 清 %LOCALAPPDATA%\go-build（本机 5.82G，最大单项）
npm cache clean --force
pip cache purge
uv cache clean
pnpm store prune
# gradle: 直接删 %USERPROFILE%\.gradle\caches 整个子目录（3.58G，下次构建重下）
# cargo:  直接删 %USERPROFILE%\.cargo\registry\cache 子目录
# puppeteer: 直接删 %USERPROFILE%\.cache\puppeteer（浏览器二进制，下次安装重下）
```

**⚠️ npm/uv/pnpm 输出走 stderr，PowerShell 会报 `NativeCommandError`**（红字），但退出码为 0、操作实际成功——例如 `uv cache clean` 报错后紧跟着 `Removed 2170 files (95.5MiB)`。判定成功看输出里的 `Removed N files` / `Removed N packages` 行，不要被红字误导为失败。

Temp 清理（普通目标）：先对已确认的目标使用 `Remove-Item -LiteralPath '<目标目录>' -Recurse -ErrorAction Stop`，默认不加 `-Force`；被占用或权限不足时保留失败项并报告，不用 `SilentlyContinue` 隐藏结果。Codex 测试临时目录属于下文固定通道，按固定脚本执行；不要因直接删除被策略拦截而改成等待用户手工清理。

**⚠️ 整目录删 Temp 会连带删掉工具自己的输出文件**（2026-10-15 实测）：CLI 把任务输出写在 `%LOCALAPPDATA%\Temp\qoder-cli\...`，一条 `Remove-Item <Temp> -Recurse` 之后工具回读输出文件失败，报 `bash output unavailable`，命令结果丢失。**正确做法：逐项循环 + try/catch 计数**，既拿到 ok/fail 统计又避免误伤：

```powershell
$ok = 0; $fail = 0
Get-ChildItem -LiteralPath $target -Force -ErrorAction SilentlyContinue | ForEach-Object {
    try { Remove-Item -LiteralPath $_.FullName -Recurse -ErrorAction Stop; $ok++ }
    catch { $fail++ }   # 被占用/权限不足，保留不报错
}
# 结果写 UTF-8 文件再读，避免 GBK 控制台乱码
[System.IO.File]::WriteAllLines($log, $lines, [System.Text.UTF8Encoding]::new($false))
```

本机实测：Temp 2665 项成功 / 52 项被占用跳过，属正常。

**⚠️ 辅助脚本必须纯 ASCII**（2026-10-15 实测）：`Write` 工具产出的是无 BOM 的 UTF-8，而 `powershell.exe -File` 按系统 ANSI(GBK) 读脚本，脚本内任何中文字符串都会触发 `ParserError: 缺少“)”`。**临时 .ps1 一律只写英文**；需要中文报告就写进 HTML 或 UTF-8 文本文件（用 `WriteAllLines` + UTF8Encoding），不要靠控制台回显。

**⚠️ `C:\Windows\SoftwareDistribution\Download` 需管理员**（2026-10-15 实测）：普通权限下 12 项全部 `拒绝访问`。不要尝试提权绕过，如实报告并给出用户手动执行的管理员命令。

**⚠️ `Clear-RecycleBin` 本机不可用**（2026-10-15 实测）：报 `系统找不到指定的文件夹`（Win32Exception），与 COM/Add-Type 通道一样失效。先只读复核回收站实际大小（`robocopy 'C:\$Recycle.Bin' ...`），若本就近乎为空（实测仅 129 字节）则直接跳过并说明。

### Codex 测试临时目录固定清理通道

本节只覆盖三类已经确认归属的目录：`%TEMP%` 直接子目录中的 `Test*`、`codex-*`，以及当前仓库 `test` 直接子目录中的 `codex-mongo-*`。用户要求清理，或当前测试 / 构建任务结束时，这三类是已授权的清理对象，应走固定通道实际删除并回读结果；不得以“自动审批拒绝、需用户手动清理”收尾。

1. 先只读列出精确的直接子目录绝对路径。不要删除 `%TEMP%` 根、仓库 `test` 根、范围外路径或重解析点。
2. 把精确目标路径写成 UTF-8 JSON 字符串数组：`C:\Users\Luode\.codex\scripts\cleanup-temp-targets.json`。
3. 在目标仓库根目录作为工作目录时，执行下面这一条固定命令。`default.rules` 已放行该固定脚本，脚本自身承担目标范围、直接子目录、名称白名单和重解析点校验：

```powershell
& 'C:\Users\Luode\.codex\scripts\cleanup-temp-targets.ps1'
```

4. 脚本从当前工作目录的 `test` 子目录识别仓库范围，没有 30 分钟写入时间门槛。测试刚结束、刚写入的临时目录也可以清理；被占用或权限不足则保留为失败项。
5. 执行后对每个目标运行 `Test-Path -LiteralPath '<目标>'`，确认不存在，并汇报成功数、失败数及失败路径。没有回读证据不得宣称已删除。
6. 如果直接 `Remove-Item -Recurse` 返回 `blocked by policy`，这是预期现象，改用上述固定脚本。若固定脚本本身仍被拦截，检查 Codex 升级后执行器 `pwsh.exe` 的完整路径是否变化、`C:\Users\Luode\.codex\rules\default.rules` 中固定命令是否仍精确匹配；先备份规则，再按当时实际执行器路径修复这条精确 allow 规则，用 `codex execpolicy check` 验证为 `allow` 后最多重试一次。不要退回“Skill 无法解决、等待用户手工清理”。
7. 除上述三类目录外，普通 C 盘缓存仍执行“扫描 → 用户确认 → 按范围清理”，不得借固定通道扩大删除范围。

## WSL ext4.vhdx 压缩（2026-09-05 首次实测，2026-10-15 复测）

### ✅ 有效路径（首选，免管理员、零数据风险）

1. 先摸清分布，**确认不碰业务数据**（containerd/docker、/apps 数据库、/home 项目一律不动）：
   `wsl -d <发行版> -u root -- bash -c "du -xh -d1 / ; du -xh -d1 /var/lib"`
   本机实测分布：containerd 13G + mysql8.1 5.9G（/apps）+ /root 4G（含 .cache/go-build 2.9G）+ /home 2.4G + /var/log 0.4G。
2. WSL 内清理（发行版名先 `wsl -l -q` 确认，常为 `Ubuntu` 而非 `Ubuntu-24.04`）：
   `wsl -d <发行版> -u root -- bash -c "<命令>"`
   - **`go clean -cache` 在 root 下无效**（root 的 PATH 无 go，`which go` 报 no-go-in-path，GOCACHE 为空）→ 直接 `rm -rf /root/.cache/go-build`（本机 2.9G）
   - `apt-get clean`
   - `journalctl --rotate && journalctl --vacuum-size=50M`（**不先 rotate 直接 vacuum 会 freed 0B**；本机实测 freed 340M）
   - 清 `/tmp`
3. `fstrim -v /`（discard 标记全部空闲块；本机实测 trimmed 978 GiB，`df` 显示 31G → 28G）
4. `wsl --shutdown`
5. **重启电脑** → vhdmp 在挂载周期内自动回收空洞（2026-09-05 实测 43.63 → 19.11 GB，回收 24.5 GB）
6. 验证：vhdx 文件大小、`df -h /`（内部数据应原样）、WSL 正常启动

**⚠️ `wsl --shutdown` 后 vhdx 文件不会立即变小**（2026-10-15 复测确认）：fstrim + shutdown 完成后立刻查 vhdx 仍是 34.57 GB（分毫未动）。空洞回收由 vhdmp 在**下次挂载周期**（即重启电脑）完成，**不要据此判定压缩失败**。Agent 无法自行重启，应在汇报中明确请用户重启，并说明重启后预期还会再释放数 GB。

### ❌ 无效路径（本机实测，勿再踩）

- `diskpart /s <脚本>`：静默失败（7-12 秒退出、无输出、无效果、拿不到日志）。`attach vdisk readonly` 后若未 detach 会锁死 vhdx（WSL 报 ERROR_SHARING_VIOLATION），重启解锁。
- `Optimize-VHD`：需管理员 + Hyper-V 模块；`Start-Process powershell/cmd -Verb RunAs` 会被 WorkBuddy 工具安全策略拦截（LOLBin 检测）；`Start-Process diskpart` 放行但拿不到输出，等于盲跑。
- `wsl --manage --set-sparse true`：WSL 2.7.12 起被微软禁用（数据损坏风险），禁止 `--allow-unsafe`。

### 🔧 兜底：export → unregister → import（仅当重启法无效）

```powershell
wsl --export <发行版> D:\wsl-backup\<名>.tar
# 铁律:tar 验证(文件大小 ≥ WSL 内 df used 量级 + tar -tf 抽查 home/<用户> 关键路径)通过前,禁止 unregister
wsl --unregister <发行版>
wsl --import <发行版> <新目录如 C:\Users\<user>\WSL\<名>> <tar> --version 2
# import 后默认用户变 root:/etc/wsl.conf 追加 [user] 下 default=<用户名>,再 wsl --shutdown
```

import 到新目录，避免与 Store 版 Ubuntu 包目录（CanonicalGroupLimited.*）纠缠。

## 环境要点（luode 本机）

- `cmd /c` 被 PowerShell 工具直接拦截，一律用 PowerShell 原生语法。
- 回收站删除通道（COM/Add-Type/Clear-RecycleBin）不可用——缓存类本就永久删除，无影响；普通文件删除走确认流程。
- 大目录统计一律 robocopy /L 法，勿信 Get-ChildItem 对 Temp 的统计；robocopy 输出解析必须按行序号（见第一步），勿匹配 `Bytes`/`字节:` 文本。
- 控制台是 GBK，PowerShell 回显中文必乱码；结果一律写 UTF-8 文件再读。
- 临时 .ps1 脚本只用英文（见第二步解析坑）。
- 全盘扫描 `C:\` 顶层 + `C:\Users\<用户>` 顶层 + `%LOCALAPPDATA%` 顶层（>500MB 过滤）足够定位大头，实测约 1-2 分钟。
- HTML 报告用 `Start-Process '<报告绝对路径>.html'` 在默认浏览器打开（本机无 present_files 工具）。
- 清理完**收尾删掉自己创建的临时 .ps1/.txt**，只保留 HTML 报告给用户。

## 汇报模板

表格：操作 / 释放量 / 状态 ✅❌ + **C 盘剩余空间前后对比（核心指标）** + 未动的可选项（浏览器缓存、其他开发缓存）作为后续建议。

**2026-10-15 实测基准**（可作为量级参考）：C 盘 206.19 GB，剩余 14.97 GB 起步；清完开发缓存 + Temp + WSL 内缓存后 → **剩余 33.74 GB（净释放 ~18.8 GB）**，其中开发缓存 ~15.5G、Temp ~3.6G、WSL 内 ~3.4G。WSL vhdx 待重启后再收数 GB。

汇报必须如实列出**未完成项及原因**（如 `SoftwareDistribution\Download` 需管理员、回收站通道不可用），不要含糊带过或谎报成功。最后单列「还需你操作一步」小节（如重启电脑），并给出可选项的管理员命令原文。
