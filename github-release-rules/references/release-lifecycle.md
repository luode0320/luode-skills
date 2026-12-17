# Release 生命周期：创建、清理与重打 tag

## 1. 手工创建 Release

```bash
gh release create v0.1.61 \
  --repo <owner>/<repo> \
  --title "OpenIDEA v0.1.61" \
  --notes-file <notes.md> \
  ./OpenIDEA_0.1.61_x64-setup.exe \
  ./OpenIDEA_0.1.61_x64-portable.exe \
  ./OpenIDEA_0.1.61_windows_x64_portable.zip \
  ./SHA256SUMS.txt
```

- 本地打包命令：`corepack pnpm exec tauri build --bundles nsis --ci`。版本号变更会触发全量重编译，耗时可达十几分钟，需按长任务处理。
- 产物默认落在 `target/release/bundle/nsis/`（受 `.gitignore` 的 `target/` 覆盖，不入库）。
- 发布说明中的验证表述只能写实测过的行为，见 SKILL.md 第 4 节。

## 2. 多余 draft 的识别与清理

症状：`gh release list` 同一 tag 出现两条记录，一条 Latest、一条 Draft。

```bash
gh release list --repo <owner>/<repo>            # 看到同 tag 两条记录
gh api repos/<owner>/<repo>/releases --jq '.[] | {id, tag_name, draft, assets: (.assets|length)}'
gh release delete <tag> --repo <owner>/<repo> --yes
```

- 0 资产 draft 是误创建的残留，删除时用 `--yes` 跳过交互确认；删除的是 release 记录本身，**不会**删 tag。
- 删除前先核对 id 与资产数，只删多余的那条，已发布的那条必须保留。
- 同类残留也可能出现在 `gh release create` 之后、资产上传之前，需在创建后立刻 `gh release list` 复查一次。

## 3. 重打 tag（CI 修复后必须走）

触发条件：tag 已在 CI 修复提交之前打出，导致工作流跑的是缺修复的代码。

```bash
gh run cancel <run-id> --repo <owner>/<repo>            # 先取消排队或运行中的 run
gh release delete v0.1.62 --repo <owner>/<repo> --yes   # 删掉已生成的 draft release
git push origin :refs/tags/v0.1.62                    # 删远端 tag
git tag -d v0.1.62                                    # 删本地 tag
git tag -a v0.1.62 -m "OpenIDEA v0.1.62" <new-sha>     # 重建，指向含修复的提交
git push origin refs/tags/v0.1.62                    # 推新 tag，重新触发工作流
git ls-remote --tags origin | grep v0.1.62            # 确认指向新提交
```

要点：

- 先 `gh run cancel` 再删 tag。运行中的 run 不会因为 tag 被删而自动停，取消必须显式做。
- 远端 tag 与本地 tag 都要删，只删一边会出现「本地已存在导致 push 被跳过」的假象，必须用 `git ls-remote` 复核。
- tag 推送后新 run 才会排队；用 `gh run list` 确认新 run 的 id，与旧 run 区分开。
- 该流程包含删 tag、删 release、取消 run 三类破坏性动作，属 SKILL.md 第 4 节的确认项。

## 4. 发布后收口

```bash
gh release view <tag> --repo <owner>/<repo>          # 确认非 draft、非 prerelease、资产齐全
gh run list --repo <owner>/<repo> --limit 5 --json databaseId,name,status,conclusion,headSha
```

收口结论必须写明：是否 draft、是否 prerelease、资产清单与数量、是否有残留 draft、工作流最终结论、尚未验证项。
