# Windows 防错基线

> 归属 owner：`windows-encoding-rules`。
> 本文件从 `windows-encoding-rules/SKILL.md` 的《Windows 防错基线》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

**能用 bash 就不用 PowerShell：普通仓库命令一律优先 Git Bash / bash，只有 PowerShell 专项场景才进入 PowerShell，且专项场景优先 PowerShell 7、5.1 仅阻断回退。判定口径以 `AGENTS.md` 的「Windows / WSL 执行规则」内联摘要为准。**

- 普通仓库命令优先使用 Git Bash / bash，并让 Git 与脚本工具遵守 UTF-8 / 换行约束：
```bash
export LANG=C.UTF-8
export LC_ALL=C.UTF-8
git config --get core.autocrlf
git config --get core.filemode
```

- 只有在 PowerShell 专项场景中，控制台显示前先执行：
```powershell
[Console]::InputEncoding  = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
```
- 若要把当前用户 PowerShell 永久切到 UTF-8，仅在 PowerShell 专项场景中执行：
```powershell
pwsh -NoLogo -NoProfile -ExecutionPolicy Bypass -File .\windows-encoding-rules\scripts\enable_powershell_utf8.ps1
```
- 若当前环境尚未提供 `pwsh`，才使用 Windows PowerShell 5.1 兼容入口：
```powershell
powershell -ExecutionPolicy Bypass -File .\windows-encoding-rules\scripts\enable_powershell_utf8.ps1
```
- 脚本默认保持兼容：不带参数等同于 `-Mode Apply -OutputFormat Human`。环境编排或自动化测试必须使用结构化接口，不得解析人类输出：
```powershell
# 只读审计：不会创建 profile、事务文件，也不会修改执行策略。
& .\windows-encoding-rules\scripts\enable_powershell_utf8.ps1 -Mode Audit -OutputFormat Json

# 正式写入：将每个 profile 的备份、写前/写后 hash 保存到指定事务文件。
& .\windows-encoding-rules\scripts\enable_powershell_utf8.ps1 -Mode Apply -OutputFormat Json -TransactionPath C:\temp\utf8-transaction.json

# 隔离测试：必须使用绝对临时目录；脚本会强制跳过 CurrentUser ExecutionPolicy。
& .\windows-encoding-rules\scripts\enable_powershell_utf8.ps1 -Mode Apply -OutputFormat Json -TestMode -ProfileRoot C:\temp\utf8-profiles -TransactionPath C:\temp\utf8-transaction.json

# 安全回滚：只有 profile 的当前 hash 仍等于 Apply 后 hash 时才恢复备份；否则返回 rollback_refused。
& .\windows-encoding-rules\scripts\enable_powershell_utf8.ps1 -Mode Rollback -OutputFormat Json -TransactionPath C:\temp\utf8-transaction.json
```
- `TestMode` 只允许写入 `ProfileRoot` 下的临时 profile，且无论是否传入 `SkipExecutionPolicy` 都不会修改真实用户执行策略；真实模式忽略测试根目录，始终从目标 shell 自己的 `$PROFILE.CurrentUserAllHosts` 与 `$PROFILE.CurrentUserCurrentHost` 发现 profile 路径。
- `Rollback` 只恢复由该事务改动的 profile；执行策略不自动回滚，以免覆盖用户后续调整。
- 永久化脚本会优先检查可用的 PowerShell 7（`pwsh` 主版本至少为 7），存在时先初始化并验证 PowerShell 7 profile，再初始化 Windows PowerShell 5.1 profile；未发现 PowerShell 7 时保留 5.1 兼容路径并明确报告状态。PowerShell 7 的安装由 Windows 环境准备 skill 负责，本脚本不安装包或修改 PATH。
- 脚本会同时补齐 Windows PowerShell 5.1 与已检测到的 PowerShell 7 用户级 profile，并写入 UTF-8 初始化片段；脚本未执行成功时，不得使用 PowerShell 执行需要稳定中文 I/O 的专项命令。
- 永久化脚本还应确保当前用户的 PowerShell 执行策略至少允许本地 profile 加载；若 profile 文件已落盘但新会话仍因 execution policy 被拦截，则视为脚本仍未完成闭环。
- 脚本执行完成后，应按 PowerShell 7 优先、5.1 兼容的顺序用新的 PowerShell 子进程验证 `[Console]::InputEncoding`、`[Console]::OutputEncoding`、`$OutputEncoding` 与 `chcp` 是否都已经切到 UTF-8；只有已检测 shell 的验证全部通过，才算满足 PowerShell 专项命令前提。
- 读写文件统一使用显式 UTF-8 编码，推荐：
```powershell
Get-Content -Encoding UTF8 <path>
Set-Content -Encoding UTF8 <path> <content>
Add-Content -Encoding UTF8 <path> <content>
Out-File -Encoding utf8 <path>
```
- 运行 Python 脚本处理中文文件时，优先设置：
```powershell
$env:PYTHONUTF8 = "1"
```
- Windows PowerShell 5.1 中，若需要用 `Invoke-WebRequest`、`Invoke-RestMethod`、`iwr`、`irm` 下载文件、拉取远端文本、请求 API 或执行远端安装脚本，默认先执行：
```powershell
$PSDefaultParameterValues['Invoke-WebRequest:UseBasicParsing'] = $true
$PSDefaultParameterValues['Invoke-RestMethod:UseBasicParsing'] = $true
```
- 单次命令也可显式附带 `-UseBasicParsing`；凡是无人值守脚本，默认必须启用，避免弹出“是否继续执行 / 使用 IE 解析”的人工确认框。
- 若只是下载文件到本地，优先使用 `curl.exe` 替代 PowerShell Web Cmdlet，以减少交互提示。
- 禁止直接使用 `>`、`>>` 写入代码、文档、配置、脚本、规则文件、中文关键内容或生成文本（除非已明确当前 shell 的 UTF-8 策略并完成落盘验证）。
- 禁止把 GBK、ANSI 或系统默认编码作为仓库文件写入格式；发现文件已被这些编码污染时，先转回 UTF-8，再继续业务修改。
- 对关键文档（如 `README.md`）优先“整段替换/精确替换”，少用盲目追加。
- 每次中文写入后都执行“回读核对 + Git diff 核对”。
- 对 Windows 下的仓库写入前，优先使用 Git Bash / bash 或显式 UTF-8 的脚本语言入口；若必须使用 PowerShell，则先确认当前 PowerShell 会话是否已完成 UTF-8 初始化。未完成且又无法先运行永久化脚本时，记录为环境阻断，不要直接用未初始化的 PowerShell 写仓库文件。
- 默认建议仓库提交 `.gitattributes` 与 `.editorconfig`，显式固定 `LF`、`UTF-8`、末尾换行和基础编辑器行为。
- 对已有历史仓库，`.gitattributes` 默认先采用“最小约束”策略：先用 `* text=auto`，对 `*.sh` / `*.bash` 这类明确必须 `LF` 的脚本，以及 CI / 工作流 / 配置类文件 `*.yml` / `*.yaml` 显式强制 `eol=lf`；不要一上来对 `*.go`、`*.vue`、`*.sql`、`*.md` 全量强制 `eol=lf`，否则容易触发整仓重规范化。
- Windows 下若 Git 出现 `.sh` 文件仅有 `100755 => 100644` 之类 mode change，优先检查并关闭仓库级与全局 `core.filemode`。
- Windows 下若 Git 出现大量 `LF will be replaced by CRLF`，优先检查并关闭仓库级与全局 `core.autocrlf`，同时为仓库补齐 `.gitattributes`。
