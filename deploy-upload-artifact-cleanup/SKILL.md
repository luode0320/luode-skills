---
name: deploy-upload-artifact-cleanup
description: >-
  部署上传产物（镜像 tar、二进制、静态包）在常驻服务器上的零残留回收规则与实现模板。
  当 CI / 部署 workflow 会把构建产物上传到长期运行的服务器（scp / rsync / ssh +
  docker load、上传 tar / zip / 二进制到远程目录）并且必须保证「无论成功、失败、
  被取消，都不在机器上留垃圾」时触发。典型信号：部署后 tar 没删、服务器磁盘只增不减、
  上传包堆了几十个、清理只写在脚本最后一行、`docker image ls` 里一堆 `<none>`、
  要给清理加 `trap` 或 `if: always()`、排查「磁盘又满了」、审查现有部署 workflow 的
  清理是否真的成立。生成镜像直传 workflow 本体走 docker-direct-deploy；本 skill 只负责
  产物回收、磁盘回收与可复现验证。
---

# 部署上传产物零残留：trap + `if: always()` + 悬空镜像回收

一次性交付物（镜像 tar、二进制、zip）上传到常驻服务器后必须被回收。它不像 runner 上的临时目录会随作业销毁，服务器是长期机器：**一次漏删就是一份永久占位，失败越多次叠得越厚**。

## 何时使用

- 写或改 `.github/workflows/*.yml` 里的「上传产物 → 远程加载/启动」链路。
- 已有 workflow 的清理只在最后一步、只有成功才跑，需要加固。
- 服务器磁盘告警，怀疑是历次部署的上传包或悬空镜像累积。
- 审查别人写的部署脚本：判断「清理」是不是真的挂在每一条退出路径上。

## 铁律（五条，缺一条就是漏）

1. **清理不能只挂在成功路径**。`set -e` 下任何一处 `exit 1` 都会跳过脚本末尾的 `rm`，而失败那一版恰恰最需要清理。同进程退出用 `trap ... EXIT`，进程被 KILL（ssh 取消、超时）用 workflow 末端的 `if: always()` 步骤补刀，两层缺一层就有关门漏。
2. **`rm` 的返回码不能当删除证据**。权限、目录占用、被挂载都会让 `rm` 一声不响地留下东西；删完必须回读目录，剩一个就 `exit 1` 让流水线红。
3. **镜像类部署必须配套回收悬空镜像**。每次 `docker load` 都会把上一版顶成 `<none>`，Docker 永不自动回收；它比 tar 更占地方，且随部署次数线性增长。只清悬空（`docker image prune -f`，不加 `-a`），有标签或被容器引用的都安全。
4. **判红的位置要分级**。部署脚本内删包失败只告警不判红（容器已经起来，红会把回滚分支一起拉起来）；只有 workflow 末尾那个收尾步骤在回读发现残留时才判红。
5. **回滚点必须是不可变指针，不能是文件副本**。「清理」和「备份」是两条独立预算：脚本把每个包 `cp` 一份进 `archive/` 保留 N 份时，上传包删得再干净也固定占住 N × 包大小，而且每轮都在写新的。回滚能力用 `docker tag IMAGE IMAGE:prev`（层共享、零额外磁盘）或 registry digest / git commit 承担，不要用 tar 副本。

## 标准实现：三处兜底

### ① 部署脚本内 `trap`

```bash
set -eu
TAR_PATH="$APP_DIR/$IMAGE_TAR"

# 上传包只用于本次加载：任何退出路径都先删除
cleanup_tar() {
  rm -f "$TAR_PATH" || true
}
trap cleanup_tar EXIT

# ... docker load / docker rm -f / docker run ...
```

- `trap` 内的命令一律 `|| true`，否则清理失败会改写真实退出码，掩盖真实失败原因。
- 用 POSIX 的 `set -eu` 而不是 `set -euo pipefail`：部分远端 `/bin/sh` 是 dash，`pipefail` 在 dash 下直接报错；需要管道判错时改用不回管道的方式（见下）。

### ② workflow 末尾 `if: always()` 收尾步骤

```yaml
      - name: 清理上传包与悬空镜像
        if: always()
        uses: appleboy/ssh-action@v1.2.5
        with:
          host: ${{ secrets.REMOTE_HOST }}
          username: ${{ secrets.REMOTE_USER }}
          password: ${{ secrets.REMOTE_PASSWORD }}
          port: ${{ secrets.REMOTE_PORT }}
          script: |
            set -eu
            APP_DIR="${{ env.APP_DIR }}"
            IMAGE_TAR="${{ env.IMAGE_TAR }}"
            TAR_PATH="$APP_DIR/$IMAGE_TAR"

            # 清理明确命名的本次产物及临时文件
            for stale in "$TAR_PATH" "$TAR_PATH.part" "$TAR_PATH.tmp"; do
              rm -f "$stale" || true
            done
            if [ "${{ job.status }}" = "success" ]; then
              docker image prune -f || true
            else
              echo "skip image prune: job status is ${{ job.status }}, keep previous image for manual rollback"
            fi
            docker system df || true
            df -h "$APP_DIR" || true

            # 回读确认，剩一个就判红
            for stale in "$TAR_PATH" "$TAR_PATH.part" "$TAR_PATH.tmp"; do
              if [ -e "$stale" ] || [ -L "$stale" ]; then
                echo "cleanup failed, leftover archive: $stale"
                exit 1
              fi
            done
            echo "cleanup ok: no image archive left in $APP_DIR"
```

要点：

- `if: always()` 必须排在 `if: failure()` 回滚步骤**之后**；回滚步骤不能兼职清理。
- 首次部署、上传那一步就失败时服务器上还没有清理脚本，所以这里必须**就地** `rm`，不能依赖远端脚本存在。
- 逐项使用 `[ -e "$p" ] || [ -L "$p" ]` 检查固定目标，覆盖目录和悬空符号链接。
- 只删除本次产物和明确约定的 `.part`、`.tmp` 文件；同前缀历史文件或邻居文件未经明确授权不得删除。
- `docker system df` 与 `df -h` 是留给下一次「磁盘怎么又满了」的现场快照，别省。

### ③ 成功路径的悬空镜像回收

放在 ② 里用 `${{ job.status }}` 门控即可，不必单独一步。**部署失败时跳过 prune**：此时悬空镜像可能是上一版唯一副本，留着供人工回滚；失败次数有限，人工介入即收口。

### ④ 回滚点：标签位移 + 暂存目录，不留备份副本

```bash
IMAGE="ns/app:latest"; PREV="ns/app:prev"
UPLOAD_DIR="$APP_DIR/incoming"; TAR="$UPLOAD_DIR/app.tar"

cleanup_upload() { rm -f "$TAR" "$APP_DIR/app.tar" || true; rmdir "$UPLOAD_DIR" 2>/dev/null || true; }
trap cleanup_upload EXIT

# 1) 加载前把在跑的镜像挪成回滚点（层共享，不额外占盘）
if docker image inspect "$IMAGE" >/dev/null 2>&1; then docker tag "$IMAGE" "$PREV"; fi
docker load -i "$TAR"

# 2) 起容器后探活；起不来就退回 :prev（回滚也要走同一个启动函数，避免两处分叉）
# 3) 成功后删本次包并回收悬空镜像；历史备份另行确认后处理
```

要点：

- **先 `[ -d ]` 再 `find`**：`find` 打到不存在的目录会非零返回，在 `set -euo pipefail` 下一条 `x=$(find … | wc -l)` 就能把**已经切到新版的部署**判红。缺失目录是常态（新机器、刚清过）。
- 上传落到 `incoming/` 这类暂存子目录，收尾连目录一起删；`scp` 的中断半截文件也一并覆盖回收。
- 历史备份不属于本次上传产物，须明确确认范围后另行处理。
- workflow 上加 `concurrency: {group: <deploy>, cancel-in-progress: false}`：部署被 cancel 时可能停在 `docker load` 中间，既留包又留半替换容器。频繁重推的分支尤其要排队而不是取消。

## 常见漏点检查表

| 检查项 | 不合格表现 |
| --- | --- |
| 部署脚本有 `trap ... EXIT` | 只有末尾一行 `rm -f` |
| 有 `if: always()` 收尾步骤 | 只有 `if: failure()` 回滚，或清理步骤没写 `if` |
| 收尾步骤回读判红 | 只 `rm` 不检查，永远绿 |
| 回读判据逐项用 `[ -e ]` 和 `[ -L ]` | 用 `ls *.tar`：同名目录会假通过 |
| 有 `docker image prune -f` | 只删 tar，`<none>` 无限堆积 |
| 删除范围为明确的本次产物及临时文件 | 按前缀匹配可能误删邻居项目产物 |
| 覆盖半截文件 | scp 中断留下的半截同名包从未被单独处理 |
| 覆盖 `:prev` / 回滚镜像 | 用了 `docker image prune -a`，把可回滚的标签镜像一起清掉 |
| 回滚点用 `:prev` 标签而非 tar 副本 | `cp` 每个包进 `archive/` 保留 N 份：清理过关，磁盘仍线性增长 |
| 收尾里的 `find`/`grep` 先判 `[ -d ]`/`[ -f ]` | 目标不存在时命令替换非零返回，`pipefail` 把成功的部署判红 |
| 部署 job 有 `concurrency` 且不 cancel | 频繁重推时互相取消，停在 `docker load` 中间留包 |
| `eval` 参数块里的字面量变量已在远端赋值 | `DOCKER_RUN_ARGS` 用 `<<'EOF'` 送出、内含 `${REMOTE_BASE_DIR}`，但远端从没赋值 → `set -u` 下一展开即 `unbound variable`，部署停在 `docker run` 那行（包倒是删干净了，日志只剩一句莫名其妙的报错） |

## 磁盘又满了：排查顺序

1. `df -h` 确认是哪个挂载点；容器场景注意 overlay 也占同一块盘。
2. `du -sh "$APP_DIR"`，看 `*.tar` / `*.zip` 的上传包残留（这张表能直接定位「清理没生效」）。
3. `docker image ls -f dangling=true`，悬空镜像往往比上传包更大。
4. `docker system df -v` 看 build cache 与 volume；`docker builder prune` 是另一条独立回收线，但它属于构建机，不属于部署收尾。
5. 日志侧：最近几次部署 run 的收尾步骤是否绿；绿但仍有残留 → 判红逻辑被 `|| true` 吞掉了。

## 验证方法（必须做，不能只读代码）

用**打桩假 `docker`** 在本地跑远端脚本，不连任何服务器：

1. 正常路径：包被删、脚本 `exit 0`。
2. 失败路径：`docker load` 返回 1 → 包仍被删、脚本 `exit 1`。
3. **变异对照**：把 `trap` 那一行从副本删掉，同一失败场景包应残留——证明断言绑在 `trap` 上，不是别的东西碰巧删了它。
4. 清理脚本：本次包及明确临时文件删净，同前缀邻居包、`other-project.tar` 与数据目录保留。
5. 守卫有效性：`mkdir xxx.tar` 造不可删目标 → 回读判红 `exit 1`。这一步同时是**回读判据的变异测试**：换成 `ls *.tar` 写法后同一输入会假通过（exit 0 且打印"已清理"），必须看到假通过再换回正确写法并看到 `exit 1`。
6. 门控：`job.status=failure` 时不调用 `image prune`；`success` 时调用。
7. POSIX：用 `sh`（不是 `bash`）再跑一遍收尾步骤——远端 `/bin/sh` 可能是 dash，`pipefail` 与任何 bashism 都会在第一行炸掉。
8. 部署脚本本身能跑到 `docker run`：`eval` 用的参数块里如果是 `<<'EOF'` 送出的字面量变量（`${REMOTE_BASE_DIR}` 之类），该变量必须在同一个 ssh 脚本里赋值，否则 `set -u` 下展开即中断。
9. 历史备份保留：预置 `archive/<name>.tar.*`，自动清理不得修改它们。
10. 部署被"卡在中途"的形状：让 `docker inspect` 一直返回 `false` → 脚本走回滚分支、`exit 1`、包仍被删。
11. 上传落暂存子目录的形态（`incoming/` 之类）：夹具必须铺到子目录里，否则部署脚本第一句 `[ ! -s "${APP_DIR}/incoming/x.tar" ]` 就退出——整轮测的是"包不存在"这条错误前提，还会显得处处都"清理干净"。用 `STUB_UPLOAD_SUBDIR=incoming`。
12. 回读仅检查明确命名的本次目标，且保留同前缀邻居文件和历史备份。

**从 workflow YAML 直接抽脚本再跑**（最省力的复用姿势，`references/stub-test.sh` 就是这么做的）：用 PyYAML 读 `.github/workflows/<file>.yml`，把 `jobs.<job>.steps[].with.script` 原文抽成 `.sh`，再把 `${{ vars.X || '默认' }}` 替换成默认值、把远端 `APP_DIR` 改指临时目录，即可原样执行——这样测的是**真正要上线的那段文本**，而不是手抄的副本；手抄副本会漏掉缩进、`if:` 门控与表达式替换。

可直接复用的两个资产（Windows Git Bash / Linux 均可跑，不连服务器；`.stub-run` 落在 `$TMPDIR`，不写进 skill 目录）：

```bash
# 1) 抽脚本：路径类变量（APP_DIR / REMOTE_BASE_DIR …）渲染成 ${STUB_APP_DIR}，
#    `if: always()` 步骤出 success/failure 两份，secrets 渲染成占位；残留 `${{` 直接报错
python references/extract-workflow-scripts.py .github/workflows/deploy.yml deploy ./stub

# 2) 打桩断言（用例按脚本实际形态自适应，不适用的自动 skip；CLIProxyAPI 实测 PASS=27 FAIL=0）
STUB_PREFIX=sanar \
STUB_DEPLOY_SH=./stub/step6.sh \
STUB_CLEANUP_SH_SUCCESS=./stub/step7-success.sh \
STUB_CLEANUP_SH_FAILURE=./stub/step7-failure.sh \
bash references/stub-test.sh

# 形态不同时的开关：上传落暂存子目录 / 让容器"起不来"以触发回滚分支
STUB_UPLOAD_SUBDIR=incoming STUB_RUNNING=false bash references/stub-test.sh
```

`STUB_PREFIX` 是产物前缀（`sanar` / `app-api` 之类）：桩测靠它区分「哪些残留该删、哪些邻居产物该保留」。可粘贴的步骤片段：`references/workflow-snippets.md`。

两个只在真跑时才暴露的坑：① `${{ vars.X || '默认' }}` 必须按默认值渲染（或用同名环境变量覆盖），抽脚本时不支持这种表达式就会在错误取值下全绿；② Windows 下别给 `STUB_WORK` 传 `C:/...` 形态——它进了 `PATH` 会被冒号切成两段，桩 `docker` 直接 `command not found`（rc=127，看起来像脚本自己的错），脚本已自动归一成 POSIX 路径。

## 与相邻 skill 的边界

- `docker-direct-deploy`：生成镜像直传 workflow 的**整体结构**（buildx 导出、scp、load、run、回滚）。本 skill 不重复结构，只负责**产物与镜像回收的正确性和验证**；两者对清理的口径必须一致，改动任一侧都要回看另一侧。
- `ssh-server-ops-rules`：远端状态类写操作的备份与回滚；本 skill 处理一次性交付物回收，两者回滚点不同。
- `runtime-process-cleanup-rules`：本机进程与临时目录收口；本 skill 面向远端服务器磁盘。

## 实战实例

- `binance-wangge-go`（2026-11-28）：`docker build` + `docker save` + `scp` + `ssh` 部署，原清理步骤无 `if`、只在成功路径 `rm`，`docker load` 顶出的悬空镜像无人回收。改造后部署步骤加 `trap`、末步改 `if: always()` 并回读判红，8 条桩测断言全绿。
- `web-xiaoshuo`（同日，另一形态：`buildx --output type=docker`、双 tar、`:prev` 标签、回滚脚本）：同一根因，修法一致。
- `new-api`（同日，`.github/workflows/docker-deploy.yml`）：`rm -f` 落在脚本最后一行，前面有 tar 检查、SESSION_SECRET 检查等 4 处 `exit 1`，整条 workflow 也没有 `docker image prune`。补 `trap cleanup_tar EXIT`（挂在第一个 `exit` 之前）+ 成功路径 prune + 末尾 `if: always()` 收尾步骤。Git Bash 本地桩测 5 个用例：成功路径删净且保留非 tar 文件、失败路径有 trap 时删净、删掉 trap 行后残留、`mkdir new-api.tar` 时 `ls` 版回读假通过、`find` 版如实判红。**这个实例的价值不在"又踩一次"，而在发现回读判据本身会假通过。**
- `CLIProxyAPI`（同日，`.github/workflows/deploy-server.yml`）：上传包确实每次都被覆盖，脚本也没有忘记删——但它**主动**把每个包 `cp` 进 `archive/` 保留最近 3 份当回滚点，镜像侧一次 `prune` 都没有。改造：上传落 `incoming/` 暂存目录、`trap` 删包、加载前 `docker tag :latest → :prev`、探活失败自动回滚到 `:prev` 后 `exit 1`、成功后 prune + 默认清空历史 `archive/*.tar.*`、末尾 `if: always()` 收尾用 `find -maxdepth 2 -type f -name '*.tar'` 回读判红。桩测 9 个用例 27 条断言全绿（含删 `trap` 行、删收尾 `rm` 行两处变异）。**顺带抓到：`legacy_count="$(find archive … | wc -l)"` 在 `archive/` 不存在时让整条命令替换非零返回，`pipefail` 把容器已经起来的部署判红** —— 清理代码写对之后，下一个坑在条件判断次序上。
- `Sanar`（2026-11-28）：首版部署使用不互相取消的并发策略，远端脚本显式赋值 `REMOTE_BASE_DIR`，并检查本次归档及明确命名的 `.part` / `.tmp` 临时文件。桩测资产位于 `references/extract-workflow-scripts.py` 与 `references/stub-test.sh`。
