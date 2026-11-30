# 可粘贴片段：部署步骤与 `if: always()` 收尾步骤

以下片段按 GitHub Actions + `appleboy/ssh-action` 写法，变量来自 job 级 `env`（`APP_DIR` / `IMAGE` / `IMAGE_TAR` / `CONTAINER`）。换部署方式时只替换「加载并启动」那几行，三处兜底结构不变。

## 1. 部署步骤（含 `trap EXIT`）

```yaml
      - name: 登录服务器加载并启动容器
        uses: appleboy/ssh-action@v1.2.5
        with:
          host: ${{ secrets.REMOTE_HOST }}
          username: ${{ secrets.REMOTE_USER }}
          password: ${{ secrets.REMOTE_PASSWORD }}
          port: ${{ secrets.REMOTE_PORT }}
          script: |
            set -eu
            IMAGE="${{ env.IMAGE }}"
            CONTAINER="${{ env.CONTAINER }}"
            APP_DIR="${{ env.APP_DIR }}"
            TAR_PATH="$APP_DIR/${{ env.IMAGE_TAR }}"
            DATA_DIR="$APP_DIR/data"
            LOG_DIR="$APP_DIR/log"

            # 上传包只用于本次加载：任何退出路径（成功 / exit 1 / 收到 TERM）都先删除
            cleanup_tar() {
              rm -f "$TAR_PATH" || true
            }
            trap cleanup_tar EXIT

            mkdir -p "$DATA_DIR" "$LOG_DIR"
            if [ ! -s "$TAR_PATH" ]; then
              echo "image archive not found: $TAR_PATH"
              exit 1
            fi
            docker load -i "$TAR_PATH"
            docker rm -f "$CONTAINER" || true
            docker run -d \
              --network host \
              --restart=always \
              --name "$CONTAINER" \
              -v "$DATA_DIR":/app/data \
              -v "$LOG_DIR":/app/log \
              -e ENV=prod \
              "$IMAGE" \
              ./main -env=prod
            docker ps --filter "name=^/${CONTAINER}$" --format '{{.Names}} {{.Status}} {{.Image}}'
```

非镜像产物（二进制 / zip / 静态包）把 `docker load` 换成 `install -m 0755 "$TAR_PATH" "$APP_DIR/app"` 之类，`trap` 与收尾步骤完全复用。

## 2. 收尾步骤（`if: always()`，排在回滚步骤之后）

```yaml
      # 兜底清理：SSH 被取消、部署脚本没跑到、健康检查失败时，服务器上可能仍留着上传包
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
            # 部署未成功时保留悬空镜像（可能是上一版唯一副本）
            if [ "${{ job.status }}" = "success" ]; then
              docker image prune -f || true
            else
              echo "skip image prune: job status is ${{ job.status }}, keep previous image for manual rollback"
            fi
            docker system df || true
            df -h "$APP_DIR" || true

            # rm 的返回码不能当证据，回读目录确认真的没有残留
            for stale in "$TAR_PATH" "$TAR_PATH.part" "$TAR_PATH.tmp"; do
              if [ -e "$stale" ] || [ -L "$stale" ]; then
                echo "cleanup failed, leftover archive: $stale"
                exit 1
              fi
            done
            echo "cleanup ok: no image archive left in $APP_DIR"
```

## 3. 多个产物

同一目录放多份产物时，明确列出属于当前部署的完整文件名：

```bash
for archive in app-api.tar app-worker.tar app-admin.tar; do
  for stale in "$APP_DIR/$archive" "$APP_DIR/$archive.part" "$APP_DIR/$archive.tmp"; do
    rm -f "$stale" || true
  done
done
```

## 4. 已知不成立但常见的写法

| 写法 | 为什么不成立 |
| --- | --- |
| 末尾一行 `rm -f "$TAR"` 无 `trap` | `set -e` 下任何 `exit 1` 都跳过它，失败那版必留 |
| 清理步骤不写 `if: always()` | 前面任一步失败，清理步骤被跳过 |
| `rm -f *.tar && exit 0` | `rm` 成功不代表删掉了（权限、目录、占用） |
| 清理步骤写 `|| true` 且不回读 | 永远绿，磁盘问题在下一次告警时才暴露 |
| `docker image prune -a` | 会把带标签的可回滚镜像一起清掉 |
