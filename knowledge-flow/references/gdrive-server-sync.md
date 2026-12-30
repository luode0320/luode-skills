---
title: Google Drive 与 2.20 服务器双向同步（rclone bisync）
updated: 2026-12-30
---

# Google Drive 与 2.20 服务器双向同步（rclone bisync）

承载知识库的整个 Google Drive（本机挂载 `D:\谷歌云盘`，含 `知识库/`、`60-Secrets/`、`blog/`、`workbuddy-plugins/` 等）与 2.20 开发服务器保持双向同步，服务器侧落点 `/usr/local/src/谷歌云盘`。本页记录 2026-12-30 落地的完整流程、参数、坑与验证命令，供后续复用与排障。

## 1. 环境与落点

| 项 | 值 |
| --- | --- |
| 目标服务器 | `192.168.2.20`（ssh 别名 `ellipal`，用户 `root`，Ubuntu 22.04.5 x86_64） |
| 同步工具 | `/usr/bin/rclone` v1.76.1（rclone-current 拿不到时从 GitHub Release 资产装） |
| rclone 远程 | `gdrive`，配置在 `/root/.config/rclone/rclone.conf`（权限 600） |
| 服务器目标目录 | `/usr/local/src/谷歌云盘` |
| 同步基线状态 | `/root/.cache/rclone/bisync`（`--workdir` 显式指定，防止漂移） |
| 日志 | `/var/log/rclone-gdrive-bisync.log` |
| 常驻循环脚本 | `/usr/local/sbin/rclone-gdrive-bisync-loop.sh` |
| systemd 单元 | `/etc/systemd/system/rclone-gdrive-bisync.service`（`enabled`，开机自启） |
| 本机 OAuth 客户端 JSON | `C:\Users\luode\.config\gdrive-oauth-client.json`（桌面应用，勿提交 Git） |

## 2. Google OAuth（自建客户端，避免公共客户端限流）

rclone 自带公共客户端在 2026-12-29 对新用户返回 `403 rate_limit_exceeded`，Google 短期不会恢复，改用自建 OAuth 客户端：

1. Google Cloud Console 新建项目（本次 `rclone-knowledge-519216`），在「API 和服务 → 库」启用 **Google Drive API**。
2. 「Google Auth Platform」完成「项目配置」四步（应用名、外部用户类型、联系邮箱、同意用户数据政策）。
3. 「客户端 → 创建客户端」选「桌面应用」，下载 JSON 存到本机 `C:\Users\luode\.config\gdrive-oauth-client.json`。
4. 授权：本机执行 `rclone authorize "drive" "<client_id>" "<client_secret>" --auth-no-open-browser`，浏览器打开输出里的 `http://127.0.0.1:53682/auth?state=...` 并允许（未验证应用会提示「Google 尚未验证此应用」，点高级 → 继续即可），把返回的 token 连同 client_id/client_secret 写入服务器 `/root/.config/rclone/rclone.conf` 的 `[gdrive]` 段。
5. **把应用发布为正式版**：应用停留在「测试」状态时 refresh token 7 天过期。品牌页面（品牌塑造）先填「应用首页」并把其域名加入「已获授权的网域」，再填「应用隐私权政策链接」（本次用 `https://github.com/luode0320/luode-skills` 作首页与隐私政策、`github.com` 加入已授权网域），保存后到「受众群体」点「发布应用 → 确认」，发布状态由「测试」变「正式版」。
6. 验证：`rclone lsd gdrive:`、`rclone ls gdrive:知识库`、`rclone about gdrive:` 正常返回。

## 3. 首次基线同步

服务器首次执行 `--resync`（耗时 1h27m，17,113 个文件、903M）：

```bash
/usr/bin/rclone bisync gdrive: "/usr/local/src/谷歌云盘" \
  --create-empty-src-dirs --fast-list \
  --exclude ".tmp.drivedownload/**" --exclude ".tmp.driveupload/**" --exclude "desktop.ini" \
  --resync --log-file /var/log/rclone-gdrive-bisync.log --log-level INFO
```

## 4. 服务器侧常驻循环（systemd，替代 cron）

cron 每 15 分钟触发会与 10~15 分钟的长轮次重叠并被锁跳过，因此改为 **systemd 常驻循环**：

- `/usr/local/sbin/rclone-gdrive-bisync-loop.sh`：`while true` 每轮调用 `rclone bisync`（参数见下），成功后 `sleep 3600`（`BISYNC_INTERVAL` 可覆盖），失败时自动追加 `--resync` 重试一次；**脚本内显式 `export HOME=/root` 并传 `--workdir /root/.cache/rclone/bisync`**。
- `rclone-gdrive-bisync.service`：`ExecStart=/usr/local/sbin/rclone-gdrive-bisync-loop.sh`，`Restart=on-failure`，`RestartSec=60`，`After=network-online.target`，`WantedBy=multi-user.target`，`systemctl enable --now`。
- 每轮命令：
  `/usr/bin/rclone bisync gdrive: /usr/local/src/谷歌云盘 --create-empty-src-dirs --fast-list --exclude ".tmp.drivedownload/**" --exclude ".tmp.driveupload/**" --exclude "desktop.ini" --workdir /root/.cache/rclone/bisync --log-file /var/log/rclone-gdrive-bisync.log --log-level INFO`
- 验证命令：
  ```bash
  ssh ellipal 'systemctl is-enabled rclone-gdrive-bisync.service; systemctl is-active rclone-gdrive-bisync.service'
  ssh ellipal 'grep -E "Bisync successful|Failed to bisync" /var/log/rclone-gdrive-bisync.log | tail -5'
  ssh ellipal 'find "/usr/local/src/谷歌云盘" -type f | wc -l; du -sh "/usr/local/src/谷歌云盘"'
  ```
- 还原点：`/root/.agent-backups/RP-ellipal-20261229T164957Z`（含 crontab 备份与 rollback.sh）。

## 5. 已知坑与处置

- **`403 rate_limit_exceeded`**：rclone 公共客户端登录限流，换自建 OAuth 客户端（见第 2 节）。
- **OAuth 应用「测试」状态 refresh token 7 天过期**：必须发布为正式版（见第 2 节第 5 步）；发布按钮因缺品牌配置变灰时，就缺应用首页/已授权网域/隐私政策链接。
- **多次 `--resync`**：2026-12-30 02:22 一次增量因源端文件在传输中被改写（60-Secrets 的 `_SECRETS_INDEX.md`、`server--ssh--korea-140.yaml` 出现 size 不一致的 `.partial` 文件）触发 `Bisync critical error: corrupted on transfer: sizes differ`，bisync 中止并要求 `--resync`；脚本已加失败自动 `--resync`。遇到时直接重跑 `--resync` 即可（约 45 分钟）。
- **systemd 环境没有 `HOME`**：rclone 会把 bisync 状态放去 `/tmp/rclone/bisync`，找不到旧清单误报 `cannot find prior Path1 or Path2 listings`。修复：脚本内 `export HOME=/root`，并显式 `--workdir /root/.cache/rclone/bisync`。
- **Google Drive 同名重复目录/文件**：Windows 端显示为 `xxx (1)`、`xxx (2)`…（rclone 里同一路径多份，多次 `Duplicate directory/object found in source - ignoring`）。rclone 只能保留每路径一份，服务器侧只保留唯一命名的文件；重复副本与本地快捷方式类目录（如 `luode-skills`）不在服务器侧。已与用户确认接受该取舍（去重后继续双向同步）。
- **`lsl` 状态文件判断**：可用 `ls /root/.cache/rclone/bisync/` 看 `*.path1.lst` 等清单。

## 6. 取舍与已知限制

- 同步是周期性的（每 60 分钟一轮，每轮 10~15 分钟），不是实时同步。
- Google Drive 的短期文件或系统临时对象（`.tmp.drivedownload/`、`.tmp.driveupload/`、`desktop.ini`）不参与同步。
- 首次可用 `rclone bisync --resync` 重建基线；`rclone bisync --help` 查参数。
