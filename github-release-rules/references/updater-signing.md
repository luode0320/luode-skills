# 更新器签名与 updater 清单

## 1. 链路四要素

自动更新要真正可用，以下四项缺一不可：

1. **endpoint 指向自己的仓库**：`src-tauri/tauri.conf.json` 的 `plugins.updater.endpoints` 指向本仓库 release 资产；同时要改 Rust 侧的对应常量（如 `STABLE_ENDPOINT`、镜像 `CNB_ENDPOINT`），否则默认渠道仍查上游。
2. **自有公钥**：`plugins.updater.pubkey` 写入自己的 minisign 公钥。
3. **自有私钥**：配置成仓库的 environment secret，供打包时签名。
4. **清单产出**：打包配置保持 `createUpdaterArtifacts: true`，让 `latest.json` 与 `.sig` 产出并随 release 上传。

缺任一项的表现：

- endpoint 指向上游：点「检查更新」永远提示已是最新，或把用户升级成上游完整版（含已被裁剪的功能）——上游公钥能通过校验，所以这个风险不会报错，只会静默发生。
- 缺私钥：工作流在签名步失败，报 `A public key has been found, but no private key.`，且工作流会跳过 updater 清单生成（`no signed bundles (TAURI_SIGNING_PRIVATE_KEY unset): skipping latest.json`）。
- 缺清单：release 资产里没有 `latest.json`，客户端根本发现不了新版本。
- 公钥与私钥不配对：即使硬造清单，签名也过不了客户端校验。

## 2. 密钥配置

```bash
# 生成密钥对（私钥内容不得回显、不得进日志与文档）
minisign-keygen

# 公钥写入 tauri.conf.json 的 plugins.updater.pubkey

# 私钥配到仓库的 release environment secret
gh secret set TAURI_SIGNING_PRIVATE_KEY --repo <owner>/<repo> --env release
gh secret set TAURI_SIGNING_PRIVATE_KEY_PASSWORD --repo <owner>/<repo> --env release
```

要点：

- **私钥必须用内容方式配置**：`TAURI_SIGNING_PRIVATE_KEY` 存私钥内容，不能用 `TAURI_SIGNING_PRIVATE_KEY_PATH`（指向文件路径）。实测用 `_PATH` 时打包能过但签名步骤读不到私钥而失败。
- 无密码生成时密码为空串，secret 也要按空值配置，不能留着不配。
- 私钥与公钥必须成对来自同一次生成；换私钥就要同步换公钥，否则客户端校验必失败。
- 私钥内容全程不回显、不写入仓库文件、不进归档正文，只记录 secret 名称与配置位置。

## 3. 签名与清单校验

用 Rust 侧 `minisign-verify` 做端到端校验，比装外部 `minisign` 命令更可靠：

```rust
// .pub 与 .sig 都是「整个文件内容」的 base64 编码
let pub_text = String::from_utf8(base64_decode(read_to_string(pub_path)?)?)?;
let pk = minisign_verify::PublicKey::decode(&pub_text)?;
let sig_text = String::from_utf8(base64_decode(read_to_string(sig_path)?)?)?;
minisign_verify::verify(&pk, &sig_text, &bytes, true)?;
```

踩坑点：

- `PublicKey::decode` 接收的是**完整多行文本内容**，不是文件路径。传路径会失败。
- `.pub` 是单行纯 base64（无换行），`lines().nth(1)` 取不到第二行；正确做法是**先对整个文件做 base64 解码**，解出「注释行 + base64 行」结构后再 `decode`。
- `from_base64` 只接受纯 payload，原始 minisign 格式必须走 `decode`。
- `verify` 需要第三个参数（allow_legacy）。

## 4. 反向对照（必做）

只做正向验证可能得到假阳性：必须再验一次「上游公钥验证本 fork 签名」应当失败（报 `different key`）。反向对照失败（居然成功）说明校验根本没生效。

## 5. 清单必须覆盖两个平台键

`src-tauri/src/updates.rs` 的 `portable_target` 会按安装类型挑更新目标，因此 `latest.json` 必须同时包含安装版与便携版两个键：

- `windows-x86_64-nsis`（安装版）
- `windows-x86_64-portable`（便携版）

缺任一个键，对应安装类型的用户就收不到更新。

## 6. 旧版本内嵌上游公钥的迁移事实

已发布的旧版本（如 v0.1.61）把**上游公钥**编译进了二进制，它永远无法验证本 fork 签名的更新。这意味着：

- 「从 v0.1.61 自动更新到新版本」在技术上不成立，必须分两段验证：新版本自身能发现并安装后续更新（旧版本这条路径只能靠用户手动下载）。
- 要做迁移，只能等用户手动装一次迁移版本。
- 因此发布迁移版本时，发布说明里不要承诺旧版本可自动升级。
