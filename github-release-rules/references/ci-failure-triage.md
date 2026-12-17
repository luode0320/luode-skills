# CI 与工作流失败定位

## 1. 取运行与 job 列表

```bash
gh run list --repo <owner>/<repo> --limit 5 \
  --json databaseId,name,status,conclusion,headBranch,headSha \
  --jq '.[] | {id:.databaseId,name:.name,status:.status,conclusion:.conclusion}'

gh run view <run-id> --repo <owner>/<repo> --json jobs \
  --jq '.jobs[] | {name:.name, conclusion:.conclusion, id:.databaseId}'
```

先看 job 维度结论再下钻：全部平台同一根因失败，通常是环境或凭据问题；只有单个平台失败，才更像平台特有的构建问题。

## 2. 取错误日志

```bash
gh run view --job <job-id> --repo <owner>/<repo> --log 2>&1 \
  | sed 's/^[^\t]*\tUNKNOWN STEP\t[^ ]* //' \
  | grep -iE '##\[error\]|error'
```

- 日志里 `##[error]` 是 CI 标注的错误行；去掉 `UNKNOWN STEP` 前缀噪声后再筛，避免被无关的 error 字样带偏。
- 编译类失败要从**第一条真正的编译错误**看起，缓存清理段和后续连锁报错都是噪音。

## 3. 根因归类

按下面四类归类，不要笼统写「CI 挂了」：

| 类别 | 典型信号 | 处置 |
| --- | --- | --- |
| 凭据缺失 | `A public key has been found, but no private key. Make sure to set TAURI_SIGNING_PRIVATE_KEY environment variable.` | 补 secret，不是代码缺陷 |
| 代码缺陷 | 真实编译错误、测试断言失败 | 改代码，走 `git-collaboration-rules` |
| 环境差异 | 本地通过、CI 失败，且差异可归到行尾符、工具链版本、平台检出方式 | 在等价的干净环境复现后再判 |
| 流程误操作 | tag 指向旧提交、发布了错误资产 | 走 `release-lifecycle.md` 重打 tag |

**典型误判**：多平台 job 全部失败但每个平台的编译与打包步骤都成功、只有签名步失败 —— 根因是 fork 侧缺少 updater 签名私钥，属凭据缺失，不是被裁剪的代码有缺陷。此时 4 个平台编译打包成功、macOS 因其余 job 失败被 cancelled（macOS 构建本身未验证），不能写成「macOS 也验证通过」。

## 4. 环境差异两类噪声

### 4.1 CRLF 行尾符噪声

现象：`pnpm format:check` 报告成百上千个文件（实测 2048 个）不通过，但这些文件本轮根本没改。

判据：索引（index）存 LF、工作树是 CRLF，CI 在 Linux 上 checkout 得到 LF，本地 Windows 工作树是 CRLF。

```bash
git ls-files --eol <file>        # 看 i/lf 与 w/crlf 的差异
git diff --ignore-all-space --shortstat   # 归零即纯行尾差异
```

处理方式：在 LF 检出副本上重跑校验，才能得到真实问题数。实测 2048 → 45，45 个才是真实格式偏差。修复也在 LF 副本里做，再按 LF 写回主工作树（用 Python 以 `newline="\n"` 显式写，避免本地 CRLF 再次污染）。

### 4.2 符号链接被格式化

现象：`CLAUDE.md` 被格式化工具补了换行符，内容从 `AGENTS.md` 变成 `AGENTS.md\n`。

- `CLAUDE.md` 是指向 `AGENTS.md` 的符号链接（mode 120000）。Linux 检出为真符号链接、格式化工具会跳过；Windows 本地检出为普通文件，才触发补换行。
- 这类改动必须**还原**：它破坏符号链接语义，且 CI 失败清单里并不包含它（CI 上会被跳过），不是真问题。

## 5. Rust lint 的版本差异

现象：`cargo clippy --workspace --all-targets -- -D warnings` 在 CI 失败，本地通过。

- 原因：CI 用 `stable` 工具链，比本地固定版本更激进，`cargo::unused_dependencies` 这类 lint 会随版本变化收紧，被 `-D warnings` 提升为错误。
- 实测案例：裁剪后 `ide-host` 的 `image` 依赖未被使用，CI 报未使用依赖错误，本地同版本不报。
- 处置：删掉确认未使用的依赖后重跑；注意 `Cargo.lock` 中仍可能保留同名依赖，但若它属于另一个 vendored crate（如 `tauri-plugin-mcp-bridge`）则是正确保留，不要误删。
- 本地复现要显式对齐工具链，别用本地通过掩盖 CI 失败。
