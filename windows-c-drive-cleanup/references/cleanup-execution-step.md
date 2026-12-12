# 第二步：执行清理（严格按用户确认的范围）

> 归属 owner：`windows-c-drive-cleanup`。
> 本文件从 `windows-c-drive-cleanup/SKILL.md` 的《第二步：执行清理（严格按用户确认的范围）》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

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

#### Codex 测试临时目录固定清理通道

本节只覆盖三类已经确认归属的目录：`%TEMP%` 直接子目录中的 `Test*`、`codex-*`，以及当前仓库 `test` 直接子目录中的 `codex-mongo-*`。用户要求清理，或当前测试 / 构建任务结束时，这三类是已授权的清理对象，应走固定通道实际删除并回读结果；不得以“自动审批拒绝、需用户手动清理”收尾。

1. 先只读列出精确的直接子目录绝对路径。不要删除 `%TEMP%` 根、仓库 `test` 根、范围外路径或重解析点。
2. 把精确目标路径写成 UTF-8 JSON 字符串数组：`$CLEANUP_TARGETS_JSON`（本机示例 `C:\Users\<用户名>\.codex\scripts\cleanup-temp-targets.json`,按实际位置替换）。
3. 先把固定脚本路径赋给变量 `CLEANUP_SCRIPT`（本机示例 `C:\Users\<用户名>\.codex\scripts\cleanup-temp-targets.ps1`，按本机 `default.rules` 实际放行的路径替换）。然后在目标仓库根目录作为工作目录时，执行下面这一条固定命令。`default.rules` 已放行该固定脚本，脚本自身承担目标范围、直接子目录、名称白名单和重解析点校验：

```powershell
& '$CLEANUP_SCRIPT'
```

4. 脚本从当前工作目录的 `test` 子目录识别仓库范围，没有 30 分钟写入时间门槛。测试刚结束、刚写入的临时目录也可以清理；被占用或权限不足则保留为失败项。
5. 执行后对每个目标运行 `Test-Path -LiteralPath '<目标>'`，确认不存在，并汇报成功数、失败数及失败路径。没有回读证据不得宣称已删除。
6. 如果直接 `Remove-Item -Recurse` 返回 `blocked by policy`,这是预期现象,改用上述固定脚本。若固定脚本本身仍被拦截,检查 Codex 升级后执行器 `pwsh.exe` 的完整路径是否变化、`$CODEX_RULES`（本机示例 `C:\Users\<用户名>\.codex\rules\default.rules`）中固定命令是否仍精确匹配；先备份规则,再按当时实际执行器路径修复这条精确 allow 规则,用 `codex execpolicy check` 验证为 `allow` 后最多重试一次。不要退回“Skill 无法解决、等待用户手工清理”。
7. 除上述三类目录外，普通 C 盘缓存仍执行“扫描 → 用户确认 → 按范围清理”，不得借固定通道扩大删除范围。
