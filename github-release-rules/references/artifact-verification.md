# 发布产物核对

## 1. 产物语义

| 产物 | 语义 | 典型大小 |
| --- | --- | --- |
| `*_x64-setup.exe` | NSIS 安装包（安装版） | 约 20 MB |
| `*_x64-portable.exe` | 免安装可执行程序（便携版） | 约 67 MB，PE32+ GUI |
| `*_windows_x64_portable.zip` | 便携版压缩包 | 约 26-27 MB |
| `SHA256SUMS.txt` | 校验和清单 | — |

**哈希判据**：安装包与便携版的 SHA-256 必须不同。两者相同说明便携版其实是安装包的副本（实测踩过：把 setup 误拷成 portable，两者哈希完全相同）。三个产物哈希各不相同且与文件名语义一致，才算通过。

## 2. 本地算哈希

```bash
sha256sum OpenIDEA_0.1.61_x64-setup.exe \
  OpenIDEA_0.1.61_x64-portable.exe \
  OpenIDEA_0.1.61_windows_x64_portable.zip
```

同时核对 `SHA256SUMS.txt` 里的条目与实际文件一一对应。

## 3. 从远端回下载复算

发布后必须从 GitHub 重新下载产物复算哈希，确认远端资产与本地一致：

```bash
gh release download <tag> --repo <owner>/<repo> --dir <tmp-dir> --clobber
sha256sum <tmp-dir>/*
```

- 这一步能抓到「上传错文件」「上传了旧构建」「哈希清单写错」三类问题。
- 下载目录用临时目录，收口时清理。

## 4. 冒烟验证的边界

发布产物可做的最低验证：启动、打开仓库、读取提交日志、命令行 `--version` / `--help`。

不可外推的结论：

- debug 构建里逐项验证过的写入类操作（暂存、提交、推送、合并、变基、暂存架、拉取），在 release 包上通常无法复跑——release 包不含仅调试启用的自动化桥（如 `#[cfg(debug_assertions)]` 包裹的 MCP 桥）。
- 「打包与启动验证已通过」不等于「全部功能已验证」。发布说明里要如实区分。
