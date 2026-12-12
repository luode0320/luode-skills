# 2. 执行流程（顺序不可颠倒）

> 归属 owner：`github-repo-env-config`。
> 本文件从 `github-repo-env-config/SKILL.md` 的《2. 执行流程（顺序不可颠倒）》一节下沉而来，供按需读取；正文只保留要点与路由句，细则以本文件为准。

---

#### Step 1 定位仓库与层级

```bash
git remote -v                 # 取 owner/repo
git rev-parse --abbrev-ref HEAD
```

同时确认是否存在环境级配置（决定 secret 放哪一层）：

```bash
curl -s -H "Authorization: Bearer $TOKEN" \
  "https://api.github.com/repos/<owner>/<repo>/environments"
```
`total_count: 0` → 全部放仓库级。若工作流 job 里写了 `environment: xxx`，则该 job **优先** 读环境级 secret，需在环境层也配一份或改为仓库级引用。

#### Step 2 盘点现状（值不可读，只能看元数据）

```bash
curl -s -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/<owner>/<repo>/actions/secrets"
```

输出 `name` + `updated_at`。判断要点：

- **GitHub 不允许读回 secret 值**，所以"是否已配"只能靠 `name` 是否存在、"是否刚更新"只能靠 `updated_at` 是否刷新到当前时间。**不要声称已验证值正确**。
- `updated_at` 是很久以前的时间戳，说明该 secret 是历史遗留，换主机/换密码后很可能已失效——必须在收口时显式提示用户。

#### Step 3 写入 Secret

**通道 A：有 `gh` CLI（首选，最省事）**

```bash
gh secret set REMOTE_HOST --repo <owner>/<repo> --body "<host>"
gh secret set REMOTE_PORT --repo <owner>/<repo> --body "<port>"
gh secret set REMOTE_USER --repo <owner>/<repo> --body "<user>"
gh secret set REMOTE_PASSWORD --repo <owner>/<repo> --body "<password>"
```

**通道 B：无 `gh`（本机默认无），用 libsodium sealed box**

用本 skill 自带脚本，参数化、secret 值不走命令行历史：

```bash
python -m pip install pynacl --target "$TEMP/wb_pynacl" -q
PYTHONPATH="$TEMP/wb_pynacl" python <skill>/scripts/set_repo_secret.py \
  <owner>/<repo> REMOTE_HOST "<host>" --token-file "<pat 路径>"
```

一次配四个用批处理模式（值从 JSON 或 env 文件读，避免逐条手敲）：

```bash
PYTHONPATH="$TEMP/wb_pynacl" python <skill>/scripts/set_repo_secret.py \
  <owner>/<repo> --json-file ./repo-env.json --token-file "<pat 路径>"
```

写入成功判据：`GET /actions/secrets` 中该项 `updated_at` 已刷新为当前时间（秒级）。

#### Step 4 对齐 `.github/workflows`

原则：**`steps.<id>.with` 里直连 `secrets.*`，不经 `env` 中转。**

```yaml
      - name: 上传产物
        uses: appleboy/scp-action@master
        with:
          host: ${{ secrets.REMOTE_HOST }}
          username: ${{ secrets.REMOTE_USER }}
          password: ${{ secrets.REMOTE_PASSWORD }}
          port: ${{ secrets.REMOTE_PORT }}
```

```diff
     env:
       PROJECT_SLUG: <slug>
-      # 留空时默认复用 ...
-      REMOTE_USER: root
-      REMOTE_PORT: 22
+      # 远端 host/port/user/password 四要素统一由仓库级 Actions Secret 提供，
+      # 仓库内不保留明文默认值：REMOTE_HOST / REMOTE_PORT / REMOTE_USER / REMOTE_PASSWORD。
```

为什么不用 `env` 中转：`jobs.<job_id>.env` 对 `secrets` 上下文的支持不如 `steps.*.with` 明确，`env: REMOTE_PORT: ${{ secrets.REMOTE_PORT }}` 属于灰色地带；直连零歧义，也少一层排障面。

**必须逐个引用点改完**，常见漏改位置：

| 位置 | 形态 |
|---|---|
| 上传/部署 action | `appleboy/scp-action`、`appleboy/ssh-action`、`rsync` action、`docker context` |
| 裸命令脚本 | `run:` 里的 `ssh -p $PORT`、`scp -P $PORT`（**ssh 是小写 `-p`，scp 是大写 `-P`**） |
| 复合 action | 自定义 `action.yml` 内的 `inputs.port` 默认值 |
| 文档 | README / 部署说明里粘贴过的主机与端口 |

同一文件多处替换用 `replace_all`，**一次一个 Edit 调用、串行执行**（同文件并行 Edit 会静默互相覆盖）。

#### Step 5 机器校验（不可用口头说明替代）

```bash
python <skill>/scripts/validate_workflow_secrets.py .github/workflows \
  --required REMOTE_HOST,REMOTE_PORT,REMOTE_USER,REMOTE_PASSWORD
```

脚本做三件事：YAML 可解析；`job.env` 内无这四个明文键；每个含 `host:` 的步骤四项均为 `secrets.*` 表达式。任一失败即视为未完成。

#### Step 6 实证连通性（区分"配置对"与"服务器通"）

配置正确 ≠ 服务可达。用 TCP + banner 实测，能提前把"端口写错"和"密码错"分开：

```python
import socket
for host, port in [("<host>", <port>), ("<host>", 22)]:
    s = socket.socket(); s.settimeout(6)
    try:
        s.connect((host, port))
        s.settimeout(3)
        print(host, port, "OK banner=", s.recv(64))
    except Exception as e:
        print(host, port, "FAIL", type(e).__name__, e)
    finally:
        s.close()
```

判读：返回 `SSH-2.0-OpenSSH_x.y` 才算端口确实指向 SSH 服务；22 端口能连上但无 banner，通常是防火墙静默丢包（DROP），正好反证非默认端口配置是必要的。

#### Step 7 收口

- 说明**工作流改动是否已提交**。禁止自动 commit/push，需用户逐次明确授权。
- 明确告知：**secret 值不可回读**，本次验证依据是 `updated_at` 刷新 + 端口连通性，**未覆盖密码正确性**。
- 追加项目工作记忆：本次四要素取值来源、端口实测结论、遗留的旧 `updated_at` 项。
